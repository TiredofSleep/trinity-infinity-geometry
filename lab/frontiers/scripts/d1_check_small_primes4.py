"""Direction 1, the small-prime puzzle, part 4 (2026-12-24, exploratory, decides nothing).
After part 3: the negative correlation of a_p with the leading value L* at moderate primes is carried by no single BSD
factor (period, regulator, Tamagawa, Sha, torsion) and not by the minimal discriminant; holding all of them leaves it.
Guess, stated before this ran (Claude's): it is the explicit formula's response to the lowest zero 1/2 + i*g1 of L(E,s).
Moving that zero changes a_p/sqrt(p) along a wave in g1*log p, so the sign turns where g1*log p reaches a fixed value.
At rank 2 the double zero at the centre pushes g1 out, so the turn comes at smaller p (11 against 41), and a second
turn shows by 400 (about 200).
Checks, stated before this ran:
  (a) Spearman(log g1, log L*) >= 0.5 at both ranks;
  (b) holding log g1, the moderate-band correlations with L* ([41,150) and [150,401) at rank 1; [11,41) and [41,150) at
      rank 2) shrink to at most half their size;
  (c) split at the median g1: the first sign turn of corr(a_p, L*) (first prime p0 >= 3 at which the mean correlation
      over p0 and the next four primes is negative) comes at a larger prime in the lower-g1 half, at both ranks.
Same 2,000 curves per rank as parts 2 and 3 (seed 20261238). Curves whose band has no good prime are left out of that
band (part 3 let them rank last).  Usage: python d1_check_small_primes4.py BLOCK_FILE [CURVES_PER_RANK]
"""
import sys
import time
import numpy as np
from cypari import pari
pari.allocatemem(8 * 10 ** 8, silent=True)
P = np.array([int(p) for p in pari("primes([2, 400])")])
BANDS = [(2, 11), (11, 41), (41, 150), (150, 401)]
MODERATE = {"1": [2, 3], "2": [1, 2]}
NC = int(sys.argv[2]) if len(sys.argv) > 2 else 2000


def rk(v):
    return np.argsort(np.argsort(v)).astype(float)


def pcorr(a, b, Z=()):
    ok = np.isfinite(a) & np.isfinite(b)
    for z in Z:
        ok &= np.isfinite(z)
    a, b = a[ok], b[ok]
    X = np.column_stack([np.ones(len(a))] + [rk(z[ok]) for z in Z])
    ra = rk(a) - X @ np.linalg.lstsq(X, rk(a), rcond=None)[0]
    rb = rk(b) - X @ np.linalg.lstsq(X, rk(b), rcond=None)[0]
    return np.corrcoef(ra, rb)[0, 1]


def first_turn(A, good, L):
    r = np.array([pcorr(np.where(good[:, j], A[:, j], np.nan), L) for j in range(len(P))])
    for j in range(1, len(P) - 4):
        if r[j:j + 5].mean() < 0:
            return int(P[j]), r
    return None, r


for rank in ("1", "2"):
    rows = []
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == rank and c[2] == "1":
                rows.append((int(c[9]), c[10], float(c[43])))
    rng = np.random.default_rng(20261238)
    idx = rng.choice(len(rows), min(2000, len(rows)), replace=False)[:NC]
    A = np.zeros((len(idx), len(P))); good = np.zeros_like(A, bool); L = np.zeros(len(idx)); g1 = np.full(len(idx), np.nan)
    t0 = time.time()
    for k, i in enumerate(idx):
        N, a, lv = rows[i]
        E = pari(f"ellinit({a})")
        an = pari.ellan(E, int(P[-1]))
        A[k] = [int(an[p - 1]) / np.sqrt(p) for p in P]; good[k] = N % P != 0; L[k] = np.log(lv)
        z = [float(t) for t in pari.lfunzeros(pari.lfuncreate(E), 3)]
        z = [t for t in z if t > 1e-6]
        if z:
            g1[k] = min(z)
        if k == 9 or (k + 1) % 500 == 0:
            print(f"   rank {rank}: {k + 1} curves, {time.time() - t0:.0f}s", flush=True)
    lg = np.log(g1)
    M = np.column_stack([np.array([np.mean(A[k, good[k] & (P >= lo) & (P < hi)]) if (good[k] & (P >= lo) & (P < hi)).any()
                                   else np.nan for k in range(len(idx))]) for lo, hi in BANDS])
    print(f"rank {rank}: {len(idx)} curves; lowest nonzero zero found below height 3 for {np.isfinite(g1).sum()}; "
          f"median g1 {np.nanmedian(g1):.3f}")
    print(f"   (a) Spearman(log g1, log L*) = {pcorr(lg, L):+.3f}   [guess: >= +0.5]")
    print("   " + " " * 36 + "".join(f"  [{lo:3d},{hi:3d})" for lo, hi in BANDS))
    base = [pcorr(M[:, j], L) for j in range(len(BANDS))]
    held = [pcorr(M[:, j], L, (lg,)) for j in range(len(BANDS))]
    print(f"   {'corr(mean a_p/sqrt p, log L*)':36s}" + "".join(f"  {v:+9.3f}" for v in base))
    print(f"   {'  the same, holding log g1':36s}" + "".join(f"  {v:+9.3f}" for v in held))
    print(f"   {'corr(mean a_p/sqrt p, log g1)':36s}" + "".join(f"  {pcorr(M[:, j], lg):+9.3f}" for j in range(len(BANDS))))
    print(f"   {'  the same, holding log L*':36s}" + "".join(f"  {pcorr(M[:, j], lg, (L,)):+9.3f}" for j in range(len(BANDS))))
    shrink = all(abs(held[j]) <= 0.5 * abs(base[j]) for j in MODERATE[rank])
    print(f"   (b) moderate bands shrink to at most half when log g1 is held: {shrink}")
    med = np.nanmedian(g1)
    lo_h, hi_h = g1 < med, g1 >= med
    t_lo, r_lo = first_turn(A[lo_h], good[lo_h], L[lo_h])
    t_hi, r_hi = first_turn(A[hi_h], good[hi_h], L[hi_h])
    t_all, r_all = first_turn(A, good, L)
    print(f"   (c) first sign turn of corr(a_p, L*): all curves {t_all}; lower-g1 half {t_lo}; upper-g1 half {t_hi}  "
          f"[guess: lower half later]: {t_lo is not None and t_hi is not None and t_lo > t_hi}")
    for name, r in (("lower-g1 half", r_lo), ("upper-g1 half", r_hi)):
        print(f"      {name}: " + " ".join(f"{P[j]}:{r[j]:+.2f}" for j in range(0, 30)))
