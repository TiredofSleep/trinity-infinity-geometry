"""Direction 1, the small-prime puzzle, part 3 (2026-12-24, exploratory, decides nothing). After part 2: a_p correlates
positively with the leading value L* at p <= 7 but negatively at moderate primes (rank 1 from about 41; rank 2 from 11).
Question, stated before this ran: is the negative part carried by one BSD factor (L* = Omega Reg Tam Sha / tors^2) or by
the minimal discriminant? My guess, stated before: by the real period / the discriminant (the size of Delta_min sets
Omega and, at fixed N, moves the murmuration profile; see D1_REGISTRATION_CLOSENESS.md, read after the run).
Same 2,000 curves per rank as part 2 (seed 20261238).  Usage: python d1_check_small_primes3.py BLOCK_FILE
"""
import ast
import sys
import numpy as np
from cypari import pari
pari.allocatemem(4 * 10 ** 8, silent=True)
P = np.array([int(p) for p in pari("primes([2, 400])")])
BANDS = [(2, 11), (11, 41), (41, 150), (150, 401)]


def rk(v):
    return np.argsort(np.argsort(v)).astype(float)


def pcorr(a, b, Z):
    """Spearman partial correlation of a and b given the columns of Z (all rank-transformed)."""
    X = np.column_stack([np.ones(len(a))] + [rk(z) for z in Z]) if Z else np.ones((len(a), 1))
    ra = rk(a) - X @ np.linalg.lstsq(X, rk(a), rcond=None)[0]
    rb = rk(b) - X @ np.linalg.lstsq(X, rk(b), rcond=None)[0]
    return np.corrcoef(ra, rb)[0, 1]


for rank in ("1", "2"):
    rows = []
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == rank and c[2] == "1":
                rows.append((int(c[9]), c[10], float(c[34]), int(c[35]), int(c[38]), float(c[39]), float(c[43]),
                             int(c[45])))
    rng = np.random.default_rng(20261238)
    idx = rng.choice(len(rows), min(2000, len(rows)), replace=False)
    F = {k: [] for k in ("L*", "Omega", "Reg", "Tam", "Sha", "tors", "|Delta|")}
    M = np.zeros((len(idx), len(BANDS)))
    worst = 0.0
    for k, i in enumerate(idx):
        N, a, reg, tors, tam, om, lv, sha = rows[i]
        E = pari(f"ellinit({a})")
        worst = max(worst, abs(om * reg * tam * sha / tors ** 2 / lv - 1))
        an = pari.ellan(E, int(P[-1]))
        ap = np.array([int(an[p - 1]) for p in P]); good = N % P != 0
        for j, (lo, hi) in enumerate(BANDS):
            s = good & (P >= lo) & (P < hi)
            M[k, j] = np.mean(ap[s] / np.sqrt(P[s]))
        for key, v in zip(F, (lv, om, reg, tam, sha, tors, abs(int(E.disc())))):
            F[key].append(np.log(float(v)))
    F = {key: np.array(v) for key, v in F.items()}
    triv = F["tors"] == 0
    print(f"rank {rank}: {len(idx)} curves; BSD identity to {worst:.1e}; trivial torsion {triv.sum()}")
    print("   Spearman of mean a_p/sqrt(p) over good primes in each band with:")
    print("   " + " " * 34 + "".join(f"  [{lo:3d},{hi:3d})" for lo, hi in BANDS))
    for key in F:
        print(f"   {'log ' + key:34s}" + "".join(f"  {pcorr(M[:, j], F[key], []):+9.3f}" for j in range(len(BANDS))))
    print("   with log L*, holding (partial Spearman):")
    for name, Z in [("log Omega", ["Omega"]), ("log |Delta|", ["|Delta|"]), ("log Tam", ["Tam"]), ("log tors", ["tors"]),
                    ("log Reg", ["Reg"]), ("Omega, |Delta|", ["Omega", "|Delta|"]),
                    ("Omega, |Delta|, Tam, tors, Sha", ["Omega", "|Delta|", "Tam", "tors", "Sha"])]:
        print(f"   {'  ' + name:34s}" + "".join(f"  {pcorr(M[:, j], F['L*'], [F[z] for z in Z]):+9.3f}"
                                              for j in range(len(BANDS))))
    print(f"   {'  trivial torsion only (no hold)':34s}" + "".join(f"  {pcorr(M[triv, j], F['L*'][triv], []):+9.3f}"
                                                                for j in range(len(BANDS))))
    print("   with log Omega, holding log L* (partial Spearman):")
    print(f"   {'  log L*':34s}" + "".join(f"  {pcorr(M[:, j], F['Omega'], [F['L*']]):+9.3f}" for j in range(len(BANDS))))
    print(f"   {'  log L*, log |Delta|':34s}" + "".join(f"  {pcorr(M[:, j], F['Omega'], [F['L*'], F['|Delta|']]):+9.3f}"
                                                     for j in range(len(BANDS))))
    print(f"   Spearman(log Omega, log |Delta|) = {pcorr(F['Omega'], F['|Delta|'], []):+.3f};  "
          f"Spearman(log L*, log Omega) = {pcorr(F['L*'], F['Omega'], []):+.3f}")
