"""Direction 1, POST-HOC part 5 (2026-12-24): do the S1, R3 and R4 difference curves have the same shape on two disjoint
conductor ranges? Correlation of each curve between DATA_A and DATA_B (registered strata), and a null for that
correlation: the same correlation when the labels on DATA_B are shuffled inside strata (500 shuffles, seed 20261228).
Usage: python d1_posthoc_replicate.py DATA_A.npz DATA_B.npz"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T
rng = np.random.default_rng(20261228)
def labels(D, v, fixed):
    strata = np.zeros(len(D["N"]), np.int64)
    for s, k in fixed:
        strata = strata * k + T.q(s, k)
    lab = np.ones(len(D["N"]), np.int64)
    for g in np.unique(strata):
        idx = np.flatnonzero(strata == g)
        if len(idx) >= 30:
            lab[idx] = T.q(v[idx], 3)
    return lab, strata
curve = lambda M, lab: M[lab == 2].mean(0) - M[lab == 0].mean(0)
A, B = T.load(sys.argv[1]), T.load(sys.argv[2])
for name, var, fix in [("S1 y | conductor, regulator(5)", "y", "reg"), ("R3 regulator | conductor, leading value(5)", "reg", "lval"),
                       ("R4 leading value | conductor, regulator(5)", "lval", "reg")]:
    la, _ = labels(A, A[var], [(A["N"], 10), (A[fix], 5)]); lb, sb = labels(B, B[var], [(B["N"], 10), (B[fix], 5)])
    ca, cb = curve(A["M"], la), curve(B["M"], lb); r = np.corrcoef(ca, cb)[0, 1]
    order = np.argsort(sb, kind="stable"); L = np.empty(len(lb), np.int64); null = []
    for _ in range(500):
        L[order] = lb[np.lexsort((rng.random(len(lb)), sb))]
        null.append(np.corrcoef(ca, curve(B["M"], L))[0, 1])
    null = np.array(null)
    print(f"{name:45s} corr between ranges {r:+.3f}; null (B shuffled) {null.mean():+.3f} +- {null.std():.3f},"
          f" largest of 500 {null.max():+.3f}")
