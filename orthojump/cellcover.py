"""Cell-level knife cover: choose a small measurement panel that sorts individual samples.

Coin picture. For every ordered pair of classes (A, B), each measurement is a coin: its two sides are which
class sits higher, its edge is the knife cut that best splits A from B (argmax of the Kolmogorov-Smirnov gap).
A measurement "sorts" sample i of class A away from B if its cut is a real one (sharpness D >= delta) and
sample i lies on A's side. Items = (sample, other class); each ordered class pair carries total weight 1.

Convergence ("converge, then tighten"):
  phase 1  gains 1 for the first correct cut on an item, 0.5 for the second, 0 after (max coverage),
  phase 2  once the best phase-1 gain is below conv_frac of total weight, gains become 0.5**count
           (each extra correct cut halves the leftover cloud), so later picks keep stacking evidence.
Small budgets are polished by an exact integer program on the phase-1 objective.

Certificate: the LP relaxation bounds the best phase-1 value any panel of that size can reach, over all
candidate measurements. value / bound is a proven optimality ratio.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sps


@dataclass
class CellCoverResult:
    chosen: list
    value: float                  # phase-1 objective of the panel (first cut 1, second 0.5)
    max_value: float              # 1.5 x total item weight (every item cut twice)
    coverage: float               # weighted share of items with at least one correct cut
    bound: float | None = None    # LP upper bound on the best phase-1 value at this size
    method: str = ""
    notes: list = field(default_factory=list)

    @property
    def ratio(self) -> float | None:
        return None if self.bound is None else self.value / self.bound

    def report(self) -> str:
        s = f"[{self.method}] {len(self.chosen)} chosen; coverage {self.coverage:.3f}; value {self.value:.2f}/{self.max_value:.2f}"
        if self.bound is not None:
            s += f"; LP bound {self.bound:.2f} -> proven >= {100 * self.ratio:.1f}% of optimal"
        return s


class CellCover:
    def __init__(self, X, y, names=None, delta: float = 0.7, n_cuts: int = 32):
        X = np.asarray(X.toarray() if sps.issparse(X) else X, dtype=np.float32)
        y = np.asarray(y).astype(str)
        self.names = list(names) if names is not None else list(range(X.shape[1]))
        self.classes = sorted(set(y))
        grid = np.quantile(X, np.linspace(0.02, 0.98, n_cuts), axis=0)
        idx = [np.where(y == c)[0] for c in self.classes]
        G = X.shape[1]
        above = [(X[ix][:, None, :] > grid[None]).mean(0) for ix in idx]
        cols, wts, self.sharp = [], [], {}
        for a in range(len(self.classes)):
            xa = X[idx[a]]
            for b in range(len(self.classes)):
                if a == b:
                    continue
                diff = above[a] - above[b]
                k = np.abs(diff).argmax(0)
                up = diff[k, np.arange(G)] > 0
                cut = grid[k, np.arange(G)]
                D = np.abs(diff).max(0)
                ok = D >= min(delta, D.max())          # floor: the bluntest pair keeps its best cuts
                self.sharp[(self.classes[a], self.classes[b])] = D
                cols.append(np.where(up[None], xa > cut[None], xa <= cut[None]) & ok[None])
                wts.append(np.full(len(idx[a]), 1.0 / len(idx[a])))
        self.C = np.concatenate(cols, 0).T             # measurements x items
        self.w = np.concatenate(wts)

    # objective helpers
    def _value(self, idx) -> float:
        cnt = self.C[idx].sum(0) if len(idx) else np.zeros(self.C.shape[1])
        return float((self.w * ((cnt >= 1) + 0.5 * (cnt >= 2))).sum())

    def _result(self, idx, method, bound=None) -> CellCoverResult:
        cnt = self.C[idx].sum(0)
        return CellCoverResult([self.names[i] for i in idx], self._value(idx), 1.5 * float(self.w.sum()),
                               float((self.w * (cnt >= 1)).sum() / self.w.sum()), bound, method)

    def greedy(self, n: int, conv_frac: float = 0.01) -> list[int]:
        Cf = self.C.astype(np.float32)
        cnt = np.zeros(self.C.shape[1]); ch: list[int] = []; geo = False; W = self.w.sum()
        for _ in range(min(n, self.C.shape[0])):
            if not geo:
                gain = Cf @ (self.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32)
                gain[ch] = -1
                if gain.max() < conv_frac * W:
                    geo = True
            if geo:
                gain = Cf @ (self.w * 0.5 ** cnt).astype(np.float32)
                gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); cnt += self.C[g]
        return ch

    def _lp(self, n: int, integral: bool, time_limit: float):
        from scipy.optimize import Bounds, LinearConstraint, linprog, milp
        Cs = sps.csr_matrix(self.C.T.astype(np.float64)); G, I = self.C.shape
        A = sps.vstack([sps.hstack([-Cs, sps.eye(I), sps.eye(I)]),                       # z1 + z2 <= cuts
                        sps.hstack([sps.csr_matrix((I, G)), -sps.eye(I), sps.eye(I)]),     # z2 <= z1
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * I))])]).tocsr()
        b = np.concatenate([np.zeros(2 * I), [n]]); c = -np.concatenate([np.zeros(G), self.w, 0.5 * self.w])
        if not integral:
            r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs")
            return -r.fun, None
        m = milp(c, constraints=[LinearConstraint(A, -np.inf, b)], bounds=Bounds(0, 1),
                 integrality=np.concatenate([np.ones(G), np.zeros(2 * I)]), options={"time_limit": time_limit})
        return (None, None) if m.x is None else (-m.fun, [int(g) for g in np.where(m.x[:G] > 0.5)[0]][:n])

    def select(self, n: int, exact_up_to: int = 8, certify: bool = True, time_limit: float = 60.0) -> CellCoverResult:
        idx, method = self.greedy(n), "greedy"
        if n <= exact_up_to:
            _, ex = self._lp(n, True, time_limit)
            if ex is not None and self._value(ex) >= self._value(idx):
                idx, method = ex, "exact-ILP"
        bound = self._lp(n, False, 0)[0] if certify else None
        return self._result(idx, method, bound)
