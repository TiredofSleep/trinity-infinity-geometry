"""Direction 3, extend 1: why the Markov gap of the three-qutrit code is zero on exactly 12 messages.
The code (the paper that introduced the code, Cleve, Gottesman and Lo 1999): message psi = (c0, c1, c2) goes to
sum_j c_j |j~>, |j~> = (1/sqrt 3) sum_k |k, k+j, k+2j> (mod 3), the same code words as scripts/d3_markov_gap.py.

Argument (checked below, symbolically where it is algebra and numerically where it is a claim about all messages):
 (a) every one-qutrit marginal of every code word is I/3;
 (b) zero Markov gap means a sum of triangle states (Zou, Siva, Soejima, Mong and Zaletel 2021). With all one-qutrit
     marginals I/3, every block has the same dimension d in each part and each part is maximally mixed in it, so the
     three links have equal Schmidt rank x with d = x^2. With d <= 3 that forces d = 1: three blocks, so the state is
     (1/sqrt 3) sum_m |a_m>|b_m>|c_m> for three orthonormal bases (GHZ type). Then the support V of rho_AB is spanned
     by the product vectors a_m (x) b_m;
 (c) V = span of w_l = <l|_C (code word), and as 3x3 matrices sum_l t_l w_l = M(t) below. M(t) has rank 1 only if,
     for some i, (P, Q) = (t_j t_k, t_i^2) solves three linear equations whose coefficient matrix K(c) must then have
     rank <= 1. The 2x2 minors of K(c) are c2(c0^3 - c1^3), c1(c0^3 - c2^3), c0(c1^3 - c2^3): all zero exactly for the
     3 basis messages and the 9 messages (1, w^a, w^b)/sqrt 3 (w = exp(2 pi i/3)), the four mutually unbiased bases;
 (d) those 12 are stabilizer states and their code words have gap 0 (checked numerically below).
So the gap is zero on exactly these 12 messages. For every other message the support of rho_AB contains no product
vector at all, so rho_AB is entangled (range criterion). Not claimed as new: (b) is the cited theorem plus a dimension
count, and (c) is a few lines of algebra.
"""
import itertools
import numpy as np
import sympy as sp

w = sp.exp(2 * sp.pi * sp.I / 3)
t = sp.symbols("t0:3"); c = sp.symbols("c0:3")
fails = []

# the code tensor T[a, b, cc] = sum_j c_j [b = a + j, cc = a + 2j] / sqrt 3 (the 1/sqrt 3 is dropped in the algebra)
T = [[[sp.S(0) + sum(c[j] for j in range(3) if (b - a) % 3 == j and (cc - a) % 3 == (2 * j) % 3) for cc in range(3)]
      for b in range(3)] for a in range(3)]

# (a) one-qutrit marginals, for symbolic messages (cross terms vanish identically)
cb = sp.symbols("cb0:3")                                 # stands for the complex conjugates
conj = {c[j]: cb[j] for j in range(3)}
rhoA = sp.Matrix(3, 3, lambda a, a2: sp.expand(sum(T[a][b][k] * T[a2][b][k].subs(conj) for b in range(3) for k in range(3))))
rhoB = sp.Matrix(3, 3, lambda b, b2: sp.expand(sum(T[a][b][k] * T[a][b2][k].subs(conj) for a in range(3) for k in range(3))))
rhoC = sp.Matrix(3, 3, lambda k, k2: sp.expand(sum(T[a][b][k] * T[a][b][k2].subs(conj) for a in range(3) for b in range(3))))
norm = sum(c[j] * cb[j] for j in range(3))
ok_a = all((r - norm * sp.eye(3)).expand() == sp.zeros(3, 3) for r in (rhoA, rhoB, rhoC))
print(f"(a) every one-qutrit marginal is (|c0|^2+|c1|^2+|c2|^2) I / 3, identically in c: {ok_a}")
ok_a or fails.append("a")

# (c) M(t) = sum_l t_l <l|_C (code word), as a 3x3 matrix in (A, B)
M = sp.Matrix(3, 3, lambda a, b: sum(t[l] * T[a][b][l] for l in range(3)))
print("(c) M(t) =", M.tolist())
minors = [sp.expand(M[r1, k1] * M[r2, k2] - M[r1, k2] * M[r2, k1])
          for r1, r2 in itertools.combinations(range(3), 2) for k1, k2 in itertools.combinations(range(3), 2)]
K = [(c[0] ** 2, -c[1] * c[2]), (c[1] ** 2, -c[0] * c[2]), (c[2] ** 2, -c[0] * c[1])]   # rows act on (P, Q)
forms = set()
for i in range(3):
    j, k = [x for x in range(3) if x != i]
    P, Q = t[j] * t[k], t[i] ** 2
    for (kp, kq) in K:
        forms.add(sp.expand(kp * P + kq * Q)); forms.add(sp.expand(-(kp * P + kq * Q)))
covered = all(m in forms for m in minors)
print(f"    each of the 9 minors is K-row . (t_j t_k, t_i^2) for some i and row (up to sign): {covered}")
covered or fails.append("c-forms")
pairs = {}
for m in minors:
    for i in range(3):
        j, k = [x for x in range(3) if x != i]
        for r, (kp, kq) in enumerate(K):
            f = sp.expand(kp * t[j] * t[k] + kq * t[i] ** 2)
            if m in (f, -f):
                pairs.setdefault((r, i), []).append(m)
onto = len(pairs) == 9 and all(len(v) == 1 for v in pairs.values())
print(f"    and the 9 minors meet all 9 (row, i) pairs, one each: {onto}  (so rank M(t) <= 1 with t != 0 gives K(c) v = 0"
      f" for a nonzero v = (t_j t_k, t_i^2), i.e. rank K(c) <= 1)")
onto or fails.append("c-onto")
Kmin = [sp.factor(K[r][0] * K[s][1] - K[r][1] * K[s][0]) for r, s in [(0, 1), (0, 2), (1, 2)]]
print("    2x2 minors of K(c):", Kmin)
# solve K-minors = 0 projectively: c0 = 1 (when c0 != 0), then c0 = 0, c1 = 1, then c = (0, 0, 1)
sols = []
for fix in ({c[0]: 1}, {c[0]: 0, c[1]: 1}, {c[0]: 0, c[1]: 0, c[2]: 1}):
    eqs = [sp.expand(m.subs(fix)) for m in Kmin]; free = [v for v in c if v not in fix]
    if not free:
        if all(e == 0 for e in eqs):
            sols.append(tuple(fix[v] for v in c))
        continue
    for s in sp.solve([e for e in eqs if e != 0], free, dict=True):
        if any(v not in s for v in free):
            raise SystemExit(f"a family of solutions: {s}")
        sols.append(tuple(sp.nsimplify(fix.get(v, s.get(v))) for v in c))
sols = sorted(set(sols), key=str)
num = [np.array([complex(sp.N(x)) for x in v]) for v in sols]
mub = [np.eye(3)[i] for i in range(3)] + [np.array([1, np.exp(2j * np.pi * a / 3), np.exp(2j * np.pi * b / 3)])
                                          for a in range(3) for b in range(3)]
same = lambda u, v: abs(abs(np.vdot(u, v)) - np.linalg.norm(u) * np.linalg.norm(v)) < 1e-12
match = len(num) == 12 and all(any(same(u, v) for v in mub) for u in num) and all(any(same(u, v) for u in num) for v in mub)
print(f"    projective solutions: {len(sols)}; equal to the 12 vectors of the four mutually unbiased bases: {match}")
match or fails.append("c-solutions")

# numerical side: gap (as in d3_markov_gap.py), support V of rho_AB, best overlap of V with product vectors
def S(r):
    e = np.linalg.eigvalsh(r); e = e[e > 1e-13]; return float(-(e * np.log2(e)).sum())
def gap(psi):
    Tn = psi.reshape(3, 3, 3); rAB = np.einsum("abc,xyc->abxy", Tn, Tn.conj()).reshape(9, 9)
    rA = np.einsum("abc,xbc->ax", Tn, Tn.conj()); rB = np.einsum("abc,ayc->by", Tn, Tn.conj())
    I = S(rA) + S(rB) - S(rAB); e, v = np.linalg.eigh(rAB); e = np.clip(e, 0, None)
    Mp = ((v * np.sqrt(e)) @ v.conj().T).reshape(3, 3, 3, 3)
    return S(np.einsum("abxy,cbzy->axcz", Mp, Mp.conj()).reshape(9, 9)) - I
Ln = np.zeros((3, 27), complex)
for j in range(3):
    for k in range(3):
        Ln[j, np.ravel_multi_index((k, (k + j) % 3, (k + 2 * j) % 3), (3, 3, 3))] = 1 / np.sqrt(3)
code = lambda cv: (cv / np.linalg.norm(cv)) @ Ln
def best_product_overlap(psi, rng, starts=20, iters=300):
    Tn = psi.reshape(3, 3, 3); rAB = np.einsum("abc,xyc->abxy", Tn, Tn.conj()).reshape(9, 9)
    e, v = np.linalg.eigh(rAB); P = v[:, e > 1e-9] @ v[:, e > 1e-9].conj().T; P4 = P.reshape(3, 3, 3, 3); best = 0.0
    for _ in range(starts):
        u = rng.normal(size=3) + 1j * rng.normal(size=3); u /= np.linalg.norm(u)
        x = rng.normal(size=3) + 1j * rng.normal(size=3); x /= np.linalg.norm(x)
        for _ in range(iters):                                  # alternating maximisation of <u x|P|u x>
            Bm = np.einsum("a,abcd,c->bd", u.conj(), P4, u); x = np.linalg.eigh(Bm)[1][:, -1]
            Am = np.einsum("b,abcd,d->ac", x.conj(), P4, x); u = np.linalg.eigh(Am)[1][:, -1]
        best = max(best, float(np.real(np.vdot(np.kron(u, x), P @ np.kron(u, x)))))
    return best
rng = np.random.default_rng(20261224)
g12 = [gap(code(v)) for v in mub]; o12 = [best_product_overlap(code(v), rng, 6, 100) for v in mub]
print(f"(d) the 12 messages: largest |gap| {max(abs(g) for g in g12):.2e} bits; product vector in V (overlap 1): "
      f"smallest best overlap {min(o12):.12f}")
max(abs(g) for g in g12) < 1e-9 or fails.append("d")
gr, orr = [], []
for _ in range(200):
    cv = rng.normal(size=3) + 1j * rng.normal(size=3); gr.append(gap(code(cv))); orr.append(best_product_overlap(code(cv), rng, 10, 200))
print(f"    200 random messages: smallest gap {min(gr):.4f} bits; largest best overlap of V with a product vector "
      f"{max(orr):.6f} (< 1: no product vector in V)")
(min(gr) > 0 and max(orr) < 1 - 1e-6) or fails.append("random")
near = []
for v in mub[:4]:
    for eps in (1e-1, 1e-2, 1e-3):
        dv = rng.normal(size=3) + 1j * rng.normal(size=3); near.append((eps, gap(code(v / np.linalg.norm(v) + eps * dv / np.linalg.norm(dv)))))
print("    near the 12 (distance eps): " + "; ".join(f"eps {e:g}: gap {g:.2e}" for e, g in near[:6]) + " ...")
all(g > 0 for _, g in near) or fails.append("near")
print("ALL CHECKS PASS" if not fails else f"FAILED: {fails}")
