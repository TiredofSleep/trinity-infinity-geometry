"""Erdos #101: test of Brayden's prediction of 23 December 2026 (registered in TWO_PAIRS_AND_ONE.md before this ran).

  "The adding and multiplying conditions are the first and last of the four symmetric combinations of the four points
   (sum, pair-products, triple-products, product). I predict the two middle combinations tie them together, so that
   the four-point condition is one statement about the single quartic whose roots are the points."

Curve pairs (as in TWO_PAIRS_AND_ONE.md): parabolas y = x^2 and y = x^2 + c; hyperbolas xy = 1 and xy = c.
The points are their x-coordinates; Q(z) = (z - x1)(z - x2)(z - x3)(z - x4) = z^4 - e1 z^3 + e2 z^2 - e3 z + e4.
Candidate statement (worked by hand first, tested here): Q + K is the square of a quadratic, where
    K = c^2/4                 (parabolas)
    K = (1 - c)^2/(4c) * e4   (hyperbolas; e4 = Q(0) is the product of the four points).
Control (outside the prediction): two circles, the points as complex numbers x + iy.
    python two_pairs_quartic_test.py
"""
import itertools
import numpy as np
import sympy as sp

fails = []; TAG = ["T1"]
def check(name, ok, detail=""):
    print(f"  [{'pass' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not ok: fails.append((TAG[0], name))

z, m, b, c, al, rho = sp.symbols("z m b c alpha rho")
E1, E2, E3, E4 = sp.symbols("e1 e2 e3 e4")

def coeffs(Q):
    p = sp.Poly(sp.expand(Q), z).all_coeffs()
    assert sp.cancel(p[0] - 1) == 0
    return -p[1], p[2], -p[3], p[4]

print("1. ONE STATEMENT ABOUT THE QUARTIC (symbolic, exact)")
q1 = z**2 - m*z - b                       # line y = m z + b meets y = z^2 where q1 = 0
q2 = q1 + c                               # ... and y = z^2 + c where q2 = 0
Qp = sp.expand(q1 * q2)
check("parabolas: Q + c^2/4 = (q1 + c/2)^2", sp.expand(Qp + c**2/4 - (q1 + c/2)**2) == 0)
R = z**2 + al*z + rho                     # converse: any monic quadratic R, Q = R^2 - c^2/4 = (R - c/2)(R + c/2)
L = -al*z + c/2 - rho                     # the line y = L(z)
check("parabolas, converse: roots of R - c/2 are points of y = x^2 on the line y = L",
      sp.expand((R - c/2) - (z**2 - L)) == 0)
check("parabolas, converse: roots of R + c/2 are points of y = x^2 + c on the same line",
      sp.expand((R + c/2) - (z**2 + c - L)) == 0)

h1 = z**2 + (b/m)*z - 1/m                 # line y = m z + b meets xy = 1 where h1 = 0
h2 = z**2 + (b/m)*z - c/m                 # ... and xy = c where h2 = 0
Qh = sp.expand(h1 * h2)
kap = (1 - c)**2 / (4*c)
check("hyperbolas: Q + (1-c)^2/(4c) Q(0) = ((h1 + h2)/2)^2",
      sp.cancel(Qh + kap*Qh.subs(z, 0) - sp.expand(((h1 + h2)/2)**2)) == 0)
# converse: Q + kap Q(0) = R^2 forces Q(0) = rho^2/(1 + kap), so kap Q(0) = k^2 with k = (1-c) rho/(1+c), Q = (R-k)(R+k)
k = (1 - c)/(1 + c) * rho
check("hyperbolas, converse: kap/(1 + kap) = ((1-c)/(1+c))^2, so kap Q(0) = k^2", sp.cancel(kap/(1 + kap) - ((1-c)/(1+c))**2) == 0)
Qc = sp.expand((R - k)*(R + k))
check("hyperbolas, converse: (R - k)(R + k) + kap Q(0) = R^2", sp.cancel(Qc + kap*Qc.subs(z, 0) - sp.expand(R**2)) == 0)
pi_ = 2*rho/(1 + c); mL, bL = -1/pi_, -al/pi_
check("hyperbolas, converse: R + k is the xy = 1 pair of the line y = mL z + bL",
      sp.cancel((R + k) - (z**2 + (bL/mL)*z - 1/mL)) == 0)
check("hyperbolas, converse: R - k is the xy = c pair of the same line",
      sp.cancel((R - k) - (z**2 + (bL/mL)*z - c/mL)) == 0)

print("\n2. THE MIDDLE COMBINATIONS (symbolic, exact)")
TAG[0] = "T2"
xs = sp.symbols("x1:5")
s = [sum(sp.prod(t) for t in itertools.combinations(xs, r)) for r in (1, 2, 3, 4)]
x1, x2, x3, x4 = xs
check("e1^3 - 4 e1 e2 + 8 e3 = product over the 3 pairings of (one pair's sum - the other's)",
      sp.expand(s[0]**3 - 4*s[0]*s[1] + 8*s[2] - (x1+x2-x3-x4)*(x1+x3-x2-x4)*(x1+x4-x2-x3)) == 0)
K_sym = sp.Symbol("K")
Qg = z**4 - E1*z**3 + E2*z**2 - E3*z + E4
Rg = z**2 - E1/2*z + (4*E2 - E1**2)/8
rem = sp.expand(Qg + K_sym - Rg**2)
check("any monic quartic: Q + K - R^2 = -(e3 - e1(4e2 - e1^2)/8) z + (e4 + K - (4e2 - e1^2)^2/64)",
      sp.expand(rem - (-(E3 - E1*(4*E2 - E1**2)/8)*z + (E4 + K_sym - (4*E2 - E1**2)**2/64))) == 0)
add_c = 8*E3 - E1*(4*E2 - E1**2)
for name, Q, Kx in (("parabolas", Qp, c**2/4), ("hyperbolas", Qh, kap*E4)):
    f = coeffs(Q); sub = dict(zip((E1, E2, E3, E4), f))
    mul_c = (4*E2 - E1**2)**2 - 64*(E4 + Kx)
    check(f"{name}: adding condition is 8 e3 = e1 (4 e2 - e1^2)", sp.cancel(add_c.subs(sub)) == 0)
    check(f"{name}: multiplying condition is (4 e2 - e1^2)^2 = 64 (e4 + K)", sp.cancel(mul_c.subs(sub)) == 0)
    used = lambda ex: ", ".join(str(v) for v in (E1, E2, E3, E4) if v in ex.free_symbols)
    print(f"      {name}: the adding condition uses {used(add_c)}; the multiplying condition uses {used(mul_c)}")
print("      so given the sum e1 and the product e4: 4 e2 - e1^2 = +/- 8 sqrt(e4 + K), then e3 = e1 (4 e2 - e1^2)/8:"
      " two choices (one sign)")

print("\n3. HOW MANY EQUATIONS (rank of the family of lines inside the quartics)")
TAG[0] = "T3"
rng = np.random.default_rng(2026)
for name, Q in (("parabolas", Qp), ("hyperbolas", Qh)):
    J = sp.Matrix([[sp.diff(fi, v) for v in (m, b)] for fi in coeffs(Q)])
    ranks = {J.subs({m: sp.Rational(int(rng.integers(2, 50)), 7), b: sp.Rational(int(rng.integers(-40, 40)), 11),
                     c: sp.Rational(int(rng.integers(2, 30)), 3)}).rank() for _ in range(5)}
    check(f"{name}: the lines give a 2-parameter family of quartics, so the statement is 2 equations", ranks == {2},
          f"ranks {sorted(ranks)}")

print("\n4. RANDOM LINES, MOVED POINTS, AND THE CONVERSE FROM (SUM, PRODUCT) (floating point)")
TAG[0] = "T1"
def resid(p, K):
    e1, e2, e3, e4 = -p[1], p[2], -p[3], p[4]; w = 4*e2 - e1*e1
    r1 = abs(8*e3 - e1*w) / (abs(8*e3) + abs(e1*w) + 1e-300)
    r2 = abs(w*w - 64*(e4 + K)) / (abs(w*w) + 64*abs(e4 + K) + 1e-300)
    return max(r1, r2)
cc = 3.0; kh = (1 - cc)**2/(4*cc)
good, moved = [], []
for _ in range(2000):
    mm, bb = rng.uniform(-3, 3), rng.uniform(cc + 0.1, cc + 3)
    P1, P2 = np.roots([1, -mm, -bb]), np.roots([1, -mm, -bb + cc])
    good.append(resid(np.poly(np.r_[P1, P2]), cc*cc/4))
    moved.append(resid(np.poly(np.r_[P1, P2[0] + 1e-3, P2[1]]), cc*cc/4))
check("parabolas: on 2000 random lines the statement holds", max(good) < 1e-10, f"worst {max(good):.1e}")
check("parabolas: moving one point by 0.001 breaks it", min(moved) > 1e-7, f"smallest {min(moved):.1e}")
good, moved = [], []
for _ in range(2000):
    mm, bb = rng.uniform(0.2, 3), rng.uniform(-3, 3)
    H1, H2 = np.roots([mm, bb, -1]), np.roots([mm, bb, -cc])
    p = np.poly(np.r_[H1, H2]); good.append(resid(p, kh*p[4]))
    p = np.poly(np.r_[H1, H2[0] + 1e-3, H2[1]]); moved.append(resid(p, kh*p[4]))
check("hyperbolas: on 2000 random lines the statement holds", max(good) < 1e-10, f"worst {max(good):.1e}")
check("hyperbolas: moving one point by 0.001 breaks it", min(moved) > 1e-7, f"smallest {min(moved):.1e}")

TAG[0] = "T2"
worst = 0.0
for _ in range(1000):                       # parabolas: from a random (sum, product) build both quartics, check the line
    e1, e4 = rng.uniform(-4, 4), rng.uniform(-3, 3)
    for sg in (1, -1):
        w = sg*8*np.sqrt(complex(e4 + cc*cc/4)); al_, be = -e1/2, w/8
        P1, P2 = np.roots([1, al_, be - cc/2]), np.roots([1, al_, be + cc/2])
        Lz = lambda x: -al_*x + cc/2 - be
        # The first run compared sorted roots here. All four roots share the real part e1/4 whenever they are complex,
        # so the sort paired the wrong roots (results/two_pairs_quartic_test_first_run.txt). Coefficients are compared.
        worst = max(worst, *(abs(x*x - Lz(x)) for x in P1), *(abs(x*x + cc - Lz(x)) for x in P2),
                    float(np.max(np.abs(np.poly(np.r_[P1, P2]) - np.array([1, -e1, (w + e1*e1)/4, -e1*w/8, e4])))))
check("parabolas: each (sum, product) gives two quartics, each splitting 2 + 2 on one line", worst < 1e-8, f"worst {worst:.1e}")
worst = 0.0
for _ in range(1000):                       # hyperbolas: same, with K = kap e4
    e1, e4 = rng.uniform(-4, 4), rng.uniform(0.1, 3)
    for sg in (1, -1):
        w = sg*8*np.sqrt((1 + kh)*e4); kk = np.sqrt(kh*e4)
        A, B = np.roots([1, -e1/2, w/8 + kk]), np.roots([1, -e1/2, w/8 - kk])
        if abs(np.prod(B)/np.prod(A) - cc) > abs(np.prod(A)/np.prod(B) - cc): A, B = B, A
        x1_, x2_ = A; slope, icpt = -1/(x1_*x2_), (x1_ + x2_)/(x1_*x2_)
        worst = max(worst, *(abs(cc/x - (slope*x + icpt)) for x in B))
check("hyperbolas: each (sum, product) gives two quartics, each splitting 2 + 2 on one line", worst < 1e-8, f"worst {worst:.1e}")

print("\n5. WHOLE-NUMBER POINTS: FOUR-POINT LINES COUNTED BY PAIRS AND BY THE QUARTIC")
TAG[0] = "T3"
M = 48
S = np.array(list(itertools.combinations(range(1, M + 1), 4)), dtype=np.int64)
f1 = S.sum(1); f4 = S.prod(1)
f2 = sum(S[:, i]*S[:, j] for i, j in itertools.combinations(range(4), 2))
f3 = sum(S[:, i]*S[:, j]*S[:, k_] for i, j, k_ in itertools.combinations(range(4), 3))
w = 4*f2 - f1*f1
by_sum = {}
for u, v in itertools.combinations(range(1, M + 1), 2): by_sum.setdefault(u + v, set()).add(u*v)
print(f"  points at x = 1..{M} on both curves ({2*M} points)")
for cv in (2, 6, 12, 24):
    pairs = sum(1 for ps in by_sum.values() for p in ps if p + cv in ps)
    quart = int(np.count_nonzero((8*f3 == f1*w) & (w*w == 64*f4 + 16*cv*cv)))
    check(f"parabolas c = {cv:2d}: {pairs:4d} lines by pairs, {quart:4d} by the quartic", pairs == quart)
for cv in (2, 3, 4, 6):
    pairs = sum(1 for ps in by_sum.values() for p in ps if cv*p in ps)
    quart = int(np.count_nonzero((8*f3 == f1*w) & (cv*w*w == 16*(1 + cv)**2*f4)))
    check(f"hyperbolas c = {cv}: {pairs:4d} lines by pairs, {quart:4d} by the quartic", pairs == quart)

print("\n6. CONTROL (outside the prediction): two circles, points as complex numbers x + iy")
TAG[0] = "C"
r = 1.7; kc = (1 - r*r)**2/(4*r*r); res = []
for _ in range(2000):
    phi, h = rng.uniform(0, np.pi), rng.uniform(-0.95, 0.95); rot = np.exp(1j*phi)
    pts = [rot*(sg*np.sqrt(RR*RR - h*h) + 1j*h) for RR in (1, r) for sg in (1, -1)]
    p = np.poly(pts); res.append(resid(p, kc*p[4]))
check(f"circles with one centre (radii 1, {r}): the hyperbola statement holds with c = r^2", max(res) < 1e-10,
      f"worst {max(res):.1e}")
d, r2 = 0.6, 1.3; near, formula = 0, 0.0; cnt = 0
while cnt < 2000:
    phi, h = rng.uniform(0, np.pi), rng.uniform(-0.95, 0.95); rot = np.exp(1j*phi)
    t = h + d*np.sin(phi)
    if abs(t) >= r2: continue
    A = [rot*(sg*np.sqrt(1 - h*h) + 1j*h) for sg in (1, -1)]
    B = [rot*(d*np.cos(phi) + sg*np.sqrt(r2*r2 - t*t) + 1j*h) for sg in (1, -1)]
    zs = A + B; spread = max(abs(u - v) for u in zs for v in zs)
    gaps = [abs(zs[0] + zs[1] - zs[2] - zs[3]), abs(zs[0] + zs[2] - zs[1] - zs[3]), abs(zs[0] + zs[3] - zs[1] - zs[2])]
    near += min(gaps)/spread < 1e-6
    formula = max(formula, abs(gaps[0] - 2*d*abs(np.cos(phi))))
    cnt += 1
check(f"circles with centres {d} apart: pair sums differ by 2*{d}*|cos(direction)|", formula < 1e-12, f"worst {formula:.1e}")
print(f"      lines (of 2000) on which some pairing has equal sums: {near}; without that, no Q + K is a square")

print("\nVERDICT")
bad = {t for t, _ in fails}
print("  Test 1, one statement about Q (both directions, random lines, moved points):",
      "HOLDS on both curve pairs" if "T1" not in bad else "FAILS")
print("  Test 2, the sum and the product fix the two middle combinations:",
      "HOLDS, up to one sign (two lines)" if "T2" not in bad else "FAILS")
print("  Test 3, is it one equation or one group condition:",
      "NO. It is two equations, and whole-number counts are identical both ways" if "T3" not in bad else "see failures")
print("  Control:", "one centre behaves like the hyperbolas; different centres: no pairing has equal sums"
      if "C" not in bad else "see failures")
print("  ALL CHECKS PASS" if not fails else f"  {len(fails)} FAILED: {fails}")
