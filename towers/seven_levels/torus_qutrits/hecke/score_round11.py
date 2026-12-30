"""score_round11.py -- round 11's logged oscillator states, scored against the Haar mean (2026-12-28).

Round 11 (../../oscillator_states.py, 2026-11-13) logged, at each of the 77 primes from 5 to 401 and for each torus,
the smallest S/sqrt p over the torus's one-line eigenstates.  This script compares that smallest S with the Haar mean
E S = 2 Gamma(p/2 + 1) / (sqrt(pi) Gamma(p/2 + 1/2)).  The split rows are a check: they must agree with the threshold
survey (../threshold/survey_10999_out.txt), which computed the same states anew.  The logged values carry 6 decimals,
so a ratio is good to about 1e-6.

Run:  python -I -B -X utf8 score_round11.py   (seconds; writes score_round11_out.txt)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from torus_lib import below_normal, haar_mean

below_normal()
LOG = os.path.join(HERE, "..", "..", "oscillator_states_run.log")
SURVEY = os.path.join(HERE, "..", "threshold", "survey_10999_out.txt")

rows = {}
for line in open(LOG, encoding="utf-8"):
    f = line.split()
    if len(f) >= 10 and f[0] == "TORUS" and f[1].isdigit():
        p, kind, count, minS = int(f[1]), f[2], int(f[3]), float(f[8])
        rows[(p, kind)] = (count, minS)
survey = {}
for line in open(SURVEY, encoding="utf-8"):
    f = line.split()
    if len(f) >= 8 and f[0].isdigit() and f[1].isdigit():
        survey[int(f[0])] = float(f[5])

out = []
def say(s=""):
    print(s); out.append(s)

primes = sorted({p for p, _ in rows})
say("round 11's logged states, scored against the Haar mean: ratio = (smallest S) / (Haar mean of S)")
say(f"{len(primes)} primes, {primes[0]} to {primes[-1]}")
say("    p   turn: states  min ratio   stretch: states  min ratio   survey (stretch)   agree")
worst_gap, lose_turn, lose_stretch = 0.0, [], []
for p in primes:
    H = haar_mean(p)
    nt, mt = rows[(p, "nonsplit")]; ns, ms = rows[(p, "split")]
    rt, rs = mt * math.sqrt(p) / H, ms * math.sqrt(p) / H
    sv = survey[p]
    gap = abs(rs - sv); worst_gap = max(worst_gap, gap)
    assert nt == p and ns == p - 2, (p, nt, ns)
    assert gap < 1e-5, (p, rs, sv)
    if rt < 1: lose_turn.append(p)
    if rs < 1: lose_stretch.append(p)
    say(f"{p:5d}   {nt:11d}  {rt:9.6f}   {ns:15d}  {rs:9.6f}   {sv:16.6f}   {'yes' if gap < 1e-5 else 'NO'}")
say()
say(f"check: the stretch rows agree with the survey at every prime, largest difference {worst_gap:.1e}")
say(f"turn (Hecke states), primes with a losing state:    {lose_turn}")
say(f"stretch (split states), primes with a losing state: {lose_stretch}")
say(f"last losing prime: turn {max(lose_turn) if lose_turn else None}, stretch {max(lose_stretch) if lose_stretch else None}")
open(os.path.join(HERE, "score_round11_out.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
