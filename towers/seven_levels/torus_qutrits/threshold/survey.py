"""Where does every oscillator state start beating random?  For every odd prime power q = p^k <= QMAX and every nontrivial
character chi of F_q:  sum|W| = (3 + sum_{x != 0} |Phi_chi(x)|)/q  (../TORUS_RESULT.md, Theorem 1), against the Haar mean
D!!/(D - 1)!! at D = q.  Over all x != 0 the values |Phi_chi(x)| are the k-dimensional DFT of f(w) = chi(1 - w) conj chi(w)
at the nonzero frequencies, because Tr(xw) is a nondegenerate pairing.  One character per orbit of s -> -s and s -> p s
(complex conjugation and Frobenius leave sum|W| unchanged); the orbits are weighted.
Usage:  python -I -B -X utf8 survey.py QMAX OUTNAME      (writes OUTNAME next to this file; below-normal priority)"""
import math, os, sys, time
import numpy as np
import scipy.fft
import sympy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import fieldp
from torus_lib import below_normal, haar_mean, EIGHT_3PI

below_normal()
QMAX = int(sys.argv[1]); OUT = os.path.join(HERE, sys.argv[2])
out = open(OUT, "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n"); out.flush()

sizes = []
for p in sympy.primerange(3, QMAX + 1):
    k = 1
    while p ** k <= QMAX:
        sizes.append((p ** k, int(p), k)); k += 1
sizes.sort()
say(f"every odd prime power q <= {QMAX}: {len(sizes)} sizes; every nontrivial character chi of F_q")
say(f"{'q':>6} {'p':>5} {'k':>2} {'chars':>6} {'losers':>6}  {'min S/Haar':>10}  {'min M':>8}  {'bar T_q':>8}  {'(8/3pi - min M) sqrt q':>22}")
T0 = time.time(); losers_all = []; near = []
for q, p, k in sizes:
    F = fieldp.Field(p, k); N = q - 1
    D = np.full(q, -1, np.int64); w = np.arange(q); ok = (w != 0) & (w != F.one)
    D[ok] = (F.lg[F.one_minus[ok]] - F.lg[ok]) % N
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
    assert wts.sum() == q - 2
    R = np.exp(2j * np.pi * np.arange(N) / N); Dok = D[ok]
    B = max(1, min(512, (1 << 22) // q)); S = np.zeros(len(reps))
    for i in range(0, len(reps), B):
        ss = reps[i:i + B]
        ph = np.zeros((len(ss), q), complex)
        ph[:, ok] = R[(ss[:, None] * Dok[None, :]) % N]
        G = np.abs(scipy.fft.fftn(ph.reshape((len(ss),) + (p,) * k), axes=tuple(range(1, k + 1)), workers=3).reshape(len(ss), q))
        assert np.abs(G[:, 0] - 1).max() < 1e-7                 # |Phi(0)| = 1
        S[i:i + B] = G[:, 1:].sum(axis=1)
    sw = (3 + S) / q; hm = haar_mean(q); ratio = sw / hm
    M = S / ((q - 1) * math.sqrt(q)); T = (q * hm - 3) / ((q - 1) * math.sqrt(q))
    lose = ratio <= 1
    near += [(q, int(s)) for s, r in zip(reps, ratio) if abs(r - 1) < 1e-9]
    nl = int(wts[lose].sum())
    for s, wt in zip(reps[lose], wts[lose]):
        losers_all.append((q, p, k, int(s), int(wt), N // math.gcd(int(s), N), float(ratio[reps == s][0])))
    say(f"{q:6d} {p:5d} {k:2d} {q - 2:6d} {nl:6d}  {ratio.min():10.6f}  {M.min():8.5f}  {T:8.5f}  {(EIGHT_3PI - M.min()) * math.sqrt(q):22.3f}"
        f"   [{time.time() - T0:.0f} s]")
say()
say("every losing character (one per orbit; 'orbit' = how many characters it stands for; 'order' = the character's order):")
for q, p, k, s, wt, o, r in losers_all:
    say(f"  q = {q:5d} = {p}^{k}:  s = {s:5d}  orbit {wt:3d}  order {o:5d}   sum|W| / Haar mean = {r:.6f}")
last = max((x[0] for x in losers_all), default=None)
say(f"\nthe largest size with a losing state: q = {last};  near-ties (|ratio - 1| < 1e-9): {near if near else 'none'}")
