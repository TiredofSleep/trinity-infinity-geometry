"""Direction 1, after the registered runs on set P (2026-12-24, exploratory, decides nothing).
On P, S1's curve came out against C's (correlation -0.445; along C's direction z -2.8), and R1's curve did not match
C's (-0.159), although R1 itself is strong on P (z 24.8). Questions, stated before this ran:
  (a) is the pipeline the same? The mean profiles (the murmurations themselves) of P and C should match in shape;
  (b) is it the kind of curve or the conductor range? Compare the S1, R1 and R4 curves of P with those of C's curves
      with |Delta_min| = N (the kind P has) and of the rest of C, and P's lower conductor half with its upper half.
Usage: python d1_posthoc_P.py P.npz C.npz CREMONA_RAW_DIR LO HI
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_symmetric_test as S  # noqa: E402


def sub(D, m):
    return {k: v[m] for k, v in D.items()}


def curves(D):
    lab, _, _ = K.labels(D["lval"], [(D["N"], 10), (D["reg"], 5)])
    return dict(mean=D["M"].mean(0), S1=K.s1_curve(D), R1=T.diff_curve(D)[0], R4=K.curve_of(D["M"], lab))


P = S.load_P(sys.argv[1])
C = T.load(sys.argv[2])
labels = [str(s) for s in np.load(sys.argv[2])["label"]]
lD = K.logdisc_cremona(sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), labels)
eq = np.abs(lD - np.log(C["N"])) < 1e-6
med = np.median(P["N"])
sets = {"P": P, "P lower half": sub(P, P["N"] < med), "P upper half": sub(P, P["N"] >= med),
        "C": C, "C with |disc| = N": sub(C, eq), "C, the rest": sub(C, ~eq)}
cv = {k: curves(D) for k, D in sets.items()}
print(f"sets: " + "; ".join(f"{k} {len(D['N'])} (N {int(D['N'].min())}-{int(D['N'].max())})" for k, D in sets.items()))
for eff in ("mean", "S1", "R1", "R4"):
    print(f"\n{eff}: curves" + (" (the murmuration itself)" if eff == "mean" else ""))
    for k in sets:
        print(f"   {k:20s} {K.fmt(cv[k][eff])}")
    names = list(sets)
    print("   correlations:" + "".join(f"  {n[:12]:>12s}" for n in names))
    for a in names:
        print(f"   {a:20s}" + "".join(f"  {np.corrcoef(cv[a][eff], cv[b][eff])[0, 1]:+12.3f}" for b in names))
