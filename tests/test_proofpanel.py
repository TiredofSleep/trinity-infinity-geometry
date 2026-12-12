import numpy as np
from orthojump import ProofPanel

def toy(seed=0):
    rng = np.random.default_rng(seed); n = 60
    y = np.repeat(["a", "b", "c"], n)
    X = rng.normal(0, 1, (3 * n, 30)).astype(np.float32)
    X[y == "a", 0] += 4; X[y == "b", 1] += 4; X[y == "c", 2] += 4   # one clean marker per class
    return X, y

def test_finds_planted_markers():
    X, y = toy(); r = ProofPanel(X, y).select(3)
    assert set(r.chosen) == {0, 1, 2}
    assert r.coverage > 0.95

def test_certificate_is_valid_upper_bound():
    X, y = toy(1); cc = ProofPanel(X, y)
    for n in (1, 2, 3, 5):
        r = cc.select(n)
        assert r.bound + 1e-6 >= r.value and 0 < r.ratio <= 1 + 1e-9

def test_exact_never_worse_than_greedy():
    X, y = toy(2); cc = ProofPanel(X, y)
    for n in (2, 4):
        assert cc.select(n).value + 1e-9 >= cc._value(cc.greedy(n))

def test_greedy_keeps_adding_after_convergence():
    X, y = toy(3); cc = ProofPanel(X, y)
    assert len(set(cc.greedy(12))) == 12

def test_select_always_fills_budget():
    # few informative features: the exact solver saturates early; select must still return n picks
    rng = np.random.default_rng(4); y = np.repeat(["a", "b", "c", "d"], 40)
    X = rng.integers(0, 3, (160, 10)).astype(np.float32); X[:, 0] = np.repeat([0, 1, 2, 3], 40)
    cc = ProofPanel(X, y)
    for n in (2, 5, 8):
        assert len(cc.select(n).chosen) == n

def test_audit_flags_weak_panel_and_suggests_markers():
    X, y = toy(5); cc = ProofPanel(X, y)
    weak = cc.audit([10, 11, 12])
    good = cc.audit([0, 1, 2])
    assert weak["ratio"] < good["ratio"] and good["ratio"] > 0.99
    assert weak["swaps"] and weak["swaps"][0]["add"] in (0, 1, 2)
    assert good["swaps"] == []

def test_addon_keeps_base_and_fills_gaps():
    X, y = toy(6); cc = ProofPanel(X, y)
    ch = cc.greedy(4, fixed=[10, 11])
    assert ch[:2] == [10, 11] and len(ch) == 4 and len(set(ch) & {0, 1, 2}) == 2

def test_cost_aware_respects_budget_and_prefers_cheap():
    X, y = toy(7); cc = ProofPanel(X, y)
    cost = np.ones(X.shape[1]); cost[0] = 10.0                   # marker 0 too expensive
    ch = cc.greedy_cost(cost, budget=3.0)
    assert cost[ch].sum() <= 3.0 and 0 not in ch and {1, 2} <= set(ch)

def test_report_runs_and_renders():
    from orthojump.report import analyze, render_html
    X, y = toy(8); names = [f"g{i}" for i in range(X.shape[1])]
    r = analyze(X, y, names, n=3, panel=["g10", "g11", "nope"])
    assert set(r["proofpanel"]["genes"]) == {"g0", "g1", "g2"} and r["user"]["missing"] == ["nope"]
    assert r["cellcover"] is r["proofpanel"]                   # old key, kept for 0.3.x
    page = render_html(r, "t", "toy")
    assert page.startswith("<!DOCTYPE html>") and "Blind spots" in page and "Audit of your current panel" in page


def test_certificate_skipped_above_size_threshold_unless_forced():
    import orthojump.proofpanel as M
    X, y = toy(3)
    cc = ProofPanel(X, y)
    keep = M.MAX_CERT_ITEMS
    try:
        M.MAX_CERT_ITEMS = cc.C.shape[1] - 1                     # this toy problem now counts as "large"
        auto = cc.select(3, exact_up_to=0)
        assert auto.bound is None and auto.ratio is None and "certificate skipped" in auto.notes[0]
        forced = cc.select(3, exact_up_to=0, certify=True)
        assert forced.bound is not None and forced.bound >= forced.value - 1e-9 and not forced.notes
        off = cc.select(3, exact_up_to=0, certify=False)
        assert off.bound is None and not off.notes
        a = cc.audit(auto.chosen)
        assert a["bound"] is None and "certificate skipped" in a["notes"][0]
        assert cc.audit(auto.chosen, certify=True)["bound"] is not None
    finally:
        M.MAX_CERT_ITEMS = keep
    assert cc.select(3, exact_up_to=0).bound is not None         # small problems keep their certificate


def test_old_names_still_work_for_one_version():
    import orthojump
    import orthojump.cellcover as old
    import orthojump.proofpanel as new
    assert orthojump.__version__.startswith("0.3.")
    assert orthojump.CellCover is orthojump.ProofPanel and orthojump.CellCoverResult is orthojump.ProofPanelResult
    assert old is new and old.CellCover is new.ProofPanel
    X, y = toy(4)
    a, b = orthojump.CellCover(X, y).select(3, exact_up_to=0), ProofPanel(X, y).select(3, exact_up_to=0)
    assert a.chosen == b.chosen and a.bound == b.bound
    assert "certified within" in b.report() and "optimal" not in b.report()

def test_hybrid_flag_matches_the_benchmark_recipe():
    # select(n, hybrid=True) must pick exactly what the benchmarks' hybrid arm built: the single-cut pair cover on
    # atlas_lib.pair_sharpness with the floor, then atlas_lib.marker_order (benchmarks/spatial_human/human_panels.py)
    import os, sys
    from orthojump import PairCover
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "benchmarks", "atlas"))
    import atlas_lib as L
    rng = np.random.default_rng(6); types = ["a", "b", "c", "d", "e"]
    y = np.repeat(types, 50)
    X = rng.gamma(1.0, 1.0, (250, 40)).astype(np.float32)
    for i, t in enumerate(types):
        X[y == t, i] += 2.0 if i < 3 else 0.5     # sharp markers for a, b, c; only graded ones for d and e
    pp = ProofPanel(X, y, delta=0.7)
    grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
    pairs, D = L.pair_sharpness(X, y, types, grid)
    assert (D.max(0) < 0.7).any()                 # at least one blunt pair, so the floor is exercised
    sep = D >= np.minimum(0.7, D.max(0))
    mk = L.marker_order(X, y, types)
    for n in (3, 6, 10):
        edge = [int(g) for g in PairCover(list(range(40)), pairs, sep, k=1).greedy(budget=n).chosen]
        want = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
        r = pp.select(n, hybrid=True, certify=False)
        assert r.chosen == want and r.method == "hybrid" and len(r.chosen) == n

def test_hybrid_is_an_option_and_the_default_is_unchanged():
    X, y = toy(7); pp = ProofPanel(X, y)
    a, b = pp.select(5), pp.select(5, hybrid=False)
    assert a.chosen == b.chosen and a.method in ("greedy", "exact-ILP")
    h = pp.select(5, hybrid=True)
    assert len(h.chosen) == 5 and h.method == "hybrid" and h.notes
    assert h.bound + 1e-6 >= h.value                  # the same certificate bounds any panel of that size

# --- first cuts first (registered 12 December 2026: benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md) ---
# (graded accumulation's tests left with its code: rejected, in history at 101ef35)
from itertools import combinations as _comb

def coded_toy(seed):
    # five big classes told apart by a two-gene code (d and e share it and differ only on a graded gene, 10), and one
    # small class s halfway on both code genes, with two clean markers of its own (genes 3 and 29): the plaque pattern
    rng = np.random.default_rng(seed)
    y = np.array([c for c in "abcde" for _ in range(60)] + ["s"] * 15)
    X = rng.normal(0, 1, (len(y), 30)).astype(np.float32)
    for c, (u, v) in {"a": (3, 3), "b": (3, 0), "c": (0, 3), "s": (1.5, 1.5)}.items():
        X[y == c, 0] += u; X[y == c, 1] += v
    X[y == "s", 3] += 4; X[y == "s", 29] += 4
    X[y == "e", 10] += 1.2
    return X, y

def floor_toy(seed=11, G=12):
    # a and b have sharp markers; c and d share one (gene 2) and differ only on four graded genes, so (c, d) is a floor pair
    rng = np.random.default_rng(seed); y = np.repeat(["a", "b", "c", "d"], 50)
    X = rng.normal(0, 1, (200, G)).astype(np.float32)
    X[y == "a", 0] += 4; X[y == "b", 1] += 4; X[np.isin(y, ["c", "d"]), 2] += 4
    for g in (3, 4, 5, 6):
        X[y == "d", g] += 0.8
    return X, y

def greedy_030(pp, n, conv_frac=0.01):
    # ProofPanel 0.3.0's greedy, copied, as the reference for "the default is unchanged"
    Cf = pp.C.astype(np.float32); ch = []; cnt = np.zeros(pp.C.shape[1]); geo = False; W = pp.w.sum()
    for _ in range(min(n, pp.C.shape[0])):
        if not geo:
            gain = Cf @ (pp.w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32)
            gain[ch] = -1
            if gain.max() < conv_frac * W:
                geo = True
        if geo:
            gain = Cf @ (pp.w * 0.5 ** cnt).astype(np.float32); gain[ch] = -1
        g = int(gain.argmax()); ch.append(g); cnt += pp.C[g]
    return ch

class FirstCutsReference:
    """the registered candidate written out from the registration's text (knives, items, weights, floor, cuts; stage A,
    then the default's phase 1 and phase 2; first-cut coverage), sharing no code with ProofPanel"""
    def __init__(self, X, y, delta=0.7):
        X = np.asarray(X, np.float32); classes = sorted(set(y))
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        above = {c: (X[y == c][:, None, :] > grid[None]).mean(0) for c in classes}
        cuts, w = [], []
        for A in classes:
            xa = X[y == A]
            for B in classes:
                if B == A:
                    continue
                diff = above[A] - above[B]; k = np.abs(diff).argmax(0); G = X.shape[1]
                D = np.abs(diff)[k, np.arange(G)]; up = diff[k, np.arange(G)] > 0; t = grid[k, np.arange(G)]
                side = np.where(up[None], xa > t[None], xa <= t[None])          # samples x genes
                cuts.append(side & (D >= min(delta, D.max()))[None]); w += [1.0 / len(xa)] * len(xa)
        self.C = np.concatenate(cuts, 0).T                                        # genes x items
        self.w = np.array(w)

    def F(self, P):
        P = list(P)
        return float((self.w * self.C[P].any(0)).sum()) if P else 0.0

    def greedy(self, n, conv_frac=0.01):
        credit = [lambda c: (c == 0) * 1.0,                                       # stage A: first cuts only
                  lambda c: np.where(c == 0, 1.0, np.where(c == 1, 0.5, 0.0)),    # the default's phase 1
                  lambda c: 0.5 ** c]                                              # the default's phase 2
        Cf, W = self.C.astype(np.float32), self.w.sum()
        ch, stages, c, stage = [], [], np.zeros(len(self.w)), 0
        for _ in range(min(n, self.C.shape[0])):
            while True:
                gain = Cf @ (self.w * credit[stage](c)).astype(np.float32); gain[ch] = -1
                if stage == 2 or gain.max() >= conv_frac * W:
                    break
                stage += 1
            g = int(gain.argmax()); ch.append(g); stages.append("A12"[stage]); c = c + self.C[g]
        return ch, stages

def test_default_greedy_is_unchanged():
    for X, y in [toy(0), toy(3), coded_toy(20), floor_toy()]:
        pp = ProofPanel(X, y)
        for n in (1, 4, 8, 12):
            assert pp.greedy(n) == greedy_030(pp, n)
            want = [pp.names[i] for i in greedy_030(pp, n)]
            assert pp.select(n, exact_up_to=0, certify=False).chosen == want
            assert pp.select(n, exact_up_to=0, certify=False, first_cuts=False).chosen == want
        assert (pp.C == FirstCutsReference(X, y).C).all()                         # the cuts themselves

def test_first_cuts_matches_an_independent_reference():
    rng = np.random.default_rng(12)
    for X, y in [toy(0), toy(1), coded_toy(20), coded_toy(23), floor_toy(11), floor_toy(13)]:
        pp, ref = ProofPanel(X, y), FirstCutsReference(X, y)
        for n in (1, 3, 4, 6, 10):
            ch, st = pp.first_cuts_trace(n)
            assert (ch, st) == ref.greedy(n)
            assert pp.greedy_first_cuts(n) == ch
            assert pp.select(n, first_cuts=True, certify=False).chosen == [pp.names[i] for i in ch]
        assert pp.first_cuts_trace(10)[1][0] == "A" and set(pp.first_cuts_trace(10)[1]) - {"A"}   # stage A, then more
        for _ in range(20):
            P = list(rng.choice(X.shape[1], size=int(rng.integers(1, 9)), replace=False))
            assert abs(pp.first_cut_value(P) - ref.F(P)) < 1e-9

def test_first_cuts_skips_the_small_class_second_marker():
    # the plaque pattern: at 4 genes the default buys both of the small class's clean markers (3 and 29); the
    # candidate buys one of them and the graded gene (10) instead; the second marker returns once stage A converges
    for seed in (20, 21, 22, 23, 24):
        X, y = coded_toy(seed); pp = ProofPanel(X, y)
        assert {3, 29} <= set(pp.greedy(4))
        ch, st = pp.first_cuts_trace(4)
        assert len({3, 29} & set(ch)) == 1 and 10 in ch and st == ["A"] * 4
        ch5, st5 = pp.first_cuts_trace(5)
        assert {3, 29} <= set(ch5) and st5[-1] == "1"

def test_merging_leaves_the_lp_optimum_unchanged():
    for X, y in [toy(1), floor_toy(11), coded_toy(21)]:
        pp = ProofPanel(X, y)
        P, wu = pp._merged_items()
        assert P.shape[0] < int(pp.C.any(0).sum())                                # something was merged
        assert abs(wu.sum() - pp.w[pp.C.any(0)].sum()) < 1e-9                     # no weight lost
        for n in (1, 2, 4, 7):
            a, b = pp.first_cut_lp_bound(n), pp.first_cut_lp_bound(n, merge=False)
            assert a is not None and b is not None and abs(a - b) < 1e-7

def test_first_cut_bounds_are_valid():
    X, y = floor_toy(15, G=10); pp = ProofPanel(X, y); rng = np.random.default_rng(16)
    for n in (2, 3, 5):
        best = max(pp.first_cut_value(P) for P in _comb(range(10), n))            # every panel of size n
        lp = pp.first_cut_lp_bound(n)
        assert lp + 1e-7 >= best >= pp.first_cut_value(pp.greedy_first_cuts(n)) - 1e-12
        for P in [pp.greedy_first_cuts(n), pp.greedy(n)] + [list(rng.choice(10, n, replace=False)) for _ in range(10)]:
            assert pp.first_cut_online_bound(P, n) + 1e-9 >= best
            c = pp.first_cut_certificate(P, lp)
            assert c["bound"] == min(lp, c["online"]) and c["ratio"] <= 1 + 1e-9
            assert c["kind"] == ("LP bound" if lp <= c["online"] else "online bound")

def test_first_cuts_result_and_certify_rules():
    import orthojump.proofpanel as M
    X, y = floor_toy(11); pp = ProofPanel(X, y)
    r = pp.select(6, first_cuts=True, certify=True)
    idx = [pp.names.index(g) for g in r.chosen]
    assert r.method == "first-cuts" and abs(r.value - pp.first_cut_value(idx)) < 1e-12
    assert abs(r.max_value - pp.w.sum()) < 1e-9 and abs(r.coverage - r.value / r.max_value) < 1e-12
    assert r.bound + 1e-7 >= r.value and "first cuts first: stage A" in r.notes[0] and "certificate" in r.notes[0]
    assert r.bound_kind in ("LP bound", "online bound") and r.bound_kind in r.report()
    off = pp.select(6, first_cuts=True, certify=False)
    assert off.bound is None and "certificate" not in off.notes[0] and len(off.notes) == 1
    keep = M.MAX_CERT_ITEMS
    try:
        M.MAX_CERT_ITEMS = pp.C.shape[1] - 1                                      # this toy now counts as "large"
        auto = pp.select(6, first_cuts=True)
        assert auto.bound_kind == "online bound" and auto.bound is not None and "LP bound skipped" in auto.notes[1]
    finally:
        M.MAX_CERT_ITEMS = keep

def test_first_cuts_and_hybrid_are_exclusive():
    X, y = toy(2); pp = ProofPanel(X, y)
    try:
        pp.select(3, first_cuts=True, hybrid=True)
        assert False, "should refuse"
    except ValueError:
        pass
