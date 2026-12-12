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

Graded accumulation (0.3.2; REJECTED 12 December 2026 by its registered non-regression check on mouse MERFISH,
-0.013 at 16 genes; kept off by default, for the record, until the next candidate replaces it): select(n, graded=True). On a floor
pair (no measurement at D >= delta) every measurement adds credit D/delta to an item whose sample lies on its class's
side of that measurement's knife, and the item's total is capped at 1 (no second-cut level); sharp pairs are scored
exactly as in the default. Its certificate is the LP on that objective (per item, 30-minute limit) or a coarser valid
bound (one variable per floor ordered pair), and the result says which. Registered before any code in
benchmarks/graded/PREREG_2026-12-12_graded_accumulation.md, with its test, kill and non-regression rules. It ignores
groups=. (The second-cut cap registered the same day was withdrawn before its test; it is in history at 8eb33c1.)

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

GRADED_LP_SECONDS = 1800            # select(graded=True): the per-item LP's registered time limit (12 December 2026)
_CHUNK = 256                        # genes per block when the graded gains are computed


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
        cols, wts, ia, ib, self.sharp = [], [], [], [], {}
        self._floor, start = [], 0                    # floor ordered pairs: (first item, sides samples x genes, D)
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
                side = np.where(up[None], xa > cut[None], xa <= cut[None])
                if D.max() < delta:
                    self._floor.append((start, side, D))
                cols.append(side & ok[None])
                start += len(idx[a])
                wts.append(np.full(len(idx[a]), 1.0 / len(idx[a])))
                ia.append(np.full(len(idx[a]), a, np.int32)); ib.append(np.full(len(idx[a]), b, np.int32))
        self.C = np.concatenate(cols, 0).T             # measurements x items
        self.w = np.concatenate(wts)
        self._ia, self._ib = np.concatenate(ia), np.concatenate(ib)   # each item's own class and the class against
        self._gp = None                                 # graded parts, built on first use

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

    # --- graded accumulation (an option under test; benchmarks/graded/PREREG_2026-12-12_graded_accumulation.md)
    def _graded_parts(self):
        """(floor item indices, graded credit genes x floor items, sharp-item mask); built once"""
        if self._gp is None:
            G, I = self.C.shape
            if self._floor:
                fi = np.concatenate([np.arange(st, st + side.shape[0]) for st, side, _ in self._floor])
                E = np.concatenate([(side * (D / self.delta)[None]).T for _, side, D in self._floor], 1)
            else:
                fi, E = np.zeros(0, int), np.zeros((G, 0))
            sharp = np.ones(I, bool); sharp[fi] = False
            self._gp = (fi, np.ascontiguousarray(E, dtype=np.float32), sharp)
        return self._gp

    def _floor_gain(self, E, wf, room):
        """for every gene: sum over floor items of w * (min(1, c + e) - min(1, c)) = w * min(e, room)"""
        out = np.zeros(E.shape[0])
        if E.shape[1]:
            for a in range(0, E.shape[0], _CHUNK):
                out[a:a + _CHUNK] = np.minimum(E[a:a + _CHUNK], room[None]) @ wf
        return out

    def greedy_graded(self, n: int, conv_frac: float = 0.01) -> list[int]:
        """the default greedy with graded credit on floor pairs (sharp items exactly as in greedy)"""
        fi, E, sharp = self._graded_parts()
        Cs = (self.C & sharp[None]).astype(np.float32); wf = self.w[fi].astype(np.float64)
        ch: list[int] = []; cnt = np.zeros(self.C.shape[1]); cf = np.zeros(len(fi)); geo = False; W = self.w.sum()
        for _ in range(min(n, self.C.shape[0])):
            fg = self._floor_gain(E, wf, np.maximum(0.0, 1.0 - cf)) if len(fi) else 0.0
            if not geo:
                gain = Cs @ (self.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32) + fg
                gain[ch] = -1
                if gain.max() < conv_frac * W:
                    geo = True
            if geo:
                gain = (Cs @ (self.w * 0.5 ** cnt).astype(np.float32)) + fg
                gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); cnt += self.C[g] & sharp; cf += E[g]
        return ch

    def _graded_value(self, idx) -> tuple[float, float, float]:
        """(value, maximum, coverage) of a panel on the graded objective"""
        fi, E, sharp = self._graded_parts()
        cnt = self.C[idx].sum(0) if len(idx) else np.zeros(self.C.shape[1])
        ws = self.w[sharp]; cs = cnt[sharp]
        cf = np.minimum(1.0, E[idx].sum(0)) if len(idx) and len(fi) else np.zeros(len(fi))
        wf = self.w[fi]
        value = float((ws * ((cs >= 1) + 0.5 * (cs >= 2))).sum() + (wf * cf).sum())
        return value, float(1.5 * ws.sum() + wf.sum()), float(((ws * (cs >= 1)).sum() + (wf * cf).sum()) / self.w.sum())

    def _graded_lp(self, n: int, coarse: bool, time_limit: float):
        """LP bound on the graded objective over every n-measurement panel; coarse = one variable per floor ordered
        pair (always valid, looser); returns the bound, or None if the solver stopped without an optimum"""
        from scipy.optimize import linprog
        fi, E, sharp = self._graded_parts()
        G = self.C.shape[0]
        Cs = sps.csr_matrix(self.C[:, sharp].T.astype(np.float64)); Is = Cs.shape[0]; ws = self.w[sharp]
        if coarse:
            starts = np.cumsum([0] + [side.shape[0] for _, side, _ in self._floor])
            wf = self.w[fi]
            F = np.stack([E[:, starts[k]:starts[k + 1]] @ wf[starts[k]:starts[k + 1]] for k in range(len(self._floor))], 0) \
                if self._floor else np.zeros((0, G))                 # floor pairs x genes: sum of w * e
            Fs, wF = sps.csr_matrix(F), np.ones(F.shape[0])            # each ordered pair weighs 1
        else:
            Fs, wF = sps.csr_matrix(E.T.astype(np.float64)), self.w[fi]
        If = Fs.shape[0]
        A = sps.vstack([sps.hstack([-Cs, sps.eye(Is), sps.eye(Is), sps.csr_matrix((Is, If))]),        # z1 + z2 <= cuts
                        sps.hstack([sps.csr_matrix((Is, G)), -sps.eye(Is), sps.eye(Is), sps.csr_matrix((Is, If))]),
                        sps.hstack([-Fs, sps.csr_matrix((If, 2 * Is)), sps.eye(If)]),                  # z <= credit
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * Is + If))])]).tocsr()
        b = np.concatenate([np.zeros(2 * Is + If), [n]])
        c = -np.concatenate([np.zeros(G), ws, 0.5 * ws, wF])
        r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs", options={"time_limit": float(time_limit)})
        return -r.fun if r.status == 0 else None

    def graded_bound(self, n: int, time_limit: float = GRADED_LP_SECONDS) -> tuple[float | None, str, dict]:
        """the registered certificate bound on the graded objective: the coarse bound is always computed; the per-item
        LP is tried within time_limit seconds and, when it finishes, is the one reported (it is never looser)"""
        coarse = self._graded_lp(n, True, 1e9)
        if not self._floor:
            return coarse, "per-item LP (no floor pairs, so it equals the coarse bound)", dict(coarse=coarse, per_item=coarse)
        exact = self._graded_lp(n, False, time_limit)
        both = dict(coarse=coarse, per_item=exact)
        if exact is not None:
            return exact, "per-item LP", both
        if coarse is not None:
            return coarse, f"coarse bound (the per-item LP did not finish within {time_limit:.0f} s)", both
        return None, "none (neither LP finished)", both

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
               hybrid: bool = False, graded: bool = False) -> ProofPanelResult:
        """hybrid=True: the hybrid recipe (pair cover, then markers) instead of the default cover; no exact step.
        graded=True: graded accumulation on floor pairs (under test); no exact step; value, maximum, coverage and
        certificate are on the graded objective."""
        if hybrid and graded:
            raise ValueError("choose hybrid or graded, not both")
        if graded:
            idx = self.greedy_graded(n)
            value, top, cov = self._graded_value(idx)
            do = self._certify(certify)
            bound, kind, _ = self.graded_bound(len(idx)) if do else (None, "", {})
            res = ProofPanelResult([self.names[i] for i in idx], value, top, cov, bound, "greedy-graded")
            fi = self._graded_parts()[0]
            res.notes.append(f"graded: {len(self._floor)} floor ordered pairs ({len(fi):,} items) get graded credit"
                             + (f"; certificate: {kind}" if do else ""))
            if certify == "auto" and not do:
                res.notes.append(_skip_note(self.C.shape[1]))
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
