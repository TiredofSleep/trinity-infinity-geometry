"""Set W, stage 2 (points, no traces): for each selected curve (a JSON line from d1w_stage1.py),
- the reduced minimal model (PARI ellminimalmodel; the table's model is already minimal, stage 1 checked);
- two independent points from PARI ellrank, effort 0, 2, 5 (as for set P); its rank bounds are kept;
- a Gauss-reduced basis, proved to generate E(Q) modulo torsion by d1_saturation.py (replaced when it does not);
- the local pieces of d1_local_pieces.py (generators moved by torsion toward the identity components; every point's
  pieces checked against PARI's height): H = A + D + K;
- BSD: Sha_an = L* / (ellbsd(E) Reg), with L* the table's L^(2)(1)/2!.
Nothing here computes an a_p. Curves without two points, without a proof, or failing a check are written with the
reason and counted.
Usage: python d1w_stage2.py IN.jsonl OUT.jsonl   (one process per call)
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_local_heights as LH  # noqa: E402
import d1_saturation as SA  # noqa: E402
from d1_local_pieces import closest, low_priority, reduce_basis  # noqa: E402
from cypari import pari  # noqa: E402


def one(r):
    t0 = time.time()
    out = dict(N=r["N"], ai_table=r["ai"], ok=False)
    E = pari(f"ellminimalmodel(ellinit({r['ai']}))")
    a = [int(E[i]) for i in range(5)]
    out["ai"] = a
    gr = pari.ellglobalred(E)
    assert int(gr[0]) == r["N"] and int(gr[1][0]) == 1
    fa = gr[3]
    primes = [int(fa[i, 0]) for i in range(len(gr[4]))]
    kods = [int(gr[4][i][1]) for i in range(len(gr[4]))]
    tams = [int(gr[4][i][3]) for i in range(len(gr[4]))]
    pts, r_lo, r_hi, eff = [], None, None, None
    for effort in (0, 2, 5):
        try:
            rk = pari.ellrank(E, effort, pts) if pts else pari.ellrank(E, effort)
        except Exception as e:                                         # noqa: BLE001  (recorded, curve dropped)
            out["err"] = repr(e)[:80]
            continue
        r_lo, r_hi, eff = int(rk[0]), int(rk[1]), effort
        pts = [p for p in rk[3]]
        if r_lo >= 2:
            break
    out.update(r_lo=r_lo, r_hi=r_hi, effort=eff, t_rank=time.time() - t0)
    if r_lo is None or r_lo < 2 or len(pts) < 2:
        out["why"] = "fewer than two independent points"
        return out
    if len(pts) > 2:
        out["why"] = "more than two independent points"
        return out
    P1, P2 = reduce_basis(E, pts[0], pts[1])
    t1 = time.time()
    P1, P2, sat = SA.prove(E, a, P1, P2, kods, tams, primes)
    out["sat"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in sat.items()}
    out["t_sat"] = time.time() - t1
    if not sat["proved"]:
        out["why"] = "saturation not proved: " + sat.get("why", "")
        return out
    if sat["index"] > 1:
        P1, P2 = reduce_basis(E, P1, P2)
    T = LH.torsion_points(E)
    P1, m1 = closest(E, a, P1, T, primes)
    P2, m2 = closest(E, a, P2, T, primes)
    four = [P1, P2, pari.elladd(E, P1, P2), pari.ellsub(E, P1, P2)]
    got = [LH.check(E, a, Q, primes) for Q in four]
    mat = lambda v: [v[0], v[1], (v[2] - v[3]) / 4]                       # noqa: E731
    H = mat([g[0] for g in got])
    reg = H[0] * H[1] - H[2] ** 2
    bsd = float(pari.ellbsd(E))
    sha = r["lstar"] / (bsd * reg)
    out.update(ok=True, gens=[[str(P1[0]), str(P1[1])], [str(P2[0]), str(P2[1])]], H=H,
               A=mat([g[1][0] for g in got]), D=mat([g[1][1] for g in got]),
               K=mat([LH.kappa_total(g[1][2]) for g in got]), moved=bool(m1 or m2),
               offp=sum(1 for g in got[:2] for k in g[1][2].values() if k != 0), ntors=len(T) + 1,
               primes=primes, kods=kods, tams=tams, m=r["m"], lstar=r["lstar"], reg=reg, bsd=bsd, sha=sha,
               sec=time.time() - t0)
    return out


def main():
    low_priority()
    pari.allocatemem(6 * 10 ** 8)
    inp, outp = sys.argv[1], sys.argv[2]
    rows = [json.loads(s) for s in open(inp, encoding="utf-8")]
    t0, n_ok = time.time(), 0
    with open(outp, "w", encoding="utf-8") as g:
        for i, r in enumerate(rows):
            try:
                o = one(r)
            except Exception as e:                                     # noqa: BLE001  (recorded, curve dropped)
                o = dict(N=r["N"], ai_table=r["ai"], ok=False, why="error: " + repr(e)[:160])
            n_ok += o["ok"]
            g.write(json.dumps(o) + "\n")
            g.flush()
            if (i + 1) % 200 == 0:
                print(f"{i + 1} of {len(rows)} curves, {n_ok} complete, {time.time() - t0:.0f} s", flush=True)
    print(f"done: {len(rows)} curves, {n_ok} complete, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
