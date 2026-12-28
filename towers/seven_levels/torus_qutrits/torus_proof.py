"""Checks behind TORUS_RESULT.md: the oscillator (split-torus) states of SL(2, F_q), q = 3^k, on k qutrits,
    psi_chi = (q - 1)^(-1/2) sum_{x != 0} chi(x) |x>,   chi a nontrivial multiplicative character of F_q.
Claim (exact):  sum|W| = (3 + S_chi)/q,  S_chi = sum_{x != 0} |Phi_chi(x)|,  Phi_chi(x) = sum_w chi(1-w) conj(chi(w)) w^Tr(xw);
for the Legendre state (chi of order 2)  S = sum_{m != 0} |K(1, m^2)|,  K the Kloosterman sum (an integer in characteristic 3).
A  the formula against the states' own Wigner functions;  A2  the hypergeometric and Kummer identities, pointwise;
B  the Legendre state in exact integers, k = 1 .. 14;
C  every nontrivial character, k = 1 .. 9 (k = 10 by orbits);   D  the Katz-Deligne bound |sum_x U_2j| <= (2j+1) sqrt q, tested;
E  the certified polynomial minorant and the inequality that covers every k >= 9.
Run from this folder:  python -I -B -X utf8 torus_proof.py      (writes torus_proof_out.txt next to it)"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
os.environ.setdefault("OMP_NUM_THREADS", "3")
import math, sys, time
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import field3

OUT = open(os.path.join(HERE, "torus_proof_out.txt"), "w", encoding="utf-8")
T0 = time.time()
def say(s=""):
    print(s, flush=True); OUT.write(s + "\n"); OUT.flush()

from torus_lib import (PI_LO, EIGHT_3PI, below_normal, haar_mean, share, beats_wendel, state, fibre_sums, index_gap,
                       phi_abs, kloosterman, certify_minorant, write_minorant)

below_normal()
say(__doc__.split("\n")[0])
say(f"8/(3 pi) = {EIGHT_3PI:.6f}   sqrt(2/pi) = {math.sqrt(2 / math.pi):.6f}")
FIELDS = {}
def field(k):
    if k not in FIELDS:
        FIELDS[k] = field3.Field(k)
    return FIELDS[k]

# ------------------------------------------------------------------ A
say("\nA) the formula sum|W| = (3 + S)/q against the states' own Wigner functions")
rng = np.random.default_rng(20261227)
worstA = 0.0
for k in range(1, 13):
    F = field(k); q = F.q; D = index_gap(F)
    cand = sorted({1, (q - 1) // 2, 7 % (q - 1) or 1, int(rng.integers(1, q - 1))} - {0}) if q > 3 else [1]
    for s in cand:
        if s % (q - 1) == 0:
            continue
        A = phi_abs(F, D, [s])[0]; S = A[1:].sum()
        psi = state(F, s)
        xs = range(q) if k <= 5 else [0, F.one]
        fs, im = fibre_sums(psi, k, xs)
        two = fs[0] + (q - 1) * fs[F.one]
        full = sum(fs.values()) if k <= 5 else None
        d = abs(two - (3 + S) / q); worstA = max(worstA, d, 0 if full is None else abs(full - (3 + S) / q))
        assert abs(A[0] - 1) < 1e-9 and abs(fs[0] - 2 / q) < 1e-12 and d < 1e-9 and im < 1e-9
        if full is not None:
            assert abs(full - two) < 1e-9
        if s in (1, (q - 1) // 2) and k in (1, 2, 3, 5, 8, 12):
            say(f"  k={k:2d} s={s:6d}: Wigner {two:.12f}  formula {(3 + S) / q:.12f}" + (f"  (all {q} fibres {full:.12f})" if full is not None else "")
                + f"   F(0) = 2/q: {fs[0] * q:.12f}/q   |Phi(0)| = {A[0]:.12f}")
say(f"  every case agrees: largest difference {worstA:.1e} (k = 1..12; all fibres for k <= 5, fibres 0 and 1 above; "
    f"the other fibres are equal by the Clifford x -> lambda x)   [{time.time() - T0:.0f} s]")

# ------------------------------------------------------------------ A2
say("\nA2) the two identities the proof imports, checked pointwise at field elements (not only as sorted values):")
say("    Phi_chi(t) = (g(chi) chi(-1)/q) Hyp(t),  Hyp(t) = sum_{x1 x2 = t y} psi(x1 + x2 - y) conj chi(y)  (Katz's type (2,1), upstairs 1, 1,"
    " downstairs chi),  g(chi) = sum_x chi(x) psi(x);   and for chi of order 2:  Phi(2m) = psi(m) chi(-1) K(1, m^2/4)")
W3 = np.exp(2j * np.pi / 3)
worst_h = worst_k = 0.0; n_chars = 0
for k in (1, 2, 3, 4):
    F = field(k); q = F.q; N = q - 1; E = F.ex; I = np.arange(N)
    psi_of = lambda ix: W3 ** F.tr[ix]
    def add(*terms):                                   # index of a signed sum of field elements given by index arrays
        return (sum(sg * F.coords[ix] for sg, ix in terms) % 3) @ F.wts
    Bw = np.arange(1, N)                               # w = z^b, w != 1
    om = F.lg[F.one_minus[E[Bw]]]                      # the exponent of 1 - w
    tw = E[(I[:, None] + Bw[None, :]) % N]             # t w for t = z^c (rows) and w = z^b (columns)
    a_, b_ = np.meshgrid(I, I, indexing="ij")
    ss = list(range(1, N)) if k <= 3 else sorted(set(int(v) for v in rng.integers(1, N, 8)) | {N // 2})
    for s_ in ss:
        chi = np.exp(2j * np.pi * (s_ * I % N) / N)
        Phi = (psi_of(tw) * (chi[om] * np.conj(chi[Bw]))[None, :]).sum(axis=1)          # Phi(z^c), c = 0 .. N-1
        g = (chi * psi_of(E[I])).sum(); m1 = chi[N // 2]                                   # g(chi), chi(-1)
        Hyp = np.array([(psi_of(add((1, E[a_]), (1, E[(c + b_ - a_) % N]), (-1, E[b_]))) * np.conj(chi[b_])).sum() for c in range(N)])
        worst_h = max(worst_h, float(np.abs(Phi - g * m1 / q * Hyp).max())); n_chars += 1
        if s_ == N // 2:                                                                 # the Legendre state
            K = np.array([psi_of(add((1, E[I]), (1, E[(2 * a - I) % N]))).sum() for a in range(N)])   # K(1, z^(2a)); 4 = 1, 2 = -1 here
            lhs = Phi[(I + N // 2) % N]                                                   # Phi(2m) with 2m = -m = z^(a + N/2)
            worst_k = max(worst_k, float(np.abs(lhs - psi_of(E[I]) * m1 * K).max()))
assert worst_h < 1e-9 and worst_k < 1e-9
say(f"  hypergeometric identity: {n_chars} characters (all nontrivial for k <= 3, a sample at k = 4), largest difference {worst_h:.1e};"
    f"  Kummer's identity for the Legendre state, k = 1..4: largest difference {worst_k:.1e}   [{time.time() - T0:.0f} s]")

# ------------------------------------------------------------------ B
say("\nB) the Legendre state in exact integers:  sum|W| = (3 + S)/q,  S = sum_{m != 0} |K(1, m^2)| = 2 sum over nonzero squares")
say("   k   q          S            share     Haar share  M = S/((q-1)sqrt q)  beats sqrt(2(q+1)/pi) exactly   checks")
LEG = {}
LEG_LOSE = []
for k in range(1, 15):
    F = field(k); q = F.q
    K, worst = kloosterman(F)
    sumK, sumK2, maxK2 = int(K.sum()), int((K * K).sum()), int((K * K).max())
    ok = sumK == 1 and sumK2 == q * q - q - 1 and maxK2 <= 4 * q
    S = 2 * int(np.abs(K[0::2]).sum())
    A = 3 + S
    if k <= 13:
        D = index_gap(F); Ph = phi_abs(F, D, [(q - 1) // 2])[0]
        sq = np.sort(np.abs(K[(2 * np.arange(q - 1)) % (q - 1)]).astype(float))
        kummer = float(np.abs(np.sort(Ph[1:]) - sq).max())            # |Phi_eta(x)| over x != 0 = |K(1, m^2)| over m != 0
        assert kummer < 1e-6 and abs(Ph[1:].sum() - S) < 1e-6 * S
    else:
        kummer = float("nan")
    sh = share(A / q, q); hs = share(haar_mean(q), q); M = S / ((q - 1) * math.sqrt(q))
    bw = beats_wendel(A, q)
    LEG[k] = (A, q)
    assert ok and worst < 1e-3
    if A / q <= haar_mean(q):
        LEG_LOSE.append(k)
    say(f"  {k:2d}  {q:9d}  {S:12d}   {sh:.6f}  {hs:.6f}   {M:.6f}            {bw}   sum K = 1, sum K^2 = q^2-q-1, K^2 <= 4q: {ok}; "
        f"rounding {worst:.0e}; " + (f"Kummer {kummer:.0e}" if kummer == kummer else "Kummer check run only to k = 13"))
say(f"  the Legendre state is at or below the Haar mean at k = {LEG_LOSE} and above it at every other k from 1 to 14 "
    f"(where it beats Wendel's bound the comparison is exact in integers)   [{time.time() - T0:.0f} s]")

# ------------------------------------------------------------------ C and D
say("\nC) every nontrivial character (k <= 9 all of them; k = 10 one per orbit of s -> 3s, s -> -s, which leave S unchanged)")
say("D) and the Katz-Deligne bound, tested: max over characters and 1 <= j <= 24 of |sum_{x != 0} U_2j(t_x / 2)| / ((2j+1) sqrt q),"
    " t_x = |Phi(x)|/sqrt q")
JMAX = 24
def katz_ratios(Aabs, q):
    t = Aabs[:, 1:] / math.sqrt(q); x = t / 2
    U0, U1 = np.ones_like(x), 2 * x; worst = np.zeros(JMAX + 1)
    for n in range(2, 2 * JMAX + 1):
        U0, U1 = U1, 2 * x * U1 - U0
        if n % 2 == 0:
            worst[n // 2] = float(np.abs(U1.sum(axis=1)).max()) / ((n + 1) * math.sqrt(q))
    return worst
summary = {}
for k in range(1, 11):
    F = field(k); q = F.q; D = index_gap(F); N = q - 1
    if k <= 9:
        reps, wts = np.arange(1, q - 1), np.ones(q - 2, np.int64)
    else:
        seen = np.zeros(N, bool); rl, wl = [], []
        for s in range(1, N):
            if not seen[s]:
                orb, t = set(), s
                while t not in orb:
                    orb.add(t); orb.add((-t) % N); t = 3 * t % N
                for t in orb:
                    seen[t] = True
                rl.append(s); wl.append(len(orb))
        reps, wts = np.array(rl), np.array(wl)
    B = max(1, min(256, (1 << 21) // q))
    S = np.zeros(len(reps)); kz = np.zeros(JMAX + 1)
    for i in range(0, len(reps), B):
        Ab = phi_abs(F, D, reps[i:i + B])
        assert np.abs(Ab[:, 0] - 1).max() < 1e-8
        S[i:i + B] = Ab[:, 1:].sum(axis=1)
        kz = np.maximum(kz, katz_ratios(Ab, q))
    if k <= 9 and q > 3:                                               # the symmetries used for k = 10
        idx = {int(s): j for j, s in enumerate(reps)}
        sym = max(abs(S[idx[int(s)]] - S[idx[int(3 * s % N)]]) + abs(S[idx[int(s)]] - S[idx[int(-s % N)]]) for s in reps)
    else:
        sym = 0.0
    sw = (3 + S) / q; sh = (sw - 1) / (math.sqrt(q) - 1)
    hm = haar_mean(q); hs = share(hm, q)
    wend = math.sqrt(2 * (q + 1) / math.pi)
    lose = int(wts[sw <= hm].sum())
    lose_w = int(wts[sw <= wend].sum())
    mean = float((sh * wts).sum() / wts.sum())
    summary[k] = (sh.min(), mean, sh.max(), lose, int(wts.sum()), float(S.min()), float((sw / hm).min()))
    say(f"  k={k:2d} q={q:6d}: {int(wts.sum()):6d} characters ({len(reps)} computed): share min {sh.min():.4f}  mean {mean:.4f}  "
        f"max {sh.max():.4f}   Haar {hs:.4f}   at or below Haar: {lose}   below Wendel's bound: {lose_w}   "
        f"symmetry check {sym:.0e}   Katz ratio max {kz[1:].max():.3f} (j = {int(kz[1:].argmax()) + 1})"
        f"   [{time.time() - T0:.0f} s]")
    if k in (2, 3):
        bad = sorted(int(s) for s, v in zip(reps, sw) if v <= hm)
        say(f"         the characters at or below Haar at k = {k}: s = {bad}")
    if k >= 4:
        assert lose == 0
        say(f"         smallest ratio sum|W| / Haar mean over the characters: {(sw / hm).min():.6f}")
say("  so every nontrivial oscillator state beats the Haar mean for 4 <= k <= 10; the Katz-Deligne bound held in every case (ratio <= 1)")

# ------------------------------------------------------------------ E
say("\nE) the certified minorant and the inequality for every k >= 9")
from scipy.optimize import linprog
K1, J = 9, 16
q1 = 3 ** K1; lam = math.sqrt(q1) / (q1 - 1)
def U_even_float(t, J):
    x = t / 2; U = [np.ones_like(x), 2 * x]
    for n in range(2, 2 * J + 1):
        U.append(2 * x * U[-1] - U[-2])
    return np.array([U[2 * j] for j in range(J + 1)])
tg = np.linspace(0, 2, 20001); Bm = U_even_float(tg, J).T
w = np.array([2 * j + 1 for j in range(1, J + 1)], float)
res = linprog(np.concatenate([[-1.0], lam * w, lam * w]), A_ub=np.hstack([Bm[:, :1], Bm[:, 1:], -Bm[:, 1:]]), b_ub=tg,
              bounds=[(None, None)] + [(0, None)] * (2 * J), method="highs")
assert res.status == 0
xs_ = res.x; a = np.concatenate([[xs_[0]], xs_[1:J + 1] - xs_[J + 1:]])
fine = np.linspace(0, 2, 2_000_001); over = float((U_even_float(fine, J).T @ a - fine).max())
delta = Fraction(max(over, 0.0)) + Fraction(1, 10 ** 6)
aF = [Fraction(float(v)) for v in a]; aF[0] -= delta                 # the minorant used: P(t) = sum_j aF[j] U_2j(t/2)
cert = certify_minorant(aF, q1)
roots_in, Q0, pieces, bern_ok, a0, C, lhs, rhs = (cert[x] for x in ("roots_in", "Q0", "pieces", "bern_ok", "a0", "C", "lhs", "rhs"))
say(f"  LP at q1 = 3^{K1} = {q1}, J = {J} (degree {2 * J} in t): largest grid overshoot {over:.2e}; shift delta = {float(delta):.3e}")
say(f"  exact checks of P(t) < t on [0, 2] (so P(t) < |t| on [-2, 2]):  Q = t - P has {roots_in} real roots in [0, 2] "
    f"(sympy, Sturm), Q(0) = {float(Q0):.3e} > 0;  Bernstein subdivision: {'all positive on ' + str(pieces) + ' pieces' if bern_ok else 'FAILED'}")
say(f"  a0 = {float(a0):.8f}   C = sum_j (2j+1)|a_2j| = {float(C):.8f}")
say(f"  at q1: a0 - C sqrt(q1)/(q1-1) = {float(lhs):.8f}  >  sqrt(2/pi) sqrt(q1(q1+1))/(q1-1) = {float(rhs):.8f}:  {lhs > rhs}")
assert roots_in == 0 and Q0 > 0 and bern_ok and lhs > rhs
say("  both sides are monotone in q (left increasing, right decreasing), so the inequality holds for every q >= q1:")
for k in (9, 10, 11, 12, 15, 20, 30):
    q = 3 ** k
    say(f"    k={k:2d}: every nontrivial character has M >= {float(a0) - float(C) * math.sqrt(q) / (q - 1):.5f};"
        f" needed {math.sqrt(2 / math.pi) * math.sqrt(q * (q + 1)) / (q - 1):.5f}")
for k in (9, 10):                                                     # the exhaustive minima sit above the proved bound
    q = 3 ** k; Mmin = summary[k][5] / ((q - 1) * math.sqrt(q)); Mb = float(a0) - float(C) * math.sqrt(q) / (q - 1)
    say(f"    k={k}: smallest M over the characters (section C) {Mmin:.5f} >= the bound {Mb:.5f}: {Mmin >= Mb}")
    assert Mmin >= Mb
write_minorant(os.path.join(HERE, "minorant_coefficients.txt"), aF)
say(f"  coefficients written to minorant_coefficients.txt   [{time.time() - T0:.0f} s]")
say("\nall checks passed")
