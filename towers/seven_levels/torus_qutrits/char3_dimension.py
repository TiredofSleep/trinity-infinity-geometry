"""A side check of the sheaf analysis in characteristic 3.  For the hypergeometric sheaf H behind the oscillator state of chi,
G_j = Sym^2j H (x) det(H)^-j has H^1_c of dimension Swan_inf(G_j) = 2j - 2 floor(j/3) (see below), so |sum_{x != 0} U_2j(cos theta_x)| <= (2j - 2 floor(j/3)) sqrt q.  (At infinity H = T + W and det H = T W, so G_j is the sum
of T^-c W^c over c = -j .. j, and W^c is tame exactly when 3 | c.  char3_lfunction.py confirms the dimension exactly.)  The proof only uses the weaker (2j + 1) sqrt q.
Here: the largest |sum| / sqrt q over all nontrivial characters, k = 5 .. 8, j = 1 .. 30, against both.
Run from this folder:  python -I -B -X utf8 char3_dimension.py      (writes char3_dimension_out.txt)"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import field3
from torus_lib import below_normal, index_gap, phi_abs

below_normal()
out = open(os.path.join(HERE, "char3_dimension_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

J = 30
dim = np.array([2 * j - 2 * (j // 3) for j in range(J + 1)])
for k in (5, 6, 7, 8):
    F = field3.Field(k); q = F.q; D = index_gap(F); N = q - 1
    ss = np.arange(1, N); B = max(1, min(256, (1 << 21) // q))
    worst = np.zeros(J + 1)
    for i in range(0, len(ss), B):
        x = phi_abs(F, D, ss[i:i + B])[:, 1:] / math.sqrt(q) / 2
        U0, U1 = np.ones_like(x), 2 * x
        for n in range(2, 2 * J + 1):
            U0, U1 = U1, 2 * x * U1 - U0
            if n % 2 == 0:
                worst[n // 2] = max(worst[n // 2], float(np.abs(U1.sum(axis=1)).max()) / math.sqrt(q))
    r_dim = worst[1:] / dim[1:]; r_wide = worst[1:] / (2 * np.arange(1, J + 1) + 1)
    say(f"k={k} (q={q}, {N - 1} characters): largest |sum|/sqrt q over (2j - 2 floor(j/3)) = {r_dim.max():.3f} (j = {int(r_dim.argmax()) + 1});"
        f" over (2j + 1) = {r_wide.max():.3f}")
    say("   j:              " + " ".join(f"{j:5d}" for j in range(1, 13)))
    say("   largest/sqrt q: " + " ".join(f"{v:5.2f}" for v in worst[1:13]))
    say("   2j-2floor(j/3): " + " ".join(f"{int(v):5d}" for v in dim[1:13]))
    assert r_dim.max() <= 1
say("every sum is within the characteristic-3 dimension, so within the bound the proof uses")
