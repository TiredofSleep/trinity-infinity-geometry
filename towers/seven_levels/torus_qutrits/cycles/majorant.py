"""majorant.py -- an upper bound for every one-line eigenstate of one cycle, at every size q >= q1 = 3^11 (2026-12-29).

For a one-line eigenstate of either face on q qutrit levels, M = (q S - c)/((q - 1) sqrt q) is the mean of |t_n|, over the
q - 1 points n != 0, where t_n = 2 cos(theta_n) lies in [-2, 2].  Here c = 3 on the stretch face and 1 on the turn face.
Theorems 2 and 2' of the face pages give |sum_n U_2j(t_n/2)| <= (2j + 1) sqrt q for every j >= 1.  So a polynomial
    Q(t) = sum_j b_2j U_2j(t/2) >= |t|   on [-2, 2]
gives M <= b0 + C' sqrt(q)/(q - 1), with C' = sum_{j >= 1} (2j + 1)|b_2j|, and therefore
    rho = S / sqrt(q) = c / q^(3/2) + ((q - 1)/q) M  <=  b0 + C' / sqrt(q) + 3 / q^(3/2),
whose right side falls as q grows.  This is the minorant certificate of ../verify_minorant.py turned upside down.
The script finds Q by linear programming at q1, rounds its coefficients to exact rationals, and proves Q(t) - t > 0 on [0, 2]
in exact arithmetic twice: by Bernstein coefficients on a subdivision, and by a Sturm count (sympy).  Q is even, so this gives
Q >= |t| on [-2, 2].  It then checks
    b0 + C' / sqrt(q1) + 3 / q1^(3/2)  <  (27/25) sqrt(2/pi)
with rational bounds for the square roots and for pi.  The right side is what the type 'one cycle + two strange qutrits' has
to stay under (THEOREM_C.md).
Writes majorant_coefficients.txt and majorant_out.txt.
Run from this folder:  python -I -B -X utf8 majorant.py [J]      (J = 24 by default: degree 48; below-normal priority)"""
import math, os, sys, time
from fractions import Fraction
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
sys.path.insert(0, TQ)
from torus_lib import below_normal, PI_LO

PI_HI = Fraction(3141592653589794, 10 ** 15)            # a rational number above pi
Q1 = 3 ** 11
TARGET = "(27/25) sqrt(2/pi)"


def sqrt_lo(r, digits=40):
    """a rational lower bound for sqrt(r), r a nonnegative Fraction"""
    return Fraction(math.isqrt(r.numerator * 10 ** (2 * digits) // r.denominator), 10 ** digits)


def sqrt_hi(r, digits=40):
    return sqrt_lo(r, digits) + Fraction(1, 10 ** digits)


def U_table(t, J):
    U = np.zeros((2 * J + 1, len(t)))
    U[0] = 1.0
    U[1] = t
    for m in range(1, 2 * J):
        U[m + 1] = t * U[m] - U[m - 1]
    return U[0::2]


def lp_majorant(J, q1, delta):
    """minimize b0 + sum_j (2j + 1)|b_2j| / sqrt(q1) subject to Q(t) >= t + delta on a fine grid of [0, 2]"""
    M = 20000
    t = np.concatenate([np.linspace(0, 2, M + 1), 2 * np.cos(np.pi * np.arange(M + 1) / (2 * M)),
                        np.geomspace(1e-9, 2e-2, 2000)])
    t = np.unique(np.clip(t, 0, 2))
    Ut = U_table(t, J)
    w = np.array([2 * j + 1 for j in range(1, J + 1)], float)
    K = 1 / math.sqrt(q1)
    c = np.concatenate([[1.0], K * w, K * w])
    A = np.zeros((len(t), 1 + 2 * J))
    A[:, 0] = Ut[0]; A[:, 1:J + 1] = Ut[1:].T; A[:, J + 1:] = -Ut[1:].T
    res = linprog(c, A_ub=-A, b_ub=-(t + delta), bounds=[(None, None)] + [(0, None)] * (2 * J), method="highs")
    assert res.status == 0, res.message
    x = res.x
    return np.concatenate([[x[0]], x[1:J + 1] - x[J + 1:]]), len(t)


def write_coefficients(path, bF):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"# Q(t) = sum_j b_2j U_2j(t/2), exact rationals num/den, j = 0..{len(bF) - 1}; claim: Q(t) > |t| on [-2, 2]\n")
        for j, f in enumerate(bF):
            fh.write(f"{2 * j} {f.numerator}/{f.denominator}\n")


def read_coefficients(path):
    bF = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        n, fr = line.split()
        assert int(n) == 2 * len(bF)
        bF.append(Fraction(fr))
    return bF


def certify_majorant(bF, q1, sturm=True):
    """exact: R(t) = Q(t) - t > 0 on [0, 2] (Bernstein on a subdivision; Sturm count of roots in [0, 2] plus R(0) > 0),
    and b0 + C' / sqrt(q1) + 3 / q1^(3/2) < (27/25) sqrt(2/pi) with rational bounds"""
    n = 2 * (len(bF) - 1)
    # monomial coefficients of Q: U_m(t/2) = sum_i (-1)^i C(m - i, i) t^(m - 2i)
    coef = [Fraction(0)] * (n + 1)
    for j, f in enumerate(bF):
        m = 2 * j
        for i in range(m // 2 + 1):
            coef[m - 2 * i] += f * (-1) ** i * math.comb(m - i, i)
    coef[1] -= 1                                                    # R(t) = Q(t) - t
    def shift_scale(c, a_, h):                                      # coefficients of R(a_ + h u) in u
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
    roots_in, R0 = None, coef[0]
    if sturm:
        import sympy
        tt = sympy.symbols("t")
        den = 1
        for c in coef:
            den = den * c.denominator // math.gcd(den, c.denominator)
        Pz = sympy.Poly([int(c * den) for c in reversed(coef)], tt, domain="ZZ")
        roots_in = int(Pz.count_roots(0, 2))
    b0 = bF[0]; Cp = sum((2 * j + 1) * abs(bF[j]) for j in range(1, len(bF)))
    u1 = 1 / sqrt_lo(Fraction(q1))                                  # >= 1/sqrt(q1)
    lhs = b0 + Cp * u1 + 3 * u1 ** 3
    rhs = Fraction(27, 25) * sqrt_lo(2 / PI_HI)                     # <= (27/25) sqrt(2/pi)
    ok = bern_ok and (roots_in in (None, 0)) and R0 > 0 and lhs < rhs
    return dict(degree=n, pieces=pieces, depth=depth, bern_ok=bern_ok, roots_in=roots_in, R0=R0, b0=b0, Cp=Cp,
                lhs=lhs, rhs=rhs, ok=ok)


def main():
    below_normal()
    J = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    out = open(os.path.join(HERE, "majorant_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    t0 = time.time()
    delta = 1e-5
    b, npts = lp_majorant(J, Q1, delta)
    say(f"linear program at q1 = 3^11 = {Q1}: J = {J} (degree {2 * J}), {npts} grid points in [0, 2], margin Q(t) >= t + {delta:g}")
    bf0 = b[0] + sum((2 * j + 1) * abs(b[j]) for j in range(1, J + 1)) / math.sqrt(Q1)
    say(f"  floating point: b0 = {b[0]:.8f}, C' = {sum((2 * j + 1) * abs(b[j]) for j in range(1, J + 1)):.6f}, "
        f"b0 + C'/sqrt(q1) = {bf0:.8f}   [{time.time() - t0:.0f} s]")
    bF = [Fraction(round(x * 2 ** 44), 2 ** 44) for x in b]
    path = os.path.join(HERE, "majorant_coefficients.txt")
    write_coefficients(path, bF)
    bF = read_coefficients(path)
    c = certify_majorant(bF, Q1)
    say(f"rounded to multiples of 2^-44 and saved to majorant_coefficients.txt; R(t) = Q(t) - t has degree {c['degree']}")
    say(f"  Bernstein coefficients (exact rationals): all positive on {c['pieces']} subintervals of [0, 2] "
        f"(finest 2^-{c['depth']} of the whole): {c['bern_ok']}")
    say(f"  Sturm (sympy, exact): real roots of R in [0, 2]: {c['roots_in']};   R(0) = {float(c['R0']):.3e} > 0: {c['R0'] > 0}")
    say(f"  b0 = {float(c['b0']):.10f}  (8/(3 pi) = {8 / (3 * math.pi):.10f}),  C' = {float(c['Cp']):.10f}")
    say(f"  at q1 = {Q1}: b0 + C'/sqrt(q1) + 3/q1^(3/2) <= {float(c['lhs']):.10f}  <  {TARGET} >= {float(c['rhs']):.10f}: "
        f"{c['lhs'] < c['rhs']}   (rational bounds in the safe direction)")
    lo, hi = 3.0, float(Q1)
    b0f, Cpf = float(c["b0"]), float(c["Cp"])
    tgt = 27 / 25 * math.sqrt(2 / math.pi)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if b0f + Cpf / math.sqrt(mid) + 3 / mid ** 1.5 >= tgt else (lo, mid)
    say(f"  (this certificate would already work from q = {hi:.0f}; the proof uses q >= 3^11, since the blocks up to 3^10 are "
        f"computed exhaustively in blocks.py)")
    assert c["ok"]
    say(f"certificate verified   [{time.time() - t0:.0f} s]")


if __name__ == "__main__":
    main()
