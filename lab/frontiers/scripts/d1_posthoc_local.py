"""Direction 1, POST-HOC part 7 (written on 2026-12-24 after parts 1-6). Exploratory; decides nothing. The last kill
attempts on the two registered signals, stated before running. Murmuration profiles at p ~ N depend on the local
structure of the conductor, so if the shape signal (S1) or the regulator signal (R2) is really that structure seen
through the lattice, it should fall when the structure is held fixed:
  semistable or not (N squarefree, i.e. no additive reduction), the number of distinct primes dividing N,
  the j-invariant (log(1 + |j|), the shape of the complex period lattice), and finer conductor bins (50).
Same statistic and within-stratum shuffle as the registered script, 500 shuffles, seed 20261230.
Usage: python d1_posthoc_local.py DATA.npz RAW_DIR LO HI
"""
import ast
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T

NULLS = 500
D = T.load(sys.argv[1])
Z = np.load(sys.argv[1])
labels = [str(x) for x in Z["label"]]
rng = np.random.default_rng(20261230)


def invariants(a):
    a1, a2, a3, a4, a6 = a
    b2, b4, b6 = a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    c4 = b2 * b2 - 24 * b4
    disc = -b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 * b6 + 9 * b2 * b4 * b6
    return c4, disc


lab, lj = [], []
for k in range(int(sys.argv[3]), int(sys.argv[4])):
    with open(os.path.join(sys.argv[2], f"cd{k}"), encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == "2" and c[2] == "1":
                c4, dd = invariants(ast.literal_eval(c[10]))
                assert dd != 0
                if c4 == 0:
                    v = 0.0
                else:
                    t = 3 * math.log(abs(c4)) - math.log(abs(dd))          # log|j|
                    v = t if t > 30 else math.log1p(math.exp(t))
                lab.append(c[0]); lj.append(v)
assert lab == labels, "curve order differs from the npz"
logj = np.array(lj)

N = D["N"]
spf = np.zeros(int(N.max()) + 1, np.int64)                                  # smallest prime factor sieve
for p in range(2, len(spf)):
    if spf[p] == 0:
        spf[p::p][spf[p::p] == 0] = p
omega_N = np.empty(len(N), np.int64); semistable = np.empty(len(N), np.int64)
for i, n in enumerate(N):
    n = int(n); w = 0; sf = 1
    while n > 1:
        p = spf[n]; e = 0
        while n % p == 0:
            n //= p; e += 1
        w += 1; sf &= e == 1
    omega_N[i] = min(w, 5); semistable[i] = sf


def test_codes(name, v, codes):
    M = D["M"]; n = len(v)
    order = np.argsort(codes, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(codes[order])) + 1)
    lab_ = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab_[g] = T.q(v[g], 3)
    obs = T.stat(M, lab_); null = np.empty(NULLS); L = np.empty(n, np.int64)
    for i in range(NULLS):
        L[order] = lab_[np.lexsort((rng.random(n), codes))]
        null[i] = T.stat(M, L)
    z = (obs - null.mean()) / null.std()
    print(f"  {name:72s} observed {obs:.4f}  null {null.mean():.4f} +- {null.std():.4f}  z {z:6.1f}  ({len(groups)} strata)",
          flush=True)


def code(*parts):
    c = np.zeros(len(parts[0]), np.int64)
    for p in parts:
        u, inv = np.unique(p, return_inverse=True)
        c = c * len(u) + inv
    return c


reg, y, om, tam = D["reg"], D["y"], D["omega"], D["tam"]
q = T.q
print(f"POST-HOC part 7, exploratory ({len(N)} curves)\n")
print(f"semistable share {semistable.mean():.3f};  primes dividing N: " +
      ", ".join(f"{w}{'+' if w == 5 else ''}: {int((omega_N == w).sum())}" for w in range(1, 6)))
dec = q(N, 10)
sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
for nm, v in [("semistable", semistable.astype(float)), ("primes dividing N", omega_N.astype(float)), ("log(1+|j|)", logj)]:
    print(f"  Spearman inside conductor tenths: y vs {nm:18s} {np.mean([sp(y[dec == d], v[dec == d]) for d in range(10)]):+.3f};"
          f"  regulator vs {nm:18s} {np.mean([sp(reg[dec == d], v[dec == d]) for d in range(10)]):+.3f}")
print("\nS1, elongation at fixed regulator:")
test_codes("* y | conductor (10), regulator (5)  [registered strata]", y, code(q(N, 10), q(reg, 5)))
test_codes("  y | conductor (50), regulator (10)", y, code(q(N, 50), q(reg, 10)))
test_codes("  y | conductor (10), regulator (10), semistable", y, code(q(N, 10), q(reg, 10), semistable))
test_codes("  y | conductor (10), regulator (10), primes dividing N", y, code(q(N, 10), q(reg, 10), omega_N))
test_codes("  y | conductor (10), regulator (10), j (5)", y, code(q(N, 10), q(reg, 10), q(logj, 5)))
test_codes("  y | conductor (10), regulator (5), semistable, primes dividing N, j (3)", y,
           code(q(N, 10), q(reg, 5), semistable, omega_N, q(logj, 3)))
print("\nR2, regulator at fixed period and Tamagawa product (the registered regulator test):")
test_codes("* regulator | conductor (10), period (4), Tamagawa (4)  [registered strata]", reg, code(q(N, 10), q(om, 4), q(tam, 4)))
test_codes("  regulator | conductor (10), period (4), Tamagawa (4), semistable, primes dividing N", reg,
           code(q(N, 10), q(om, 4), q(tam, 4), semistable, omega_N))
test_codes("  regulator | conductor (10), period (4), Tamagawa (4), j (5)", reg,
           code(q(N, 10), q(om, 4), q(tam, 4), q(logj, 5)))
