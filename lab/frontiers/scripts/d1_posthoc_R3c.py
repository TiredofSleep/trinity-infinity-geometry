"""Direction 1, the regulator results without bins (2026-12-24, exploratory, decides nothing; before the note to Wachs
is sent). Wachs's 2603.22807v2 withdrew a "Tamagawa channel" of its first version as an artefact of decile conditioning
and of the rank-0 BSD formula. Our R3 (rank 2) and Q3 (rank 1) condition on the leading value in fifths, and part 2 of
the P post-hoc found R3 carried by curves with Tamagawa product > 1 or torsion > 1. Question, stated before this ran:
do the regulator results survive the continuous method (smooth controls, no strata; d1_closeness_test.cont_test)?
  R3c: log Reg | s(log N), s(log L*)              (rank 2, C held-out; its subsets; set P)
  R2c: log Reg | s(log N), s(log Omega), s(log Tam)  (rank 2, C held-out)
  Q3c: log Reg | s(log N), s(log L*)              (rank 1, blocks 10-19)
Seed 20261243.  Usage: python d1_posthoc_R3c.py C.npz RANK1.npz P.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402

import d1_registered_test as T  # noqa: E402
import d1_symmetric_test as S  # noqa: E402


def load1(path):
    """d1_rank1_test.load1, copied (that module runs its test on import)."""
    Z = np.load(path)
    N = Z["N"].astype(float)
    S15 = Z["S"].astype(np.int64).reshape(len(N), 15, 10).sum(2)
    n15 = Z["n"].astype(np.int64).reshape(len(N), 15, 10).sum(2)
    assert n15.min() > 0, "an empty bin"
    return dict(N=N, M=S15 / n15, reg=Z["reg"].astype(float), omega=Z["omega"].astype(float),
                tam=Z["tam"].astype(float), lval=Z["lval"].astype(float))


rng = np.random.default_rng(20261243)
L = np.log
C = T.load(sys.argv[1])
C["tors"] = np.load(sys.argv[1])["tors"].astype(float)
plain = (C["tam"] == 1) & (C["tors"] == 1)
print(f"rank 2, set C held-out: {len(C['N'])} curves; Tamagawa 1 and trivial torsion: {plain.sum()}")
K.cont_test(C["M"], L(C["reg"]), [L(C["N"]), L(C["lval"])], rng, "R3c  log Reg | s(log N), s(log L*)            [C]")
K.cont_test(C["M"], L(C["reg"]), [L(C["N"]), L(C["lval"]), L(C["tam"])], rng,
            "R3c' log Reg | s(log N), s(log L*), s(log Tam)  [C]")
for name, m in (("Tamagawa 1, trivial torsion", plain), ("Tamagawa > 1 or torsion > 1", ~plain)):
    K.cont_test(C["M"][m], L(C["reg"][m]), [L(C["N"][m]), L(C["lval"][m])], rng,
                f"R3c  log Reg | s(log N), s(log L*)  [C: {name}]")
K.cont_test(C["M"], L(C["reg"]), [L(C["N"]), L(C["omega"]), L(C["tam"])], rng,
            "R2c  log Reg | s(log N), s(log Omega), s(log Tam)  [C]")
D1 = load1(sys.argv[2])
print(f"rank 1, blocks 10-19: {len(D1['N'])} curves")
K.cont_test(D1["M"], L(D1["reg"]), [L(D1["N"]), L(D1["lval"])], rng, "Q3c  log Reg | s(log N), s(log L*)            [rank 1]")
K.cont_test(D1["M"], L(D1["reg"]), [L(D1["N"]), L(D1["omega"]), L(D1["tam"])], rng,
            "Q2c  log Reg | s(log N), s(log Omega), s(log Tam)  [rank 1]")
P = S.load_P(sys.argv[3])
print(f"rank 2, set P: {len(P['N'])} curves (all Tamagawa 1, trivial torsion)")
K.cont_test(P["M"], L(P["reg"]), [L(P["N"]), L(P["lval"])], rng, "R3c  log Reg | s(log N), s(log L*)            [P]")
