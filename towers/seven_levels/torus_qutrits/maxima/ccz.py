"""ccz.py -- the qudit CCZ state and the cubic-phase states: Wigner zeros and mana (2026-12-31)

CCZ.md.  For a cubic polynomial f on F_p^n with cubic part f3, the cubic-phase state psi_f = p^(-n/2) sum_x omega^f(x) |x>
has W(x, m) = p^(-2n) Phi(2 grad f(x) + m) with Phi(b) = sum_z omega^(2 f3(z) + b.z), each value p^n times (round 13's
identity, README section 14).  For the CCZ state (f = x1 x2 x3 on three qudits), Phi(b) = p Kl(b1, -b2 b3 / 2) when
b3 != 0, and p (p[b1 = 0] + p[b2 = 0] - 1) when b3 = 0, so
    S = p^(-2) [(p - 1)^2 sum_(t != 0) |K(t)| + 6 (p - 1)^2 + 2p - 1],   K(t) = sum_(z != 0) omega^(z + t/z).
Every Kloosterman sum is = -1 modulo a prime above p, so W never vanishes.  Theorem K: S > sqrt(p^3 / 2) at every odd prime,
so by criticality by symmetry and Lemma 2 of LOCAL_MAXIMA.md the CCZ state is a strict local maximum of mana at every odd p,
and so are the twisted CCZ state and the field norm state.  Theorem H: a three-qudit cubic-phase state has no Wigner zeros
when the Hasse invariant H(f3) is nonzero mod p.

Part A  round 13's formula, re-checked on random cubic polynomials of 2 and 3 qudits at p = 3, 5, 7 against direct Wigner.
Part B  the CCZ state at p = 3, 5, 7, 11: the Kloosterman form against the direct Wigner function, zeros, and S.
Part C  the CCZ state's sign operator at p = 3, 5, 7, 11: its whole spectrum.
Part D  every prime: the exact moments of Kloosterman sums (to PM), an even degree-6 minorant of |x| on [-2, 2] certified in
        exact arithmetic, the threshold p0 above which it proves S > sqrt(p^3 / 2), and S itself at every prime 3 <= p < PD.
Part E  two qudits: every type of binary cubic form, in each cube class, at every prime 3 <= p <= 23: zeros, S, rho and,
        for the zero-free ones, the whole spectrum of the sign operator.
Part F  three qudits: cubic parts z3 g(z1, z2) + h(z1, z2) with random h (g nondegenerate: a node, no zeros by the congruence;
        g = z1^2: a cusp, zeros), the twisted CCZ state z3 (z1^2 - eps z2^2), the Fermat cubic, and every Weierstrass cubic
        at p = 5, 7, 11, 13 (zeros against a_p), at 19 with an exact zero test (Phi(b) = 0 iff #{F = c} is constant), and
        the supersingular ones at 31 and 37; at 13, the spectrum of every zero-free state that Lemma 2 cannot decide.
Part G  Theorem H: #{z : 2 f3(z) + b.z = c} = H(f3) mod p on random ternary cubics, no zeros when H(f3) != 0, the Hasse
        values of the named forms, and the field norm state of NORM_STATE.md at p = 3, 5, 7, 11 (zeros, S, spectrum).
Run from this folder:  python -I -B -X utf8 ccz.py   (writes ccz_out.txt; below-normal priority, 4 workers)
"""
import itertools, math, os, sys, time
from fractions import Fraction
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import multiprocessing as mp
import numpy as np
import sympy
from sympy import primerange
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from torus_lib import below_normal

PA = (3, 5, 7)
PB = (3, 5, 7, 11)
PM = 400
PD = 2 * 10 ** 5
NEAR = (99000, 101000)
PE = tuple(primerange(3, 24))
WORKERS = 4
R2 = Fraction(7071068, 10 ** 7)            # a rational upper bound for 1/sqrt(2)


# ------------------------------------------------------------------------------------------------- common
def grid(p, n):
    """all points of F_p^n, (p^n, n), in C order"""
    return np.array(list(itertools.product(range(p), repeat=n)), dtype=np.int64).reshape(p ** n, n)


def index(P, p):
    """C-order index of the points P[..., :]"""
    w = p ** np.arange(P.shape[-1] - 1, -1, -1, dtype=np.int64)
    return (P % p) @ w


def root(k, p):
    return np.exp(2j * np.pi * (np.asarray(k, np.int64) % p) / p)


def wigner(psi, p, n):
    """W[x, m] = p^(-n) sum_z conj psi(x - z) psi(x + z) omega^(m.z), as in one_qudit.py, for n qudits"""
    X = grid(p, n); D = p ** n
    F = np.conj(psi[index(X[:, None, :] - X[None, :, :], p)]) * psi[index(X[:, None, :] + X[None, :, :], p)]
    return np.fft.ifftn(F.reshape((D,) + (p,) * n), axes=tuple(range(1, n + 1))).reshape(D, D)


def sign_operator(W, p, n):
    """M = (1/D) sum_u sign(W(u)) A_u:  M[a, b] = ifft_m(s(x, m))[(b - a)/2] with x = (a + b)/2"""
    D = p ** n; h = (p + 1) // 2; X = grid(p, n)
    s = np.sign(W.real)
    Sh = np.fft.ifftn(s.reshape((D,) + (p,) * n), axes=tuple(range(1, n + 1))).reshape(D, D)
    return Sh[index((X[:, None, :] + X[None, :, :]) * h, p), index((X[None, :, :] - X[:, None, :]) * h, p)]


def spectrum(psi, W, p, n):
    """the sign operator's top two eigenvalues, the top eigenvector's overlap with psi, and <psi|M|psi>"""
    M = sign_operator(W, p, n)
    herm = float(np.abs(M - M.conj().T).max())
    lam, V = np.linalg.eigh((M + M.conj().T) / 2)
    return dict(top=float(lam[-1]), second=float(lam[-2]), overlap=float(abs(np.vdot(V[:, -1], psi)) ** 2),
                expect=float(np.vdot(psi, M @ psi).real), herm=herm)


def modpow(a, e, p):
    a = np.asarray(a, np.int64) % p; r = np.ones_like(a)
    while e:
        if e & 1:
            r = r * a % p
        a = a * a % p; e >>= 1
    return r


def kloosterman_all(p):
    """K(t) = sum_(z != 0) omega^(z + t/z), t = 0..p-1, by one FFT (y = 1/z); K(0) = -1; and the largest imaginary part"""
    g = np.zeros(p, complex)
    g[1:] = root(modpow(np.arange(1, p), p - 2, p), p)
    K = p * np.fft.ifft(g)
    return K.real, float(np.abs(K.imag).max())


def eta_coeffs(spec, N):
    """q-expansion coefficients 0..N of the product of eta(d tau)^r (as exact_moments.py builds them)"""
    shift = sum(d * r for d, r in spec)
    poly = [0] * (N + 1); poly[0] = 1
    for d, r in spec:
        for n in range(1, N // d + 1):
            step = d * n
            for _ in range(r):
                for k in range(N, step - 1, -1):
                    poly[k] -= poly[k - step]
    s = shift // 24
    return [0] * s + poly[:N + 1 - s]


# ------------------------------------------------------------------------------------------------- polynomials
def poly_eval(f, X, p):
    v = np.zeros(len(X), dtype=np.int64)
    for e, c in f.items():
        t = np.full(len(X), c % p, dtype=np.int64)
        for i, k in enumerate(e):
            for _ in range(k):
                t = t * X[:, i] % p
        v = (v + t) % p
    return v


def poly_grad(f, n):
    g = [dict() for _ in range(n)]
    for e, c in f.items():
        for i in range(n):
            if e[i]:
                e2 = list(e); e2[i] -= 1; e2 = tuple(e2)
                g[i][e2] = g[i].get(e2, 0) + c * e[i]
    return g


def cubic_part(f):
    return {e: c for e, c in f.items() if sum(e) == 3}


def state(f, p, n):
    return root(poly_eval(f, grid(p, n), p), p) / math.sqrt(p ** n)


def K_of(f, p, n):
    """Phi(b) = sum_z omega^(2 f3(z) + b.z) at every b, in C order, by one FFT (the array is called K below)"""
    X = grid(p, n); D = p ** n
    return D * np.fft.ifftn(root(2 * poly_eval(cubic_part(f), X, p), p).reshape((p,) * n)).reshape(D)


def wigner_formula(f, p, n):
    """W[x, m] = p^(-2n) Phi(2 grad f(x) + m), Phi(b) = sum_z omega^(2 f3(z) + b.z); returns W and Phi"""
    X = grid(p, n)
    K = K_of(f, p, n)
    G = np.stack([poly_eval(gi, X, p) for gi in poly_grad(f, n)], axis=1)
    return K[index(2 * G[:, None, :] + X[None, :, :], p)] / p ** (2 * n), K


# ------------------------------------------------------------------------------------------------- Part A
def partA(say):
    say("Part A. The formula W(x, m) = p^(-2n) Phi(2 grad f(x) + m), for random cubic polynomials f (all monomials of degree")
    say("  <= 3, random coefficients, nonzero cubic part), against the direct Wigner function")
    ok = True
    for n in (2, 3):
        for p in PA:
            rng = np.random.default_rng(1000 * n + p)
            mons = [e for e in itertools.product(range(4), repeat=n) if sum(e) <= 3]
            worst = 0.0; cnt = 0
            for trial in range(6):
                while True:
                    f = {e: int(rng.integers(p)) for e in mons}
                    if any(c % p for c in cubic_part(f).values()):
                        break
                W = wigner(state(f, p, n), p, n)
                Wf, K = wigner_formula(f, p, n)
                worst = max(worst, float(np.abs(W - Wf).max()) * p ** n); cnt += 1
            good = worst < 1e-10
            ok &= good
            say(f"  {n} qudits, p = {p}: {cnt} polynomials, worst |W - W_formula| D = {worst:.1e}  {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part B and C
def ccz_closed(p):
    """the Kloosterman form of the CCZ state's Wigner function, W[x, m] with b = 2 grad f(x) + m"""
    z = np.arange(1, p, dtype=np.int64); inv = modpow(z, p - 2, p)
    a = np.arange(p, dtype=np.int64)
    Kl = root(a[:, None, None] * z[None, None, :] + a[None, :, None] * inv[None, None, :], p).sum(axis=2)   # Kl[a, c]
    X = grid(p, 3)
    K = np.empty(p ** 3, complex)
    b1, b2, b3 = X[:, 0], X[:, 1], X[:, 2]
    hv = (p + 1) // 2
    nz = b3 != 0
    K[nz] = p * Kl[b1[nz], (-b2[nz] * b3[nz] * hv) % p]
    K[~nz] = p * (p * (b1[~nz] == 0) + p * (b2[~nz] == 0) - 1)
    f = {(1, 1, 1): 1}
    G = np.stack([poly_eval(gi, X, p) for gi in poly_grad(f, 3)], axis=1)
    return K[index(2 * G[:, None, :] + X[None, :, :], p)] / p ** 6, K


def ccz_S(p, Ksum):
    return ((p - 1) ** 2 * Ksum + 6 * (p - 1) ** 2 + 2 * p - 1) / p ** 2


def partBC(say):
    say("Part B. The CCZ state, f = x1 x2 x3 on three qudits: the Kloosterman form against the direct Wigner function")
    ok = True; specs = {}
    for p in PB:
        t0 = time.time()
        f = {(1, 1, 1): 1}; psi = state(f, p, 3); D = p ** 3
        W = wigner(psi, p, 3)
        Wc, K = ccz_closed(p)
        err = float(np.abs(W - Wc).max()) * D
        imag = float(np.abs(W.imag).max()) * D
        Kt, _ = kloosterman_all(p)
        S = float(np.abs(W.real).sum()); Sf = ccz_S(p, float(np.abs(Kt[1:]).sum()))
        minK = float(np.abs(K).min()) / p
        zeros = int((np.abs(W) * D * D < 1e-6).sum())
        rho = S / D ** 0.5
        good = err < 1e-10 and zeros == 0 and abs(S - Sf) < 1e-9 and abs(float(W.real.sum()) - 1) < 1e-9
        ok &= good
        say(f"  p = {p:2d}: D = {D}; worst |W - W_Kloosterman| D = {err:.1e} (imaginary parts {imag:.1e}); zeros {zeros}; "
            f"smallest |Phi(b)|/p = {minK:.4f}; S = {S:.6f}, formula {Sf:.6f}; rho = {rho:.6f}  [{time.time() - t0:.0f} s]  "
            f"{'ok' if good else 'FAIL'}")
        specs[p] = (psi, W, S)
    say("")
    say("Part C. The CCZ state's sign operator M = (1/D) sum_u sign(W(u)) A_u: its whole spectrum")
    say("  'top' and 'second' are its two largest eigenvalues, 'overlap' |<top eigenvector|psi>|^2, 'bound' Lemma 2's sqrt(D - S^2)")
    for p in PB:
        t0 = time.time()
        psi, W, S = specs[p]; D = p ** 3
        r = spectrum(psi, W, p, 3)
        bound = math.sqrt(D - S * S)
        strict = abs(r["top"] - S) < 1e-9 and r["overlap"] > 1 - 1e-9 and r["second"] < S - 1e-6
        good = strict and r["herm"] < 1e-9 and abs(r["expect"] - S) < 1e-9 and r["second"] <= bound + 1e-9
        ok &= good
        say(f"  p = {p:2d}: S = {S:.6f}, <psi|M|psi> = {r['expect']:.6f}; top {r['top']:.6f}, second {r['second']:.6f}, "
            f"bound {bound:.6f}; overlap {r['overlap']:.12f}; 2S^2 > D: {2 * S * S > D}; strict local maximum: {strict}  "
            f"[{time.time() - t0:.0f} s]  {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part D
def minorant():
    """the even degree-6 polynomial q <= |x| on [-2, 2] with the largest semicircle mean, rounded to rationals, lowered by
    1e-7, and certified: x - q(x) has no root in [0, 2] and is positive at 0 (exact Sturm count)"""
    x = np.linspace(0, 2, 20001)
    A = np.stack([np.ones_like(x), x ** 2, x ** 4, x ** 6], axis=1)
    r = linprog(-np.array([1.0, 1.0, 2.0, 5.0]), A_ub=A, b_ub=x, bounds=[(None, None)] * 4, method="highs")
    co = [Fraction(float(c)).limit_denominator(10 ** 12) for c in r.x]
    co[0] -= Fraction(1, 10 ** 7)
    X = sympy.Symbol("x")
    P = sympy.Poly(X - (co[0] + co[1] * X ** 2 + co[2] * X ** 4 + co[3] * X ** 6), X, domain="QQ")
    nroots = int(P.count_roots(0, 2))
    pos0 = bool(P.eval(0) > 0)
    mean = co[0] + co[1] + 2 * co[2] + 5 * co[3]                    # semicircle moments 1, 1, 2, 5
    return co, nroots, pos0, mean, -r.fun


def threshold(co):
    """the largest real root s* of P(s); for p > s*^2 the minorant proves S > sqrt(p^3/2)"""
    s = sympy.Symbol("s", positive=True)
    al, be, ga, de = (sympy.Rational(c.numerator, c.denominator) for c in co)
    p = s ** 2
    L = (al * (p - 1) + be * (p ** 2 - p - 1) / p + ga * (2 * p ** 3 - 3 * p ** 2 - 3 * p - 1) / p ** 2
         + de * (5 * p ** 4 - 10 * p ** 3 - 9 * p ** 2 - 5 * p - 1) / p ** 3 - 2 * abs(de) * s)
    r2 = sympy.Rational(R2.numerator, R2.denominator)
    Pexpr = sympy.expand(p ** 3 * ((p - 1) ** 2 * s * L + 6 * (p - 1) ** 2 + 2 * p - 1 - r2 * s ** 7))
    Pp = sympy.Poly(Pexpr, s, domain="QQ")
    roots = [float(v) for v in Pp.real_roots()] if Pp.degree() > 0 else []
    smax = max([v for v in roots if v > 0], default=0.0)
    return smax, bool(Pp.LC() > 0), Pp.degree()


def _init():
    below_normal()


def twisted_S(p, Ksum):
    return ((p * p - 1) * (1 + Ksum) + p * p) / p ** 2


def norm_S(p, Ksum):
    """the norm state of the field with p^3 elements (NORM_STATE.md, Theorem 2 and its corollary)"""
    return ((p + 1) + (p * p + p + 1) * Ksum) / p ** 2


def ccz_prime(p):
    K, imag = kloosterman_all(p)
    weil = float(np.abs(K[1:]).max()) / (2 * math.sqrt(p))
    Ksum = float(np.abs(K[1:]).sum())
    return (p, ccz_S(p, Ksum) / p ** 1.5, weil, imag, Ksum - (2 * p - 3), twisted_S(p, Ksum) / p ** 1.5,
            norm_S(p, Ksum) / p ** 1.5)


def partD(say, pool):
    say("Part D. The CCZ state at every prime")
    ok = True
    b6 = eta_coeffs([(1, 2), (2, 2), (3, 2), (6, 2)], PM)
    bad = []; n = 0
    for p in primerange(3, PM):
        K, _ = kloosterman_all(p)
        Kt = K[1:]
        V = [int(round(float((Kt ** k).sum()))) for k in (1, 2, 4, 6)]
        want = [1, p * p - p - 1, 2 * p ** 3 - 3 * p * p - 3 * p - 1, 5 * p ** 4 - 10 * p ** 3 - (b6[p] + 9) * p * p - 5 * p - 1]
        n += 1
        if V != want:
            bad.append(p)
    ok &= not bad
    say(f"  the moments: sum_t K(t) = 1, sum K^2 = p^2 - p - 1, sum K^4 = 2p^3 - 3p^2 - 3p - 1 and sum K^6 = 5p^4 - 10p^3 - "
        f"(b(p) + 9)p^2 - 5p - 1, b(p) from (eta(t) eta(2t) eta(3t) eta(6t))^2: {n - len(bad)} of the {n} primes 3 <= p < {PM}"
        + (f"; off at {bad}" if bad else ""))
    co, nroots, pos0, mean, lpval = minorant()
    cert = nroots == 0 and pos0 and mean > R2
    ok &= cert
    say(f"  the minorant q(x) = a + b x^2 + c x^4 + d x^6 <= |x| on [-2, 2]: a = {float(co[0]):.9f}, b = {float(co[1]):.9f}, "
        f"c = {float(co[2]):.9f}, d = {float(co[3]):.9f} (rationals, lowered by 1e-7); x - q(x) has {nroots} roots in [0, 2] "
        f"and is positive at 0: {pos0}; its semicircle mean {float(mean):.6f} (the linear program's {lpval:.6f}) > 1/sqrt2: "
        f"{mean > R2}")
    smax, lcpos, deg = threshold(co)
    p0 = int(sympy.nextprime(int(smax ** 2)))
    ok &= lcpos and p0 < PD
    say(f"  the threshold: with |b(p)| <= 2 p^(3/2) (Deligne, p >= 5), sum_t |K(t)| >= sqrt(p) sum_t q(K(t)/sqrt p) gives "
        f"S > sqrt(p^3/2) wherever P(sqrt p) > 0; P has degree {deg}, positive leading coefficient: {lcpos}, largest real "
        f"root {smax:.4f}; so the minorant proves it for every prime p >= {p0}")
    t0 = time.time()
    primes = list(primerange(3, PD))
    res = pool.map(ccz_prime, primes, chunksize=64)
    rho = np.array([r[1] for r in res]); P = np.array(primes)
    weil = max(r[2] for r in res); imag = max(r[3] for r in res)
    i = int(np.argmin(rho))
    allpass = bool((rho > 1 / math.sqrt(2)).all())
    ok &= allpass and weil <= 1 + 1e-9
    say(f"  direct, at all {len(primes)} primes 3 <= p < {PD}: rho > 1/sqrt2 at every one: {allpass}; smallest rho "
        f"{rho[i]:.6f} (p = {P[i]}); largest |K(t)|/(2 sqrt p) {weil:.6f} (Weil: <= 1); imaginary parts {imag:.1e}  "
        f"[{time.time() - t0:.0f} s]")
    bands = [(3, 100), (100, 1000), (1000, 10 ** 4), (10 ** 4, 10 ** 5), (10 ** 5, PD)]
    say("    " + ";  ".join(f"[{lo}, {hi}): {int(((P >= lo) & (P < hi)).sum())} primes, rho {rho[(P >= lo) & (P < hi)].min():.6f} "
                           f"to {rho[(P >= lo) & (P < hi)].max():.6f}" for lo, hi in bands))
    sel = (P >= NEAR[0]) & (P <= NEAR[1])
    st = 8 / (3 * math.pi)
    dev = float(np.abs(rho[sel] - st).max())
    say(f"    primes {NEAR[0]} to {NEAR[1]}: rho {rho[sel].min():.6f} to {rho[sel].max():.6f}; largest distance from "
        f"8/(3 pi) = {st:.6f}: {dev:.6f}")
    say(f"  so S > sqrt(p^3/2) at every odd prime (direct below {p0}, the minorant from {p0} on): {ok}")
    gap = np.array([r[4] for r in res]); rtw = np.array([r[5] for r in res]); rno = np.array([r[6] for r in res])
    j = int(np.argmin(gap))
    u17 = (17 ** 2 - 17 - 1) / (2 * math.sqrt(17)) - (2 * 17 - 3)
    order = bool((rno >= rtw - 1e-12).all() and (rtw >= rho - 1e-12).all())
    tw_ok = (bool((gap >= -1e-9).all()) and u17 > 0 and bool((rtw > 1 / math.sqrt(2)).all())
             and bool((rno > 1 / math.sqrt(2)).all()) and order)
    ok &= tw_ok
    say(f"  the twisted CCZ and field norm states (Parts F and G): sum_t |K(t)| - (2p - 3) >= 0 at every prime 3 <= p < {PD}: "
        f"{bool((gap >= -1e-9).all())} (smallest {gap[j]:.6f}, at p = {P[j]}); for p >= 17 it follows from sum |K| >= "
        f"sum K^2 / max|K| >= (p^2 - p - 1)/(2 sqrt p), which exceeds 2p - 3 at 17 by {u17:.3f} and grows faster from there")
    say(f"    rho, twisted CCZ {rtw.min():.6f} to {rtw.max():.6f}; field norm state {rno.min():.6f} to {rno.max():.6f}; "
        f"norm >= twisted >= CCZ at every prime: {order}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part E
def binary_forms(p):
    """(type, f) for each type of binary cubic form: triple, double, three, one and no rational root"""
    eps = next(c for c in range(2, p) if pow(c, (p - 1) // 2, p) == p - 1)
    a, b = next((a, b) for a in range(p) for b in range(1, p)
                if all((t ** 3 + a * t + b) % p for t in range(p)))
    return [("triple root x^3", {(3, 0): 1}),
            ("double root x^2 y", {(2, 1): 1}),
            ("three roots xy(x + y)", {(2, 1): 1, (1, 2): 1}),
            (f"one root x(x^2 - {eps} y^2)", {(3, 0): 1, (1, 2): -eps}),
            (f"no root x^3 + {a} x y^2 + {b} y^3", {(3, 0): 1, (1, 2): a, (0, 3): b})]


def nroots(f, p):
    pts = [(t, 1) for t in range(p)] + [(1, 0)]
    return sum(1 for v in pts if poly_eval(f, np.array([v], dtype=np.int64), p)[0] == 0)


def partE(say):
    say("Part E. Two qudits: every type of binary cubic form f, in each cube class c f, at every prime 3 <= p <= 23")
    say("  'zeros' counts the points b of F_p^2 with Phi(b) = 0 (each is p^2 Wigner zeros); for the zero-free states, the whole")
    say("  spectrum of the sign operator decides: strict local maximum when S is its simple top eigenvalue with eigenvector psi")
    ok = True; summary = {}; strict_all = True; flags = 0; pred_double = True; pred_one = True
    for p in PE:
        classes = [1]
        if p % 3 == 1:
            g = next(c for c in range(2, p) if pow(c, (p - 1) // 3, p) != 1)
            classes = [1, g, g * g % p]
        for name, f0 in binary_forms(p):
            r = nroots(f0, p)
            for c in classes:
                f = {e: (c * v) % p for e, v in f0.items()}
                psi = state(f, p, 2); D = p * p
                Wf, K = wigner_formula(f, p, 2)
                W = wigner(psi, p, 2)
                err = float(np.abs(W - Wf).max()) * D
                aK = np.abs(K)
                zeros = int((aK < 1e-6).sum())
                small = float(aK[aK >= 1e-6].min()) if (aK >= 1e-6).any() else float("nan")
                flags += int(((aK >= 1e-9) & (aK < 1e-3)).sum())
                S = float(aK.sum()) / D; rho = S / p
                line = (f"  p = {p:2d}  {name:32s} c = {c:2d}: roots {r}; zeros {zeros:3d}; Phi(0)/p {K[0].real / p:+.3f}; "
                        f"S = {S:.6f}, rho {rho:.6f}; 2S^2 > D: {str(2 * S * S > D):5s}; |W - W_formula| D {err:.0e}")
                if name.startswith("double"):
                    pred_double &= zeros > 0
                if name.startswith("one root") and p % 3 == 2:
                    pred_one &= abs(K[0]) < 1e-6
                verdict = "zeros"
                if zeros == 0:
                    sp = spectrum(psi, W, p, 2)
                    strict = abs(sp["top"] - S) < 1e-9 and sp["overlap"] > 1 - 1e-9 and sp["second"] < S - 1e-6
                    strict_all &= strict
                    verdict = "strict" if strict else "NOT strict"
                    line += f"; top {sp['top']:.6f}, second {sp['second']:.6f}: {verdict}"
                ok &= err < 1e-10
                say(line)
                summary.setdefault(name.split(" x")[0], []).append((p, c, zeros, verdict, rho))
    say("")
    say("  by type (prime: classes zero-free / classes):")
    for t, v in summary.items():
        per = {}
        for p, c, z, verdict, rho in v:
            a = per.setdefault(p, [0, 0]); a[1] += 1; a[0] += int(z == 0)
        say(f"    {t:12s} " + "  ".join(f"{p}: {a[0]}/{a[1]}" for p, a in per.items()))
    say(f"  x^2 y has zeros at every prime: {pred_double};  at p = 2 mod 3 the one-root type has Phi(0) = 0: {pred_one}")
    say(f"  every zero-free state is a strict local maximum: {strict_all};  values with 1e-9 <= |Phi| < 1e-3 (none expected): {flags}")
    say("")
    return ok and flags == 0


# ------------------------------------------------------------------------------------------------- Part F
PF = (3, 5, 7, 11)
PF_SPEC = (3, 5, 7)
PW = (5, 7, 11, 13)
PW_MORE = (19,)                            # after the run: where the pattern of 5 to 13 breaks, with an exact zero test
PW_SS = (31, 37)                           # after the run: the supersingular ones only, with the exact test
PW_LOW = 13                                # after the run: the whole spectrum of every zero-free state with 2S^2 <= D


def nonsquare(p):
    return next(c for c in range(2, p) if pow(c, (p - 1) // 2, p) == p - 1)


def exact_zero_test(f, p, K):
    """Phi(b) = sum_c N_b(c) omega^c with N_b(c) = #{z : 2 f3(z) + b.z = c}; the only relation among 1, omega, ... is that
    they add to 0, so Phi(b) = 0 exactly when N_b(c) is the same for every c.  Tested at every b with |Phi(b)| < 0.05 p"""
    X = grid(p, 3)
    F0 = 2 * poly_eval(cubic_part(f), X, p) % p
    cand = np.flatnonzero(np.abs(K) < 0.05 * p)
    ez = 0; agree = True
    for i in cand:
        N = np.bincount((F0 + X @ X[i]) % p, minlength=p)
        z = bool((N == N[0]).all())
        ez += z; agree &= z == (abs(K[i]) < 1e-6)
    return ez, agree, len(cand)


def legendre(v, p):
    v %= p
    return 0 if v == 0 else (1 if pow(v, (p - 1) // 2, p) == 1 else -1)


def cube_classes(p):
    if p % 3 != 1:
        return [1]
    g = next(c for c in range(2, p) if pow(c, (p - 1) // 3, p) != 1)
    return [1, g, g * g % p]


def report(f, p, n, spec):
    """zeros (points b with Phi(b) = 0), Phi(0), S, rho = S/sqrt(D), near-zero flags; with spec, the direct Wigner function's
    agreement with the formula and the sign operator's verdict"""
    D = p ** n
    K = K_of(f, p, n)
    aK = np.abs(K)
    r = dict(zeros=int((aK < 1e-6).sum()), K0=complex(K[0]), S=float(aK.sum()) / D, flags=int(((aK >= 1e-9) & (aK < 1e-3)).sum()),
             small=float(aK[aK >= 1e-6].min()) / p if (aK >= 1e-6).any() else float("nan"))
    r["rho"] = r["S"] / math.sqrt(D)
    if spec:
        psi = state(f, p, n)
        W = wigner(psi, p, n)
        Wf, _ = wigner_formula(f, p, n)
        r["err"] = float(np.abs(W - Wf).max()) * D
        if r["zeros"] == 0:
            sp = spectrum(psi, W, p, n)
            r["strict"] = abs(sp["top"] - r["S"]) < 1e-9 and sp["overlap"] > 1 - 1e-9 and sp["second"] < r["S"] - 1e-6
            r["second"] = sp["second"]; r["top"] = sp["top"]
    return r


def binary_cubic(rng, p):
    return {(3, 0, 0): int(rng.integers(p)), (2, 1, 0): int(rng.integers(p)), (1, 2, 0): int(rng.integers(p)),
            (0, 3, 0): int(rng.integers(p))}


def lower_terms(rng, p):
    return {e: int(rng.integers(p)) for e in itertools.product(range(3), repeat=3) if sum(e) <= 2}


def partF(say):
    say("Part F. Three qudits: cubic parts z3 g(z1, z2) + h(z1, z2) (nodes: g nondegenerate; cusps: g = z1^2), the twisted")
    say("  CCZ state, the Fermat cubic and the Weierstrass cubics.  'zeros' counts points b with Phi(b) = 0 (each is p^3 Wigner")
    say("  zeros); 'strict' = S is the sign operator's simple top eigenvalue, with eigenvector psi")
    ok = True; flags = 0
    # nodes and cusps
    pred7 = True; pred8 = True; pred10 = True; nstrict = [0, 0]
    for p in PF:
        eps = nonsquare(p)
        kinds = [("split node   g = z1 z2", {(1, 1, 1): 1}),
                 (f"conj. node   g = z1^2 - {eps} z2^2", {(2, 0, 1): 1, (0, 2, 1): -eps}),
                 ("cusp         g = z1^2", {(2, 0, 1): 1})]
        for name, g in kinds:
            rows = []
            for trial in range(4):
                rng = np.random.default_rng(10000 * p + 100 * len(rows) + 7 * len(name) + trial)
                f = lower_terms(rng, p)
                for e, c in binary_cubic(rng, p).items():
                    f[e] = c
                for e, c in g.items():
                    f[e] = c
                r = report(f, p, 3, p in PF_SPEC)
                flags += r["flags"]
                if "err" in r:
                    ok &= r["err"] < 1e-10
                rows.append(r)
            zs = [r["zeros"] for r in rows]
            if name.startswith("cusp"):
                pred8 &= all(z > 0 for z in zs)
            else:
                pred7 &= all(z == 0 for z in zs)
                for r in rows:
                    if "strict" in r:
                        nstrict[0] += int(r["strict"]); nstrict[1] += 1
                        pred10 &= r["strict"]
            line = f"  p = {p:2d}  {name:34s} 4 random h: zeros {zs}; rho " + ", ".join(f"{r['rho']:.4f}" for r in rows)
            if all("strict" in r for r in rows):
                line += "; strict " + ", ".join(str(r["strict"]) for r in rows)
            if any("err" in r for r in rows):
                line += f"; |W - W_formula| D {max(r['err'] for r in rows):.0e}"
            say(line)
    say(f"  nodes zero-free at every prime: {pred7};  cusps with zeros at every prime: {pred8};  nodal examples strict: "
        f"{nstrict[0]} of {nstrict[1]}")
    # the twisted CCZ state
    pred9 = True
    for p in PF:
        eps = nonsquare(p)
        f = {(2, 0, 1): 1, (0, 2, 1): -eps}
        r = report(f, p, 3, True)
        Kt, _ = kloosterman_all(p)
        Sf = twisted_S(p, float(np.abs(Kt[1:]).sum()))
        good = r["zeros"] == 0 and abs(r["S"] - Sf) < 1e-9 and r.get("strict", False) and r["err"] < 1e-10
        pred9 &= good
        ok &= r["err"] < 1e-10
        say(f"  p = {p:2d}  twisted CCZ z3 (z1^2 - {eps} z2^2): zeros {r['zeros']}; S = {r['S']:.6f}, formula {Sf:.6f}; rho "
            f"{r['rho']:.6f}; top {r['top']:.6f}, second {r['second']:.6f}; strict {r['strict']}; |W - W_formula| D {r['err']:.0e}")
    say(f"  the twisted CCZ state: formula, no zeros and strict at {PF}: {pred9}")
    # Fermat and Weierstrass
    pred11a = True; pred11b = True; tally = {}
    for p in PW:
        for c in cube_classes(p):
            f = {(3, 0, 0): c, (0, 3, 0): c, (0, 0, 3): c}
            r = report(f, p, 3, False)
            pred11a &= (r["zeros"] == 0) == (p % 3 == 1)
            say(f"  p = {p:2d}  Fermat c (x^3 + y^3 + z^3), c = {c:2d}: zeros {r['zeros']}; rho {r['rho']:.6f}")
    iff = {}
    for p in PW + PW_MORE:
        rows = []; exact = [0, 0, True]
        for a, b in itertools.product(range(p), repeat=2):
            d = (4 * a ** 3 + 27 * b * b) % p
            if d == 0:
                continue
            ap = -sum(legendre(x ** 3 + a * x + b, p) for x in range(p))          # a_p = p + 1 - #E(F_p)
            j = 1728 * 4 * a ** 3 * pow(d, -1, p) % p
            for c in cube_classes(p):
                f = {(0, 2, 1): c, (3, 0, 0): -c, (1, 0, 2): -c * a, (0, 0, 3): -c * b}
                r = report(f, p, 3, p <= 7)
                flags += r["flags"]
                if "err" in r:
                    ok &= r["err"] < 1e-10
                if p % 3 == 2:
                    pred11b &= abs(r["K0"] + p * ap) < 1e-6
                if p in PW_MORE:
                    ez, agree, nc = exact_zero_test(f, p, K_of(f, p, 3))
                    exact[0] += nc; exact[2] &= agree and ez == r["zeros"]; exact[1] += ez
                r["j"] = j
                rows.append((a, b, c, ap, r))
        iff[p] = all((x[4]["zeros"] == 0) == (x[3] != 0) for x in rows)
        zf = [x for x in rows if x[4]["zeros"] == 0]
        ss = [x for x in rows if x[3] % p == 0]
        st = [x for x in zf if "strict" in x[4]]
        tally[p] = (len(zf), len(rows))
        say(f"  p = {p:2d}  Weierstrass y^2 z - x^3 - a x z^2 - b z^3, every (a, b) with 4a^3 + 27b^2 != 0 and each cube class: "
            f"{len(rows)} states, {len(zf)} zero-free; supersingular (a_p = 0): {len(ss)}, of them with zeros {sum(1 for x in ss if x[4]['zeros'] > 0)}; "
            f"rho of the zero-free {min([x[4]['rho'] for x in zf], default=float('nan')):.4f} to "
            f"{max([x[4]['rho'] for x in zf], default=float('nan')):.4f}"
            + (f"; strict {sum(1 for x in st if x[4]['strict'])} of {len(st)}" if st else ""))
        byap = {}
        for a, b, c, ap, r in rows:
            byap.setdefault(ap, [0, 0]); byap[ap][1] += 1; byap[ap][0] += int(r["zeros"] == 0)
        say("      zero-free / states by a_p: " + "  ".join(f"{k:+d}: {v[0]}/{v[1]}" for k, v in sorted(byap.items())))
        if ss:
            byj = {}
            for x in ss:
                byj.setdefault(x[4]["j"], [0, 0]); byj[x[4]["j"]][1] += 1; byj[x[4]["j"]][0] += int(x[4]["zeros"] == 0)
            say("      supersingular, zero-free / states by j: " + "  ".join(f"j = {k}: {v[0]}/{v[1]}" for k, v in sorted(byj.items())))
        low = [x for x in rows if x[4]["zeros"] == 0 and 2 * x[4]["S"] ** 2 <= p ** 3]
        if low:
            line = (f"      zero-free with 2S^2 <= D (Lemma 2 silent): {len(low)}, with j in {sorted(set(x[4]['j'] for x in low))}, "
                    f"rho down to {min(x[4]['rho'] for x in low):.6f}")
            if p == PW_LOW:
                nst = 0
                for a, b, c, ap, r in low:
                    f = {(0, 2, 1): c, (3, 0, 0): -c, (1, 0, 2): -c * a, (0, 0, 3): -c * b}
                    psi = state(f, p, 3)
                    W = wigner(psi, p, 3)
                    sp = spectrum(psi, W, p, 3)
                    nst += int(abs(sp["top"] - r["S"]) < 1e-9 and sp["overlap"] > 1 - 1e-9 and sp["second"] < r["S"] - 1e-6)
                line += f"; strict by the whole spectrum: {nst} of {len(low)}"
                ok &= nst == len(low)
            say(line)
        if p in PW_MORE:
            ok &= exact[2]
            say(f"      exact test (Phi(b) = 0 iff #{{F = c}} is the same for every c) on the {exact[0]} values with |Phi| < 0.05 p: "
                f"{exact[1]} zeros, the same as the floating-point count: {exact[2]}")
    say("  zero-free exactly when ordinary (a_p != 0): " + ", ".join(f"{p}: {v}" for p, v in iff.items()))
    for p in PW_SS:
        byj = {}; exact = [0, 0, True]
        for a, b in itertools.product(range(p), repeat=2):
            d = (4 * a ** 3 + 27 * b * b) % p
            if d == 0 or sum(legendre(x ** 3 + a * x + b, p) for x in range(p)) != 0:
                continue
            j = 1728 * 4 * a ** 3 * pow(d, -1, p) % p
            for c in cube_classes(p):
                f = {(0, 2, 1): c, (3, 0, 0): -c, (1, 0, 2): -c * a, (0, 0, 3): -c * b}
                K = K_of(f, p, 3)
                z = int((np.abs(K) < 1e-6).sum())
                ez, agree, nc = exact_zero_test(f, p, K)
                exact[0] += nc; exact[1] += ez; exact[2] &= agree and ez == z
                byj.setdefault(j, [0, 0]); byj[j][1] += 1; byj[j][0] += int(z == 0)
        ok &= exact[2]
        say(f"  p = {p:2d}  supersingular Weierstrass cubics only, each cube class: zero-free / states by j: "
            + "  ".join(f"j = {k}: {v[0]}/{v[1]}" for k, v in sorted(byj.items()))
            + f"; exact test on {exact[0]} values with |Phi| < 0.05 p: {exact[1]} zeros, as the floating-point count: {exact[2]}")
    say(f"  Fermat zero-free exactly at p = 1 mod 3: {pred11a};  at p = 2 mod 3, Phi(0) = -p a_p for every curve: {pred11b};  "
        f"zero-free counts at 7 and 13: " + ", ".join(f"{p}: {tally[p][0]}/{tally[p][1]}" for p in PW if p % 3 == 1))
    say(f"  values with 1e-9 <= |Phi| < 1e-3 (none expected): {flags}")
    say("")
    return ok and flags == 0


# ------------------------------------------------------------------------------------------------- Part G
PG = (3, 5, 7, 11, 13)
PN = (3, 5, 7, 11)


def hasse(f3, p):
    """H(f3): the coefficient of (z1 z2 z3)^(p-1) in f3^(p-1), mod p (monomials with an exponent above p - 1 dropped)"""
    poly = {(0, 0, 0): 1}
    for _ in range(p - 1):
        new = {}
        for e1, c1 in poly.items():
            for e2, c2 in f3.items():
                e = (e1[0] + e2[0], e1[1] + e2[1], e1[2] + e2[2])
                if max(e) <= p - 1:
                    new[e] = (new.get(e, 0) + c1 * c2) % p
        poly = {e: c for e, c in new.items() if c}
    return poly.get((p - 1, p - 1, p - 1), 0)


def norm_form(p):
    """the norm of F_p[t]/(t^3 - a1 t - a0) on x0 + x1 t + x2 t^2: the determinant of multiplication by x"""
    a1, a0 = next((a1, a0) for a1 in range(p) for a0 in range(1, p) if all((t ** 3 - a1 * t - a0) % p for t in range(p)))
    x0, x1, x2 = sympy.symbols("x0 x1 x2")
    M = sympy.Matrix([[x0, a0 * x2, a0 * x1], [x1, x0 + a1 * x2, a1 * x1 + a0 * x2], [x2, x1, x0 + a1 * x2]])
    P = sympy.Poly(sympy.expand(M.det()), x0, x1, x2)
    return {e: int(c) % p for e, c in P.terms() if int(c) % p}, (a1, a0)


def partG(say):
    say("Part G. Theorem H: for a cubic form f3 on three qudits, #{z : 2 f3(z) + b.z = c} = H(f3) mod p at every b and c, so")
    say("  Phi(b)/p = -H(f3) mod (1 - omega); when H(f3) != 0 mod p the state has no Wigner zeros.  H(f3) is the coefficient of")
    say("  (z1 z2 z3)^(p-1) in f3^(p-1)")
    ok = True
    mons3 = [e for e in itertools.product(range(4), repeat=3) if sum(e) == 3]
    tot = dict(forms=0, cong=0, congbad=0, Hnz=0, Hnz_zero=0, Hz=0, Hz_zero=0)
    for p in PG:
        rng = np.random.default_rng(777 + p)
        X = grid(p, 3)
        row = dict(forms=0, Hnz=0, Hnz_zero=0, Hz=0, Hz_zero=0)
        for trial in range(40):
            f3 = {e: int(rng.integers(p)) for e in mons3}
            if not any(f3.values()):
                continue
            H = hasse(f3, p)
            F0 = 2 * poly_eval(f3, X, p) % p
            for bi in [0] + [int(v) for v in rng.integers(1, p ** 3, size=4)]:
                N = np.bincount((F0 + X @ X[bi]) % p, minlength=p)
                tot["cong"] += 1
                tot["congbad"] += int(not (N % p == H).all())
            K = K_of(f3, p, 3)
            z = int((np.abs(K) < 1e-6).sum())
            row["forms"] += 1
            if H:
                row["Hnz"] += 1; row["Hnz_zero"] += int(z > 0)
            else:
                row["Hz"] += 1; row["Hz_zero"] += int(z > 0)
        for k in row:
            tot[k] += row[k]
        say(f"  p = {p:2d}: {row['forms']} random forms; H != 0: {row['Hnz']}, of them with zeros {row['Hnz_zero']}; H = 0: {row['Hz']}, "
            f"of them with zeros {row['Hz_zero']}")
    ok &= tot["congbad"] == 0 and tot["Hnz_zero"] == 0
    say(f"  the congruence #{{F = c}} = H mod p: {tot['cong'] - tot['congbad']} of {tot['cong']} (form, b) pairs, every c;  "
        f"forms with H != 0 and a zero: {tot['Hnz_zero']} (Theorem H: none)")
    fam = []
    for p in PF:
        eps = nonsquare(p)
        fam.append((p, "CCZ x1 x2 x3", hasse({(1, 1, 1): 1}, p)))
        fam.append((p, f"twisted z3 (z1^2 - {eps} z2^2)", hasse({(2, 0, 1): 1, (0, 2, 1): -eps}, p)))
        fam.append((p, "cusp z3 z1^2", hasse({(2, 0, 1): 1}, p)))
        fam.append((p, "field norm", hasse(norm_form(p)[0], p)))
        if p > 3:
            fam.append((p, "Fermat", hasse({(3, 0, 0): 1, (0, 3, 0): 1, (0, 0, 3): 1}, p)))
    say("  H of the named forms: " + ";  ".join(f"{p}: {name} {h}" for p, name, h in fam))
    say("  the field norm state psi = sum omega^N(x) |x> / p^(3/2), N the norm of the field with p^3 elements (NORM_STATE.md):")
    for p in PN:
        N, (a1, a0) = norm_form(p)
        r = report(N, p, 3, True)
        Kt, _ = kloosterman_all(p)
        Sf = norm_S(p, float(np.abs(Kt[1:]).sum()))
        good = r["zeros"] == 0 and abs(r["S"] - Sf) < 1e-9 and r.get("strict", False) and r["err"] < 1e-10
        ok &= good
        say(f"    p = {p:2d} (t^3 = {a1} t + {a0}): zeros {r['zeros']}; S = {r['S']:.6f}, NORM_STATE's formula {Sf:.6f}; rho {r['rho']:.6f}; "
            f"top {r['top']:.6f}, second {r['second']:.6f}; strict {r['strict']}; |W - W_formula| D {r['err']:.0e}  {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- main
def main():
    below_normal()
    t00 = time.time()
    out = []

    def say(s=""):
        print(s, flush=True)
        out.append(s)

    say("ccz.py -- the qudit CCZ state and the cubic-phase states: Wigner zeros and mana (2026-12-31)")
    say("")
    parts = sys.argv[1:] or ["A", "B", "D", "E", "F", "G"]
    res = {}
    if "A" in parts:
        res["A"] = partA(say)
    if "B" in parts:
        res["B"] = partBC(say)
    if "D" in parts:
        with mp.Pool(WORKERS, initializer=_init) as pool:
            res["D"] = partD(say, pool)
    if "E" in parts:
        res["E"] = partE(say)
    if "F" in parts:
        res["F"] = partF(say)
    if "G" in parts:
        res["G"] = partG(say)
    say(", ".join(f"Part {k} {v}" for k, v in res.items()))
    allok = all(res.values())
    say(f"{'all checks hold' if len(res) == 6 else 'the checks run hold'}: {allok}   [{time.time() - t00:.0f} s]")
    if not sys.argv[1:]:
        with open(os.path.join(HERE, "ccz_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
