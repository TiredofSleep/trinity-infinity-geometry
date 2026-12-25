"""Checks of d1_saturation.py's height-difference bound, on many curves and many points per curve.

For every rational point Q: h^(Q) - h(x(Q)) = D(Q) + sum_p kappa_p(Q) log p >= LB = (1/3) log eps + sum_p kappa_min(p)
log p. This script tests the two halves separately on each point, D(Q) >= (1/3) log eps and kappa_p(Q) >= kappa_min(p),
and their sum against PARI's own height, on:
- the curves where an earlier version of eps_inf failed (BAD.jsonl: lines with ai_table);
- a seeded sample of set W's curves (w_in_*.jsonl, stage-1 lines), PER curves from each table.
Points per curve: the two points of ellrank (Gauss-reduced), their negatives, sums, differences, doubles, 2P1 + P2,
P1 + 2P2, 3P1, 3P2, and every non-torsion point with naive height of x below 10^4 (hyperellratpoints).
Every curve also gets eps_inf's grid check. Prints counts and the smallest margins only.
Usage: python d1_saturation_check.py BAD.jsonl W_DIR PER SEED
"""
import json
import os
import random
import sys
import time
from math import log

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_local_heights as LH  # noqa: E402
import d1_saturation as SA  # noqa: E402
from d1_local_pieces import low_priority, reduce_basis  # noqa: E402
from cypari import pari  # noqa: E402


def curve_points(E, a):
    rk = pari.ellrank(E, 0)
    if int(rk[0]) < 2 or len(rk[3]) < 2:
        return None
    P1, P2 = reduce_basis(E, rk[3][0], rk[3][1])
    add, mul = (lambda P, Q: pari.elladd(E, P, Q)), (lambda k, P: pari.ellmul(E, P, k))
    pts = [P1, P2, pari.ellneg(E, P1), add(P1, P2), pari.ellsub(E, P1, P2), mul(2, P1), mul(2, P2),
           add(mul(2, P1), P2), add(P1, mul(2, P2)), mul(3, P1), mul(3, P2)]
    a1, a2, a3, a4, a6 = a
    pts += list(pari.hyperellratpoints([SA.X ** 3 + a2 * SA.X ** 2 + a4 * SA.X + a6, a1 * SA.X + a3], 10 ** 4))
    return [Q for Q in pts if len(Q) == 2 and int(pari.ellorder(E, Q)) == 0]


def check_curve(ai, st):
    E = pari(f"ellminimalmodel(ellinit({ai}))")
    a = [int(E[i]) for i in range(5)]
    gr = pari.ellglobalred(E)
    fa = gr[3]
    primes = [int(fa[i, 0]) for i in range(len(gr[4]))]
    kods = [int(gr[4][i][1]) for i in range(len(gr[4]))]
    tams = [int(gr[4][i][3]) for i in range(len(gr[4]))]
    eps = SA.eps_inf(a)
    ok, low = SA.grid_check(a, eps)
    st["grid_fail"] += not ok
    st["grid_ratio_min"] = min(st["grid_ratio_min"], low / eps)
    pts = curve_points(E, a)
    if pts is None:
        st["no_points"] += 1
        return
    st["curves"] += 1
    kmin = {p: SA.kappa_min(k, c) for p, k, c in zip(primes, kods, tams)}
    LB = log(eps) / 3 + sum(float(v) * log(p) for p, v in kmin.items())
    for Q in pts:
        st["points"] += 1
        lam, logden, kap = LH.pieces(E, a, Q, primes)
        x = LH.fr(Q[0])
        Dq = lam - log(max(1, abs(x)))
        m_arch = Dq - log(eps) / 3
        st["arch_min"] = min(st["arch_min"], m_arch)
        st["arch_fail"] += m_arch < -1e-9
        st["kappa_fail"] += any(kap[p] < kmin[p] for p in primes)
        h = float(pari.ellheight(E, Q))
        m_all = h - SA.naive(Q) - LB
        st["total_min"] = min(st["total_min"], m_all)
        st["total_fail"] += m_all < -1e-9


def main():
    low_priority()
    pari.allocatemem(4 * 10 ** 8)
    bad, wdir, per, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    groups = {"curves where the earlier eps_inf failed": [json.loads(s)["ai_table"] for s in open(bad, encoding="utf-8")]}
    rng = random.Random(seed)
    sample = []
    for k in range(5, 20):
        rows = [json.loads(s)["ai"] for s in open(os.path.join(wdir, f"w_in_{k:03d}.jsonl"), encoding="utf-8")]
        sample += rng.sample(rows, per)
    groups[f"set W, {per} curves from each table (seed {seed})"] = sample
    for name, ais in groups.items():
        t0 = time.time()
        st = dict(curves=0, no_points=0, points=0, grid_fail=0, grid_ratio_min=float("inf"), arch_fail=0,
                  arch_min=float("inf"), kappa_fail=0, total_fail=0, total_min=float("inf"))
        for ai in ais:
            check_curve(ai, st)
        print(f"{name}: {len(ais)} curves, {time.time() - t0:.0f} s")
        print(f"  grid check of eps: {st['grid_fail']} fail; smallest grid minimum / eps {st['grid_ratio_min']:.6f}")
        print(f"  {st['curves']} curves with two points ({st['no_points']} without), {st['points']} non-torsion points")
        print(f"  archimedean half D(Q) >= log(eps)/3: {st['arch_fail']} fail; smallest margin {st['arch_min']:.3e}")
        print(f"  bad-prime half kappa_p(Q) >= kappa_min(p): {st['kappa_fail']} fail")
        print(f"  whole bound against PARI's height: {st['total_fail']} fail; smallest margin {st['total_min']:.3e}",
              flush=True)


if __name__ == "__main__":
    main()
