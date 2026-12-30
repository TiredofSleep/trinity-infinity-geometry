"""ququint_minorant.py -- a lower bound for every one-line eigenstate of one cycle on k >= 9 ququints (2026-12-30).

For a one-line eigenstate of either face on q levels, M = (q S - c)/((q - 1) sqrt q) is the mean of |t_n| over the q - 1
points n != 0, where t_n = 2 cos(theta_n) lies in [-2, 2]; c = 3 on the stretch face and 1 on the turn face.  Theorems 2 and
2' of the face pages give |sum_n U_2j(t_n/2)| <= (2j + 1) sqrt q for every j >= 1, in every characteristic.  The first rung
is known exactly, by Parseval: U_2(t/2) = t^2 - 1, and
    stretch:  sum_{x in F_q} |Phi_chi(x)|^2 = q (q - 2)  and  |Phi_chi(0)| = 1,   so  sum_{x != 0} (t_x^2 - 1) = -1 - 1/q;
    turn:     sum_{n in F_q} |K_lambda(n)|^2 = q^2  and  |K_lambda(0)| = 1,       so  sum_{n != 0} (t_n^2 - 1) =  1 - 1/q
(../hecke/HECKE_RESULT.md, Theorem 2', step 1; check A below tests both on every state of nine small fields).  So a polynomial
    P(t) = sum_j a_2j U_2j(t/2) <= |t|   on [-2, 2]
gives M >= a0 - |a2| (1 + 1/q)/(q - 1) - C2 sqrt(q)/(q - 1), with C2 = sum_{j >= 2} (2j + 1)|a_2j|, and so
    rho = S/sqrt(q) = c/q^(3/2) + ((q - 1)/q) M  >=  L(q) = ((q - 1)/q) a0 - |a2| (1 + 1/q)/q - C2/sqrt(q),
which rises with q.  Using the first rung exactly is what lets the bound start at 5^9 rather than 5^10.

The use (THEOREM_D.md): the type 'a k-cycle beside the one-ququint turn torus' on n = k + 1 ququints.  Its best ququint factor
has rho_1 = S_1/sqrt 5 with S_1 = 2.11335444670113 (prime_blocks_summary.txt, entered with a relative margin of 1e-9).  The
product beats the Haar mean when  L(q) rho_1 > sqrt(2/pi) sqrt(1 + 1/(5q)),  a bound for H(5q)/sqrt(5q) by Wendel's inequality,
and the right side falls as q grows.  So one check at q1 = 5^9 covers every k >= 9.

The script finds P by linear programming at q1, rounds its coefficients to multiples of 2^-44, and proves t - P(t) > 0 on [0, 2]
in exact arithmetic twice: by Bernstein coefficients on a subdivision, and by a Sturm count (sympy).  P is even, so P < |t| on
[-2, 2].  It then checks the inequality at q1 with rational bounds for the square roots and for pi.
Writes ququint_minorant_coefficients.txt and ququint_minorant_out.txt.
Run from this folder:  python -I -B -X utf8 ququint_minorant.py [J]      (J = 48 by default: degree 96; below-normal priority)"""
import math, os, sys, time
from fractions import Fraction
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "cycles"), os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ):
    sys.path.insert(0, _d)
from torus_lib import below_normal, write_minorant, read_minorant, PI_LO
from majorant import sqrt_lo, sqrt_hi, U_table
import blocks, fieldp
import hecke_formula as hf

Q1 = 5 ** 9
EPS = Fraction(1, 10 ** 9)
COEF = os.path.join(HERE, "ququint_minorant_coefficients.txt")


def best_ququint():
    """S of the best one-ququint turn-torus state, from prime_blocks_summary.txt"""
    for line in open(os.path.join(HERE, "prime_blocks_summary.txt"), encoding="utf-8"):
        f = line.split()
        if f[:3] == ["5", "1", "-"]:
            return Fraction(f[6])
    raise RuntimeError("the one-ququint turn torus is missing from prime_blocks_summary.txt")


def lp_minorant(J, q1, delta):
    """maximize a0 - mu |a2| - lam sum_{j >= 2} (2j + 1)|a_2j| subject to P(t) <= t - delta on a fine grid of [0, 2]"""
    M = 20000
    t = np.concatenate([np.linspace(0, 2, M + 1), 2 * np.cos(np.pi * np.arange(M + 1) / (2 * M)),
                        np.geomspace(1e-9, 2e-2, 2000)])
    t = np.unique(np.clip(t, 0, 2))
    Ut = U_table(t, J)
    lam = math.sqrt(q1) / (q1 - 1); mu = (1 + 1 / q1) / (q1 - 1)
    w = np.array([mu] + [lam * (2 * j + 1) for j in range(2, J + 1)])
    c = np.concatenate([[-1.0], w, w])
    A = np.hstack([Ut[:1].T, Ut[1:].T, -Ut[1:].T])
    res = linprog(c, A_ub=A, b_ub=t - delta, bounds=[(None, None)] + [(0, None)] * (2 * J), method="highs")
    assert res.status == 0, res.message
    x = res.x
    return np.concatenate([[x[0]], x[1:J + 1] - x[J + 1:]]), len(t)


def certify(aF, q1, S1, sturm=True):
    """exact: Q(t) = t - P(t) > 0 on [0, 2] (Bernstein on a subdivision; Sturm count of roots in [0, 2] and Q(0) > 0), and
    L(q1) rho_1 > sqrt(2/pi) sqrt(1 + 1/(5 q1)) with rational bounds in the safe direction"""
    n = 2 * (len(aF) - 1)
    coef = [Fraction(0)] * (n + 1)                                     # monomial coefficients of Q(t) = t - P(t)
    for j, f in enumerate(aF):
        m = 2 * j
        for i in range(m // 2 + 1):
            coef[m - 2 * i] -= f * (-1) ** i * math.comb(m - i, i)
    coef[1] += 1
    def shift_scale(c, a_, h):                                         # coefficients of Q(a_ + h u) in u
        d = len(c) - 1; out = list(c)
        for i in range(d):
            for k in range(d - 1, i - 1, -1):
                out[k] += a_ * out[k + 1]
        return [out[i] * h ** i for i in range(d + 1)]
    def bern_min(c):
        d = len(c) - 1
        return min(sum(Fraction(math.comb(i, k), math.comb(d, k)) * c[k] for k in range(i + 1)) for i in range(d + 1))
    stack, pieces, bern_ok, depth = [(Fraction(0), Fraction(2))], 0, True, 0
    while stack:
        lo, hi = stack.pop()
        if bern_min(shift_scale(coef, lo, hi - lo)) > 0:
            pieces += 1
            depth = max(depth, (Fraction(2) / (hi - lo)).numerator.bit_length() - 1)
        elif hi - lo < Fraction(1, 2 ** 40):
            bern_ok = False; break
        else:
            mid = (lo + hi) / 2; stack += [(lo, mid), (mid, hi)]
    roots_in, Q0 = None, coef[0]
    if sturm:
        import sympy
        tt = sympy.symbols("t")
        den = 1
        for c in coef:
            den = den * c.denominator // math.gcd(den, c.denominator)
        Pz = sympy.Poly([int(c * den) for c in reversed(coef)], tt, domain="ZZ")
        roots_in = int(Pz.count_roots(0, 2))
    a0, A2 = aF[0], abs(aF[1])
    C2 = sum((2 * j + 1) * abs(aF[j]) for j in range(2, len(aF)))
    q = Fraction(q1)
    L = (q - 1) / q * a0 - A2 * (1 + 1 / q) / q - C2 / sqrt_lo(q)       # a lower bound for rho at every q >= q1
    rho1 = S1 * (1 - EPS) / sqrt_hi(Fraction(5))
    lhs = L * rho1
    rhs = sqrt_hi(2 / PI_LO * (1 + 1 / (5 * q)))                         # >= sqrt(2/pi) sqrt(1 + 1/(5 q1))
    ok = bern_ok and roots_in in (None, 0) and Q0 > 0 and a0 > 0 and L > 0 and lhs > rhs
    return dict(degree=n, pieces=pieces, depth=depth, bern_ok=bern_ok, roots_in=roots_in, Q0=Q0, a0=a0, A2=A2, C2=C2, L=L,
                rho1=rho1, lhs=lhs, rhs=rhs, ok=ok)


def rung1_check(say):
    """check A: the first rung, exactly as above, on every state of nine small fields (floating point)"""
    worst = 0.0; count = 0
    for p, k in ((5, 1), (5, 2), (5, 3), (5, 4), (7, 1), (7, 2), (11, 1), (11, 2), (13, 2)):
        q = p ** k; N = q - 1
        F = fieldp.Field(p, k)
        D = np.full(q, -1, np.int64); w = np.arange(q); ok = (w != 0) & (w != F.one)
        D[ok] = (F.lg[F.one_minus[ok]] - F.lg[ok]) % N
        R = np.exp(2j * np.pi * np.arange(N) / N)
        ss = np.arange(1, N)                                             # every nontrivial character
        ph = np.zeros((len(ss), q), complex)
        ph[:, ok] = R[(ss[:, None] * D[ok][None, :]) % N]
        G = np.abs(scipy.fft.fftn(ph.reshape((len(ss),) + (p,) * k), axes=tuple(range(1, k + 1))).reshape(len(ss), q))
        r1 = (G[:, 1:] ** 2 / q - 1).sum(axis=1)
        e_st = float(np.abs(r1 - (-1 - 1 / q)).max())
        FF = hf.FastField(p, k); tau, S0, d, kofr = hf.torus(FF)
        Ka = hf.circle_abs(FF, kofr, np.arange(1, q + 1))                # every nontrivial character of the circle
        r1t = (Ka[:, 1:] ** 2 / q - 1).sum(axis=1)
        e_tu = float(np.abs(r1t - (1 - 1 / q)).max())
        worst = max(worst, e_st, e_tu); count += len(ss) + q
        say(f"  q = {q:5d} = {p}^{k}: {len(ss)} oscillator states, rung 1 = -1 - 1/q to {e_st:.1e};"
            f"  {q} Hecke states, rung 1 = 1 - 1/q to {e_tu:.1e}")
    return worst, count


def main():
    below_normal()
    J = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    out = open(os.path.join(HERE, "ququint_minorant_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    t0 = time.time()
    say("A) the first rung, exactly (Parseval), on every one-line state of both faces:")
    worst, count = rung1_check(say)
    say(f"  {count} states, largest error {worst:.1e}: {worst < 1e-8}")
    assert worst < 1e-8
    S1 = best_ququint()
    delta = 2e-5
    a, npts = lp_minorant(J, Q1, delta)
    say(f"\nB) linear program at q1 = 5^9 = {Q1}: J = {J} (degree {2 * J}), {npts} grid points in [0, 2], margin P(t) <= t - {delta:g}")
    lam = math.sqrt(Q1) / (Q1 - 1)
    Lf = (Q1 - 1) / Q1 * a[0] - abs(a[1]) * (1 + 1 / Q1) / Q1 - sum((2 * j + 1) * abs(a[j]) for j in range(2, J + 1)) / math.sqrt(Q1)
    say(f"  floating point: a0 = {a[0]:.8f}, |a2| = {abs(a[1]):.6f}, C2 = {sum((2 * j + 1) * abs(a[j]) for j in range(2, J + 1)):.6f},"
        f" L(q1) = {Lf:.8f}   [{time.time() - t0:.0f} s]")
    aF = [Fraction(round(x * 2 ** 44), 2 ** 44) for x in a]
    write_minorant(COEF, aF)
    aF = read_minorant(COEF)
    c = certify(aF, Q1, S1)
    say(f"  rounded to multiples of 2^-44 and saved to ququint_minorant_coefficients.txt; Q(t) = t - P(t) has degree {c['degree']}")
    say(f"  Bernstein coefficients (exact rationals): all positive on {c['pieces']} subintervals of [0, 2] "
        f"(finest 2^-{c['depth']} of the whole): {c['bern_ok']}")
    say(f"  Sturm (sympy, exact): real roots of Q in [0, 2]: {c['roots_in']};   Q(0) = {float(c['Q0']):.3e} > 0: {c['Q0'] > 0}")
    say(f"  a0 = {float(c['a0']):.10f}  (8/(3 pi) = {8 / (3 * math.pi):.10f}),  |a2| = {float(c['A2']):.10f},  C2 = {float(c['C2']):.10f}")
    say(f"\nC) at q1 = 5^9: every one-line state of a cycle on k >= 9 ququints has rho >= L(q1) = {float(c['L']):.10f};")
    say(f"  times rho_1 >= {float(c['rho1']):.10f} (the best ququint state, S_1 = {float(S1):.14f}) this is >= {float(c['lhs']):.10f}")
    say(f"  > sqrt(2/pi) sqrt(1 + 1/(5 q1)) <= {float(c['rhs']):.10f}: {c['lhs'] > c['rhs']}   (rational bounds in the safe direction)")
    lo, hi = 5.0 ** 8, float(Q1)
    a0f, A2f, C2f, r1f = float(c["a0"]), float(c["A2"]), float(c["C2"]), float(c["rho1"])
    for _ in range(200):
        mid = (lo + hi) / 2
        Lm = (mid - 1) / mid * a0f - A2f * (1 + 1 / mid) / mid - C2f / math.sqrt(mid)
        lo, hi = (mid, hi) if Lm * r1f <= math.sqrt(2 / math.pi) * math.sqrt(1 + 1 / (5 * mid)) else (lo, mid)
    say(f"  (this certificate would already work from q = {hi:.0f}; the proof uses q >= 5^9, since the blocks up to 5^8 are "
        f"computed exhaustively in prime_blocks.py)")
    assert c["ok"]
    say(f"certificate verified   [{time.time() - t0:.0f} s]")


if __name__ == "__main__":
    main()
