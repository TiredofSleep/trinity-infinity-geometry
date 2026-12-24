"""Direction 1: the regulator at fixed real period on set P (2026-12-24, exploratory, decides nothing).
On Cremona's tables the regulator at fixed conductor, real period and Tamagawa product gives z 71.8 (rank 2) and 82.0
(rank 1). Set P has Tamagawa 1 and trivial torsion throughout, so there it is the regulator at fixed period alone.
Question, stated before this ran: does it hold on P? Binned (conductor 10, period 4: 40 strata) and without bins.
Seed 20261244.  Usage: python d1_posthoc_R2P.py P.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_symmetric_test as S  # noqa: E402

T.NULLS = 2000
rng = np.random.default_rng(20261244)
P = S.load_P(sys.argv[1])
L = np.log
print(f"set P: {len(P['N'])} curves; Tamagawa 1 on {(P['tam'] == 1).mean():.1%}")
T.test(P, rng, "R2P  regulator | conductor (10), real period (4)", P["reg"], [(P["N"], 10), (P["omega"], 4)])
K.cont_test(P["M"], L(P["reg"]), [L(P["N"]), L(P["omega"])], rng, "R2Pc log Reg | s(log N), s(log Omega)  [P]")
