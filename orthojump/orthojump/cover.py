"""Robust pairwise cover: every required pair must be separated by at least k measurements.

Use this when single measurements are noisy (genes drop out, sensors misread):
asking for k >= 2 distinct separators per pair builds in redundancy on purpose.

Input is a boolean matrix sep[m, p]: does measurement m separate pair p? That
relation need not come from a labeling, so margin-based rules work, e.g.
"gene g separates cell types A and B if their detection rates differ by >= 0.4".
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass
class CoverResult:
    chosen: list[str]
    deficit: float            # weighted shortfall still unmet (0 = every pair has its k)
    min_separators: int       # weakest pair: how many chosen measurements split it
    unmet_pairs: list         # pairs still below their k
    total_cost: float
    method: str
    lower_bound: float | None = None   # LP bound on the optimum (exact method only)

    def report(self) -> str:
        s = [f"[{self.method}] {len(self.chosen)} chosen, cost {self.total_cost:g}, "
             f"weakest pair split {self.min_separators}x, deficit {self.deficit:g}"]
        if self.lower_bound is not None:
            s.append(f"  LP lower bound on optimum cost: {self.lower_bound:.3f}")
        if self.unmet_pairs:
            s.append(f"  unmet pairs ({len(self.unmet_pairs)}): {self.unmet_pairs[:8]}")
        return "\n".join(s)


class PairCover:
    def __init__(self, names: Sequence[str], pairs: Sequence, sep: np.ndarray,
                 k: int | Sequence[int] = 1, weights: Sequence[float] | None = None,
                 cost: Sequence[float] | None = None):
        self.names = list(names)
        self.pairs = list(pairs)
        self.sep = np.asarray(sep, dtype=bool)
        if self.sep.shape != (len(self.names), len(self.pairs)):
            raise ValueError("sep must have shape (n_measurements, n_pairs)")
        P = len(self.pairs)
        self.k = np.full(P, k, dtype=int) if np.isscalar(k) else np.asarray(k, dtype=int)
        self.w = np.ones(P) if weights is None else np.asarray(weights, dtype=float)
        self.cost = np.ones(len(self.names)) if cost is None else np.asarray(cost, dtype=float)
        # a pair can never get more separators than exist
        self.k_feasible = np.minimum(self.k, self.sep.sum(0))

    def _deficit(self, counts: np.ndarray) -> float:
        return float((self.w * np.maximum(0, self.k - counts)).sum())

    def _result(self, idx: list[int], method: str, lb=None) -> CoverResult:
        counts = self.sep[idx].sum(0) if idx else np.zeros(len(self.pairs), int)
        unmet = [self.pairs[p] for p in np.where(counts < self.k)[0]]
        return CoverResult([self.names[i] for i in idx], self._deficit(counts),
                           int(counts.min()) if len(self.pairs) else 0, unmet,
                           float(self.cost[idx].sum()) if idx else 0.0, method, lb)

    def greedy(self, budget: int | None = None, start: Sequence[str] = (), use_cost: bool = True) -> CoverResult:
        """Add the measurement that cuts the weighted deficit most (per cost), until
        every pair has its k, the budget is spent, or nothing helps."""
        idx = [self.names.index(s) for s in start]
        counts = self.sep[idx].sum(0) if idx else np.zeros(len(self.pairs), int)
        avail = np.ones(len(self.names), bool); avail[idx] = False
        while budget is None or len(idx) < budget:
            need = (counts < self.k).astype(float) * self.w          # pairs still short
            if need.sum() == 0:
                break
            gain = self.sep[:, :].astype(float) @ need               # weighted pairs each candidate helps
            gain[~avail] = 0
            score = gain / self.cost if use_cost else gain
            j = int(np.argmax(score))
            if gain[j] <= 0:
                break
            idx.append(j); avail[j] = False; counts = counts + self.sep[j]
        return self._result(idx, "greedy")

    def best_with_budget(self, budget: int) -> CoverResult:
        """Greedy that, once every pair meets k, keeps raising the bar (k+1, k+2, ...)
        so a fixed panel size buys extra robustness instead of stopping early."""
        idx: list[int] = []
        counts = np.zeros(len(self.pairs), int)
        avail = np.ones(len(self.names), bool)
        target = self.k.copy()
        while len(idx) < budget:
            need = (counts < target).astype(float) * self.w
            if need.sum() == 0:
                target = target + 1
                continue
            gain = self.sep.astype(float) @ need; gain[~avail] = 0
            j = int(np.argmax(gain / self.cost))
            if gain[j] <= 0:
                target = target + 1
                if (target > self.sep.sum(0)).all():
                    break
                continue
            idx.append(j); avail[j] = False; counts = counts + self.sep[j]
        return self._result(idx, f"greedy-budget{budget}")

    def exact(self, time_limit: float = 60.0) -> CoverResult:
        """Minimum-cost set meeting every pair's feasible k, by integer programming
        (scipy.optimize.milp). Also reports the LP relaxation bound: no set can be
        cheaper than that, which is a certificate on panel size."""
        from scipy.optimize import Bounds, LinearConstraint, milp
        A = self.sep.T.astype(float)                        # pairs x measurements
        cons = LinearConstraint(A, lb=self.k_feasible, ub=np.inf)
        bounds = Bounds(0, 1)
        lp = milp(self.cost, constraints=[cons], bounds=bounds, integrality=np.zeros(len(self.names)))
        res = milp(self.cost, constraints=[cons], bounds=bounds,
                   integrality=np.ones(len(self.names)), options={"time_limit": time_limit})
        if res.x is None:
            raise RuntimeError(f"ILP failed: {res.message}")
        idx = [int(i) for i in np.where(res.x > 0.5)[0]]
        return self._result(idx, "exact-ILP", lb=float(lp.fun) if lp.x is not None else None)
