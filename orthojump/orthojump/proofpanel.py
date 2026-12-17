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

Size switch (0.3.5, an option; the default is unchanged): select(n, small="mrmr", cutoff=6) returns mRMR's panel at a
budget of `cutoff` or fewer and the default cover above it. Registered test survived, margins under 0.01; the cut-off of
6 isn't pinned down by the data (any value from 4 to 7 gave the same result). The certificate is always reported for
whichever panel is returned (benchmarks/cytometry3/PREREG_2026-12-13_size_switch.md: on fresh spectral flow data it beat
the default by 0.008 and mRMR by 0.007 on average over 4, 6, 8 and 12 markers). It was tested on cytometry panels.

Three candidates for a new default are in history, not in the package: the second-cut cap (withdrawn before its test;
8eb33c1), graded accumulation (0.3.2; rejected by its mouse MERFISH non-regression check; 101ef35) and first cuts first
(0.3.3; killed on its fresh skin MERFISH test, 12 December 2026: it trailed SepSolve by 0.0105 at 8 genes, past the
0.005 line; removed in 0.3.4; tag first-cuts-tested; benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md).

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


@dataclass
class ProofPanelResult:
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
            s += (f"; LP bound {self.bound:.2f} -> certified within {100 * (1 - self.ratio):.1f}% of the best possible "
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


def _mrmr(X, y, n):
    """mRMR: relevance = mutual information with the label (scaled to max 1), redundancy = mean absolute correlation
    with the measurements already chosen. Identical to benchmarks/cytometry/cyto_lib.mrmr, which the size-switch test
    used; it runs on the reference data given to ProofPanel."""
    from sklearn.feature_selection import mutual_info_classif
    rel = mutual_info_classif(X, y, random_state=0)
    rel = rel / (rel.max() + 1e-12)
    R = np.abs(np.nan_to_num(np.corrcoef(X.T)))
    ch = [int(rel.argmax())]
    while len(ch) < min(n, X.shape[1]):
        s = rel - R[:, ch].mean(1)
        s[ch] = -np.inf
        ch.append(int(s.argmax()))
    return ch[:n]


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
        # 0.3.5: the request is capped at the pool; the markers order is built one pick at a time, so its first k picks
        # are the same for any longer request, and no panel changes (the uncapped call crashed when n + the cover's
        # picks exceeded the pool: benchmarks/cytometry3, amendment A4)
        want = min(n + len(edge), self.C.shape[0])
        rest = [int(g) for g in _marker_order(self._X, self._y, self.classes)(want) if g not in edge]
        return edge + rest[: n - len(edge)], len(edge)

    def _merged_items(self):
        """the distinct cut patterns (items no measurement cuts are dropped) as a sparse patterns x measurements
        matrix, with each pattern's summed item weight. Identical items give identical LP constraints, so merging them
        leaves the LP optimum unchanged. (0.3.3's helper; benchmarks/cytometry2/c2_lib.merged_items.)"""
        C = self.C
        kept = np.where(C.any(0))[0]
        if not len(kept):
            return sps.csr_matrix((0, C.shape[0])), np.zeros(0)
        rows = np.ascontiguousarray(np.packbits(C[:, kept], axis=0).T)
        _, first, inv = np.unique(rows.view(np.dtype((np.void, rows.shape[1]))).ravel(), return_index=True,
                                  return_inverse=True)
        wu = np.bincount(inv.ravel(), weights=self.w[kept], minlength=len(first))
        g, u = np.nonzero(C[:, kept[first]])
        return sps.csr_matrix((np.ones(len(g)), (u, g)), shape=(len(first), C.shape[0])), wu

    def _bound_merged(self, n: int) -> float | None:
        """the LP bound of _lp(n, integral=False), solved over the merged patterns: the same optimum, and fast when
        few patterns are distinct (cytometry: a few hundred). None if the solver stops without an optimum."""
        from scipy.optimize import linprog
        P, wu = self._merged_items()
        G, U = self.C.shape[0], P.shape[0]
        if U == 0:
            return 0.0
        eye = sps.eye(U)
        A = sps.vstack([sps.hstack([-P, eye, eye]),                                       # z1 + z2 <= the item's cuts
                        sps.hstack([sps.csr_matrix((U, G)), -eye, eye]),                    # z2 <= z1
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * U))])]).tocsr()
        b = np.concatenate([np.zeros(2 * U), [n]])
        c = -np.concatenate([np.zeros(G), wu, 0.5 * wu])
        r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs")
        return -r.fun if r.status == 0 else None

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

    def select(self, n: int, exact_up_to: int = 0, certify="auto", time_limit: float = 60.0,
               hybrid: bool = False, small: str | None = None, cutoff: int = 6) -> ProofPanelResult:
        """The default (0.3.6): greedy at every size, plus the certificate. That is the recipe every benchmark
        tested (exact_up_to=0). exact_up_to=k is an option: at a budget of k or fewer it also runs an exact step (an
        integer program stopped after time_limit seconds) and keeps that panel when it covers at least as well as
        greedy's. The step stops on the clock, so under CPU load it can return a different panel.

        hybrid=True: the hybrid recipe (pair cover, then markers) instead of the default cover; no exact step.

        small="mrmr" (0.3.5, the size switch; an option, the default is unchanged): mRMR's panel, computed on the
        reference data, at a budget of `cutoff` or fewer; the default cover above it (exact_up_to and time_limit apply
        there; the registered test used exact_up_to=0, the default since 0.3.6). Registered test survived,
        margins under 0.01; the cut-off of 6 isn't pinned down by the data (any value from 4 to 7 gave the same
        result). The certificate is always reported for whichever panel is returned: it is computed at any size (by
        the LP over merged patterns, the same bound), so certify=False is refused. Tested on cytometry panels."""
        if small is not None:
            return self._switch(n, small, cutoff, exact_up_to, certify, time_limit, hybrid)
        if hybrid:
            idx, n_edge = self._hybrid(n)
            do = self._certify(certify)
            res = self._result(idx, "hybrid", self._lp(len(idx), False, 0)[0] if do else None)
            res.notes.append(f"hybrid: {n_edge} from the single-cut pair cover, {len(idx) - n_edge} from the markers order")
            if certify == "auto" and not do:
                res.notes.append(_skip_note(self.C.shape[1]))
            return res
        return self._default(n, exact_up_to, certify, time_limit)

    def _switch(self, n, small, cutoff, exact_up_to, certify, time_limit, hybrid) -> ProofPanelResult:
        if small != "mrmr":
            raise ValueError(f'small must be None or "mrmr", not {small!r}')
        if hybrid:
            raise ValueError("the size switch takes the default cover above the cut-off; it was not tested with "
                             "hybrid=True")
        if certify is False:
            raise ValueError("the size switch always reports the certificate of the panel it returns")
        if n <= cutoff:
            res = self._result(_mrmr(self._X, self._y, n), "mrmr")
            res.notes.append(f"size switch: {n} markers <= cut-off {cutoff}, so mRMR's panel")
        else:
            res = self._default(n, exact_up_to, False, time_limit)
            res.notes.append(f"size switch: {n} markers > cut-off {cutoff}, so the default cover")
        res.bound = self._bound_merged(len(res.chosen))
        if res.bound is None:
            res.notes.append("certificate: the LP solver stopped without an optimum")
        return res

    def _default(self, n, exact_up_to, certify, time_limit) -> ProofPanelResult:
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
