import numpy as np
from orthojump import CellCover

def toy(seed=0):
    rng = np.random.default_rng(seed); n = 60
    y = np.repeat(["a", "b", "c"], n)
    X = rng.normal(0, 1, (3 * n, 30)).astype(np.float32)
    X[y == "a", 0] += 4; X[y == "b", 1] += 4; X[y == "c", 2] += 4   # one clean marker per class
    return X, y

def test_finds_planted_markers():
    X, y = toy(); r = CellCover(X, y).select(3)
    assert set(r.chosen) == {0, 1, 2}
    assert r.coverage > 0.95

def test_certificate_is_valid_upper_bound():
    X, y = toy(1); cc = CellCover(X, y)
    for n in (1, 2, 3, 5):
        r = cc.select(n)
        assert r.bound + 1e-6 >= r.value and 0 < r.ratio <= 1 + 1e-9

def test_exact_never_worse_than_greedy():
    X, y = toy(2); cc = CellCover(X, y)
    for n in (2, 4):
        assert cc.select(n).value + 1e-9 >= cc._value(cc.greedy(n))

def test_greedy_keeps_adding_after_convergence():
    X, y = toy(3); cc = CellCover(X, y)
    assert len(set(cc.greedy(12))) == 12
