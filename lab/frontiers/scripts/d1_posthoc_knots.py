"""Direction 1, extend 5, POST-HOC part 3 (2026-12-24; exploratory, decides nothing): is S1c (the shape test with no
bins, z 7.5 with 7 interior knots as registered) sensitive to the number of knots? 5 and 11 knots, 500 permutations,
seed 20261236.  Usage: python d1_posthoc_knots.py C.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402

K.NPERM = 500
D = T.load(sys.argv[1])
lN, lR, ly, lL = np.log(D["N"]), np.log(D["reg"]), np.log(D["y"]), np.log(D["lval"])
rng = np.random.default_rng(20261236)
base_spline = K.spline
for k in (5, 7, 11):
    K.spline = lambda x, k_int=k, deg=3: base_spline(x, k_int, deg)
    K.cont_test(D["M"], ly, [lN, lR], rng, f"S1c  log y | s(log N), s(log Reg)          [{k} interior knots]")
    K.cont_test(D["M"], ly, [lN, lR, lL], rng, f"S1c' log y | s(log N), s(log Reg), s(log L*) [{k} interior knots]")
