"""lines.py -- the 27 lines on the fibre surfaces of a cubic-phase state, and where the Wigner zeros fall (2027-01-01)

LINES.md.  For a smooth ternary cubic f3 with curve E: f3 = 0 and a_p = p + 1 - #E(F_p), put N_b(c) = #{z in F_p^3 :
2 f3(z) + b.z = c}, so that Phi(b) = sum_c N_b(c) omega^c.  The projective closure of that fibre is the cubic surface
X_(b,c): 2 f3(z) + (b.z) w^2 - c w^3 = 0, whose plane w = 0 cuts out E.  T(b,c) = (N_b(c) - p^2 - a_p)/p is an integer,
and when X_(b,c) is smooth it is the trace of Frobenius on the E6 part of the Picard lattice, read off the 27 lines.
Phi(b)/p = sum_c T(b,c) omega^c, so b is a zero exactly when every fibre has trace 0.  Counting on the lines through the
origin gives two identities: T(b,0) + T(nu b,0) = 2(r_b - 1) (the Eckardt fibre; r_b = #(L_b cap E)(F_p), L_b the line
b.z = 0 of the plane) and sum_(mu != 0) T(mu b, c) = M_b(c) - p - a_p - T(0,c).  From them: at p = 1 mod 3 no line through
the origin lies in the zero set.

Part A  W(E6) on the 27 lines: the pairs (trace on E6, rational lines); the traces of the elements fixing a tritangent trio,
        by their action on it, with and without the Eckardt involution; the Frobenius weights det(p - a_p w + w^2).
Part B  the dictionary at 7 and 13, on the supersingular states and nine ordinary ones at each prime: T integral, Phi(b)/p =
        sum_c T omega^c, the critical values of z -> 2 f3(z) + b.z (the singular fibres) from the Jacobian algebra, the
        rational lines of every fibre (by a formula and by brute force), the pairs (T, lines), and the distribution of T.
        After the run: the mean of T^2 over all p^4 fibres is exactly (p - 1)/p + a_p^2/p^2 (Parseval); and the rational
        lines of each fibre over b = 0 (w^3 = (2/c) f3) are the three over each rational flex P of E whose value f3(Q),
        at a rational point Q != P of the flex tangent, is (2/c)^(-1) times a cube.
Part C  the two identities at 7, 13 and 19, and the Eckardt fibre's traces by line type.
Part D  the zeros at 7, 13 and 19 by line type: half-lines, no full lines, tau_b and t_chi, the value at b = 0.
Part E  the supersingular states at 31, 37, 43, 61, 67, 73, 79 and 97: zeros by an exact test, full lines, |t_chi|.
Part F  (after the run) p = 2 mod 3, where the argument of Part D has no cubic character: the supersingular states at 5, 11,
        17 and 23, their full lines of zeros, and the Eckardt identity (every full line meets E in one rational point).
Part G  (after the run) |t_chi|^2 = the number of rational flexes of E: every smooth Weierstrass curve at 7, 13, 19, 31,
        37 and 43 (there it is #E(F_p)[3], and t_chi = 1 on the supersingular ones), and 300 random smooth ternary cubics
        at each of 7, 13, 19 and 31, whose rational flexes' values c_P (f3 = c_P l^3 on the flex tangent) lie in one
        cube class.
Run from this folder:  python -I -B -X utf8 lines.py   (writes lines_out.txt; below-normal priority, one process)
"""
import cmath, itertools, math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from torus_lib import below_normal
from ccz import grid, index, root, poly_eval, poly_grad, legendre, cube_classes, nonsquare

PB = (7, 13)
PC = (7, 13, 19)
PE = (31, 37, 43, 61, 67, 73, 79, 97)
PF = (5, 11, 17, 23)                       # after the run: p = 2 mod 3, full lines of zeros
PGW = (7, 13, 19, 31, 37, 43)              # after the run: t_chi on every smooth Weierstrass curve
PGR = (7, 13, 19, 31)                      # after the run: t_chi on random smooth ternary cubics
MON3 = [(i, j, 3 - i - j) for i in range(4) for j in range(4 - i)]
TYPES = ("three", "one", "none", "tangent", "flex")
RPTS = {"three": 3, "one": 1, "none": 0, "tangent": 2, "flex": 1}
TRIO_OF = {"three": "fix", "one": "swap", "none": "cycle"}


# ------------------------------------------------------------------------------------------------- W(E6)
def we6():
    """W(E6) as 7x7 integer matrices on Pic = Z<L, E1..E6> (form diag(1, -1^6)), its action on the 27 lines, the traces on
    E6 = K-perp, the characteristic polynomials on E6, and a tritangent trio with its Eckardt involution"""
    Q = np.diag([1, -1, -1, -1, -1, -1, -1]).astype(np.int64)
    e = np.eye(7, dtype=np.int64)
    L = [e[i] for i in range(1, 7)]
    L += [e[0] - e[i] - e[j] for i, j in itertools.combinations(range(1, 7), 2)]
    L += [2 * e[0] - sum(e[k] for k in range(1, 7) if k != i) for i in range(1, 7)]
    L = np.array(L)
    K = -3 * e[0] + e[1:].sum(axis=0)
    assert len(L) == 27 and all(l @ Q @ l == -1 and l @ Q @ K == -1 for l in L)
    roots = [e[i] - e[i + 1] for i in range(1, 6)] + [e[0] - e[1] - e[2] - e[3]]
    gens = [np.eye(7, dtype=np.int64) + np.outer(a, a) @ Q for a in roots]
    seen = {np.eye(7, dtype=np.int8).tobytes(): np.eye(7, dtype=np.int64)}
    front = [np.eye(7, dtype=np.int64)]
    while front:
        nxt = []
        for M in front:
            for g in gens:
                N = g @ M
                k = N.astype(np.int8).tobytes()
                if k not in seen:
                    seen[k] = N; nxt.append(N)
        front = nxt
    G = np.array(list(seen.values()))
    code = lambda V: ((V + 4) * (9 ** np.arange(7))).sum(axis=-1)
    lc = code(L); order = np.argsort(lc)
    img = np.einsum("gij,lj->gli", G, L)
    perm = order[np.searchsorted(lc[order], code(img))]
    assert (lc[perm] == code(img)).all()
    tr = np.trace(G, axis1=1, axis2=2) - 1
    fix = (perm == np.arange(27)).sum(axis=1)
    cps = Counter()
    for M, t in zip(G, tr):
        c7 = np.round(np.poly(M.astype(float))).astype(np.int64)
        c6 = [int(c7[0])]                                     # divide by (x - 1): synthetic division, high to low
        for a in c7[1:-1]:
            c6.append(int(a) + c6[-1])
        assert int(c7[-1]) + c6[-1] == 0
        cps[(tuple(c6), int(t))] += 1
    dot = lambda a, b: int(L[a] @ Q @ L[b])
    trios = [c for c in itertools.combinations(range(27), 3) if all(dot(a, b) == 1 for a, b in itertools.combinations(c, 2))]
    T0 = trios[0]
    third = {}
    for t3 in trios:
        for a in t3:
            r = [x for x in t3 if x != a]
            third[(a, r[0])] = r[1]; third[(a, r[1])] = r[0]
    ip = []
    for m in range(27):
        if m in T0:
            ip.append(m); continue
        li = [l for l in T0 if dot(l, m) == 1]
        assert len(li) == 1
        ip.append(third[(li[0], m)])
    gi = int(np.flatnonzero((perm == np.array(ip)).all(axis=1))[0])
    iota = G[gi]
    inT = (np.isin(perm[:, list(T0)], list(T0))).all(axis=1)
    moved = (perm[:, list(T0)] != np.array(T0)).sum(axis=1)
    kind = {0: "fix", 2: "swap", 3: "cycle"}
    trio = defaultdict(Counter)
    for g in np.flatnonzero(inT):
        trio[kind[int(moved[g])]][(int(tr[g]), int(np.trace(G[g] @ iota)) - 1)] += 1
    return dict(order=len(G), pairs=Counter(zip(tr.tolist(), fix.tolist())), trios=len(trios), trio=trio,
                iota=(int(tr[gi]), int(fix[gi])), cps=cps)


def trace_dist(cps, p=None, ap=0):
    """the distribution of the trace on E6: uniform on W(E6) (p None), or weighted by det(p - a_p w + w^2) = |chi_w(alpha)|^2,
    alpha a root of x^2 - a_p x + p (the number of E6-structures on E with Frobenius w)"""
    d = Counter()
    for (c6, t), n in cps.items():
        if p is None:
            d[t] += n
        else:
            alpha = (ap + cmath.sqrt(ap * ap - 4 * p)) / 2
            d[t] += n * round(abs(np.polyval(c6, alpha)) ** 2)
    s = sum(d.values())
    return {t: v / s for t, v in sorted(d.items())}


def partA(say):
    say("Part A. W(E6) on the 27 lines of a smooth cubic surface")
    t0 = time.time()
    W = we6()
    ok = W["order"] == 51840 and len(W["pairs"]) == 19 and W["trios"] == 45 and W["iota"] == (-2, 3)
    say(f"  order {W['order']}; pairs (trace on E6, fixed lines): {len(W['pairs'])}; tritangent trios: {W['trios']}; "
        f"the Eckardt involution: trace {W['iota'][0]}, fixed lines {W['iota'][1]}")
    for t in sorted({t for t, f in W["pairs"]}):
        say(f"    trace {t:+d}: " + ", ".join(f"{f} lines ({W['pairs'][(t, f)]})" for tt, f in sorted(W["pairs"]) if tt == t))
    say("  elements fixing the trio, by their action on it: traces of F and of F iota (iota the Eckardt involution)")
    sizes = {"fix": 192, "swap": 576, "cycle": 384}
    for k in ("fix", "swap", "cycle"):
        cnt = W["trio"][k]; n = sum(cnt.values())
        ok &= n == sizes[k]
        ts = sorted({a for a, b in cnt}); z = sum(v for (a, b), v in cnt.items() if a == 0)
        both = sum(v for (a, b), v in cnt.items() if a == 0 and b == 0)
        tf = sorted({(a + b) for a, b in cnt})
        say(f"    {k:5s}: {n} elements; tr F in {ts}; tr F = 0 for {z} ({z / n:.4f}); tr F = tr F iota = 0 for {both}; "
            f"tr F + tr F iota = {tf}")
    ok &= all(sorted({a + b for a, b in W["trio"][k]}) == [2 * (r - 1)] for k, r in (("fix", 3), ("swap", 1), ("cycle", 0)))
    u = trace_dist(W["cps"])
    say("  the trace on E6: uniform " + ", ".join(f"{t:+d}: {v:.4f}" for t, v in u.items()))
    for p in PB:
        w = trace_dist(W["cps"], p, 0)
        say(f"  weighted by det(p + w^2) (a supersingular E) at p = {p}: " + ", ".join(f"{t:+d}: {v:.4f}" for t, v in w.items()))
    say(f"  characteristic polynomials on E6: {len({c for c, t in W['cps']})}   [{time.time() - t0:.0f} s]")
    say(f"  Part A holds: {ok}")
    say("")
    return ok, W


# ------------------------------------------------------------------------------------------------- the cubics
def weier(A, B, m):
    """m (y^2 z - x^3 - A x z^2 - B z^3), variables (x, y, z) = (z1, z2, z3), as in ccz.py"""
    return {(0, 2, 1): m, (3, 0, 0): -m, (1, 0, 2): -m * A, (0, 0, 3): -m * B}


def ap_of(A, B, p):
    return -sum(legendre(x ** 3 + A * x + B, p) for x in range(p))


def jinv(A, B, p):
    return 1728 * 4 * A ** 3 * pow((4 * A ** 3 + 27 * B * B) % p, -1, p) % p


def orbit_reps(p, want):
    """one (A, B) per orbit {(u^4 A, u^6 B)} (the change x -> u^2 x, y -> u^3 y, a Clifford equivalence) among the smooth
    curves with want(A, B)"""
    seen = set(); reps = []
    for A, B in itertools.product(range(p), repeat=2):
        if (4 * A ** 3 + 27 * B * B) % p == 0 or (A, B) in seen or not want(A, B):
            continue
        seen |= {(u ** 4 * A % p, u ** 6 * B % p) for u in range(1, p)}
        reps.append((A, B))
    return reps


def states(p, which):
    if which == "ss":
        reps = orbit_reps(p, lambda A, B: ap_of(A, B, p) == 0)
    else:
        nu = nonsquare(p)
        other = next((A, B) for A, B in itertools.product(range(1, p), repeat=2)
                     if (4 * A ** 3 + 27 * B * B) % p and ap_of(A, B, p) != 0 and jinv(A, B, p) not in (0, 1728 % p))
        reps = [(0, 1), (0, nu), other]
    return [(A, B, m) for A, B in reps for m in cube_classes(p)]


def proj_points(p):
    pts = [(1, y, z) for y in range(p) for z in range(p)] + [(0, 1, z) for z in range(p)] + [(0, 0, 1)]
    return np.array(pts, dtype=np.int64)


def cubic_char(p):
    """chi on F_p (chi(0) = 0): v^((p-1)/3) is 1, rho or rho^2 for rho = g^((p-1)/3), g a non-cube; chi = 1, zeta, zeta^2"""
    g = next(c for c in range(2, p) if pow(c, (p - 1) // 3, p) != 1)
    rho = pow(g, (p - 1) // 3, p)
    z3 = complex(-0.5, math.sqrt(3) / 2)
    tab = {1: 1 + 0j, rho: z3, rho * rho % p: z3 * z3}
    return np.array([0j] + [tab[pow(v, (p - 1) // 3, p)] for v in range(1, p)])


def plane_basis(b, p):
    i = next(k for k in range(3) if b[k] % p)
    inv = pow(int(b[i]), -1, p)
    out = []
    for j in range(3):
        if j != i:
            v = np.zeros(3, np.int64); v[j] = 1; v[i] = (-int(b[j]) * inv) % p
            out.append(v)
    return out


def line_data(f3, b, p, chi):
    """how L_b: b.z = 0 meets E: its type, r_b = the number of distinct rational points, and tau_b = sum chi(f3) over L_b"""
    u1, u2 = plane_basis(b, p)
    P1 = np.array([(s, 1) for s in range(p)] + [(1, 0)], dtype=np.int64)
    vals = poly_eval(f3, (P1[:, :1] * u1 + P1[:, 1:] * u2) % p, p)
    g = lambda s, t: int(poly_eval(f3, ((s * u1 + t * u2) % p)[None, :], p)[0])
    c3, c0, gp, gm = g(1, 0), g(0, 1), g(1, 1), g(1, p - 1)
    i2 = pow(2, -1, p)
    c1 = ((gp + gm) * i2 - c3) % p; c2 = ((gp - gm) * i2 - c0) % p
    disc = (c2 * c2 * c1 * c1 - 4 * c3 * c1 ** 3 - 4 * c2 ** 3 * c0 - 27 * c3 * c3 * c0 * c0 + 18 * c3 * c2 * c1 * c0) % p
    r = int((vals == 0).sum())
    if disc:
        typ = {3: "three", 1: "one", 0: "none"}[r]
    else:
        hess = [(c2 * c2 - 3 * c3 * c1) % p, (c2 * c1 - 9 * c3 * c0) % p, (c1 * c1 - 3 * c2 * c0) % p]
        typ = "flex" if not any(hess) else "tangent"
    assert r == RPTS[typ]
    return typ, r, complex(chi[vals].sum())


def rational_flexes(f3, p):
    """the rational flexes of E: f3 = 0, the points of P^2(F_p) where f3 and its Hessian both vanish (p >= 5)"""
    P2 = proj_points(p)
    H = [[poly_eval(h, P2, p) for h in poly_grad(g, 3)] for g in poly_grad(f3, 3)]
    det = (H[0][0] * (H[1][1] * H[2][2] - H[1][2] * H[2][1]) - H[0][1] * (H[1][0] * H[2][2] - H[1][2] * H[2][0])
           + H[0][2] * (H[1][0] * H[2][1] - H[1][1] * H[2][0])) % p
    return P2[(poly_eval(f3, P2, p) == 0) & (det == 0)]


def flex_value(f3, P, p):
    """f3 at a rational point Q != P of the flex tangent at P. On that line f3 = c_P l^3 with l vanishing at P, so f3(Q)
    and c_P lie in the same cube class"""
    n = np.array([int(poly_eval(g, P[None, :], p)[0]) for g in poly_grad(f3, 3)]) % p
    for v in plane_basis(n, p):
        if (np.cross(v, P) % p).any():
            return int(poly_eval(f3, v[None, :], p)[0])


def directions(p):
    """one nonzero b per line through the origin of F_p^3, and the index of each b != 0's direction"""
    dirs = proj_points(p)
    didx = np.full(p ** 3, -1, np.int64)
    for k, d in enumerate(dirs):
        for mu in range(1, p):
            didx[index((mu * d) % p, p)] = k
    return dirs, didx


# ------------------------------------------------------------------------------------------------- counts, lines, fibres
def N_table(F0, X, p):
    """N[b, c] = #{z : F0(z) + b.z = c} for every b in C order"""
    D = p ** 3; N = np.zeros((D, p), np.int64)
    ch = max(1, 4_000_000 // D)
    for s in range(0, D, ch):
        V = (F0[None, :] + X[s:s + ch] @ X.T) % p
        off = (np.arange(V.shape[0]) * p)[:, None]
        N[s:s + ch] = np.bincount((V + off).ravel(), minlength=V.shape[0] * p).reshape(V.shape[0], p)
    return N


def E_points(f3, p):
    P2 = proj_points(p)
    return P2[poly_eval(f3, P2, p) == 0]


def kernel_not(Te, e, p):
    """a vector u with Te.u = 0 that is not a multiple of e"""
    for v in plane_basis(Te, p):
        if (np.cross(v, e) % p).any():
            return v


def lines_formula(f3, p, X, Eps):
    """rational lines of every X_(b,c): a line meets w = 0 in one point e of E; through a rational e they are z0 + s e with
    z0 = t u (u in the kernel of grad f3(e), not a multiple of e) and 2 t^2 grad f3(u).e + b.e = 0; the fibre value is
    2 t^3 f3(u) + t b.u"""
    G = poly_grad(f3, 3)
    grad = lambda v: np.array([poly_eval(g, v[None, :], p)[0] for g in G]) % p
    L = np.zeros((p ** 3, p), np.int64); rows = np.arange(p ** 3)
    for e in Eps:
        u = kernel_not(grad(e), e, p)
        al = 2 * int(grad(u) @ e) % p
        f3u = int(poly_eval(f3, u[None, :], p)[0])
        be = (X @ e) % p; ga = (X @ u) % p
        for t in range(p):
            okt = (al * t * t + be) % p == 0
            cv = (2 * t ** 3 * f3u + t * ga) % p
            np.add.at(L, (rows[okt], cv[okt]), 1)
    return L


def lines_brute(F0, X, p, Eps):
    """the same by brute force: z0 + s e lies on the fibre iff F0(z0 + s e) - F0(z0) + s b.e = 0 at s = 1, 2, 3 (a cubic in
    s with no constant term; 12 != 0 mod p); each line is met p times"""
    L = np.zeros((p ** 3, p), np.int64)
    for e in Eps:
        Dl = np.stack([(F0[index(X + s * e, p)] - F0) % p for s in (1, 2, 3)])
        be = (X @ e) % p
        for beta in range(p):
            Zb = np.flatnonzero(((Dl + np.array([[1], [2], [3]]) * beta) % p == 0).all(axis=0))
            if not len(Zb):
                continue
            sel = np.flatnonzero(be == beta)
            vals = (F0[Zb][None, :] + X[sel] @ X[Zb].T) % p
            np.add.at(L, (np.repeat(sel, len(Zb)), vals.ravel()), 1)
    assert (L % p == 0).all()
    return L // p


MONS = [m for d in range(6, -1, -1) for m in sorted(((i, j, d - i - j) for i in range(d + 1) for j in range(d + 1 - i)),
                                                    reverse=True)]
MIDX = {m: k for k, m in enumerate(MONS)}
MONS4 = [m for m in MONS if sum(m) <= 4]


def rref_mod(A, p):
    A = A % p; nr, nc = A.shape; piv = []; r = 0
    for c in range(nc):
        if r == nr:
            break
        nz = np.flatnonzero(A[r:, c])
        if not len(nz):
            continue
        k = r + int(nz[0])
        if k != r:
            A[[r, k]] = A[[k, r]]
        A[r] = A[r] * pow(int(A[r, c]), -1, p) % p
        col = A[:, c].copy(); col[r] = 0
        A = (A - np.outer(col, A[r])) % p
        piv.append(c); r += 1
    return A[:r], piv


def charpoly_mod(A, p):
    """det(x - A) mod p, coefficients low to high: Hessenberg form by similarity, then the usual recurrence"""
    n = len(A); A = [[int(x) % p for x in row] for row in A]
    for j in range(n - 2):
        k = next((i for i in range(j + 1, n) if A[i][j]), None)
        if k is None:
            continue
        if k != j + 1:
            A[k], A[j + 1] = A[j + 1], A[k]
            for row in A:
                row[k], row[j + 1] = row[j + 1], row[k]
        inv = pow(A[j + 1][j], -1, p)
        for i in range(j + 2, n):
            f = A[i][j] * inv % p
            if f:
                A[i] = [(x - f * y) % p for x, y in zip(A[i], A[j + 1])]
                for row in A:
                    row[j + 1] = (row[j + 1] + f * row[i]) % p
    P = [[1]]
    for k in range(n):
        new = [(a - A[k][k] * b) % p for a, b in zip([0] + P[k], P[k] + [0])]
        prod = 1
        for i in range(k - 1, -1, -1):
            prod = prod * A[i + 1][i] % p
            co = A[i][k] * prod % p
            if co:
                for d, v in enumerate(P[i]):
                    new[d] = (new[d] - co * v) % p
        P.append(new)
    return P[n]


def det_mod(A, p):
    A = [[int(x) % p for x in row] for row in A]; n = len(A); d = 1
    for c in range(n):
        k = next((i for i in range(c, n) if A[i][c]), None)
        if k is None:
            return 0
        if k != c:
            A[c], A[k] = A[k], A[c]; d = -d
        d = d * A[c][c] % p
        inv = pow(A[c][c], -1, p)
        for i in range(c + 1, n):
            f = A[i][c] * inv % p
            if f:
                A[i] = [(x - f * y) % p for x, y in zip(A[i], A[c])]
    return d % p


def root_mults(cp, p):
    out = {}
    for c in range(p):
        q = cp[:]; k = 0
        while len(q) > 1:
            acc = 0; quo = []
            for a in q[::-1]:
                acc = (acc * c + a) % p; quo.append(acc)
            if quo.pop():
                break
            q = quo[::-1]; k += 1
        if k:
            out[c] = k
    return out


def critical_values(f3, b, p):
    """the critical values of phi = 2 f3 + b.z with multiplicity: the roots of the characteristic polynomial of
    multiplication by phi on F_p[z]/(grad phi), an algebra of dimension 8 (the leading forms 2 grad f3 have no common zero);
    its basis is read off the echelon form of all m.g_i of degree <= 6"""
    G = poly_grad(f3, 3)
    gens = []
    for i in range(3):
        g = {e: 2 * c % p for e, c in G[i].items()}
        g[(0, 0, 0)] = (g.get((0, 0, 0), 0) + int(b[i])) % p
        gens.append(g)
    rows = np.zeros((3 * len(MONS4), len(MONS)), np.int64)
    r = 0
    for m in MONS4:
        for g in gens:
            for e, c in g.items():
                rows[r, MIDX[(m[0] + e[0], m[1] + e[1], m[2] + e[2])]] += c
            r += 1
    R, piv = rref_mod(rows, p)
    ps = set(piv)
    std = [k for k in range(len(MONS)) if k not in ps]
    assert len(std) == 8 and all(sum(MONS[k]) <= 3 for k in std)
    phi = {e: 2 * c % p for e, c in f3.items()}
    for i in range(3):
        e = tuple(int(i == k) for k in range(3)); phi[e] = (phi.get(e, 0) + int(b[i])) % p
    M = np.zeros((8, 8), np.int64)
    for col, k in enumerate(std):
        m = MONS[k]; v = np.zeros(len(MONS), np.int64)
        for e, c in phi.items():
            v[MIDX[(m[0] + e[0], m[1] + e[1], m[2] + e[2])]] += c
        v %= p
        v = (v - v[piv] @ R) % p
        M[:, col] = v[std]
    return root_mults(charpoly_mod(M, p), p), M


# ------------------------------------------------------------------------------------------------- one state
def analyse(p, A, B, m, W, chi, dirs, didx, lines=True, crit=False, brute=False):
    f3 = weier(A, B, m); ap = ap_of(A, B, p)
    X = grid(p, 3); D = p ** 3
    F0 = 2 * poly_eval(f3, X, p) % p
    N = N_table(F0, X, p)
    num = N - p * p - ap
    res = dict(A=A, B=B, m=m, ap=ap, j=jinv(A, B, p), integral=bool((num % p == 0).all()))
    T = num // p
    Phi = D * np.fft.ifftn(root(F0, p).reshape(p, p, p)).reshape(D)
    w = np.exp(2j * np.pi * np.arange(p) / p)
    res["phi_err"] = float(np.abs(T @ w - Phi / p).max())
    zero = (N == N[:, :1]).all(axis=1)
    res["zero"] = zero; res["T"] = T
    res["fft_agree"] = bool(((np.abs(Phi) < 1e-6) == zero).all())
    res["zero_T"] = bool((T[zero] == 0).all())
    nu = nonsquare(p); inu = index((nu * X) % p, p)
    res["inu"] = inu
    # line data per direction
    ld = [line_data(f3, d, p, chi) for d in dirs]
    res["ld"] = ld
    typ = np.array([ld[didx[i]][0] if i else "" for i in range(D)], dtype=object)
    rb = np.array([ld[didx[i]][1] if i else 0 for i in range(D)])
    res["typ"] = typ
    nz = np.arange(1, D)
    # the Eckardt fibre
    res["eckardt"] = bool((T[nz, 0] + T[inu[nz], 0] == 2 * (rb[nz] - 1)).all())
    tset = W["trio"]; okset = True
    for i in nz:
        k = TRIO_OF.get(typ[i])
        if k is not None:
            okset &= T[i, 0] in {a for a, b in tset[k]}
    res["trio_traces"] = bool(okset)
    # the line sum
    Ssum = np.zeros((D, p), np.int64)
    for mu in range(1, p):
        Ssum += T[index((mu * X) % p, p)]
    ok_ls = True
    st = np.array([(s, t) for s in range(p) for t in range(p)], dtype=np.int64)
    for k, d in enumerate(dirs):
        u1, u2 = plane_basis(d, p)
        pts = (st[:, :1] * u1 + st[:, 1:] * u2) % p
        Mb = np.bincount(2 * poly_eval(f3, pts, p) % p, minlength=p)
        i = index(d[None, :], p)[0]
        ok_ls &= bool((Ssum[i] == Mb - p - ap - T[0]).all())
    res["line_sum"] = ok_ls
    # half-lines and full lines
    sq = sorted({k * k % p for k in range(1, p)})
    res["half"] = all(bool((zero[index((s * X) % p, p)] == zero).all()) for s in sq)
    res["full"] = int((zero[nz] & zero[inu[nz]]).sum())
    # tau_b and t_chi
    P2 = proj_points(p)
    tchi = complex(chi[poly_eval(f3, P2, p)].sum()) / p
    res["tchi"] = tchi
    taus_ok = True
    for typ_d, r, tau in ld:
        if typ_d in ("three", "one", "none"):
            taus_ok &= abs(abs(tau) ** 2 - p) < 1e-6
        elif typ_d == "flex":
            taus_ok &= abs(abs(tau) - p) < 1e-6
        else:
            taus_ok &= abs(tau) < 1e-6
    res["taus"] = taus_ok
    gch = complex((np.conj(chi) * w).sum())
    res["phi0"] = abs(Phi[0] - (-p * ap + 2 * p * (chi[2 % p] * gch * tchi).real)) < 1e-6
    # lines on every fibre
    if lines:
        Eps = E_points(f3, p)
        L = lines_formula(f3, p, X, Eps)
        res["L"] = L
        if brute:
            res["brute"] = bool((lines_brute(F0, X, p, Eps) == L).all())
    if crit:
        cv = []; mult_ok = True; tan_ok = True
        for i in range(D):
            rm, _ = critical_values(f3, X[i], p)
            cv.append(rm)
            mult_ok &= sum(rm.values()) <= 8
            if i:
                tan_ok &= (0 in rm) == (typ[i] in ("tangent", "flex"))
        # every rational critical point z is critical for b = -2 grad f3(z) with value -4 f3(z)
        G = poly_grad(f3, 3)
        bz = (-2 * np.stack([poly_eval(g, X, p) for g in G], axis=1)) % p
        cz = (-4 * poly_eval(f3, X, p)) % p
        ib = index(bz, p)
        ok_c = all(int(c) in cv[int(i)] for i, c in zip(ib, cz))
        res["crit"] = cv; res["crit_ok"] = bool(ok_c and mult_ok and tan_ok)
        res["crit_parts"] = (bool(ok_c), bool(mult_ok), bool(tan_ok))
    return res


def smooth_pairs(res, p):
    """(T, lines) at the smooth and at the singular fibres"""
    sm, sg = Counter(), Counter()
    for i in range(p ** 3):
        for c in range(p):
            pair = (int(res["T"][i, c]), int(res["L"][i, c]))
            (sg if c in res["crit"][i] else sm)[pair] += 1
    return sm, sg


# ------------------------------------------------------------------------------------------------- parts
def charpoly_selftest(rng, p):
    for _ in range(20):
        A = rng.integers(0, p, (8, 8))
        cp = charpoly_mod(A.tolist(), p)
        for c in range(p):
            v = 0
            for a in cp[::-1]:
                v = (v * c + a) % p
            if v != det_mod((c * np.eye(8, dtype=np.int64) - A).tolist(), p):
                return False
    return True


def tv(a, b):
    return 0.5 * sum(abs(a.get(t, 0) - b.get(t, 0)) for t in set(a) | set(b))


def partB(say, W):
    say("Part B. The dictionary at 7 and 13: counts, singular fibres, rational lines, (T, lines) pairs")
    rng = np.random.default_rng(20270101)
    ok = True
    pairs = set(W["pairs"])
    for p in PB:
        t0 = time.time()
        st = charpoly_selftest(rng, p)
        ok &= st
        chi = cubic_char(p); dirs, didx = directions(p)
        uni = trace_dist(W["cps"])
        pooled = {"ss": Counter(), "ord": Counter()}; wmix = {"ss": Counter(), "ord": Counter()}
        say(f"  p = {p}: characteristic polynomial mod p checked on 20 random 8x8 matrices: {st}")
        for which in ("ss", "ord"):
            for A, B, m in states(p, which):
                r = analyse(p, A, B, m, W, chi, dirs, didx, lines=True, crit=True, brute=True)
                sm, sg = smooth_pairs(r, p)
                bad = {k: v for k, v in sm.items() if k not in pairs}
                msq = int((r["T"] ** 2).sum()) == (p - 1) * p ** 3 + p * p * r["ap"] ** 2      # after the run (Parseval)
                f3 = weier(A, B, m)                                                          # after the run (the flexes)
                fv = [flex_value(f3, P, p) for P in rational_flexes(f3, p)]
                flx = all(int(r["L"][0, c]) == 3 * sum(abs(chi[2 * pow(c, -1, p) * v % p] - 1) < 1e-9 for v in fv)
                          for c in range(1, p))
                good = (r["integral"] and r["phi_err"] < 1e-6 and r["fft_agree"] and r["zero_T"] and r["crit_ok"]
                        and r["brute"] and not bad and msq and flx)
                ok &= good
                nsing = sum(sg.values())
                say(f"    {which:3s} A={A:2d} B={B:2d} m={m:2d} j={r['j']:2d} a_p={r['ap']:+d}: zeros {int(r['zero'].sum()):3d}; "
                    f"T integral {r['integral']}, Phi/p = sum T omega^c (err {r['phi_err']:.1e}), zeros have T = 0 "
                    f"{r['zero_T']}; singular fibres {nsing} of {p ** 4} (checks {r['crit_parts']}); lines formula = brute "
                    f"force {r['brute']}; smooth (T, lines) outside W(E6): {sum(bad.values())}; "
                    f"mean T^2 = (p-1)/p + a_p^2/p^2 {msq}; rational flexes {len(fv)}, lines over b = 0 from them {flx}")
                if sg:
                    say(f"        at the singular fibres (T, lines): " + ", ".join(f"{k}: {v}" for k, v in sorted(sg.items())))
                hist = Counter()
                for (t, l), v in sm.items():
                    hist[t] += v
                pooled[which] += hist
                wd = trace_dist(W["cps"], p, r["ap"]); n = sum(hist.values())
                for t, v in wd.items():
                    wmix[which][t] += v * n
        for which in ("ss", "ord"):
            h = pooled[which]; n = sum(h.values())
            emp = {t: v / n for t, v in sorted(h.items())}
            wd = {t: v / n for t, v in wmix[which].items()}
            say(f"    pooled smooth fibres ({which}, {n}): T distribution " + ", ".join(f"{t:+d}: {v:.4f}" for t, v in emp.items()))
            say(f"      total variation to uniform W(E6) {tv(emp, uni):.4f}; to W(E6) weighted by det(p - a_p w + w^2) "
                f"{tv(emp, wd):.4f}")
        say(f"    [{time.time() - t0:.0f} s]")
    say(f"  Part B holds: {ok}")
    say("")
    return ok


def partCD(say, W):
    say("Parts C and D. The Eckardt fibre, the line sum, and the zeros by line type at 7, 13 and 19")
    okC = okD = True
    for p in PC:
        t0 = time.time()
        chi = cubic_char(p); dirs, didx = directions(p)
        for A, B, m in states(p, "ss"):
            r = analyse(p, A, B, m, W, chi, dirs, didx, lines=True)
            okC &= r["eckardt"] and r["trio_traces"] and r["line_sum"] and r["integral"]
            zero = r["zero"]; typ = r["typ"]; T = r["T"]; inu = r["inu"]; L = r["L"]
            half = (p - 1) // 2
            by = Counter()
            for i in np.flatnonzero(zero):
                if i:
                    by[typ[i]] += 1
            three_ok = all(T[inu[i], 0] == 4 and L[inu[i], 0] == 15 for i in np.flatnonzero(zero) if i and typ[i] == "three")
            okD &= r["fft_agree"] and r["half"] and r["full"] == 0 and r["taus"] and r["phi0"] and three_ok
            say(f"  p={p:2d} A={A:2d} B={B:2d} m={m:2d} j={r['j']:2d}: Eckardt {r['eckardt']}, trio traces {r['trio_traces']}, "
                f"line sum {r['line_sum']}; zeros {int(zero.sum()):3d} (b = 0: {bool(zero[0])}), half-lines {r['half']}, "
                f"full lines {r['full']}; |tau|^2 = p etc. {r['taus']}; t_chi = {r['tchi'].real:+.4f}{r['tchi'].imag:+.4f}i "
                f"(|t| {abs(r['tchi']):.4f}); Phi(0) formula {r['phi0']}")
            lt = Counter(x[0] for x in r["ld"])
            say("      zero half-lines by line type: " + ", ".join(f"{t} {by[t] // half} of {2 * lt[t]}" for t in TYPES)
                + f"; three-point zeros with T(nu b, 0) = 4 and 15 lines: {three_ok}")
        say(f"    [{time.time() - t0:.0f} s]")
    say(f"  Part C holds: {okC}")
    say(f"  Part D holds: {okD}")
    say("")
    return okC, okD


def partE(say):
    say("Part E. The supersingular states at larger primes: zeros by an exact test, full lines, |t_chi|")
    ok = True
    for p in PE:
        t0 = time.time()
        X = grid(p, 3); D = p ** 3
        chi = cubic_char(p); nu = nonsquare(p); inu = index((nu * X) % p, p)
        P2 = proj_points(p)
        reps = orbit_reps(p, lambda A, B: ap_of(A, B, p) == 0)
        js = sorted({jinv(A, B, p) for A, B in reps})
        nzs = 0; nst = 0; tabs = []; minr = 1e9; agree = True
        for A, B in reps:
            for m in cube_classes(p):
                f3 = weier(A, B, m)
                F0 = 2 * poly_eval(f3, X, p) % p
                Phi = D * np.fft.ifftn(root(F0, p).reshape(p, p, p)).reshape(D)
                aP = np.abs(Phi)
                cand = np.flatnonzero(aP < 0.05 * p)
                zero = np.zeros(D, bool)
                for i in cand:
                    Nb = np.bincount((F0 + X @ X[i]) % p, minlength=p)
                    zero[i] = bool((Nb == Nb[0]).all())
                agree &= bool(((aP < 1e-6) == zero).all())
                nzs += int(zero.sum()); nst += 1
                if zero.any():
                    ok &= int((zero[1:] & zero[inu[1:]]).sum()) == 0
                minr = min(minr, float(aP.min()) / p)
                tabs.append(abs(complex(chi[poly_eval(f3, P2, p)].sum()) / p))
        ok &= agree
        say(f"  p = {p}: supersingular j in {js}; {len(reps)} curves up to u^4, u^6 scaling, {nst} states; zeros {nzs}; "
            f"exact test agrees with the FFT {agree}; smallest |Phi(b)|/p {minr:.2e}; |t_chi| in "
            f"{sorted({round(t, 6) for t in tabs})}   [{time.time() - t0:.0f} s]")
    say(f"  Part E holds: {ok}")
    say("")
    return ok


def partF(say):
    say("Part F (after the run). p = 2 mod 3: full lines of zeros on the supersingular states")
    ok = True
    for p in PF:
        t0 = time.time()
        X = grid(p, 3); nu = nonsquare(p); inu = index((nu * X) % p, p)
        dirs, didx = directions(p)
        dummy = np.ones(p, complex); dummy[0] = 0            # no cubic character when p = 2 mod 3; tau_b is not used here
        for A, B in orbit_reps(p, lambda A, B: ap_of(A, B, p) == 0):
            f3 = weier(A, B, 1)
            F0 = 2 * poly_eval(f3, X, p) % p
            N = N_table(F0, X, p)
            num = N - p * p
            T = num // p
            ld = [line_data(f3, d, p, dummy) for d in dirs]
            rb = np.array([ld[didx[i]][1] for i in range(1, p ** 3)])
            eck = bool((num % p == 0).all()) and bool((T[1:, 0] + T[inu[1:], 0] == 2 * (rb - 1)).all())
            zero = (N == N[:, :1]).all(axis=1)
            full = np.flatnonzero(zero[1:] & zero[inu[1:]]) + 1
            one = all(ld[int(didx[i])][1] == 1 for i in full)
            ok &= eck and one
            tys = Counter(ld[int(didx[i])][0] for i in full)
            say(f"  p={p:2d} A={A:2d} B={B:2d} j={jinv(A, B, p):2d}: zeros {int(zero.sum()):4d} (b = 0: {bool(zero[0])}); full lines "
                f"{len(full) // (p - 1)}" + (" (" + ", ".join(f"{t} {v // (p - 1)}" for t, v in sorted(tys.items())) + ")" if tys else "")
                + f"; Eckardt identity {eck}; every full line meets E in one rational point {one}")
        say(f"    [{time.time() - t0:.0f} s]")
    say(f"  Part F holds: {ok}")
    say("")
    return ok


def partG(say):
    say("Part G (after the run). t_chi = p^-1 sum over P^2 of chi(f3), against the rational flexes of E")
    ok = True
    for p in PGW:
        t0 = time.time()
        chi = cubic_char(p); P2 = proj_points(p)
        pairs = Counter(); bad = 0; cong = True; ss = Counter()
        for A, B in itertools.product(range(p), repeat=2):
            if (4 * A ** 3 + 27 * B * B) % p == 0:
                continue
            t = complex(chi[poly_eval(weier(A, B, 1), P2, p)].sum()) / p
            n3 = 1 + sum(1 + legendre(x ** 3 + A * x + B, p) for x in range(p)
                          if (3 * x ** 4 + 6 * A * x * x + 12 * B * x - A * A) % p == 0)      # the 3-division polynomial
            ap = ap_of(A, B, p)
            pairs[(round(abs(t) ** 2), n3)] += 1
            bad += abs(abs(t) ** 2 - n3) > 1e-6
            cong &= round(2 * t.real) % 3 == (p + 1 - ap) % 3
            if ap == 0:
                ss[abs(t - 1) < 1e-9] += 1
        ok &= bad == 0 and cong and ss[False] == 0
        say(f"  p = {p}: every smooth Weierstrass curve (m = 1), (|t_chi|^2, #E(F_p)[3]): "
            + ", ".join(f"{k}: {v}" for k, v in sorted(pairs.items())) + f"; mismatches {bad}; 2 Re t_chi = #E(F_p) mod 3 "
            f"{cong}; supersingular curves with t_chi = 1: {ss[True]} of {sum(ss.values())}   [{time.time() - t0:.0f} s]")
    rng = np.random.default_rng(20270102)
    for p in PGR:
        t0 = time.time()
        chi = cubic_char(p); P2 = proj_points(p)
        pairs = Counter(); bad = 0; n = tries = 0; split = 0
        while n < 300:
            tries += 1
            f3 = {mo: int(c) for mo, c in zip(MON3, rng.integers(0, p, len(MON3))) if c}
            try:
                critical_values(f3, np.zeros(3, np.int64), p)      # asserts a finite Jacobian algebra, so f3 is smooth
            except AssertionError:
                continue
            n += 1
            fl = rational_flexes(f3, p)
            nf = len(fl)
            t = complex(chi[poly_eval(f3, P2, p)].sum()) / p
            pairs[(round(abs(t) ** 2), nf)] += 1
            bad += abs(abs(t) ** 2 - nf) > 1e-6
            # the cube classes of the c_P over the rational flexes (the proof says there is only one)
            split += len({round(cmath.phase(chi[flex_value(f3, P, p)]) * 3 / (2 * math.pi)) % 3 for P in fl}) > 1
        ok &= bad == 0 and split == 0
        say(f"  p = {p}: 300 random smooth ternary cubics ({tries} drawn), (|t_chi|^2, rational flexes): "
            + ", ".join(f"{k}: {v}" for k, v in sorted(pairs.items())) + f"; mismatches {bad}; cubics whose flexes' c_P "
            f"lie in more than one cube class: {split}   [{time.time() - t0:.0f} s]")
    say(f"  Part G holds: {ok}")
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

    say("lines.py -- the 27 lines on the fibre surfaces of a cubic-phase state, and where the Wigner zeros fall (2027-01-01)")
    say("")
    parts = sys.argv[1:] or ["A", "B", "C", "E", "F", "G"]
    res = {}
    okA, W = partA(say)
    res["A"] = okA
    if "B" in parts:
        res["B"] = partB(say, W)
    if "C" in parts:
        res["C"], res["D"] = partCD(say, W)
    if "E" in parts:
        res["E"] = partE(say)
    if "F" in parts:
        res["F"] = partF(say)
    if "G" in parts:
        res["G"] = partG(say)
    say(", ".join(f"Part {k} {v}" for k, v in res.items()))
    say(f"{'all checks hold' if len(res) == 7 else 'the checks run hold'}: {all(res.values())}   [{time.time() - t00:.0f} s]")
    if not sys.argv[1:]:
        with open(os.path.join(HERE, "lines_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
