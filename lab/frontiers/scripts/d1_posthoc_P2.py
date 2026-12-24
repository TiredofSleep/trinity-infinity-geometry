"""Direction 1, after the registered runs on set P, part 2 (2026-12-24, exploratory, decides nothing).
Part 1 showed that curves with |Delta_min| = N (all of set P; 3,290 of set C) have a murmuration of their own, and
that their effect curves follow it. Questions, stated before this ran:
  (a) on C, S1 makes elongated lattices' murmuration flatter: its curve runs against C's own mean profile. Does S1's
      curve run against its own set's mean profile on P too (a flattening that holds for both kinds of curve)?
      Fit: effect curve = alpha + beta * (the set's mean profile minus its average); flattening means beta < 0.
  (b) on P the regulator curve R1 looks like the leading-value curve R4; on C it does not. Correlation R1 vs R4.
  (c) R3 (regulator at fixed leading value) is 27 on C's held-out set and 1.8 on P. On P, Tamagawa = 1 for nearly all
      curves, so R3 there is the period at fixed leading value. Is C's R3 carried by the Tamagawa product and torsion?
      R3 on C's curves with Tamagawa product 1 and trivial torsion (seed 20261242), and on C's |Delta| = N curves.
Usage: python d1_posthoc_P2.py P.npz C.npz CREMONA_RAW_DIR LO HI
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_symmetric_test as S  # noqa: E402


def sub(D, m):
    return {k: v[m] for k, v in D.items()}


P = S.load_P(sys.argv[1])
C = T.load(sys.argv[2])
Zc = np.load(sys.argv[2])
C["tors"] = Zc["tors"].astype(float)
labels = [str(s) for s in Zc["label"]]
lD = K.logdisc_cremona(sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), labels)
eq = np.abs(lD - np.log(C["N"])) < 1e-6
sets = {"P": P, "C": C, "C with |disc| = N": sub(C, eq), "C, the rest": sub(C, ~eq)}
print("(a) effect curve = alpha + beta * (own mean profile - its average); flattening means beta < 0")
for k, D in sets.items():
    m = D["M"].mean(0)
    dev = m - m.mean()
    lab, _, _ = K.labels(D["lval"], [(D["N"], 10), (D["reg"], 5)])
    cur = {"S1": K.s1_curve(D), "R1": T.diff_curve(D)[0], "R4": K.curve_of(D["M"], lab)}
    out = []
    for e, c in cur.items():
        X = np.column_stack([np.ones(15), dev])
        coef = np.linalg.lstsq(X, c, rcond=None)[0]
        out.append(f"{e}: beta {coef[1]:+.3f}, corr {np.corrcoef(c, dev)[0, 1]:+.3f}")
    print(f"   {k:20s} ({len(D['N']):6d})  " + ";  ".join(out) +
          f";   (b) corr(R1, R4) {np.corrcoef(cur['R1'], cur['R4'])[0, 1]:+.3f}")
print("(c) R3, the regulator at fixed leading value (binned, as registered on C's held-out set)")
rng = np.random.default_rng(20261242)
for name, m in (("C, all (as registered: 27.2)", np.ones(len(C["N"]), bool)),
                ("C, Tamagawa 1 and trivial torsion", (C["tam"] == 1) & (C["tors"] == 1)),
                ("C, Tamagawa > 1 or torsion > 1", ~((C["tam"] == 1) & (C["tors"] == 1))),
                ("C with |disc| = N", eq)):
    D = sub(C, m)
    print(f"   {name}: {m.sum()} curves")
    T.test(D, rng, f"R3   regulator | conductor, leading value (5)  [{name[:28]}]", D["reg"], [(D["N"], 10), (D["lval"], 5)])
Ztp = np.load(sys.argv[1])
print(f"   set P: Tamagawa product 1 on {(P['tam'] == 1).mean():.1%} of curves; torsion values in P's file "
      f"{sorted(set(Ztp['tors'].astype(int)))}")
