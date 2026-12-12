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

# --- graded accumulation (registered 12 December 2026: benchmarks/graded/PREREG_2026-12-12_graded_accumulation.md) ---
from itertools import combinations as _comb

def coded_toy(seed):
    # five big classes told apart by a two-gene code (d and e share it and differ only on a graded gene), and one
    # small class s halfway on both code genes, with two clean markers of its own (genes 3 and 29)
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

class GradedReference:
    """the registered definitions, written out from the registration's text (knives, items, sharp and floor pairs,
    graded credit, value, greedy), sharing no code with ProofPanel"""
    def __init__(self, X, y, delta=0.7):
        X = np.asarray(X, np.float32); classes = sorted(set(y))
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        above = {c: (X[y == c][:, None, :] > grid[None]).mean(0) for c in classes}
        frozen, credit, is_floor, w = [], [], [], []
        for A in classes:
            xa = X[y == A]
            for B in classes:
                if B == A:
                    continue
                diff = above[A] - above[B]; k = np.abs(diff).argmax(0); G = X.shape[1]
                D = np.abs(diff)[k, np.arange(G)]; up = diff[k, np.arange(G)] > 0; t = grid[k, np.arange(G)]
                side = np.where(up[None], xa > t[None], xa <= t[None])          # samples x genes
                floor = D.max() < delta
                frozen.append(side & (D >= min(delta, D.max()))[None])
                credit.append(side * (D / delta)[None] if floor else (side & (D >= delta)[None]).astype(float))
                is_floor += [floor] * len(xa); w += [1.0 / len(xa)] * len(xa)
        self.C0 = np.concatenate(frozen, 0).T                                     # frozen's cuts, genes x items
        self.E = np.concatenate(credit, 0).T                                      # candidate's credit, genes x items
        self.fl = np.array(is_floor); self.w = np.array(w)

    def value(self, P):
        c = self.E[list(P)].sum(0)
        return float((self.w * np.where(self.fl, np.minimum(1, c), (c >= 1) + 0.5 * (c >= 2))).sum())

    def greedy(self, n, conv_frac=0.01):
        sh = ~self.fl; Cs = (self.E * sh[None]).astype(np.float32); Ef = self.E[:, self.fl]; wf = self.w[self.fl]
        ch, c, geo, W = [], np.zeros(len(self.w)), False, self.w.sum()
        for _ in range(min(n, self.E.shape[0])):
            room = np.maximum(0, 1 - c[self.fl]); fg = np.minimum(Ef, room[None]) @ wf
            if not geo:
                gain = Cs @ (self.w * np.where(c == 0, 1.0, np.where(c == 1, 0.5, 0.0)) * sh).astype(np.float32) + fg
                gain[ch] = -1
                if gain.max() < conv_frac * W:
                    geo = True
            if geo:
                gain = Cs @ (self.w * 0.5 ** c * sh).astype(np.float32) + fg; gain[ch] = -1
            g = int(gain.argmax()); ch.append(g); c = c + self.E[g]
        return ch

def test_default_greedy_is_unchanged():
    for X, y in [toy(0), toy(3), coded_toy(20), floor_toy()]:
        pp = ProofPanel(X, y)
        for n in (1, 4, 8, 12):
            assert pp.greedy(n) == greedy_030(pp, n)
            assert pp.select(n, exact_up_to=0, certify=False).chosen == [pp.names[i] for i in greedy_030(pp, n)]
    X, y = floor_toy(); assert (ProofPanel(X, y).C == GradedReference(X, y).C0).all()   # the cuts themselves

def test_graded_equals_default_when_no_pair_is_floor():
    for X, y in [toy(0), toy(1), toy(4)]:
        pp = ProofPanel(X, y); assert not pp._floor
        for n in range(1, 13):
            assert pp.greedy_graded(n) == pp.greedy(n)
        r = pp.select(6, graded=True, certify=False)
        assert r.chosen == pp.select(6, exact_up_to=0, certify=False).chosen
        assert abs(r.value - pp._value(pp.greedy(6))) < 1e-9

def test_graded_matches_an_independent_reference():
    rng = np.random.default_rng(12)
    for seed in (11, 13, 14):
        X, y = floor_toy(seed); pp = ProofPanel(X, y); ref = GradedReference(X, y)
        assert pp._floor and ref.fl.any() and not ref.fl.all()                  # floor and sharp pairs both present
        for n in (2, 4, 8, 12):
            assert pp.greedy_graded(n) == ref.greedy(n)
        for _ in range(20):
            P = list(rng.choice(X.shape[1], size=int(rng.integers(1, 9)), replace=False))
            assert abs(pp._graded_value(P)[0] - ref.value(P)) < 1e-6
        raw4, raw8 = (ref.E[pp.greedy_graded(n)][:, ref.fl].sum(0) for n in (4, 8))
        assert ((raw4 > 0) & (raw4 < 1)).any() and (raw8 > 1).any()            # partial credit and the cap both occur
        assert pp.select(8, graded=True, certify=False).method == "greedy-graded"

def test_graded_bounds_are_valid():
    X, y = floor_toy(15, G=10); pp = ProofPanel(X, y); rng = np.random.default_rng(16)
    for n in (2, 3, 5):
        exact, kind, both = pp.graded_bound(n)
        assert kind == "per-item LP" and both["coarse"] + 1e-7 >= both["per_item"]
        best = max(pp._graded_value(list(P))[0] for P in _comb(range(10), n))   # every panel of size n
        assert exact + 1e-7 >= best >= pp._graded_value(pp.greedy_graded(n))[0] - 1e-9
        for _ in range(10):
            assert exact + 1e-7 >= pp._graded_value(list(rng.choice(10, n, replace=False)))[0]
    r = pp.select(3, graded=True, certify=True)
    assert r.bound + 1e-7 >= r.value and "certificate: per-item LP" in r.notes[0]

def test_graded_and_hybrid_are_exclusive():
    X, y = toy(2); pp = ProofPanel(X, y)
    try:
        pp.select(3, graded=True, hybrid=True)
        assert False, "should refuse"
    except ValueError:
        pass
