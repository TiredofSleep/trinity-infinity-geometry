import sys, os, random
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from orthojump import Measurement, Problem


def brute_pairs_left(states, labels, names, target=None):
    c = 0
    for a, b in combinations(range(len(states)), 2):
        if all(labels[n][a] == labels[n][b] for n in names) and (target is None or target[a] != target[b]):
            c += 1
    return c


def test_crt_separates():
    p = Problem(range(15), [Measurement("m3", lambda x: x % 3), Measurement("m5", lambda x: x % 5)])
    assert p.is_separating(["m3", "m5"]) and not p.is_separating(["m3"])
    assert p.pairs_left(["m3"]) == 3 * (5 * 4 // 2)


def test_counts_match_bruteforce_random():
    rng = random.Random(0)
    for _ in range(50):
        n = rng.randint(2, 30); states = list(range(n))
        ms, labels = [], {}
        for k in range(rng.randint(1, 5)):
            lab = [rng.randint(0, rng.randint(1, 4)) for _ in states]
            labels[f"m{k}"] = lab; ms.append(Measurement(f"m{k}", (lambda L: lambda x: L[x])(lab)))
        tgt = [rng.randint(0, 3) for _ in states] if rng.random() < 0.5 else None
        p = Problem(states, ms, target=(lambda T: lambda x: T[x])(tgt) if tgt else None)
        for r in range(len(ms) + 1):
            for combo in combinations([m.name for m in ms], r):
                assert p.pairs_left(list(combo)) == brute_pairs_left(states, labels, combo, tgt)


def test_greedy_never_adds_useless():
    p = Problem(range(8), [Measurement("bit0", lambda x: x & 1), Measurement("same", lambda x: 0),
                           Measurement("bit1", lambda x: x >> 1 & 1), Measurement("bit2", lambda x: x >> 2 & 1)])
    sel = p.greedy()
    assert sel.separated and "same" not in sel.chosen and all(s.pairs_split > 0 for s in sel.steps)


def test_exact_is_minimal():
    # 16 states; one 16-valued measurement beats four bits
    ms = [Measurement(f"bit{i}", (lambda i: lambda x: x >> i & 1)(i)) for i in range(4)]
    ms.append(Measurement("whole", lambda x: x, cost=10))
    p = Problem(range(16), ms)
    assert p.exact().chosen == ["whole"]
    assert sorted(p.exact(use_cost=True).chosen) == [f"bit{i}" for i in range(4)]


def test_target_mode_ignores_same_target_pairs():
    p = Problem(range(6), [Measurement("parity", lambda x: x % 2)], target=lambda x: x % 2)
    assert p.is_separating(["parity"])


def test_impossible_reports_confused():
    p = Problem(["a", "b", "c"], [Measurement("m", lambda s: s in "ab")])
    sel = p.greedy()
    assert not sel.separated and sel.confused == [("a", "b")]


def test_prune_drops_redundant():
    ms = [Measurement("cheap_a", lambda x: x % 2, cost=1), Measurement("pricey_ab", lambda x: x, cost=5),
          Measurement("cheap_b", lambda x: x // 2, cost=1)]
    p = Problem(range(4), ms)
    sel = p.greedy()
    assert sel.separated and p.redundant(sel.chosen) == []


def test_paircover_k2_and_exact():
    import numpy as np
    from orthojump import PairCover
    rng = np.random.default_rng(1)
    sep = rng.random((20, 15)) < 0.35
    pc = PairCover([f"g{i}" for i in range(20)], list(range(15)), sep, k=2)
    g = pc.greedy(); e = pc.exact()
    assert e.deficit == g.deficit == pc._deficit(pc.k_feasible)  # both meet every feasible k
    assert len(e.chosen) <= len(g.chosen)
    assert e.lower_bound is not None and e.lower_bound <= len(e.chosen) + 1e-9
    # brute-force check that exact is minimal
    from itertools import combinations
    best = min(r for r in range(1, 21) for c in combinations(range(20), r)
               if (sep[list(c)].sum(0) >= pc.k_feasible).all()) if len(e.chosen) <= 6 else len(e.chosen)
    assert len(e.chosen) == best


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
