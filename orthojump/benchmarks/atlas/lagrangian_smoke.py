"""Smoke test of lagrangian_bound.py on small synthetic CellCover problems, where the exact LP is quick: the
Lagrangian bound must never fall below the exact LP bound (validity) and should approach it. Writes
lagrangian_smoke.log.

  python -I lagrangian_smoke.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

from orthojump import CellCover  # noqa: E402

import lagrangian_bound as LB  # noqa: E402


def main():
    log = open(os.path.join(HERE, "lagrangian_smoke.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")

    rng = np.random.default_rng(1)
    bad, gaps = 0, []
    for trial in range(6):
        k, cells, G = int(rng.integers(5, 12)), int(rng.integers(30, 80)), int(rng.integers(40, 120))
        y = np.repeat([f"t{j}" for j in range(k)], cells)
        X = rng.gamma(0.6, 1.0, size=(len(y), G)).astype(np.float32)
        for j in range(k):                                  # a few weak markers per type
            cols = rng.choice(G, 3, replace=False)
            X[y == f"t{j}", cols[0]] += rng.uniform(0.5, 3.0)
            X[y == f"t{j}", cols[1]] += rng.uniform(0.2, 1.0)
        cc = CellCover(X, y, delta=0.5)
        Cs = LB.sparse_cover(cc.C)
        for n in (2, 4, 8):
            panel = cc.greedy(n)
            lp = cc._lp(n, False, 0)[0]
            r = LB.lagrangian_bound(Cs, cc.w, n, panel, cc._value(panel), time_limit=3.0)
            gap = (r["bound"] - lp) / lp
            ok = r["bound"] >= lp * (1 - 1e-9)
            bad += not ok
            gaps.append(gap)
            say(f"trial {trial} k={k} G={G} items={cc.C.shape[1]} n={n}: greedy {cc._value(panel):.4f} LP {lp:.4f} "
                f"start {r['start']:.4f} Lagrangian {r['bound']:.4f} gap {100 * gap:+.4f}% steps {r['iters']} "
                f"valid {ok}")
    say(f"{len(gaps)} problems: below the LP (invalid) {bad}; within 5e-6 of the LP at "
        f"{sum(abs(g) <= 5e-6 for g in gaps)}; largest gap {100 * max(gaps):+.4f}%")


if __name__ == "__main__":
    main()
