"""Direction 1, the small-prime puzzle (2026-12-24, exploratory, decides nothing; before the note to Wachs is sent).
At rank 1 the sum of a_p over p < 200 falls as L'(E,1) rises. Questions, stated before this ran:
  (a) does the approximate functional equation L'(E,1) = 2 sum_n (a_n/n) E1(2 pi n / sqrt N) reproduce PARI's L'(1)
      (so that the "positive weights" sentence in the note is right)?
  (b) is the negative correlation carried by the good primes, the bad primes, or the composite terms?
2,000 random rank-1 class representatives of one block, seed 20261237.  Usage: python d1_check_small_primes.py BLOCK_FILE
"""
import sys
import numpy as np
from cypari import pari
pari.allocatemem(4 * 10 ** 8, silent=True)
rows = []
with open(sys.argv[1], encoding="utf-8") as f:
    for line in f:
        c = line.split()
        if len(c) > 45 and c[28] == "1" and c[2] == "1":
            rows.append((int(c[9]), c[10], float(c[43])))
rng = np.random.default_rng(20261237)
idx = rng.choice(len(rows), 2000, replace=False)
P = [int(p) for p in pari("primes([2, 199])")]
sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
L, good, bad, afe, afe200, wp, nbad, a2 = [], [], [], [], [], [], [], []
worst = 0.0
for i in idx:
    N, a, l44 = rows[i]
    E = pari(f"ellinit({a})")
    M = int(12 * N ** 0.5) + 10                                  # AFE terms: E1(2 pi n / sqrt N) < 1e-30 beyond
    an = [int(t) for t in pari.ellan(E, M)]
    x = 2 * np.pi / N ** 0.5
    w = np.array([float(pari.eint1(x * n)) for n in range(1, M + 1)])
    terms = np.array(an) / np.arange(1, M + 1) * w
    full = 2 * terms.sum()
    worst = max(worst, abs(full / l44 - 1))
    L.append(l44); afe.append(full); afe200.append(2 * terms[:199].sum())
    g = sum(an[p - 1] for p in P if N % p); b = sum(an[p - 1] for p in P if N % p == 0)
    good.append(g); bad.append(b); nbad.append(sum(1 for p in P if N % p == 0))
    wp.append(sum(an[p - 1] / p for p in P)); a2.append(an[1])
L, good, bad, afe200, wp, nbad, a2 = map(np.array, (L, good, bad, afe200, wp, nbad, a2))
print(f"(a) {len(L)} rank-1 curves: the AFE reproduces column 44 (L'(1)) to a largest relative error of {worst:.1e}")
print(f"    the AFE weights 2 E1(2 pi n / sqrt N) are positive for every n (E1 > 0 on (0, inf))")
print("(b) Spearman correlations with L'(1):")
for name, v in [("sum of a_p, p < 200, all primes", good + bad), ("  good primes only", good), ("  bad primes only", bad),
                ("sum of a_p / p, p < 200", wp), ("a_2", a2), ("number of bad primes below 200", nbad),
                ("the AFE's first 199 terms (all n < 200, weighted)", afe200)]:
    print(f"    {name:52s} {sp(v, L):+.3f}")
