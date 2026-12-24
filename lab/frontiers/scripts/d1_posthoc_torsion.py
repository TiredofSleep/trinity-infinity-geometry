"""Direction 1, POST-HOC part 3 (written on 2026-12-24 after parts 1 and 2: neither surviving signal is a leak through
coarse bins, nor the curve's size or period). Exploratory; decides nothing. Last confounder checked, stated before
running: TORSION. A rational torsion point of order t makes t divide #E(F_p) for almost all p, which pushes a_p and
so bends the murmuration profile directly; torsion also enters BSD as tors^2. If elongation or the regulator goes with
torsion, S1 or R3 could be torsion. Tests: the two signals on the trivial-torsion curves only, and with the torsion
order held fixed as exact classes. Sha is reported too. Same statistic and null, 500 shuffles, seed 20261227.
Usage: python d1_posthoc_torsion.py DATA.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T

NULLS = 500
D = T.load(sys.argv[1])
Z = np.load(sys.argv[1])
tors, sha = Z["tors"].astype(np.int64), Z["sha"].astype(np.int64)
rng = np.random.default_rng(20261227)


def test_codes(Dx, name, v, codes):
    """the registered statistic and within-stratum shuffle, with strata given as exact integer codes"""
    M = Dx["M"]; n = len(v)
    order = np.argsort(codes, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(codes[order])) + 1)
    lab = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab[g] = T.q(v[g], 3)
    obs = T.stat(M, lab); null = np.empty(NULLS); L = np.empty(n, np.int64)
    for i in range(NULLS):
        L[order] = lab[np.lexsort((rng.random(n), codes))]
        null[i] = T.stat(M, L)
    z = (obs - null.mean()) / null.std()
    print(f"  {name:70s} observed {obs:.4f}  null {null.mean():.4f} +- {null.std():.4f}  z {z:6.1f}  ({len(groups)} strata)",
          flush=True)


def code(*parts):
    c = np.zeros(len(parts[0]), np.int64)
    for p in parts:
        u, inv = np.unique(p, return_inverse=True)
        c = c * len(u) + inv
    return c


N, reg, y, lval = D["N"], D["reg"], D["y"], D["lval"]
print(f"POST-HOC part 3, exploratory ({len(N)} curves)\n")
print("torsion orders: " + ", ".join(f"{t}: {int((tors == t).sum())}" for t in np.unique(tors)))
print("Sha orders:     " + ", ".join(f"{s}: {int((sha == s).sum())}" for s in np.unique(sha)))
dec = T.q(N, 10)
for t in np.unique(tors):
    m = tors == t
    if m.sum() >= 1000:
        print(f"  torsion {t}: median y {np.median(y[m]):.3f}, median regulator {np.median(reg[m]):.3f},"
              f" median leading value {np.median(lval[m]):.3f}")
print()
m1 = tors == 1
D1 = {k: (v[m1] if isinstance(v, np.ndarray) and len(v) == len(N) else v) for k, v in D.items()}
print("S1, elongation at fixed regulator:")
test_codes(D, "* y | conductor (10), regulator (5)  [registered strata]", y, code(T.q(N, 10), T.q(reg, 5)))
test_codes(D, "  y | conductor (10), regulator (10), torsion order (exact)", y, code(T.q(N, 10), T.q(reg, 10), tors))
test_codes(D1, "  y | conductor (10), regulator (10), trivial torsion only", D1["y"], code(T.q(D1["N"], 10), T.q(D1["reg"], 10)))
test_codes(D, "  y | conductor (10), regulator (10), torsion, Sha (exact)", y, code(T.q(N, 10), T.q(reg, 10), tors, sha))
print("\nR3, regulator at fixed leading value:")
test_codes(D, "* regulator | conductor (10), leading value (5)  [registered strata]", reg, code(T.q(N, 10), T.q(lval, 5)))
test_codes(D, "  regulator | conductor (10), leading value (10), torsion order (exact)", reg,
           code(T.q(N, 10), T.q(lval, 10), tors))
test_codes(D1, "  regulator | conductor (10), leading value (10), trivial torsion only", D1["reg"],
           code(T.q(D1["N"], 10), T.q(D1["lval"], 10)))
test_codes(D, "  regulator | conductor (10), leading value (10), torsion, Sha (exact)", reg,
           code(T.q(N, 10), T.q(lval, 10), tors, sha))
