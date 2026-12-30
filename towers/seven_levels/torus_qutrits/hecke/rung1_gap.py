"""Why the turn starts winning sooner: rung 1 (HECKE_RESULT.md, The coin).  Exploration, measured, not a theorem.

M = the mean of |2 cos theta| over a state's circles.  Expand |t| = sum_j a_2j U_2j(t/2) under the semicircle law; then
M = a_0 + sum_{j >= 1} a_2j (sum_n U_2j(cos theta_n))/(q - 1).  Rung 1's sum is exact on both faces: 1 - 1/q on the turn,
-1 - 1/q on the stretch.  So rung 1 alone puts the turn's M above the stretch's by 2 a_2/(q - 1), with
a_2 = E|t|^3 - E|t| = 64/(15 pi) - 8/(3 pi) = 8/(5 pi).  The higher rungs are of order h_j/sqrt q per state, with signs
that vary from state to state.  This script compares the predicted gap with the measured gap between the two faces'
mean M over all their states, at primes, and with the turn's extra bar, 2/((q - 1) sqrt q).
Run from this folder:  python -I -B -X utf8 rung1_gap.py      (writes rung1_gap_out.txt)"""
import math, os, sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "threshold"))
import hecke_formula as hf
import fieldp
from torus_lib import below_normal

below_normal()
out = open(os.path.join(HERE, "rung1_gap_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

a2 = 8 / (5 * math.pi)
say(f"a_2 = 8/(5 pi) = {a2:.6f};  rung 1 alone predicts mean M(turn) - mean M(stretch) = 2 a_2/(q - 1)")
say(f"{'q':>6} {'mean M turn':>12} {'mean M stretch':>15} {'gap':>9} {'2a2/(q-1)':>10} {'gap/pred':>9}  {'turn bar extra':>14}")
ratios = []
for p in (19, 29, 53, 101, 211, 401, 1009, 2003):
    q = p
    FF = hf.FastField(p, 1)
    tau, S0, d, kofr = hf.torus(FF)
    St, _ = hf.s_values(FF, kofr, range(1, q + 1))                      # every Hecke state
    Mt = (q * St - 1) / ((q - 1) * math.sqrt(q))
    F = fieldp.Field(p, 1); N = q - 1                                     # every oscillator state, as in ../threshold/survey.py
    D = np.full(q, -1, np.int64); w = np.arange(q); ok = (w != 0) & (w != F.one)
    D[ok] = (F.lg[F.one_minus[ok]] - F.lg[ok]) % N
    R = np.exp(2j * np.pi * np.arange(N) / N); ss = np.arange(1, N)
    ph = np.zeros((len(ss), q), complex); ph[:, ok] = R[(ss[:, None] * D[ok][None, :]) % N]
    G = np.abs(scipy.fft.fft(ph, axis=1, workers=3))
    Ms = G[:, 1:].sum(axis=1) / ((q - 1) * math.sqrt(q))
    gap = Mt.mean() - Ms.mean(); pred = 2 * a2 / (q - 1); ratios.append(gap / pred)
    say(f"{q:6d} {Mt.mean():12.6f} {Ms.mean():15.6f} {gap:9.5f} {pred:10.5f} {gap / pred:9.3f}  {2 / ((q - 1) * math.sqrt(q)):14.5f}")
say()
say(f"measured gap / rung-1 prediction: from {min(ratios):.3f} to {max(ratios):.3f} at these {len(ratios)} primes.  The turn's extra"
    " bar is smaller than the rung-1 gain by a factor of about sqrt(q)/2.")
