"""An exact check of the dimension count, on the Legendre state's sheaf in characteristic 3.

The quadratic character of F_3, lifted to F_(3^n), is the quadratic character there, and the additive character lifts
through the trace.  So one sheaf over F_3 serves every field size 3^n.  For it, 4 cos^2(theta_x) = K(1, a)^2 / 3^n, where the
multiset runs over the nonzero squares a, each counted twice (TORUS_RESULT.md, Theorem 1, step 4).  K is a whole number,
so every sum below is an exact rational.

G_j = Sym^2j(H) (x) det(H)^-j has trace U_2j(cos theta_x) at x, and H^0_c = H^2_c = 0.  So
    s_n = - sum_{x in F_(3^n)^*} U_2j(cos theta_x) = the sum of the n-th powers of Frobenius's eigenvalues on H^1_c.
From s_1 .. s_14 (fields up to 3^14), Newton's identities find the smallest d for which s_1 .. s_d predict every later s_n
exactly.  That d is the number of eigenvalues, dim H^1_c.  The count of slopes at infinity predicts 2j - 2 floor(j/3): at
infinity H = T + W (tame + wild of slope 1) and det H = T W is wild too, so G_j = sum over c = -j .. j of T^(-c) W^c, and
W^c = L_psi(c a x) (x) tame is tame exactly when 3 divides c (2 floor(j/3) + 1 of the 2j + 1 values).
Run from this folder:  python -I -B -X utf8 char3_lfunction.py      (writes char3_lfunction_out.txt)"""
import math, os, sys
from fractions import Fraction
import numpy as np
import sympy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import field3
from torus_lib import below_normal, kloosterman

below_normal()
out = open(os.path.join(HERE, "char3_lfunction_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

NMAX, JMAX = 14, 9
hist = {}                                                     # n -> (values K^2, multiplicities)
for n in range(1, NMAX + 1):
    F = field3.Field(n); K, err = kloosterman(F)
    assert err < 1e-3
    v, c = np.unique(K[::2].astype(np.int64) ** 2, return_counts=True)       # K(1, z^(2i)): the nonzero squares
    hist[n] = ([int(x) for x in v], [2 * int(x) for x in c])
    assert sum(hist[n][1]) == F.q - 1

def U_sum(j, n):
    """exact sum over x in F_(3^n)^* of U_2j(cos theta_x), U_2j(cos t) = sum_i (-1)^i C(2j-i, i) (4 cos^2 t)^(j-i)"""
    q = 3 ** n; vals, mult = hist[n]
    num = 0
    for v, m in zip(vals, mult):
        num += m * sum((-1) ** i * math.comb(2 * j - i, i) * v ** (j - i) * q ** i for i in range(j + 1))
    return Fraction(num, q ** j)

say("Frobenius on H^1_c for G_j = Sym^2j H (x) det^-j, the Legendre state's sheaf over F_3, from the exact sums over F_(3^n), n = 1..14")
say(f"{'j':>3} {'found dim':>10} {'2j - 2floor(j/3)':>17} {'2j + 1':>7} {'checks':>7}   weights 2 log_3 |alpha| of the eigenvalues")
allok = True
for j in range(1, JMAX + 1):
    s = [None] + [-U_sum(j, n) for n in range(1, NMAX + 1)]
    found = None
    for d in range(1, NMAX):
        e = [Fraction(1)] + [Fraction(0)] * d
        for kk in range(1, d + 1):
            e[kk] = sum((-1) ** (i - 1) * e[kk - i] * s[i] for i in range(1, kk + 1)) / kk
        if all(sum((-1) ** (i - 1) * e[i] * s[nn - i] for i in range(1, d + 1)) == s[nn] for nn in range(d + 1, NMAX + 1)):
            found = (d, e); break
    pred = 2 * j - 2 * (j // 3)
    if found is None:
        say(f"{j:3d}   not found within {NMAX - 1}"); allok = False; continue
    d, e = found
    T = sympy.symbols("T")                                    # the exact polynomial with the eigenvalues as roots, factored over Q,
    poly = sympy.Poly([sympy.Rational(((-1) ** i * e[i]).numerator, ((-1) ** i * e[i]).denominator) for i in range(d + 1)], T)
    w = []                                                    # so each factor is squarefree and its roots are well conditioned
    for fac, mult in poly.factor_list()[1]:
        for r in fac.nroots(n=40):
            w += [2 * float(sympy.log(sympy.Abs(r), 3).evalf(40))] * mult
    w.sort()
    n_low = sum(abs(x + 2 * j) < 1e-6 for x in w); n0 = sum(abs(x) < 1e-6 for x in w); n1 = sum(abs(x - 1) < 1e-6 for x in w)
    allok &= (d == pred) and (NMAX - d >= 2) and (n_low, n0, n1) == (1, 2 * (j // 3) + 1, d - 2 * (j // 3) - 2)
    say(f"{j:3d} {d:10d} {pred:17d} {2 * j + 1:7d} {NMAX - d:7d}   " + " ".join(f"{x:+.3f}" for x in w))
say()
say("the first d power sums predict every later one exactly (Fractions); the weights are at most 1, as Deligne's theorem says")
assert allok
say("the dimension is 2j - 2 floor(j/3) for j = 1 .. 9, with one eigenvalue of weight -2j, 2 floor(j/3) + 1 of weight 0 and"
    " the rest, 2j - 4 floor(j/3) - 2, of weight 1 (as expected from the unipotent block at 0 and the tame pieces at infinity)")
