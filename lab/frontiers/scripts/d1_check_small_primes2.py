"""Direction 1, the small-prime puzzle, part 2 (2026-12-24, exploratory, decides nothing). After part 1: weighted as the
series weights them (sum of a_p/p), small primes correlate +0.80 with L'(E,1) at rank 1, while the plain sum of a_p over
p < 200 correlates -0.30. Question, stated before this ran: at which prime does the correlation of a_p with the leading
value change sign, at rank 1 and at rank 2, and does it sit near p = sqrt(N)/(2 pi), where the series weight turns over?
2,000 random class representatives per rank from one block, seed 20261238.  Usage: python d1_check_small_primes2.py BLOCK
"""
import sys
import numpy as np
from cypari import pari
pari.allocatemem(4 * 10 ** 8, silent=True)
P = [int(p) for p in pari("primes([2, 400])")]
sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
for rank in ("1", "2"):
    rows = []
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == rank and c[2] == "1":
                rows.append((int(c[9]), c[10], float(c[43])))
    rng = np.random.default_rng(20261238)
    idx = rng.choice(len(rows), min(2000, len(rows)), replace=False)
    A = np.zeros((len(idx), len(P))); good = np.zeros_like(A, bool); L = np.zeros(len(idx)); Ns = np.zeros(len(idx))
    for k, i in enumerate(idx):
        N, a, l = rows[i]
        an = pari.ellan(pari(f"ellinit({a})"), P[-1])
        A[k] = [int(an[p - 1]) for p in P]; good[k] = [N % p != 0 for p in P]; L[k] = l; Ns[k] = N
    r = np.array([sp(A[good[:, j], j], L[good[:, j]]) for j in range(len(P))])
    turn = np.sqrt(np.median(Ns)) / (2 * np.pi)
    print(f"rank {rank}: {len(idx)} curves, median conductor {np.median(Ns):.0f}, sqrt(N)/(2 pi) = {turn:.0f}")
    for lo, hi in [(2, 10), (10, 30), (30, 60), (60, 100), (100, 150), (150, 200), (200, 300), (300, 400)]:
        sel = [j for j, p in enumerate(P) if lo <= p < hi]
        print(f"   primes in [{lo:3d}, {hi:3d}): mean Spearman(a_p, leading value) {r[sel].mean():+.3f}  "
              f"(positive at {sum(r[sel] > 0)} of {len(sel)})")
    first_neg = next((P[j] for j in range(len(P)) if all(r[j2] < 0 for j2 in range(j, min(j + 5, len(P))))), None)
    print(f"   first prime after which five in a row are negative: {first_neg}")
    print("   by prime: " + " ".join(f"{P[j]}:{r[j]:+.2f}" for j in range(0, 25)))
