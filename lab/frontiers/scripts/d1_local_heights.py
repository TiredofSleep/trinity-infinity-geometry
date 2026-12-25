"""Local pieces of the canonical height on an elliptic curve over Q, in the normalization of Cremona's tables, PARI's
ellheight and the BSD formula (h^(P) ~ h(x(P))):

    h^(P) = lam_inf(P) + log(denominator of x(P)) + sum over bad primes p of kappa_p(P) log p.

- lam_inf(P) = Re(z eta(z)) - 2 log|sigma(z)|, twice Silverman's archimedean Neron function -log|exp(-z eta(z)/2) sigma(z)|
  without its constant (the constants (1/12) log|Delta|_v cancel over all places). z is the elliptic logarithm of P and
  eta the R-linear map that agrees with the quasi-periods on the period lattice.
- log(denominator of x(P)) = sum over p of max(0, -ord_p x(P)) log p: what every prime gives a point on the identity
  component of the Neron model.
- kappa_p(P) = 0 when P meets the identity component at p. Otherwise it is the negative rational number of Silverman's
  algorithm (J. H. Silverman, Computing heights on elliptic curves, Math. Comp. 51 (1988), Theorem 5.2; J. E. Cremona,
  Algorithms for Modular Elliptic Curves, 2nd ed., section 3.4), doubled for this normalization:
      multiplicative (p does not divide c4): i(i - n)/n, i = min(ord_p psi2(P), n/2), n = ord_p(Delta)
                                             (= -a(n - a)/n for a point on component a of an I_n fibre);
      additive: -2 ord_p(psi2)/3 when ord_p(psi3) >= 3 ord_p(psi2), else -ord_p(psi3)/4
                (III -1/2, III* -3/2, IV -2/3, IV* -4/3, I_n* -1 or -(n + 4)/4).
  The model must be minimal at p (Cremona's models are).
check() compares the three pieces with PARI's ellheight; every use of this module runs it on every point.
"""
from fractions import Fraction
from math import log

from cypari import pari

pari.set_real_precision(38)


def fr(q):
    """A PARI rational as a Fraction."""
    return Fraction(int(pari.numerator(q)), int(pari.denominator(q)))


def ordp(q, p):
    """p-adic valuation of a nonzero Fraction; None for zero."""
    if q == 0:
        return None
    v, n, d = 0, q.numerator, q.denominator
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def invariants(a):
    a1, a2, a3, a4, a6 = a
    b2, b4, b6 = a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    c4 = b2 * b2 - 24 * b4
    disc = -b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 * b6 + 9 * b2 * b4 * b6
    return b2, b4, b6, b8, c4, disc


def kappa(a, x, y, p):
    """Silverman's correction at p, as a Fraction c with correction c log p; 0 on the identity component."""
    a1, a2, a3, a4, a6 = a
    b2, b4, b6, b8, c4, disc = invariants(a)
    A = ordp(3 * x * x + 2 * a2 * x + a4 - a1 * y, p)
    B = ordp(2 * y + a1 * x + a3, p)
    assert B is not None, "a point of order 2"
    if A is not None and A <= 0 or B <= 0:
        return Fraction(0)
    n = ordp(Fraction(disc), p)
    if c4 % p != 0:                                                    # multiplicative reduction
        i = min(Fraction(B), Fraction(n, 2))
        return i * (i - n) / n
    C = ordp(3 * x ** 4 + b2 * x ** 3 + 3 * b4 * x * x + 3 * b6 * x + b8, p)
    if C is None or C >= 3 * B:
        return Fraction(-2 * B, 3)
    return Fraction(-C, 4)


def lam_inf(E, P):
    w1, w2 = E.omega()
    e1, e2 = pari.elleta(E)
    z = pari.ellpointtoz(E, P)
    M = pari.matrix(2, 2, [pari.real(w1), pari.real(w2), pari.imag(w1), pari.imag(w2)])
    st = pari.matsolve(M, pari.matrix(2, 1, [pari.real(z), pari.imag(z)]))
    s, t = st[0, 0], st[1, 0]
    eta = s * e1 + t * e2
    return float(pari.real(z * eta) - 2 * pari.real(pari.ellsigma(E, z, 1)))


def pieces(E, a, P, bad):
    """(lam_inf, log denominator, {p: kappa_p}) for a non-torsion point P = [x, y] given as a PARI vector."""
    x, y = fr(P[0]), fr(P[1])
    return lam_inf(E, P), log(x.denominator), {p: kappa(a, x, y, p) for p in bad}


def kappa_total(k):
    return sum(float(c) * log(p) for p, c in k.items())


def check(E, a, P, bad, tol=1e-9):
    """The three pieces against PARI's ellheight; returns (h^, pieces) and asserts agreement."""
    li, ld, k = pieces(E, a, P, bad)
    h = float(pari.ellheight(E, P))
    assert abs(li + ld + kappa_total(k) - h) < tol * max(1.0, h), (a, P, h, li, ld, k)
    return h, (li, ld, k)


def point(X, Y, Z):
    """Cremona's [X:Y:Z] (x = X/Z^2, y = Y/Z^3) as a PARI point."""
    return pari(f"[{X}/{Z}^2, {Y}/{Z}^3]")


def torsion_points(E):
    """All torsion points except the origin, as PARI points."""
    n, struct, gens = pari.elltors(E)
    if int(n) == 1:
        return []
    pts = [pari("[0]")]
    for g, o in zip(gens, struct):
        pts = [pari.elladd(E, q, pari.ellmul(E, g, k)) for q in pts for k in range(int(o))]
    return [q for q in pts if len(q) == 2]
