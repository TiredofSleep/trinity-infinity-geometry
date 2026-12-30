"""An exact check of the dimension count on the turn face, for one sheaf: the fixed vector of the non-split torus of
SL(2, F_3), in characteristic 3 (HECKE_RESULT.md, Theorem 2').  The stretch face's twin is ../char3_lfunction.py.

At q = 3 the torus is generated with d = -1, and the fixed vector's circle values are K(m) = sum_r sigma(1 + r^2) psi(m r)
= sign * Kl(1, -m^2) (hecke_proof_out.txt, section C: Kl(1, m^2/(4d)), and 4d = -1 in characteristic 3).  The function
r -> sigma(1 + r^2) is the trace function of one sheaf over F_3, and over F_(3^n) its trace is sigma_n(1 + r^2), so
over F_(3^n) the same sheaf has circle values Kl_n(1, -m^2): b = -m^2 runs over the nonsquares of F_(3^n) (each twice)
when n is odd (there -1 is a nonsquare, and the sheaf is the fixed vector of F_(3^n)'s own non-split torus) and over
the nonzero squares when n is even (there it takes the Legendre state's values).  Kl is a whole number in
characteristic 3, so every sum below is an exact rational.

G_j = Sym^2j(G) (x) det(G)^-j has trace U_2j(cos theta_m) at m, and H^0_c = H^2_c = 0, so
    s_n = - sum_{m in F_(3^n)^*} U_2j(cos theta_m) = the sum of the n-th powers of Frobenius's eigenvalues on H^1_c.
From s_1 .. s_14 (fields up to 3^14), Newton's identities find the smallest d for which s_1 .. s_d predict every later s_n
exactly; that d is dim H^1_c.  The slope count at infinity predicts 2j - 2 floor(j/3): at infinity
G = L_psi(m/delta) (x) tame + L_psi(-m/delta) (x) tame, and det G is tame, so G_j is the sum over i = -j .. j of
L_psi(2 i m/delta) (x) tame, wild exactly when 3 does not divide i.
Run from this folder:  python -I -B -X utf8 turn_lfunction.py      (writes turn_lfunction_out.txt)"""
import math, os, sys
from fractions import Fraction
import numpy as np
import sympy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import field3
from torus_lib import below_normal, kloosterman

below_normal()
out = open(os.path.join(HERE, "turn_lfunction_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n")

NMAX, JMAX = 14, 9
hist = {}                                                     # n -> (values Kl^2, multiplicities) over b = -m^2
for n in range(1, NMAX + 1):
    F = field3.Field(n); K, err = kloosterman(F)
    assert err < 1e-3
    q = F.q
    off = ((q - 1) // 2) % 2                                  # -1 = z^((q-1)/2), so -m^2 = z^((q-1)/2 + 2i)
    v, c = np.unique(K[off::2].astype(np.int64) ** 2, return_counts=True)
    hist[n] = ([int(x) for x in v], [2 * int(x) for x in c])
    assert sum(hist[n][1]) == q - 1

def U_sum(j, n):
    """exact sum over m in F_(3^n)^* of U_2j(cos theta_m), U_2j(cos t) = sum_i (-1)^i C(2j-i, i) (4 cos^2 t)^(j-i)"""
    q = 3 ** n; vals, mult = hist[n]
    num = 0
    for v, m in zip(vals, mult):
        num += m * sum((-1) ** i * math.comb(2 * j - i, i) * v ** (j - i) * q ** i for i in range(j + 1))
    return Fraction(num, q ** j)

say("rung 1 over F_(3^n): sum_m U_2(cos theta_m) = 1 - 3^-n for odd n (the turn's Pythagoras), -1 - 3^-n for even n")
r1 = [U_sum(1, n) for n in range(1, NMAX + 1)]
r1_ok = all(r1[n - 1] == (Fraction(1) if n % 2 else Fraction(-1)) - Fraction(1, 3 ** n) for n in range(1, NMAX + 1))
say("  " + " ".join(f"{str(x)}" for x in r1[:6]) + "  ...   " + ("exact at every n" if r1_ok else "FAIL"))
say()
say("Frobenius on H^1_c for G_j = Sym^2j G (x) det^-j, the turn's fixed-vector sheaf over F_3, from the exact sums over"
    " F_(3^n), n = 1..14")
say(f"{'j':>3} {'found dim':>10} {'2j - 2floor(j/3)':>17} {'2j + 1':>7} {'checks':>7}   weights 2 log_3 |alpha| of the eigenvalues"
    f"   [signs of the real ones]")
allok = r1_ok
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
    T = sympy.symbols("T")
    poly = sympy.Poly([sympy.Rational(((-1) ** i * e[i]).numerator, ((-1) ** i * e[i]).denominator) for i in range(d + 1)], T)
    w, signs = [], []
    for fac, mult in poly.factor_list()[1]:
        for r in fac.nroots(n=40):
            w += [2 * float(sympy.log(sympy.Abs(r), 3).evalf(40))] * mult
            if abs(sympy.im(r)) < 1e-30:
                signs += ["+" if sympy.re(r) > 0 else "-"] * mult
    w.sort()
    n_low = sum(abs(x + 2 * j) < 1e-6 for x in w); n0 = sum(abs(x) < 1e-6 for x in w); n1 = sum(abs(x - 1) < 1e-6 for x in w)
    allok &= (d == pred) and (NMAX - d >= 2) and (n_low, n0, n1) == (1, 2 * (j // 3) + 1, d - 2 * (j // 3) - 2)
    say(f"{j:3d} {d:10d} {pred:17d} {2 * j + 1:7d} {NMAX - d:7d}   " + " ".join(f"{x:+.3f}" for x in w)
        + f"   [{''.join(sorted(signs))}]")
say()
say("the first d power sums predict every later one exactly (Fractions); the weights are at most 1, as Deligne's theorem says")
assert allok
say("the dimension is 2j - 2 floor(j/3) for j = 1 .. 9, with one eigenvalue of weight -2j (the unipotent block at 0),"
    " 2 floor(j/3) + 1 of weight 0 (the tame pieces at infinity) and the rest, 2j - 4 floor(j/3) - 2, of weight 1:"
    " the same count as the stretch face's Legendre state (../char3_lfunction_out.txt)")
