"""The certificate for the turn face (HECKE_RESULT.md, Theorem 4').

For a Hecke state, M = (q S - 1)/((q - 1) sqrt q) is the mean of |2 cos theta_n| over n != 0, and Theorem 2' bounds every
rung by (2j + 1) sqrt q, exactly as for the stretch face.  So the stretch face's minorant gives the same lower bound
    M >= a0 - C sqrt(q)/(q - 1),     C = sum_{j >= 1} (2j + 1)|a_2j|.
The state beats the Haar mean when M > T'_q = (q E S - 1)/((q - 1) sqrt q), and by Wendel's inequality
E S < sqrt(2 (q + 1)/pi), so T'_q < sqrt(2/pi) sqrt(q (q + 1))/(q - 1): the very quantity the stretch face's certificate
beats (../threshold/certify_lower.py).  The turn's bar is a little higher than the stretch's (1 in place of 3), but both
sit below that quantity, so one exact certificate covers both faces.  Here it is re-run, in exact arithmetic, at q1 = 10800.
Run from this folder:  python -I -B -X utf8 certify_turn.py      (writes certify_turn_out.txt)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from torus_lib import below_normal, read_minorant, certify_minorant, haar_mean
below_normal()
out = open(os.path.join(HERE, "certify_turn_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

aF = read_minorant(os.path.join(os.path.dirname(HERE), "minorant_coefficients.txt"))
q1 = 10800
c = certify_minorant(aF, q1)
say(f"the saved minorant (degree {c['degree']}): a0 = {float(c['a0']):.8f}, C = {float(c['C']):.8f}")
say(f"P < |t| on [-2, 2]: Sturm finds {c['roots_in']} roots of t - P(t) in [0, 2], t - P(0) > 0: {c['Q0'] > 0}, "
    f"Bernstein positive on {c['pieces']} pieces: {c['bern_ok']}")
say(f"at q1 = {q1}:  a0 - C sqrt(q1)/(q1 - 1) = {float(c['lhs']):.8f}  >  sqrt(2/pi) sqrt(q1 (q1 + 1))/(q1 - 1) = "
    f"{float(c['rhs']):.8f}:  {c['lhs'] > c['rhs']}   (exact rationals)")
say()
say("the bars it has to beat (floating point, for reading only):")
for q in (10800, 10801, 19683, 59049):
    hm = haar_mean(q)
    t_turn = (q * hm - 1) / ((q - 1) * math.sqrt(q)); t_str = (q * hm - 3) / ((q - 1) * math.sqrt(q))
    w = math.sqrt(2 / math.pi) * math.sqrt(q * (q + 1)) / (q - 1)
    say(f"  q = {q:6d}:  turn T'_q = {t_turn:.8f},  stretch T_q = {t_str:.8f},  Wendel's bound {w:.8f}")
say()
assert c["ok"]
say(f"certified: every Hecke state beats the Haar mean at every odd prime power q >= {q1}.  The left side grows with q and "
    "the right side falls, so the one check at q1 covers every larger q; the survey covers every q below it.")
