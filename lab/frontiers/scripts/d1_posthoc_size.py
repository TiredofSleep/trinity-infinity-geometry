"""Direction 1, POST-HOC part 2 (written on 2026-12-24, after d1_posthoc.py showed that neither surviving signal is a
leak through coarse bins). Exploratory; decides nothing. One hypothesis, stated before this ran:
  the elongation signal (S1) and the regulator-at-fixed-leading-value signal (R3) are both the SIZE of the curve
  (its minimal discriminant) or its real period, seen through the lattice. Small generator heights go with small
  curves (Lang's conjecture bounds the smallest height below by a multiple of log|discriminant|), and by BSD the
  regulator trades against the period at fixed leading value.
Test: hold log|minimal discriminant| (10 bins) or the real period (10 bins) fixed as well. If a signal is size or
period, it should fall to the null. Same statistic and null as the registered script, 500 shuffles, seed 20261226.
Usage: python d1_posthoc_size.py DATA.npz RAW_DIR LO HI    (RAW_DIR = the curvedata blocks the npz was built from)
"""
import ast
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T

T.NULLS = 500
D = T.load(sys.argv[1])
Z = np.load(sys.argv[1])
labels = [str(x) for x in Z["label"]]


def disc(a):
    a1, a2, a3, a4, a6 = a
    b2, b4, b6 = a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    return -b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 * b6 + 9 * b2 * b4 * b6     # exact integers


lab, ld = [], []
for k in range(int(sys.argv[3]), int(sys.argv[4])):
    with open(os.path.join(sys.argv[2], f"cd{k}"), encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == "2" and c[2] == "1":
                dd = disc(ast.literal_eval(c[10]))
                assert dd != 0
                lab.append(c[0]); ld.append(np.log(abs(float(dd))))
assert lab == labels, "curve order differs from the npz"
logD = np.array(ld)
N, reg, y, lval, om = D["N"], D["reg"], D["y"], D["lval"], D["omega"]
hmin = np.sqrt(reg) / y
C = (N, 10)
rng = np.random.default_rng(20261226)
print(f"POST-HOC part 2, exploratory ({len(N)} curves; log|minimal discriminant| from the a-invariants, exact integers)\n")

dec = T.q(N, 10)
sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
print("Spearman correlations inside conductor tenths (averaged):")
for na, a, nb, b in [("smallest height", hmin, "log|disc|", logD), ("smallest height", hmin, "period", om),
                     ("regulator", reg, "log|disc|", logD), ("regulator", reg, "period", om),
                     ("period", om, "log|disc|", logD), ("leading value", lval, "period", om)]:
    print(f"  {na:16s} vs {nb:10s} {np.mean([sp(a[dec == d], b[dec == d]) for d in range(10)]):+.3f}")
print()
print("S1, elongation at fixed regulator, with size or period also held:")
T.test(D, rng, "* y | conductor, regulator (5)  [registered strata, 500 shuffles]", y, [C, (reg, 5)])
T.test(D, rng, "  y | conductor, regulator (10), log|disc| (10)", y, [C, (reg, 10), (logD, 10)])
T.test(D, rng, "  y | conductor, regulator (10), period (10)", y, [C, (reg, 10), (om, 10)])
print("\nR3, regulator at fixed leading value, with size or period also held:")
T.test(D, rng, "* regulator | conductor, leading value (5)  [registered strata, 500 shuffles]", reg, [C, (lval, 5)])
T.test(D, rng, "  regulator | conductor, leading value (10), log|disc| (10)", reg, [C, (lval, 10), (logD, 10)])
T.test(D, rng, "  regulator | conductor, leading value (10), period (10)", reg, [C, (lval, 10), (om, 10)])
print("\nFor scale: size and period themselves, at fixed regulator and leading value:")
T.test(D, rng, "  log|disc| | conductor, regulator (5), leading value (5)", logD, [C, (reg, 5), (lval, 5)])
T.test(D, rng, "  period | conductor, regulator (5), leading value (5)", om, [C, (reg, 5), (lval, 5)])
