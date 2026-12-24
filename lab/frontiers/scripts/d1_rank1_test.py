"""Direction 1, Extend 3: the registered rank-1 test of D1_REGISTRATION_RANK1.md, run as registered.
Input: the rank-1 npz from d1_traces_rank1.py and the rank-2 npz of the same conductors (blocks 10-19, exploratory)
for prediction P3. Statistic, strata rule and null are d1_registered_test.py's, unchanged.
Usage: python d1_rank1_test.py RANK1.npz RANK2_SAME_CONDUCTORS.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T

SEED = 20261231
T.NULLS = 2000


def load1(path):
    Z = np.load(path); N = Z["N"].astype(float)
    S15 = Z["S"].astype(np.int64).reshape(len(N), 15, 10).sum(2); n15 = Z["n"].astype(np.int64).reshape(len(N), 15, 10).sum(2)
    assert n15.min() > 0, "an empty bin"
    return dict(N=N, M=S15 / n15, reg=Z["reg"].astype(float), omega=Z["omega"].astype(float), tam=Z["tam"].astype(float),
                lval=Z["lval"].astype(float), sha=Z["sha"].astype(np.int64), tors=Z["tors"].astype(np.int64))


def labels(D, v, fixed):
    """the strata and tercile rule of d1_registered_test.test, without the shuffles"""
    n = len(D["N"]); strata = np.zeros(n, np.int64)
    for s, k in fixed:
        strata = strata * k + T.q(s, k)
    order = np.argsort(strata, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(strata[order])) + 1)
    lab = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab[g] = T.q(v[g], 3)
    return lab


curve = lambda D, lab: D["M"][lab == 2].mean(0) - D["M"][lab == 0].mean(0)
fmt = lambda c: " ".join(f"{x:+.2f}" for x in c)

D = load1(sys.argv[1]); D2 = T.load(sys.argv[2])
print(f"rank 1: {len(D['N'])} class representatives, conductors {int(D['N'].min())}-{int(D['N'].max())}")
print("  Sha orders: " + ", ".join(f"{s}: {int((D['sha'] == s).sum())}" for s in np.unique(D["sha"])))
print("  torsion orders: " + ", ".join(f"{t}: {int((D['tors'] == t).sum())}" for t in np.unique(D["tors"])))
print(f"  mean rank-1 profile (15 bins of p/N): {fmt(D['M'].mean(0))}")
print(f"  mean rank-2 profile, same conductors: {fmt(D2['M'].mean(0))}\n")
rng = np.random.default_rng(SEED); C = (D["N"], 10); z = {}
z["Q1"] = T.test(D, rng, "Q1  regulator | conductor", D["reg"], [C])
z["Q2"] = T.test(D, rng, "Q2  regulator | conductor, real period (4), Tamagawa product (4)", D["reg"],
                 [C, (D["omega"], 4), (D["tam"], 4)])
z["Q3"] = T.test(D, rng, "Q3  regulator | conductor, leading value (5)", D["reg"], [C, (D["lval"], 5)])
z["Q4"] = T.test(D, rng, "Q4  leading value | conductor, regulator (5)", D["lval"], [C, (D["reg"], 5)])

print("\nDECISIONS (as registered):")
print("  regulator claim at rank 1: " + ("HOLDS (Q2 z >= 3)" if z["Q2"] >= 3 else "rank-2 finding only (Q2 z < 3)"))
print("  the part that is not the leading value: " + ("present at rank 1 (Q3 z >= 3)" if z["Q3"] >= 3 else
      "absent at rank 1; the regulator signal is the leading value alone (Q3 z < 3)"))
print("PREDICTIONS (mine):")
print(f"  P1 (Q2 >= 3 and Q3 >= 3): {'held' if z['Q2'] >= 3 and z['Q3'] >= 3 else 'FAILED'}")
c4 = curve(D, labels(D, D["lval"], [C, (D["reg"], 5)]))
print(f"  P2 (Q4 difference curve has negative mean): mean {c4.mean():+.3f} -> {'held' if c4.mean() < 0 else 'FAILED'}")
print(f"     Q4 curve: {fmt(c4)}")
c3 = curve(D, labels(D, D["reg"], [C, (D["lval"], 5)]))
c3b = curve(D2, labels(D2, D2["reg"], [(D2["N"], 10), (D2["lval"], 5)]))
r = float(np.corrcoef(c3, c3b)[0, 1])
print(f"  P3 (|corr| of rank-1 Q3 curve with rank-2 R3 curve >= 0.5): r = {r:+.3f} -> "
      + ("held, positive: the effect does not care about the root number" if r >= 0.5 else
         "held, negative: the effect flips with the murmuration" if r <= -0.5 else "FAILED: the two ranks differ"))
print(f"     rank-1 Q3 curve: {fmt(c3)}")
print(f"     rank-2 R3 curve: {fmt(c3b)}")
print("WHAT FOLLOWS: Extend 4 draft " + ("goes ahead (Q2 >= 3)" if z["Q2"] >= 3 else "is not written (Q2 < 3)"))
