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
