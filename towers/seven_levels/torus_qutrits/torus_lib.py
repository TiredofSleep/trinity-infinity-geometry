"""Shared pieces for the torus-state checks (torus_proof.py, verify_minorant.py, char3_dimension.py).
The states: psi_chi = (q - 1)^(-1/2) sum_{x != 0} chi(x) |x> on k qutrits read as F_q, q = 3^k, chi(z^i) = e^{2 pi i s i/(q-1)}."""
import ctypes, math
from fractions import Fraction
import numpy as np

PI_LO = Fraction(3141592653589793, 10 ** 15)          # a rational number below pi
EIGHT_3PI = 8 / (3 * math.pi)


def below_normal():
    try:
        k32 = ctypes.WinDLL("kernel32")
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k32.SetPriorityClass.restype = ctypes.c_int
        return bool(k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000))
    except Exception:
        return False


def haar_mean(q):
    """E sum|W| over Haar-random pure states in odd dimension D = q:  2 Gamma(D/2 + 1) / (sqrt(pi) Gamma(D/2 + 1/2))"""
    import mpmath
    mpmath.mp.dps = 40
    D = mpmath.mpf(q)
    return float(2 * mpmath.gamma(D / 2 + 1) / (mpmath.sqrt(mpmath.pi) * mpmath.gamma(D / 2 + mpmath.mpf(1) / 2)))


def share(sw, q):
    return (sw - 1) / (math.sqrt(q) - 1)


def beats_wendel(A, q):
    """exact: A/q > sqrt(2(q+1)/pi), which is above the Haar mean by Wendel's inequality.  A an integer."""
    return A * A * PI_LO > 2 * (q + 1) * q * q


def state(F, s):
    psi = np.zeros(F.q, complex)
    psi[F.ex] = np.exp(2j * np.pi * (s * np.arange(F.q - 1) % (F.q - 1)) / (F.q - 1)) / math.sqrt(F.q - 1)
    return psi


def fibre_sums(psi, k, xs):
    """F[x] = sum_m |W(x, m)|, W(x, m) = q^-1 sum_y psi(x+y) conj psi(x-y) w^(-<m, y>)  (any nondegenerate pairing
    gives the same sum over m)"""
    q = 3 ** k; P = psi.reshape((3,) * k); Pn = P[np.ix_(*[[0, 2, 1]] * k)]; ax = tuple(range(k))
    out, im = {}, 0.0
    for xf in xs:
        x = np.unravel_index(xf, (3,) * k)
        v = np.roll(P, tuple(-int(t) for t in x), ax) * np.conj(np.roll(Pn, tuple(int(t) for t in x), ax))
        W = np.fft.fftn(v) / q
        im = max(im, float(np.abs(W.imag).max())); out[xf] = float(np.abs(W.real).sum())
    return out, im


def index_gap(F):
    """D[w] = e(1 - w) - e(w) mod (q - 1) for w != 0, 1 (else -1), e(x) the exponent with z^e(x) = x, so that
    chi(1 - w) conj chi(w) = e^{2 pi i s D[w]/(q-1)}"""
    q = F.q; D = np.full(q, -1, np.int64); w = np.arange(q)
    ok = (w != 0) & (w != F.one)
    D[ok] = (F.lg[F.one_minus[ok]] - F.lg[ok]) % (q - 1)
    return D


def phi_abs(F, D, ss):
    """|Phi_s(x)| for a batch of characters s and all x, Phi_s(x) = sum_w chi_s(1-w) conj chi_s(w) w^Tr(xw), in a relabelled
    order of x (Tr(xw) is a nondegenerate pairing, so over all x the values are the coordinate FFT's).  Column 0 is x = 0."""
    q, k = F.q, F.k; ok = D >= 0
    ph = np.zeros((len(ss), q), complex)
    ph[:, ok] = np.exp(2j * np.pi * ((np.asarray(ss, np.int64)[:, None] * D[ok][None, :]) % (q - 1)) / (q - 1))
    G = np.fft.fftn(ph.reshape((len(ss),) + (3,) * k), axes=tuple(range(1, k + 1))).reshape(len(ss), q)
    return np.abs(G)


def kloosterman(F):
    """K(1, z^n) = sum_{x != 0} w^Tr(x + z^n/x) for n = 0 .. q-2, as exact integers: three 0/1 sequences (the trace of z^i)
    convolved cyclically, rounded, and checked (pair counts, N1 = N2, the totals)"""
    q = F.q; N = q - 1; t = F.tr[F.ex]
    e = [(t == r).astype(np.float64) for r in range(3)]
    E = [np.fft.rfft(v) for v in e]
    C, worst = {}, 0.0
    for r in range(3):
        for s in range(r, 3):
            v = np.fft.irfft(E[r] * E[s], n=N); vr = np.rint(v)
            worst = max(worst, float(np.abs(v - vr).max()))
            C[r, s] = vr.astype(np.int64)
            assert int(C[r, s].sum()) == int(e[r].sum()) * int(e[s].sum())
    N0 = C[0, 0] + 2 * C[1, 2]; N1 = C[2, 2] + 2 * C[0, 1]; N2 = C[1, 1] + 2 * C[0, 2]
    assert (N1 == N2).all() and (N0 + N1 + N2 == N).all()
    return N0 - N1, worst


# ------------------------------------------------------------------ the minorant certificate (exact arithmetic only)
def write_minorant(path, aF):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"# P(t) = sum_j a_2j U_2j(t/2), exact rationals num/den, j = 0..{len(aF) - 1}; claim: P(t) < |t| on [-2, 2]\n")
        for j, f in enumerate(aF):
            fh.write(f"{2 * j} {f.numerator}/{f.denominator}\n")


def read_minorant(path):
    aF = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        n, fr = line.split()
        assert int(n) == 2 * len(aF)
        aF.append(Fraction(fr))
    return aF


def isqrt_hi(n_num, n_den, digits=30):
    """a rational upper bound for sqrt(n_num / n_den)"""
    return Fraction(math.isqrt(n_num * 10 ** (2 * digits) // n_den) + 1, 10 ** digits)


def certify_minorant(aF, q1):
    """Exact checks: (1) Q(t) = t - P(t) has no real root in [0, 2] (Sturm, sympy) and Q(0) > 0, so P < t there and, P being
    even, P < |t| on [-2, 2]; (2) the same by Bernstein coefficients on a subdivision of [0, 2]; (3) the size inequality at q1:
    a0 - C sqrt(q1)/(q1 - 1) > sqrt(2/pi) sqrt(q1(q1 + 1))/(q1 - 1), C = sum_{j >= 1} (2j + 1)|a_2j|, with rational bounds."""
    import sympy
    tt = sympy.symbols("t")
    def U_poly(n):                                     # U_n(t/2) = sum_m (-1)^m C(n-m, m) t^(n-2m), integer coefficients
        return sum((-1) ** m * math.comb(n - m, m) * tt ** (n - 2 * m) for m in range(n // 2 + 1))
    Pexpr = sum(sympy.Rational(f.numerator, f.denominator) * U_poly(2 * j) for j, f in enumerate(aF))
    Q = sympy.Poly(sympy.expand(tt - Pexpr), tt, domain="QQ")
    roots_in = int(Q.count_roots(0, 2)); Q0 = Fraction(int(Q.eval(0).p), int(Q.eval(0).q))
    coef = [Fraction(int(c.p), int(c.q)) for c in reversed(Q.all_coeffs())]
    def shift_scale(c, a_, h):                         # coefficients of Q(a_ + h u) in u
        n = len(c) - 1; out = list(c)
        for i in range(n):
            for j in range(n - 1, i - 1, -1):
                out[j] += a_ * out[j + 1]
        return [out[i] * h ** i for i in range(n + 1)]
    def bern_min(c):
        n = len(c) - 1
        return min(sum(Fraction(math.comb(i, j), math.comb(n, j)) * c[j] for j in range(i + 1)) for i in range(n + 1))
    stack, pieces, bern_ok = [(Fraction(0), Fraction(2))], 0, True
    while stack:
        lo, hi = stack.pop()
        if bern_min(shift_scale(coef, lo, hi - lo)) > 0:
            pieces += 1
        elif hi - lo < Fraction(1, 2 ** 30):
            bern_ok = False; break
        else:
            mid = (lo + hi) / 2; stack += [(lo, mid), (mid, hi)]
    a0 = aF[0]; C = sum((2 * j + 1) * abs(aF[j]) for j in range(1, len(aF)))
    sq_hi = isqrt_hi(q1, 1); r_hi = isqrt_hi(q1 * (q1 + 1), 1)
    c_hi = isqrt_hi(2 * PI_LO.denominator, PI_LO.numerator)      # sqrt(2/pi) < sqrt(2/PI_LO) <= c_hi
    lhs = a0 - C * sq_hi / (q1 - 1); rhs = c_hi * r_hi / (q1 - 1)
    return dict(degree=Q.degree(), roots_in=roots_in, Q0=Q0, pieces=pieces, bern_ok=bern_ok, a0=a0, C=C, lhs=lhs, rhs=rhs,
                ok=(roots_in == 0 and Q0 > 0 and bern_ok and lhs > rhs))
