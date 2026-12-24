"""Direction 1, POST-HOC (written on 2026-12-24 after the registered held-out result was saved at 01:06:06).
Exploratory: it decides nothing that D1_REGISTRATION.md decided. Question: are the two surviving signals real effects of
their split variable, or the much larger neighbouring effect leaking through coarse strata?
  S1 (elongation y at fixed regulator, z 6.2 held out): y = sqrt(regulator)/hmin, and the regulator effect is huge
     (z 46-72), so a regulator spread left inside five regulator bins could pass for an elongation effect.
  R3 (regulator at fixed leading value, z 27.2 held out): the leading-value effect is larger still (z 247).
Same statistic and shuffle null as the registered script (imported from it), 500 shuffles per row, seed 20261225.
Usage: python d1_posthoc.py DATA.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T                                   # load, test, q (the registered code, unchanged)

T.NULLS = 500
D = T.load(sys.argv[1])
N, reg, y, lval = D["N"], D["reg"], D["y"], D["lval"]
rng = np.random.default_rng(20261225)
C = (N, 10)
print(f"POST-HOC, exploratory ({len(N)} curves). Rows marked * repeat the registered stratification.\n")


def within(v, w, fixed):
    """mean over strata (>= 30 curves) of the Spearman correlation of v and w inside the stratum"""
    strata = np.zeros(len(N), np.int64)
    for s, k in fixed:
        strata = strata * k + T.q(s, k)
    cs = []
    for g in np.unique(strata):
        idx = np.flatnonzero(strata == g)
        if len(idx) >= 30:
            ra, rb = np.argsort(np.argsort(v[idx])), np.argsort(np.argsort(w[idx]))
            cs.append(np.corrcoef(ra, rb)[0, 1])
    return float(np.mean(cs))


print("1. Elongation y at fixed regulator, with finer regulator bins (the leak should shrink if it is a leak):")
for k in (5, 10, 20, 50):
    T.test(D, rng, f"{'*' if k == 5 else ' '} y | conductor, regulator ({k} bins)", y, [C, (reg, k)])
    print(f"      inside those strata, Spearman(y, regulator) averages {within(y, reg, [C, (reg, k)]):+.3f}")
T.test(D, rng, "  y | conductor, regulator (20), leading value (5)", y, [C, (reg, 20), (lval, 5)])
hmin = np.sqrt(reg) / y
T.test(D, rng, "  smallest height | conductor, regulator (20)", hmin, [C, (reg, 20)])

print("\n2. Regulator at fixed leading value, with finer leading-value bins:")
for k in (5, 10, 20, 50):
    T.test(D, rng, f"{'*' if k == 5 else ' '} regulator | conductor, leading value ({k} bins)", reg, [C, (lval, k)])
    print(f"      inside those strata, Spearman(regulator, leading value) averages {within(reg, lval, [C, (lval, k)]):+.3f}")
T.test(D, rng, "  regulator | conductor, leading value (20), real period (4), Tamagawa (4)", reg,
       [C, (lval, 20), (D["omega"], 4), (D["tam"], 4)])

print("\n3. For scale, the leading value at fixed regulator with finer regulator bins:")
for k in (5, 20, 50):
    T.test(D, rng, f"{'*' if k == 5 else ' '} leading value | conductor, regulator ({k} bins)", lval, [C, (reg, k)])
