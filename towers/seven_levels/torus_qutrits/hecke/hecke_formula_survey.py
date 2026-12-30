"""Where does every Hecke state start beating random?  For every odd prime power q = p^k <= QMAX and every Hecke state
(every nontrivial character lambda of the non-split torus T, of order q + 1):
    S = (1 + sum_{n != 0} |K_lambda(n)|)/q        (HECKE_RESULT.md, Theorem 1'; the code is hecke_formula.py)
against the Haar mean D!!/(D - 1)!! at D = q.  One character per orbit of s -> -s and s -> p s (complex conjugation and
Frobenius leave S unchanged: HECKE_RESULT.md, and hecke_proof_out.txt section B checks it); the orbits are weighted.
At every size |K(0)| = 1 is checked.  Below 1000 the results must match the eigenvector surveys (hecke_survey_out.txt,
hecke_primes_out.txt): the number of losing states and the smallest S / Haar mean, to 6 decimals.
Fields are given as explicit (p, k) from sympy's primes; q is never factored.
Usage:  python -I -B -X utf8 hecke_formula_survey.py QMAX OUTNAME      (writes OUTNAME next to this file; below-normal priority)"""
import math, os, sys, time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import hecke_formula as hf
from torus_lib import below_normal, haar_mean, EIGHT_3PI

below_normal()
QMAX = int(sys.argv[1]); OUT = os.path.join(HERE, sys.argv[2])
out = open(OUT, "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n"); out.flush()

eig = {}                                                      # q -> (losing states, min S/Haar) from the eigenvector runs
for name in ("hecke_survey_out.txt", "hecke_primes_out.txt"):
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        f = line.split()
        if len(f) >= 12 and f[0].isdigit() and f[11] in ("ok", "FAIL"):
            eig[int(f[0])] = (int(f[5]), float(f[6]))

sizes = []
for p in sympy.primerange(3, QMAX + 1):
    k = 1
    while p ** k <= QMAX:
        sizes.append((p ** k, int(p), k)); k += 1
sizes.sort()
say(f"every odd prime power q <= {QMAX}: {len(sizes)} sizes; every Hecke state (every nontrivial character of T, |T| = q + 1)")
say(f"{'q':>6} {'p':>5} {'k':>2} {'states':>6} {'losers':>6}  {'min S/Haar':>10}  {'min M':>8}  {'bar T_q':>8}"
    f"  {'(8/3pi - min M) sqrt q':>22}  {'tau':>5}  eig")
T0 = time.time(); losers_all = []; near = []; agree = disagree = 0; mismatches = []
for q, p, k in sizes:
    FF = hf.FastField(p, k)
    tau, S0, d, kofr = hf.torus(FF)
    N = q + 1
    seen = np.zeros(N, bool); reps, wts = [], []
    for s in range(1, N):
        if not seen[s]:
            orb, t = set(), s
            while t not in orb:
                orb.add(t); orb.add((-t) % N); t = p * t % N
            for t in orb:
                seen[t] = True
            reps.append(s); wts.append(len(orb))
    reps = np.array(reps, np.int64); wts = np.array(wts, np.int64)
    assert wts.sum() == q
    S, K0 = hf.s_values(FF, kofr, reps)
    assert np.abs(K0 - 1).max() < 1e-7                         # |K(0)| = 1
    hm = haar_mean(q); ratio = S / hm
    M = (q * S - 1) / ((q - 1) * math.sqrt(q)); T = (q * hm - 1) / ((q - 1) * math.sqrt(q))
    lose = ratio <= 1
    near += [(q, int(s)) for s, r in zip(reps, ratio) if abs(r - 1) < 1e-9]
    nl = int(wts[lose].sum())
    for s, wt, r in zip(reps[lose], wts[lose], ratio[lose]):
        losers_all.append((q, p, k, int(s), int(wt), N // math.gcd(int(s), N), float(r)))
    tag = ""
    if q in eig:
        e_nl, e_min = eig[q]
        same = (e_nl == nl) and abs(e_min - ratio.min()) < 2e-6
        agree += same; disagree += (not same); tag = "agrees" if same else "DISAGREES"
        if not same:
            mismatches.append((q, nl, e_nl, float(ratio.min()), e_min))
    say(f"{q:6d} {p:5d} {k:2d} {q:6d} {nl:6d}  {ratio.min():10.6f}  {M.min():8.5f}  {T:8.5f}  "
        f"{(EIGHT_3PI - M.min()) * math.sqrt(q):22.3f}  {tau:5d}  {tag}   [{time.time() - T0:.0f} s]")
say()
say("every losing Hecke state (one per orbit; 'orbit' = how many states it stands for; 'order' = the order of lambda):")
for q, p, k, s, wt, o, r in losers_all:
    say(f"  q = {q:5d} = {p}^{k}:  s = {s:5d}  orbit {wt:3d}  order {o:5d}   S / Haar mean = {r:.6f}")
last = max((x[0] for x in losers_all), default=None)
lsizes = sorted({x[0] for x in losers_all})
say(f"\nsizes with a losing Hecke state: {lsizes}")
say(f"the largest size with a losing state: q = {last};  near-ties (|ratio - 1| < 1e-9): {near if near else 'none'}")
say(f"against the eigenvector surveys below 1000: {agree} sizes agree, {disagree} disagree {mismatches if mismatches else ''}")
assert disagree == 0
