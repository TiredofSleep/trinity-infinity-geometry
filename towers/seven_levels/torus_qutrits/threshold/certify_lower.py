"""The certificate of ../TORUS_RESULT.md (Theorem 4) was checked at q1 = 3^9 = 19683.  Its polynomial part, P(t) < |t| on
[-2, 2], does not depend on q1, and the size inequality
    a0 - C sqrt(q1)/(q1 - 1)  >  sqrt(2/pi) sqrt(q1 (q1 + 1))/(q1 - 1)
holds for every q >= q1 once it holds at q1 (left side increasing, right side decreasing).  Here: the same saved
coefficients, checked in exact arithmetic at smaller q1, so that the exhaustive survey only has to reach q1.
Run from this folder:  python -I -B -X utf8 certify_lower.py      (writes certify_lower_out.txt)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from torus_lib import below_normal, read_minorant, certify_minorant

below_normal()
out = open(os.path.join(HERE, "certify_lower_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

aF = read_minorant(os.path.join(os.path.dirname(HERE), "minorant_coefficients.txt"))
best = None
for q1 in (10700, 10800, 10900, 11000):
    c = certify_minorant(aF, q1)
    say(f"q1 = {q1}:  P < |t| on [-2, 2] (Sturm: {c['roots_in']} roots, Q(0) > 0: {c['Q0'] > 0}, Bernstein on {c['pieces']} pieces: "
        f"{c['bern_ok']});  {float(c['lhs']):.8f} > {float(c['rhs']):.8f}: {c['lhs'] > c['rhs']}   ->  {'certified' if c['ok'] else 'not certified'}")
    if c["ok"] and best is None:
        best = q1
say(f"\nthe smallest q1 tried that the certificate covers: {best}.  So every odd prime power q >= {best} is covered, and the survey"
    f" must check every odd prime power below it.")
assert best is not None
