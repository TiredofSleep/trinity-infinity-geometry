"""ProofPanel: choose a small measurement panel that sorts individual samples, with a certificate.

Renamed from CellCover in 0.3.0 (the name belongs to a published Johns Hopkins method). CellCover and
CellCoverResult remain as aliases, and `orthojump.cellcover` as a module alias, for 0.3.x only.

Coin picture. For every ordered pair of classes (A, B), each measurement is a coin: its two sides are which
class sits higher, its edge is the knife cut that best splits A from B (argmax of the Kolmogorov-Smirnov gap).
A measurement "sorts" sample i of class A away from B if its cut is a real one (sharpness D >= delta) and
sample i lies on A's side. Items = (sample, other class); each ordered class pair carries total weight 1.

Convergence ("converge, then tighten"):
  phase 1  gains 1 for the first correct cut on an item, 0.5 for the second, 0 after (max coverage),
  phase 2  once the best phase-1 gain is below conv_frac of total weight, gains become 0.5**count
           (each extra correct cut halves the leftover cloud), so later picks keep stacking evidence.
Small budgets are polished by an exact integer program on the phase-1 objective.

Hybrid (0.3.1, an option; the default is unchanged): select(n, hybrid=True) covers every class pair once with the
single-cut pair cover (orthojump.PairCover, k = 1, on the same knife sharpness and floor), then fills the rest of the
budget from the markers order (classes in turn, each class's genes by standardized mean difference). It is the hybrid
arm of the benchmarks; it led frozen at 16 genes on mouse MERFISH and carotid plaque and trailed it in cytometry and
on SEA-AD (benchmarks/spatial_human/PREREG_2026-12-11_human_spatial.md). It ignores groups=.

First cuts first (0.3.3; KILLED on its fresh test, 12 December 2026, so not recommended; the default is unchanged):
select(n, first_cuts=True). Before the
default's phase 1 it runs a stage that credits first cuts only (an item cut for the first time earns its weight; a second
cut earns nothing) while that stage's best gain is at least conv_frac of the total weight; phase 1 and phase 2 then run
exactly as in the default, on the default's items, weights, knives and floor. Its certificate is on first-cut coverage
(the weight of items at least one panel measurement cuts): the smaller of an LP bound (identical items merged, 60-minute
limit) and the online bound (coverage plus the n largest single-measurement gains, valid because coverage is monotone
and submodular); the result says which. Registered before any code in
benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md, with its test, kill and non-regression rules. No exact step.
On the fresh skin MERFISH test it trailed SepSolve by 0.0105 at 8 genes (the kill line was 0.005) while staying within
0.002 of the default; the option is kept as the tested code.
Two earlier candidates are in history, not in the package: the second-cut cap (withdrawn before its test; 8eb33c1) and
graded accumulation (rejected by its mouse MERFISH non-regression check; 101ef35).

Certificate: the LP relaxation bounds the best phase-1 value any panel of that size can reach, over all
candidate measurements. value / bound is the certified share of the best possible value. By default (certify="auto") it is skipped above
MAX_CERT_ITEMS items, and the result says so: the exact LP took 29 min at 205k items and 1.5-3.3 h at about 540k, and a
fast Lagrangian bound missed its registered check (benchmarks/atlas/PREREG_2026-12-10_lagrangian_bound.md).
certify=True computes it at any size.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from itertools import combinations

import numpy as np
import scipy.sparse as sps

from .cover import PairCover

FIRST_CUTS_LP_SECONDS = 3600        # select(first_cuts=True): the merged LP's registered time limit (12 December 2026)
_GENE_BLOCK = 64                    # measurements per block when first-cut gains are summed in float64


@dataclass
class ProofPanelResult:
    chosen: list
    value: float                  # phase-1 objective of the panel (first cut 1, second 0.5)
    max_value: float              # 1.5 x total item weight (every item cut twice)
    coverage: float               # weighted share of items with at least one correct cut
    bound: float | None = None    # LP upper bound on the best phase-1 value at this size
    method: str = ""
    notes: list = field(default_factory=list)
    bound_kind: str = "LP bound"  # first_cuts=True: "LP bound" or "online bound"

    @property
    def ratio(self) -> float | None:
        return None if self.bound is None else self.value / self.bound

    def report(self) -> str:
        s = f"[{self.method}] {len(self.chosen)} chosen; coverage {self.coverage:.3f}; value {self.value:.2f}/{self.max_value:.2f}"
        if self.bound is not None:
            s += (f"; {self.bound_kind} {self.bound:.2f} -> certified within {100 * (1 - self.ratio):.1f}% of the best possible "
                  f"coverage")
        return s


MAX_CERT_ITEMS = 250_000


def _skip_note(items: int) -> str:
    return (f"certificate skipped: {items:,} items > {MAX_CERT_ITEMS:,}, where the exact LP takes about half an hour "
            f"to hours; pass certify=True to compute it anyway")


def _marker_order(X, y, classes):
    """Markers order: classes in turn, each class's measurements by (class mean - rest mean) / sd, best first.
    Identical to benchmarks/atlas/atlas_lib.marker_order, which the hybrid arm of the benchmarks used."""
    sd = X.std(0) + 1e-9
    orders = [list(np.argsort(-((X[y == t].mean(0) - X[y != t].mean(0)) / sd))) for t in classes]

    def take(n):
        out, ptr = [], [0] * len(classes)
        while len(out) < n:
            for i in range(len(classes)):
                while orders[i][ptr[i]] in out:
                    ptr[i] += 1
                out.append(orders[i][ptr[i]])
                ptr[i] += 1
                if len(out) == n:
                    break
        return out
    return take


class ProofPanel:
    def __init__(self, X, y, names=None, delta: float = 0.7, n_cuts: int = 32, groups=None, min_group_cells: int = 5):
        X = np.asarray(X.toarray() if sps.issparse(X) else X, dtype=np.float32)
        y = np.asarray(y).astype(str)
        self.names = list(names) if names is not None else list(range(X.shape[1]))
        self.delta, self._X, self._y = delta, X, y        # kept for select(hybrid=True)
        self.classes = sorted(set(y))
        grid = np.quantile(X, np.linspace(0.02, 0.98, n_cuts), axis=0)
        idx = [np.where(y == c)[0] for c in self.classes]
        G = X.shape[1]
        above = [(X[ix][:, None, :] > grid[None]).mean(0) for ix in idx]
        # v0.3 stable cuts: per-group class profiles (a cut must stay sharp inside every qualifying group)
        gprof = []
        if groups is not None:
            groups = np.asarray(groups)
            for g in np.unique(groups):
                prof = {}
                for ci, c in enumerate(self.classes):
                    m = (groups == g) & (y == c)
                    if m.sum() >= min_group_cells:
                        prof[ci] = (X[m][:, None, :] > grid[None]).mean(0)
                gprof.append(prof)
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
                for prof in gprof:                      # v0.3: same cut must also be sharp within each group
                    if a in prof and b in prof:
                        gd = np.abs(prof[a] - prof[b])[k, np.arange(G)]
                        ok_g = ok & (gd >= delta)
                        if ok_g.any():
                            ok = ok_g
                self.sharp[(self.classes[a], self.classes[b])] = D
                cols.append(np.where(up[None], xa > cut[None], xa <= cut[None]) & ok[None])
                wts.append(np.full(len(idx[a]), 1.0 / len(idx[a])))
        self.C = np.concatenate(cols, 0).T             # measurements x items
        self.w = np.concatenate(wts)

    # objective helpers
    def _value(self, idx) -> float:
        cnt = self.C[idx].sum(0) if len(idx) else np.zeros(self.C.shape[1])
        return float((self.w * ((cnt >= 1) + 0.5 * (cnt >= 2))).sum())

    def _result(self, idx, method, bound=None) -> ProofPanelResult:
        cnt = self.C[idx].sum(0)
        return ProofPanelResult([self.names[i] for i in idx], self._value(idx), 1.5 * float(self.w.sum()),
                               float((self.w * (cnt >= 1)).sum() / self.w.sum()), bound, method)

    def greedy(self, n: int, conv_frac: float = 0.01, fixed=None, second: float = 0.5, prior=None) -> list[int]:
        """n = total panel size; fixed = indices that are already on the panel (add-on mode)."""
        Cf = self.C.astype(np.float32)
        ch: list[int] = [int(i) for i in (fixed or [])]
        cnt = self.C[ch].sum(0).astype(float) if ch else np.zeros(self.C.shape[1]); geo = False; W = self.w.sum()
        boost = np.ones(self.C.shape[0]) if prior is None else np.asarray(prior, float)
        for _ in range(max(0, min(n, self.C.shape[0]) - len(ch))):
            if not geo:
                gain = Cf @ (self.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, second, 0.0))).astype(np.float32)
                gain = gain * boost; gain[ch] = -1
                if gain.max() < conv_frac * W:
                    geo = True
            if geo:
                gain = (Cf @ (self.w * 0.5 ** cnt).astype(np.float32)) * boost
                gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); cnt += self.C[g]
        return ch

    # --- first cuts first (killed on its fresh test; benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md)
    def first_cuts_trace(self, n: int, conv_frac: float = 0.01) -> tuple[list[int], list[str]]:
        """the candidate's picks and the stage of each: "A" (first cuts only: an item cut for the first time earns its
        weight, a second cut nothing) while A's best gain is at least conv_frac x total weight, then the default's
        phase "1" (first cut 1, second 0.5) and phase "2" (0.5 ** count), unchanged"""
        Cf = self.C.astype(np.float32); W = self.w.sum()
        ch: list[int] = []; stages: list[str] = []; cnt = np.zeros(self.C.shape[1]); stage = "A"
        for _ in range(min(n, self.C.shape[0])):
            if stage == "A":
                gain = Cf @ (self.w * (cnt == 0)).astype(np.float32); gain[ch] = -1
                if gain.max() < conv_frac * W:
                    stage = "1"
            if stage == "1":
                gain = Cf @ (self.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32)
                gain[ch] = -1
                if gain.max() < conv_frac * W:
                    stage = "2"
            if stage == "2":
                gain = Cf @ (self.w * 0.5 ** cnt).astype(np.float32); gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); stages.append(stage); cnt += self.C[g]
        return ch, stages

    def greedy_first_cuts(self, n: int, conv_frac: float = 0.01) -> list[int]:
        return self.first_cuts_trace(n, conv_frac)[0]

    def first_cut_value(self, idx) -> float:
        """first-cut coverage F(P): the weight of the items that at least one measurement of the panel cuts"""
        idx = list(idx)
        return float((self.w * self.C[idx].any(0)).sum()) if idx else 0.0

    def _first_cut_gains(self, idx) -> np.ndarray:
        """each measurement's first-cut gain over the panel (weight of the items it cuts that the panel does not cut),
        summed in float64 so that the bound built on it holds to rounding"""
        idx = list(idx)
        v = self.w * ~(self.C[idx].any(0) if idx else np.zeros(self.C.shape[1], bool))
        out = np.empty(self.C.shape[0])
        for a in range(0, self.C.shape[0], _GENE_BLOCK):
            out[a:a + _GENE_BLOCK] = self.C[a:a + _GENE_BLOCK].astype(np.float64) @ v
        return out

    def first_cut_online_bound(self, idx, n: int) -> float:
        """F(P) plus the n largest single-measurement first-cut gains over P. First-cut coverage is monotone and
        submodular, so this bounds the best coverage of any n-measurement panel (Nemhauser, Wolsey and Fisher 1978;
        the online bound of Leskovec et al. 2007)"""
        return self.first_cut_value(idx) + float(np.sort(self._first_cut_gains(idx))[::-1][:n].sum())

    def _merged_items(self):
        """the distinct cut patterns (columns of C; items no measurement cuts are dropped) as a sparse patterns x
        measurements matrix, with each pattern's summed item weight. Identical items give identical LP constraints,
        so merging them leaves the LP optimum unchanged."""
        kept = np.where(self.C.any(0))[0]
        if not len(kept):
            return sps.csr_matrix((0, self.C.shape[0])), np.zeros(0)
        rows = np.ascontiguousarray(np.packbits(self.C[:, kept], axis=0).T)
        _, first, inv = np.unique(rows.view(np.dtype((np.void, rows.shape[1]))).ravel(), return_index=True,
                                  return_inverse=True)
        wu = np.bincount(inv.ravel(), weights=self.w[kept], minlength=len(first))
        g, u = np.nonzero(self.C[:, kept[first]])
        return sps.csr_matrix((np.ones(len(g)), (u, g)), shape=(len(first), self.C.shape[0])), wu

    def first_cut_lp_bound(self, n: int, time_limit: float = FIRST_CUTS_LP_SECONDS, merge: bool = True):
        """LP bound on the best first-cut coverage of any n-measurement panel: max sum w z subject to z <= 1,
        z <= the sum of x over the measurements that cut the item, sum x <= n, 0 <= x <= 1. merge=False solves it item
        by item (for checks). None if the solver stops without an optimum (the time limit)."""
        from scipy.optimize import linprog
        G = self.C.shape[0]
        if merge:
            P, wz = self._merged_items()
        else:
            g, i = np.nonzero(self.C)
            P, wz = sps.csr_matrix((np.ones(len(g)), (i, g)), shape=(self.C.shape[1], G)), self.w
        U = P.shape[0]
        if U == 0:
            return 0.0
        A = sps.vstack([sps.hstack([-P, sps.eye(U)]),                                      # z <= the item's cuts
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, U))])]).tocsr()
        b = np.concatenate([np.zeros(U), [n]])
        c = -np.concatenate([np.zeros(G), wz])
        r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs", options={"time_limit": float(time_limit)})
        return -r.fun if r.status == 0 else None

    def first_cut_certificate(self, idx, lp_bound=None) -> dict:
        """the registered certificate: F(P) over the smaller of the LP bound (passed in, since it depends only on the
        panel size; None if not computed or not finished) and the online bound (always computed); says which"""
        idx = list(idx)
        F, online = self.first_cut_value(idx), self.first_cut_online_bound(idx, len(idx))
        bound, kind = (lp_bound, "LP bound") if lp_bound is not None and lp_bound <= online else (online, "online bound")
        return dict(value=F, bound=bound, ratio=F / bound if bound > 0 else 1.0, kind=kind, lp=lp_bound, online=online)

    def _continue(self, start: list[int], n: int) -> list[int]:
        """Extend a partial panel to n picks with geometric gains (each extra correct cut halves the cloud)."""
        Cf = self.C.astype(np.float32); ch = list(start)
        cnt = self.C[ch].sum(0).astype(float) if ch else np.zeros(self.C.shape[1])
        while len(ch) < min(n, self.C.shape[0]):
            gain = Cf @ (self.w * 0.5 ** cnt).astype(np.float32); gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); cnt += self.C[g]
        return ch

    def greedy_cost(self, cost, budget: float, conv_frac: float = 0.01) -> list[int]:
        """Cost-aware selection: greedy by gain per unit cost while the budget lasts (phase 1, then halving)."""
        cost = np.asarray(cost, float); Cf = self.C.astype(np.float32)
        cnt = np.zeros(self.C.shape[1]); ch: list[int] = []; spent = 0.0; geo = False; W = self.w.sum()
        while True:
            afford = np.where((cost <= budget - spent + 1e-9))[0]; afford = np.setdiff1d(afford, ch)
            if len(afford) == 0: break
            if not geo:
                gain = Cf[afford] @ (self.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32)
                if gain.max() < conv_frac * W: geo = True
            if geo:
                gain = Cf[afford] @ (self.w * 0.5 ** cnt).astype(np.float32)
            g = int(afford[np.argmax(gain / cost[afford])]); ch.append(g); cnt += self.C[g]; spent += cost[g]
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

    def _hybrid(self, n: int) -> tuple[list[int], int]:
        """single-cut pair cover over unordered class pairs (knife sharpness D >= min(delta, the pair's best D)),
        then the markers order; returns (indices, how many came from the cover)"""
        n = min(n, self.C.shape[0])
        pairs = list(combinations(range(len(self.classes)), 2))
        D = np.stack([self.sharp[(self.classes[a], self.classes[b])] for a, b in pairs], 1)
        sep = D >= np.minimum(self.delta, D.max(0))
        edge = [int(g) for g in PairCover(list(range(self.C.shape[0])), pairs, sep, k=1).greedy(budget=n).chosen]
        rest = [int(g) for g in _marker_order(self._X, self._y, self.classes)(n + len(edge)) if g not in edge]
        return edge + rest[: n - len(edge)], len(edge)

    def _certify(self, certify) -> bool:
        """certify = True / False, or "auto": only up to MAX_CERT_ITEMS items."""
        return bool(certify) if certify != "auto" else self.C.shape[1] <= MAX_CERT_ITEMS

    def audit(self, panel, top_swaps: int = 5, worst_pairs: int = 5, certify="auto") -> dict:
        """Score an existing panel: certified distance from the best panel of the same size, the class pairs it
        sorts worst, and the single swaps (drop one, add one) that raise the objective most."""
        pos = {nm: i for i, nm in enumerate(self.names)}
        idx = [pos[p] for p in panel if p in pos]
        missing = [p for p in panel if p not in pos]
        n = len(idx); val = self._value(idx); bound = self._lp(n, False, 0)[0] if n and self._certify(certify) else None
        cnt = self.C[idx].sum(0) if idx else np.zeros(self.C.shape[1])
        # per ordered class pair: weighted share of samples with >= 1 correct cut
        pairs, start = [], 0
        for a in self.classes:
            for b in self.classes:
                if a == b:
                    continue
                k = int(round(1.0 / self.w[start])) if self.w[start] > 0 else 0
                seg = slice(start, start + k); pairs.append(((a, b), float((cnt[seg] >= 1).mean()))); start += k
        pairs.sort(key=lambda t: t[1])
        swaps = []
        if idx:
            Cf = self.C.astype(np.float32); out = np.setdiff1d(np.arange(self.C.shape[0]), idx)
            for j, g in enumerate(idx):
                rest = idx[:j] + idx[j + 1:]; c0 = self.C[rest].sum(0) if rest else np.zeros(self.C.shape[1])
                mult = self.w * np.where(c0 == 0, 1.0, np.where(c0 == 1, 0.5, 0.0))
                gain = Cf[out] @ mult.astype(np.float32); best = int(gain.argmax())
                new_val = float((self.w * ((c0 >= 1) + 0.5 * (c0 >= 2))).sum() + gain[best])
                if new_val > val + 1e-9:
                    swaps.append(dict(drop=self.names[g], add=self.names[int(out[best])], gain=new_val - val))
            swaps.sort(key=lambda s: -s["gain"])
        return dict(size=n, value=val, bound=bound, ratio=(val / bound) if bound else None,
                    coverage=float((self.w * (cnt >= 1)).sum() / self.w.sum()), worst_pairs=pairs[:worst_pairs],
                    swaps=swaps[:top_swaps], not_in_reference=missing,
                    notes=[_skip_note(self.C.shape[1])] if n and certify == "auto" and not self._certify(certify) else [])

    def select(self, n: int, exact_up_to: int = 8, certify="auto", time_limit: float = 60.0,
               hybrid: bool = False, first_cuts: bool = False) -> ProofPanelResult:
        """hybrid=True: the hybrid recipe (pair cover, then markers) instead of the default cover; no exact step.
        first_cuts=True: first cuts first (killed); no exact step; value, maximum, coverage and certificate are on
        first-cut coverage. Its online bound is always computed unless certify=False; its LP bound follows certify
        (certify="auto": only up to MAX_CERT_ITEMS items)."""
        if hybrid and first_cuts:
            raise ValueError("choose hybrid or first_cuts, not both")
        if first_cuts:
            idx, stages = self.first_cuts_trace(n)
            W, F = float(self.w.sum()), self.first_cut_value(idx)
            cert = None
            if certify is not False:
                cert = self.first_cut_certificate(idx, self.first_cut_lp_bound(len(idx)) if self._certify(certify) else None)
            res = ProofPanelResult([self.names[i] for i in idx], F, W, F / W, None if cert is None else cert["bound"],
                                   "first-cuts", bound_kind="LP bound" if cert is None else cert["kind"])
            res.notes.append(f"first cuts first: stage A (first cuts only) for {stages.count('A')} pick(s), then the "
                             f"default's phase 1 for {stages.count('1')} and phase 2 for {stages.count('2')}"
                             + (f"; certificate on first-cut coverage: {cert['kind']}" if cert else ""))
            if cert is not None and certify == "auto" and not self._certify(certify):
                res.notes.append(f"LP bound skipped: {self.C.shape[1]:,} items > {MAX_CERT_ITEMS:,}; the online bound "
                                 f"is used; pass certify=True to try the LP")
            return res
        if hybrid:
            idx, n_edge = self._hybrid(n)
            do = self._certify(certify)
            res = self._result(idx, "hybrid", self._lp(len(idx), False, 0)[0] if do else None)
            res.notes.append(f"hybrid: {n_edge} from the single-cut pair cover, {len(idx) - n_edge} from the markers order")
            if certify == "auto" and not do:
                res.notes.append(_skip_note(self.C.shape[1]))
            return res
        idx, method = self.greedy(n), "greedy"
        if n <= exact_up_to:
            _, ex = self._lp(n, True, time_limit)
            if ex is not None and self._value(ex) >= self._value(idx):
                # the ILP may stop early when extra picks add no phase-1 value: fill the budget
                # with the greedy continuation (phase 2 keeps stacking evidence)
                ex = ex + [g for g in self._continue(ex, n) if g not in ex]
                idx, method = ex[:n], "exact-ILP"
        do = self._certify(certify)
        res = self._result(idx, method, self._lp(n, False, 0)[0] if do else None)
        if certify == "auto" and not do:
            res.notes.append(_skip_note(self.C.shape[1]))
        return res


# Old names, kept for 0.3.x only (removed in 0.4).
CellCover = ProofPanel
CellCoverResult = ProofPanelResult
