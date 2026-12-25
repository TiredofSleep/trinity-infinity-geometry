"""A proof that two independent points generate E(Q) modulo torsion, for a curve over Q of rank 2.

Bound. For every rational point P, h^(P) - h(x(P)) = D(P) + sum_p kappa_p(P) log p (d1_local_heights.py), where
    D(P) = lam_inf(P) - log max(1, |x(P)|) = sum_{n >= 0} 4^-(n+1) log Phi(x(2^n P)),
    Phi(x) = max(|f(x)|, |g(x)|) / max(1, |x|)^4,  f = 4x^3 + b2 x^2 + 2 b4 x + b6,  g = x^4 - b4 x^2 - 2 b6 x - b8
(x(2P) = g/f; the sum telescopes from lam_inf(2P) = 4 lam_inf(P) - log|f(x(P))|). So D(P) >= (1/3) log eps, with
eps = the smallest value of Phi on the real points, and kappa_p(P) >= kappa_min(p), the most negative correction its
Kodaira type and Tamagawa number allow. This is the archimedean argument of J. E. Cremona, M. Prickett and S. Siksek
(J. Number Theory 116 (2006) 42-68), with the bad primes read off the local corrections. eps is found exactly up to
38-digit root isolation: on each closed piece of the real locus (|x| <= 1 in x, |x| >= 1 in t = 1/x), the minimum
of max(|u|, |v|) sits at an end, at a root of u' or v', or where u = +-v.
Search, two ways (each gives a lower bound lam for the height of every non-torsion point; the better one is used).
 (a) All points: every point with h^(P) <= lam0 has h(x(P)) <= lam0 - LB, and PARI's hyperellratpoints lists them
     all. lam0 is the smallest height A in the lattice of the points, or less when exp(lam0 - LB) would pass the cap.
     lam = min(lam0, the smallest height found).
 (b) Identity components: on points that meet the identity component at every bad prime the corrections vanish, so
     h(x(P)) <= h^(P) - (1/3) log eps. Search those up to lam0 = min(m^2 A, the cap) with m = lcm of the Tamagawa
     numbers; mu = min(lam0, the smallest height found among them). For every point P, mP meets the identity
     components, so h^(P) = h^(mP)/m^2 >= mu/m^2 = lam.
Index. If the points generate a subgroup of index n in E(Q)/torsion, Hermite's bound in rank 2 gives
lam <= (2/sqrt 3) sqrt(Reg / n^2), so n <= (2/sqrt 3) sqrt(Reg) / lam. PARI's ellsaturation then rules out (or
removes) every prime below that bound.
The rank is taken to be 2 (the analytic rank, with ellrank's lower bound 2; its upper bound is recorded).
"""
from fractions import Fraction
from math import exp, floor, gcd, log, sqrt

import d1_local_heights as LH
from cypari import pari

X = pari("x")


def kappa_min(kod, c):
    """The most negative correction (a multiple of log p) at a bad prime with this PARI Kodaira code and c_p."""
    if c == 1:
        return Fraction(0)
    if kod >= 5:                                                       # I_m, m = kod - 4
        m = kod - 4
        return -Fraction((m // 2) * ((m + 1) // 2), m)
    table = {3: Fraction(-1, 2), -3: Fraction(-3, 2), 4: Fraction(-2, 3), -4: Fraction(-4, 3), -1: Fraction(-1)}
    if kod in table:
        return table[kod]
    if kod <= -5:                                                      # I_n*, n = -kod - 4
        return -Fraction(-kod, 4)
    raise ValueError(f"no correction for Kodaira code {kod} with c_p = {c}")


# The minimum is computed by GP code: cypari's own polrootsreal returns roots at 64 bits whatever the precision default
# says (checked 2026-12-24), so the edges and the near-common roots of f and g were found to 19 digits only.
_GP_EPS = pari("""(b2, b4, b6, b8, pr) -> localprec(pr); my(L = [[4*x^3 + b2*x^2 + 2*b4*x + b6, x^4 - b4*x^2 - 2*b6*x - b8],
  [4*x + b2*x^2 + 2*b4*x^3 + b6*x^4, 1 - b4*x^2 - 2*b6*x^3 - b8*x^4]], best = -1, u, v, qs, cs, rs, s, us, vs, val);
  for (k = 1, 2, u = L[k][1]; v = L[k][2]; qs = [u, v, deriv(u), deriv(v), u - v, u + v]; cs = List([[-1, 0], [1, 0]]);
    for (i = 1, 6, if (poldegree(qs[i]) >= 1, rs = polrootsreal(qs[i]);
      for (j = 1, #rs, if (abs(rs[j]) <= 1, listput(cs, [rs[j], i == 1])))));
    for (j = 1, #cs, s = cs[j][1]; us = subst(u, x, s); vs = subst(v, x, s);
      if (cs[j][2] || us >= 0, val = if (cs[j][2], abs(vs), max(abs(us), abs(vs)));
        if (best < 0 || val < best, best = val))));
  best""")


def _eps_at(a, prec):
    b2, b4, b6, b8, c4, disc = LH.invariants(a)
    best = _GP_EPS(int(b2), int(b4), int(b6), int(b8), prec)
    return None if best < 0 else best


def eps_inf(a):
    """The smallest value of Phi on the real points, less a relative 1e-9.
    On each closed piece (|x| <= 1 in x, |x| >= 1 in t = 1/x; u = f or t^4 f(1/t), v = g or t^4 g(1/t)), the real
    locus is {u >= 0}, and the minimum of max(|u|, |v|) sits at an end of the piece (+-1), at an edge of the locus (a
    root of u, where the value is |v|), at a root of u' or v', at a root of v, or where u = +-v. The edge roots are
    taken as they are: rounding can leave u a hair below zero there (an earlier version dropped them and so missed
    the minimum on curves whose minimum sits on an edge).
    Precision grows with the coefficients (40 + 2 x their largest number of digits): where f and g nearly share a
    root, the values cancel far below the coefficients' size. The minimum is computed twice, at that precision and
    at twice it; the two must agree to a relative 1e-12, or the curve gets no bound (ValueError)."""
    b2, b4, b6, b8, c4, disc = LH.invariants(a)
    digits = max(len(str(abs(int(v)))) for v in (b2, b4, b6, b8))
    prec = 40 + 2 * digits
    e1, e2 = _eps_at(a, prec), _eps_at(a, 2 * prec)
    if e1 is None or e2 is None or not e2 > 0 or abs(e1 - e2) > 1e-12 * abs(e2):
        raise ValueError(f"eps_inf unstable: {e1} at {prec} digits, {e2} at {2 * prec}")
    return float(e2) * (1 - 1e-9)


def grid_check(a, eps, n=4001):
    """An independent check of eps_inf: Phi on a grid of each piece's real locus never goes below eps."""
    import numpy as np
    b2, b4, b6, b8, c4, disc = (float(v) for v in LH.invariants(a))
    t = np.linspace(-1, 1, n)
    f = 4 * t ** 3 + b2 * t ** 2 + 2 * b4 * t + b6
    g = t ** 4 - b4 * t ** 2 - 2 * b6 * t - b8
    F = 4 * t + b2 * t ** 2 + 2 * b4 * t ** 3 + b6 * t ** 4
    G = 1 - b4 * t ** 2 - 2 * b6 * t ** 3 - b8 * t ** 4
    lows = [np.max(np.abs(np.stack([u, v])), 0)[u >= 0].min(initial=np.inf) for u, v in ((f, g), (F, G))]
    return min(lows) >= eps * (1 - 1e-6), min(lows)


def lower_bound(a, kods, tams, primes):
    """LB with h^(P) - h(x(P)) >= LB for every rational point P."""
    return log(eps_inf(a)) / 3 + sum(float(kappa_min(k, c)) * log(p) for p, k, c in zip(primes, kods, tams))


def naive(P):
    x = LH.fr(P[0])
    return log(max(abs(x.numerator), x.denominator))


def search(E, a, cap_log, LBv, lam0, on_identity_only, bad):
    """Smallest height among the non-torsion points with h(x) <= lam0 - LBv (identity components only, if asked)."""
    a1, a2, a3, a4, a6 = a
    pts = pari.hyperellratpoints([X ** 3 + a2 * X ** 2 + a4 * X + a6, a1 * X + a3], int(floor(exp(lam0 - LBv))) + 2)
    best = None
    for Q in pts:
        if int(pari.ellorder(E, Q)) != 0:
            continue
        x, y = LH.fr(Q[0]), LH.fr(Q[1])
        if on_identity_only and any(LH.kappa(a, x, y, p) != 0 for p in bad):
            continue
        h = float(pari.ellheight(E, Q))
        best = h if best is None else min(best, h)
    return best, len(pts)


def prove(E, a, P1, P2, kods, tams, primes, cap=10 ** 7, max_prime=2000):
    """Returns (P1, P2, info). P1, P2 generate E(Q)/torsion when info['proved'] is True (replaced if they did not)."""
    H = pari.ellheightmatrix(E, [P1, P2])
    reg = float(pari.matdet(H))
    A = min(float(H[0, 0]), float(H[1, 1]))
    try:
        eps = eps_inf(a)
    except ValueError as e:
        return P1, P2, dict(proved=False, index=1, why=str(e)[:120])
    ok, low = grid_check(a, eps)
    if not ok:
        return P1, P2, dict(proved=False, index=1, why=f"archimedean bound fails its grid check ({eps} > {low})")
    LBinf = log(eps) / 3
    LB = LBinf + sum(float(kappa_min(k, c)) * log(p) for p, k, c in zip(primes, kods, tams))
    for P in (P1, P2):
        assert naive(P) <= float(pari.ellheight(E, P)) - LB + 1e-9, "the height-difference bound fails on a generator"
    info = dict(LB=LB, LBinf=LBinf, A=A, proved=False, index=1)
    lams = []
    if A - LB <= log(cap):                                             # (a) all points, up to A itself
        best, n = search(E, a, log(cap), LB, A, False, primes)
        lams.append(min(A, best) if best is not None else A)
        info["a"] = (A, n, lams[-1])
    else:
        lam0 = log(cap) + LB                                           # (a) all points, up to the cap
        if lam0 > 0.05 * A:
            best, n = search(E, a, log(cap), LB, lam0, False, primes)
            lams.append(min(lam0, best) if best is not None else lam0)
            info["a"] = (lam0, n, lams[-1])
        m = 1
        for c in tams:
            m = m * c // gcd(m, c)
        lam0 = min(m * m * A, log(cap) + LBinf)                        # (b) identity components
        if lam0 > 0:
            best, n = search(E, a, log(cap), LBinf, lam0, True, primes)
            mu = min(lam0, best) if best is not None else lam0
            lams.append(mu / (m * m))
            info["b"] = (lam0, n, m, lams[-1])
    if not lams:
        info["why"] = "no search fits under the cap"
        return P1, P2, info
    lam = max(lams)
    nb = 2 / sqrt(3) * sqrt(reg) / lam
    info.update(lam=lam, nbound=nb)
    if nb >= max_prime:
        info["why"] = "index bound too large"
        return P1, P2, info
    if nb >= 2:
        W = pari.ellsaturation(E, [P1, P2], int(floor(nb)) + 1)
        k2 = reg / float(pari.matdet(pari.ellheightmatrix(E, W)))
        k = round(sqrt(k2))
        assert abs(k2 - k * k) < 1e-6 * k2, "saturation changed the regulator by a non-square"
        if k > 1:
            P1, P2 = W[0], W[1]
            info["index"] = k
    info["proved"] = True
    return P1, P2, info
