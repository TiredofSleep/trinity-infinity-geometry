"""Direction 1, POST-HOC part 4 (2026-12-24, descriptive only, no null): the top-minus-bottom tercile difference curves
behind S1 (elongation y at fixed regulator), R3 (regulator at fixed leading value) and R4 (leading value at fixed
regulator), with the registered strata. Splits each curve into its mean over the 15 bins (a flat shift in mean a_p)
and the rest (shape in p/N), and correlates the curves with each other.
Usage: python d1_posthoc_curves.py DATA.npz"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T
D = T.load(sys.argv[1]); N, M = D["N"], D["M"]
def curve(v, fixed):
    strata = np.zeros(len(N), np.int64)
    for s, k in fixed:
        strata = strata * k + T.q(s, k)
    lab = np.ones(len(N), np.int64)
    for g in np.unique(strata):
        idx = np.flatnonzero(strata == g)
        if len(idx) >= 30:
            lab[idx] = T.q(v[idx], 3)
    return M[lab == 2].mean(0) - M[lab == 0].mean(0)
C = (N, 10)
cv = {"S1 y | reg": curve(D["y"], [C, (D["reg"], 5)]), "R3 reg | L": curve(D["reg"], [C, (D["lval"], 5)]),
      "R4 L | reg": curve(D["lval"], [C, (D["reg"], 5)])}
print("p/N bin       " + " ".join(f"{j / 100:5.2f}" for j in range(15)))
for k, c in cv.items():
    print(f"{k:13s} " + " ".join(f"{x:+5.2f}" for x in c) +
          f"   mean {c.mean():+.3f}, RMS {np.sqrt((c ** 2).mean()):.3f}, RMS after removing the mean {c.std():.3f}")
ks = list(cv)
for i in range(3):
    for j in range(i + 1, 3):
        a, b = cv[ks[i]], cv[ks[j]]
        print(f"corr({ks[i]}, {ks[j]}) = {np.corrcoef(a, b)[0, 1]:+.3f};  after removing means: "
              f"{np.corrcoef(a - a.mean(), b - b.mean())[0, 1]:+.3f}")
