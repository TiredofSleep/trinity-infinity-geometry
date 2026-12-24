"""Direction 1, after the rank-1 result (exploratory): is Cremona's column 44 PARI's L'(E,1) at rank 1, and how does the sum
of a_p over p < 200 move with it on a random sample? Usage: python d1_check_leading_value.py BLOCK_FILE"""
import sys, ast
import numpy as np
from cypari import pari
pari.allocatemem(4 * 10**8, silent=True)
rows = []
with open(sys.argv[1], encoding="utf-8") as f:
    for line in f:
        c = line.split()
        if len(c) > 45 and c[28] == "1" and c[2] == "1":
            rows.append((c[0], int(c[9]), c[10], float(c[43])))
rng = np.random.default_rng(5); idx = rng.choice(len(rows), 200, replace=False)
small, lv, lp = [], [], []
for i in idx:
    lab, N, a, l44 = rows[i]; E = pari(f"ellinit({a})")
    r = pari.ellanalyticrank(E)                      # [rank, leading derivative L^(r)(1)]
    assert int(r[0]) == 1
    small.append(int(pari(f"sum(i=1,#primes([2,199]),ellap(ellinit({a}),primes([2,199])[i]))")))
    lv.append(l44); lp.append(float(r[1]))
lv, lp, small = np.array(lv), np.array(lp), np.array(small)
print(f"200 random rank-1 curves of block 10: max |col44 / PARI L'(1) - 1| = {np.abs(lv / lp - 1).max():.2e}")
sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
print(f"Spearman(sum_(p<200) a_p, L'(1) from PARI) = {sp(small, lp):+.3f}")
for k in np.argsort(lp)[[0, 1, 2, -3, -2, -1]]:
    print(f"   L'(1) {lp[k]:8.3f}   sum a_p (p<200) {small[k]:+4d}")
