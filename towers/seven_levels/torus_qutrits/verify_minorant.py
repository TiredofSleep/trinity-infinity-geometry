"""Re-checks the saved certificate minorant_coefficients.txt in exact arithmetic, with no linear programming and no floating
point in the checks:  P(t) = sum_j a_2j U_2j(t/2) < |t| on [-2, 2]  and, at q1 = 3^9 = 19683,
    a0 - C sqrt(q1)/(q1 - 1)  >  sqrt(2/pi) sqrt(q1 (q1 + 1))/(q1 - 1),      C = sum_{j >= 1} (2j + 1) |a_2j|.
With the Katz-Deligne bound (TORUS_RESULT.md, Theorem 2) this proves: for every odd q >= 19683 and every nontrivial character
chi of F_q, the oscillator state psi_chi has sum|W| > sqrt(2(q + 1)/pi), which is above the Haar-random mean.
Run from this folder:  python -I -B -X utf8 verify_minorant.py      (writes verify_minorant_out.txt)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from torus_lib import below_normal, read_minorant, certify_minorant, EIGHT_3PI

below_normal()
out = open(os.path.join(HERE, "verify_minorant_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

aF = read_minorant(os.path.join(HERE, "minorant_coefficients.txt"))
q1 = 3 ** 9
c = certify_minorant(aF, q1)
say(f"certificate: {len(aF)} coefficients a_0, a_2, .., a_{2 * (len(aF) - 1)}; Q(t) = t - P(t) has degree {c['degree']}")
say(f"  Sturm (sympy, exact): real roots of Q in [0, 2]: {c['roots_in']};   Q(0) = {c['Q0']} > 0: {c['Q0'] > 0}")
say(f"  Bernstein coefficients (exact rationals): all positive on {c['pieces']} subintervals of [0, 2]: {c['bern_ok']}")
say(f"  a0 = {float(c['a0']):.10f}  (8/(3 pi) = {EIGHT_3PI:.10f})   C = {float(c['C']):.10f}")
say(f"  at q1 = {q1}: left side {float(c['lhs']):.10f} > right side {float(c['rhs']):.10f}: {c['lhs'] > c['rhs']} "
    f"(square roots and pi replaced by rational bounds in the safe direction)")
lam = lambda q: math.sqrt(q) / (q - 1)
T = lambda q: math.sqrt(2 / math.pi) * math.sqrt(q * (q + 1)) / (q - 1)
a0, C = float(c["a0"]), float(c["C"])
lo, hi = 3.0, float(q1)                            # where this one certificate starts to work (for information only)
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if a0 - C * lam(mid) <= T(mid) else (lo, mid)
say(f"  (this certificate would already work from q = {hi:.0f}; the proof uses q >= {q1}, and 3^8 = 6561 is below that, "
    f"so the qutrit cases k <= 8 are done exhaustively)")
assert c["ok"]
say("certificate verified")
