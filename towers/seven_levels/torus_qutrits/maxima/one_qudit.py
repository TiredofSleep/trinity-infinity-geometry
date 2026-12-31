"""one_qudit.py -- every Clifford-stabilizer state of one qudit of prime size p, sorted and tested (2026-12-30)

Erew and Goldstein (arXiv:2512.19657) conjecture that a Clifford-stabilizer state whose Wigner function never vanishes is a
local maximum of mana.  Read literally, that concerns single lines (PRODUCTS.md, Lemma Z), and Theorem M (LOCAL_MAXIMA.md)
proves it for the lines of maximal tori.  ONE_QUDIT.md sorts every other line of one qudit by its stabilizer: a translation,
or an element of order p with a fixed point, forces zeros; a fixed-point-free element of order p gives the T states; a
stabilizer of order prime to p is a subgroup of SL(2, p) from Dickson's list.  This script checks the sorting and tests every
family.

Part A  the one-qudit Wigner function, sign operator, Weyl and Clifford unitaries written here, against the n-qudit code of
        sign_operator_check.py and structure_check_p.py.
Part B  brute force.  A line is a Clifford-stabilizer state when it is a one-line joint eigenspace of a group of Clifford
        operations.  Every subgroup of SL(2, p) has two generators, so pairs suffice, the first taken up to conjugacy.
        At p = 3, 5, 7: the whole Clifford group, translations included.  At p = 11 to 23: the operations that fix the
        origin, which is all the sorting needs for a stabilizer of order prime to p.  Each line found gets its full
        stabilizer and is matched with the families.
Part C  the families at every prime 5 <= p < PC: the Fourier states of E, the dicyclic lines (index m <= MMAX in the
        normalizer of either torus), the binary tetrahedral, octahedral and icosahedral lines wherever they can exist
        (p <= 2|G| - 1, checked below 359), and the T states.  Zeros, S, Lemma 2, and the whole sign-operator spectrum
        below PS.
Part D  the T states at every prime 5 <= p < PD: real values, the second and fourth moments, zeros exactly at p = 2 mod 3,
        and S against the Holder bound p / sqrt(2p - 1).
Part E  Theorem F, the two Fourier states of E at every prime: the closed forms for S and for the sign operator's value on
        the other Fourier state, the exact sum B of |sighat(c)| over c != +-1 that bounds every other eigenvalue
        (TWO_LINE.md, Lemma B), brute force below PE, the closed forms and the bound at every prime below PF, and the
        identities for S + lambda and S - lambda and the lower bounds on S that the proof uses.
Run from this folder:  python -I -B -X utf8 one_qudit.py   (writes one_qudit_out.txt; below-normal priority)
"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.linalg
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, os.path.join(TQ, "cycles"), os.path.join(TQ, "primes"), HERE):
    sys.path.insert(0, _d)
import structure_check_p as sc
import sign_operator_check as so
from torus_lib import below_normal

FULL = (3, 5, 7)
LIN = (11, 13, 17, 19, 23)
PC = 1000
PS = 400
PD = 10 ** 4
MMAX = 12
ZTOL = 1e-11
PE = 400
PF = 10 ** 6


# ------------------------------------------------------------------------------------------------- integers mod p
def mpow(g, k, p):
    r = np.eye(2, dtype=np.int64); b = np.asarray(g, np.int64) % p
    while k:
        if k & 1:
            r = (r @ b) % p
        b = (b @ b) % p
        k >>= 1
    return r


def morder(g, p, limit):
    """order of a 2 x 2 matrix over F_p, by iterating its powers (nothing is factored)"""
    g = np.asarray(g, np.int64) % p; h = g.copy(); one = np.eye(2, dtype=np.int64)
    for k in range(1, limit + 1):
        if (h == one).all():
            return k
        h = (h @ g) % p
    return None


def order_mod(a, p):
    x, k = a % p, 1
    while x != 1:
        x = x * a % p
        k += 1
    return k


def generator_mod(p):
    return next(z for z in range(2, p) if order_mod(z, p) == p - 1)


def minv(g, p):
    a, b, c, d = (int(t) for t in np.asarray(g).ravel())
    return np.array([[d, -b], [-c, a]], np.int64) % p


def sl2_all(p):
    r = np.arange(p)
    a, b, c, d = (t.ravel() for t in np.meshgrid(r, r, r, r, indexing="ij"))
    ok = (a * d - b * c) % p == 1
    return np.stack([a[ok], b[ok], c[ok], d[ok]], 1).reshape(-1, 2, 2).astype(np.int64)


def code(G, p):
    G = np.asarray(G, np.int64).reshape(-1, 4)
    return ((G[:, 0] * p + G[:, 1]) * p + G[:, 2]) * p + G[:, 3]


def aff_power(v, A, k, p):
    """(v, A)^k for the map u -> A u + v"""
    w = np.zeros(2, np.int64); B = np.eye(2, dtype=np.int64)
    v = np.asarray(v, np.int64) % p; A = np.asarray(A, np.int64) % p
    for _ in range(k):
        w = (v + A @ w) % p
        B = (A @ B) % p
    return w, B


def aff_order(v, A, p, limit):
    w, B = np.asarray(v, np.int64) % p, np.asarray(A, np.int64) % p
    cw, cB = w.copy(), B.copy(); one = np.eye(2, dtype=np.int64)
    for k in range(1, limit + 1):
        if (cB == one).all() and not cw.any():
            return k
        cw = (w + B @ cw) % p
        cB = (B @ cB) % p
    return None


def has_fixed_point(v, A, p):
    M = (np.asarray(A, np.int64) - np.eye(2, dtype=np.int64)) % p
    v = np.asarray(v, np.int64) % p
    if not M.any():
        return not v.any()
    if (M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]) % p:
        return True
    col = M[:, 0] if M[:, 0].any() else M[:, 1]
    return (col[0] * v[1] - col[1] * v[0]) % p == 0


# ------------------------------------------------------------------------------------------------- one qudit
class One:
    """One qudit of odd prime size p.
    Phase-point operators A_(x,m) = sum_b omega^(m (b - x)) |2x - b><b|; the Wigner function
    W[x, m] = <psi|A_(x,m)|psi>/p = (1/p) sum_z conj psi(x - z) psi(x + z) omega^(m z); the sign operator M = (1/p) sum s_u A_u.
    Weyl operators and Clifford unitaries as in structure_check_p.py:  D(x, xi)|y> = tau^(-x xi) omega^((y + x) xi)|y + x>,
    mu(g) = Y/|Y| with Y = sum_u tau^(x' xi' - x xi)|x'><x|, (x', xi') = g (x, xi).  Then D(v) mu(g) moves the points
    (x, xi) of those labels to g (x, xi) + v."""

    def __init__(self, p):
        self.p = p
        self.h = (p + 1) // 2
        x = np.arange(p)
        self.xm = (x[:, None] - x[None, :]) % p
        self.xp = (x[:, None] + x[None, :]) % p
        self.mid = ((x[:, None] + x[None, :]) * self.h) % p
        self.half = ((x[None, :] - x[:, None]) * self.h) % p

    def root(self, k):
        return np.exp(2j * np.pi * (np.asarray(k, np.int64) % self.p) / self.p)

    def tau(self, k):
        return self.root(np.asarray(k, np.int64) * self.h)

    def wigner(self, psi):
        f = np.conj(psi[..., self.xm]) * psi[..., self.xp]
        G = np.fft.ifft(f, axis=-1)
        return G.real, float(np.abs(G.imag).max())

    def sign_op(self, s):
        return np.fft.ifft(s, axis=-1)[self.mid, self.half]

    def weyl(self, v):
        p = self.p; x, xi = int(v[0]) % p, int(v[1]) % p
        y = np.arange(p)
        D = np.zeros((p, p), complex)
        D[(y + x) % p, y] = self.tau(-x * xi) * self.root((y + x) * xi)
        return D

    def mu(self, g):
        p = self.p; g = np.asarray(g, np.int64) % p
        X, XI = (t.ravel() for t in np.meshgrid(np.arange(p), np.arange(p), indexing="ij"))
        x2 = (g[0, 0] * X + g[0, 1] * XI) % p
        xi2 = (g[1, 0] * X + g[1, 1] * XI) % p
        Y = np.zeros((p, p), complex)
        np.add.at(Y, (x2, X), self.tau(x2 * xi2 - X * XI))
        return Y / (np.linalg.norm(Y) / math.sqrt(p))

    def basis(self):
        e0 = np.zeros(self.p, complex); e0[0] = 1
        return e0, np.ones(self.p, complex) / math.sqrt(self.p)


def examine(one, psi, spectrum=True):
    """zeros, S, Lemma 2; with spectrum, whether psi is the simple top eigenvector of its own sign operator"""
    p = one.p
    W, im = one.wigner(psi)
    a = np.abs(W)
    S = float(a.sum()); zmin = float(a.min())
    r = dict(S=S, rho=S / math.sqrt(p), zmin=zmin, zrel=zmin * p * p / S, im=im, zero=zmin < ZTOL, lemma2=2 * S * S > p,
             sum1=abs(float(W.sum()) - 1), w2=abs(float((W ** 2).sum()) - 1 / p), kurt=float((W ** 4).sum()) * p ** 4)
    if not r["zero"]:
        M = one.sign_op(np.sign(W))
        r["crit"] = float(np.abs(M @ psi - S * psi).max())
        r["herm"] = float(np.abs(M - M.conj().T).max())
        if spectrum:
            lam = np.linalg.eigvalsh((M + M.conj().T) / 2)
            r["top"], r["second"], r["low"] = float(lam[-1]), float(lam[-2]), float(lam[0])
            r["margin"] = S - float(lam[-2])
            r["size"] = S - max(abs(float(lam[-2])), abs(float(lam[0])))
            r["strict"] = abs(float(lam[-1]) - S) < 1e-8 * S and r["margin"] > 1e-9
    return r


def cluster(lam, tol=1e-6):
    """indices of equal eigenvalues of a unitary, by angle"""
    ang = np.angle(lam); o = np.argsort(ang); a = ang[o]
    groups = np.split(o, np.nonzero(np.diff(a) > tol)[0] + 1)
    if len(groups) > 1 and a[0] + 2 * np.pi - a[-1] < tol:
        groups[0] = np.concatenate([groups[-1], groups[0]]); groups.pop()
    return groups


def eig_unitary(U, rng):
    """orthonormal eigenvectors of a unitary from a Hermitian combination; eigenvalues; largest off-diagonal entry"""
    for _ in range(6):
        c = np.exp(1j * rng.uniform(0, 2 * np.pi))
        H = c * U; H = (H + H.conj().T) / 2
        _, Z = np.linalg.eigh(H)
        T = Z.conj().T @ U @ Z
        lam = np.diag(T).copy()
        off = float(np.abs(T - np.diag(lam)).max())
        if off < 1e-8:
            return Z, lam, off
    raise RuntimeError("no clean eigenbasis")


def true_chars(lam, N, p):
    """mu(g) = c mu_0(g) with mu_0 the Weil representation (det 1 for p >= 5); the eigenvalues of mu_0(g) are N-th roots of
    unity exp(2 pi i k / N).  c^N = lam^N and c^p = prod(lam) fix c, as a p + b N = 1.  Returns the k and the misfit."""
    u = lam[0] ** N; v = np.prod(lam)
    a = pow(p, -1, N); b = (1 - a * p) // N
    c = v ** a * u ** b
    t = lam / c
    k = np.rint(np.angle(t) * N / (2 * np.pi)).astype(np.int64) % N
    return k, float(np.abs(t - np.exp(2j * np.pi * k / N)).max())


# ------------------------------------------------------------------------------------------------- the families
def torus(p, face):
    """the generator g of the stretch (+, order p - 1) or turn (-, order p + 1) torus, its order N, and w in its normalizer
    with w g w^-1 = g^-1, det w = 1"""
    if face == "+":
        z = generator_mod(p)
        g = np.array([[z, 0], [0, pow(z, -1, p)]], np.int64)
        w = np.array([[0, 1], [p - 1, 0]], np.int64)
        N = p - 1
    else:
        N = p + 1
        for t in range(p):
            g = np.array([[0, p - 1], [1, t]], np.int64)
            if morder(g, p, N) == N:
                break
        t = int(g[1, 1])
        A, B = (u.ravel() for u in np.meshgrid(np.arange(p), np.arange(p), indexing="ij"))
        hit = int(np.nonzero((-A * A - B * B + t * A * B) % p == 1)[0][0])
        a, b = int(A[hit]), int(B[hit])
        w = np.array([[a, b], [(b - t * a) % p, (-a) % p]], np.int64)
    assert ((w @ g) % p == (minv(g, p) @ w) % p).all() and (w[0, 0] * w[1, 1] - w[0, 1] * w[1, 0]) % p == 1
    assert morder(g, p, N) == N
    return g, N, w


def torus_lines(one, face, rng):
    """the one-line eigenspaces of the torus (Theorem M's states), with their character labels"""
    p = one.p
    g, N, w = torus(p, face)
    Z, lam, off = eig_unitary(one.mu(g), rng)
    out = []
    for idx in cluster(lam):
        if len(idx) == 1:
            out.append(Z[:, idx[0]])
    return out


def dicyclic(one, face, rng, mmax=MMAX):
    """lines of the dicyclic groups <g^m, w g^j> in the normalizer of a torus (m | N, N/m even): inside each w-stable joint
    eigenspace V of g^m (dimension >= 2), the one-line eigenspaces of w g^j"""
    p = one.p
    g, N, w = torus(p, face)
    Ug, Uw = one.mu(g), one.mu(w)
    Z, lam, off = eig_unitary(Ug, rng)
    k, kmis = true_chars(lam, N, p)
    mult = np.bincount(k, minlength=N)
    out, worst = [], 0.0
    for m in range(1, mmax + 1):
        if N % m or (N // m) % 2:
            continue
        eps = (k * m) % N
        for e in sorted(set(eps.tolist())):
            if (2 * e) % N:
                continue                                   # w maps V_e to V_-e: not stable
            idx = np.nonzero(eps == e)[0]
            if len(idx) < 2:
                continue
            P = Z[:, idx]
            UwP = Uw @ P
            B0 = P.conj().T @ UwP
            worst = max(worst, float(np.abs(UwP - P @ B0).max()))
            for j in range(m):
                B = B0 * (lam[idx] ** j)[None, :]
                T2, V = scipy.linalg.schur(B, output="complex")
                for sub in cluster(np.diag(T2)):
                    if len(sub) == 1:
                        c = V[:, sub[0]]
                        ks = sorted(int(x) for x in k[idx][np.abs(c) > 1e-6])
                        orders = sorted(set(N // math.gcd(x, N) for x in ks))
                        v = P @ c
                        out.append(dict(face=face, m=m, j=j, dimV=len(idx), ks=ks, orders=orders, N=N,
                                        psi=v / np.linalg.norm(v)))
    return out, dict(off=off, kmis=kmis, inv=worst, missing=[int(x) for x in np.nonzero(mult == 0)[0]],
                     double=[int(x) for x in np.nonzero(mult == 2)[0]], N=N)


def closure(gens, p, cap=400):
    seen = {tuple(np.eye(2, dtype=np.int64).ravel())}
    frontier = [np.eye(2, dtype=np.int64)]
    while frontier:
        new = []
        for h in frontier:
            for g in gens:
                x = (h @ g) % p
                t = tuple(x.ravel())
                if t not in seen:
                    seen.add(t); new.append(x)
        frontier = new
        if len(seen) > cap:
            break
    return [np.array(t, np.int64).reshape(2, 2) for t in seen]


def binary_groups(p):
    """2T, 2O, 2I in SL(2, p) from trace triples: a = [[0, -1], [1, 0]] (trace 0), tr b = 1, tr ab = t; each also
    conjugated by diag(r, 1) with r a non-square, which reaches the other SL(2, p) class when GL(2, p) fuses two"""
    sq = {}
    for x in range(p):
        sq.setdefault(x * x % p, x)
    h = (p + 1) // 2
    want = [("2T", 1, 24), ("2T", p - 1, 24)]
    if 2 % p in sq and p > 2:
        r = sq[2 % p]
        want += [("2O", r, 48), ("2O", (-r) % p, 48)]
    if 5 % p in sq:
        r = sq[5 % p]
        for s in sorted({r, (-r) % p}):
            phi = (1 + s) * h % p
            want += [("2I", phi, 120), ("2I", (-phi) % p, 120)]
    a = np.array([[0, p - 1], [1, 0]], np.int64)
    out = []
    for name, t, order in want:
        b = None
        for al in range(p):
            de = (1 - al) % p
            disc = (t * t - 4 * (1 - al * de)) % p
            if disc in sq:
                be = (t + sq[disc]) * h % p
                ga = (be - t) % p
                b = np.array([[al, be], [ga, de]], np.int64)
                break
        if b is None:
            continue
        assert (b[0, 0] * b[1, 1] - b[0, 1] * b[1, 0]) % p == 1 and (b[0, 0] + b[1, 1]) % p == 1
        assert ((a @ b)[0, 0] + (a @ b)[1, 1]) % p == t % p
        r = next(x for x in range(2, p) if pow(x, (p - 1) // 2, p) != 1)       # a non-square
        hm, hi = np.array([[r, 0], [0, 1]], np.int64), np.array([[pow(r, -1, p), 0], [0, 1]], np.int64)
        for cj, (aa, bb) in enumerate(((a, b), ((hm @ a @ hi) % p, (hm @ b @ hi) % p))):
            Gs = closure([aa, bb], p)                    # cj = 1: conjugated by diag(r, 1), det r a non-square
            out.append(dict(name=name, t=t, conj=cj, a=aa, b=bb, order=len(Gs), want=order, elements=Gs))
    return out


def joint_lines(spA, spB, tol=1e-9):
    """one-line intersections of the eigenspaces of two unitaries; the largest cosine short of 1; all intersection dims"""
    lines, near, dims = [], 0.0, []
    for P in spA:
        for Q in spB:
            u, s, _ = np.linalg.svd(P.conj().T @ Q, full_matrices=False)
            hit = s > 1 - tol
            if (~hit).any():
                near = max(near, float(s[~hit].max()))
            n = int(hit.sum())
            if n:
                dims.append(n)
            if n == 1:
                v = P @ u[:, 0]
                lines.append(v / np.linalg.norm(v))
    return lines, near, dims


def spaces_of(one, U, rng):
    Z, lam, off = eig_unitary(U, rng)
    return [Z[:, idx] for idx in cluster(lam)], off


def exceptional(one, rng):
    p = one.p
    out = []
    for G in binary_groups(p):
        if G["order"] != G["want"]:
            out.append(dict(G=G, lines=[], near=0.0, dims=[], bad=True))
            continue
        sa, oa = spaces_of(one, one.mu(G["a"]), rng)
        sb, ob = spaces_of(one, one.mu(G["b"]), rng)
        lines, near, dims = joint_lines(sa, sb)
        out.append(dict(G=G, lines=lines, near=near, dims=dims, bad=False, off=max(oa, ob)))
    return out


def cube_classes(p):
    if p % 3 != 1:
        return [1]
    r = next(x for x in range(2, p) if pow(x, (p - 1) // 3, p) != 1)
    return [1, r, r * r % p]


def t_state(one, a):
    x = np.arange(one.p)
    return one.root(a * ((x ** 3) % one.p)) / math.sqrt(one.p)


def t_operation(one, a):
    """C = diag(omega^(a (3x^2 - 3x + 1))) X: a Clifford operation of order p with no fixed point; C psi_a = psi_a"""
    p = one.p; x = np.arange(p)
    X = np.roll(np.eye(p), 1, axis=0)
    return one.root(a * (3 * x * x - 3 * x + 1))[:, None] * X


def fourier_states(one):
    e0, pl = one.basis()
    out = []
    for s in (1, -1):
        v = e0 + s * pl
        out.append(v / np.linalg.norm(v))
    return out


# ------------------------------------------------------------------------------------------------- Part A
def partA(say, rng):
    say("Part A. The one-qudit code against the n-qudit code (sign_operator_check.py, structure_check_p.py)")
    ok = True
    for p in (3, 5, 7, 11, 13):
        one = One(p)
        sc.set_prime(p); Q = sc.Qudits(1)
        wq, wm, ws, wc, wl = 0.0, 0.0, 0.0, 0.0, 0.0
        for _ in range(4):
            psi = rng.normal(size=p) + 1j * rng.normal(size=p); psi /= np.linalg.norm(psi)
            W, _ = one.wigner(psi)
            W2 = so.wigner(Q, psi).real
            wq = max(wq, float(np.abs(np.sort(W.ravel()) - np.sort(W2.ravel())).max()))
            s = np.sign(rng.normal(size=(p, p)))
            phi = rng.normal(size=p) + 1j * rng.normal(size=p); phi /= np.linalg.norm(phi)
            Wf, _ = one.wigner(phi)
            M = one.sign_op(s)
            wm = max(wm, abs(complex(np.vdot(phi, M @ phi)) - float((s * Wf).sum())), float(np.abs(M - M.conj().T).max()))
            g = sl2_all(p)[rng.integers(0, p * (p * p - 1))]
            U = one.mu(g); U2, err = Q.clifford(g)
            ph = np.vdot(U2.ravel(), U.ravel()); ph /= abs(ph)
            wc = max(wc, float(np.abs(U - ph * U2).max()), err)
            v = rng.integers(0, p, 2)
            ws = max(ws, float(np.abs(one.weyl(v) - Q.weyl(v)).max()))
            # covariance: W of D(v) mu(g) psi at the moved point equals W of psi (labels (x, m) = (x, -2 xi))
            J = np.array([[1, 0], [0, p - 2]], np.int64); Ji = np.array([[1, 0], [0, (p - 1) // 2]], np.int64)
            gm = (J @ g @ Ji) % p; vm = (J @ v) % p
            W1, _ = one.wigner(one.weyl(v) @ U @ psi)
            xs, ms = np.meshgrid(np.arange(p), np.arange(p), indexing="ij")
            pts = np.stack([xs.ravel(), ms.ravel()], 1)
            mv = (pts @ gm.T + vm) % p
            wl = max(wl, float(np.abs(W1[mv[:, 0], mv[:, 1]] - W[pts[:, 0], pts[:, 1]]).max()))
        good = max(wq, wm, wc, ws, wl) < 1e-10
        ok &= good
        say(f"  p = {p:2d}: sorted Wigner values {wq:.1e}; <phi|M|phi> = sum s W and M Hermitian {wm:.1e}; Clifford unitary "
            f"(up to phase) and its own check {wc:.1e}; Weyl {ws:.1e}; W(D(v) mu(g) psi)(g u + v) = W(psi)(u) {wl:.1e}  "
            f"{'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part B
def class_reps(p, G, cidx, full):
    nG = len(G)
    Gi = np.array([minv(A, p) for A in G])
    if not full:
        seen = np.zeros(nG, bool); reps = []
        for e in range(nG):
            if seen[e]:
                continue
            seen[cidx[code(np.einsum("gij,jk,gkl->gil", G, G[e], Gi) % p, p)]] = True
            reps.append(e)
        return reps
    Wv = np.array([(a, b) for a in range(p) for b in range(p)], np.int64)
    N = p * p * nG
    seen = np.zeros(N, bool); reps = []
    for e in range(N):
        if seen[e]:
            continue
        vi, gi = divmod(e, nG)
        v, A = Wv[vi], G[gi]
        BAB = np.einsum("gij,jk,gkl->gil", G, A, Gi) % p
        Bv = (G @ v) % p
        nv = (Wv[:, None, :] + Bv[None] - np.einsum("gij,wj->wgi", BAB, Wv)) % p
        idx = (nv[..., 0] * p + nv[..., 1]) * nG + cidx[code(BAB, p)][None, :]
        seen[idx.ravel()] = True
        reps.append(e)
    return reps


class Classes:
    """one representative line per multiset of Wigner values (a Clifford or anti-Clifford image has the same multiset)"""

    def __init__(self, one):
        self.one = one; self.index = {}; self.reps = []; self.sorted = []; self.found = []

    def add(self, V):
        if not len(V):
            return
        p = self.one.p
        for s0 in range(0, len(V), 2000):
            Vb = V[s0:s0 + 2000]
            W, _ = self.one.wigner(Vb)
            srt = np.sort(W.reshape(len(Vb), -1), axis=1)
            kk = np.round(srt * p * p, 5) + 0.0                  # no negative zeros in the bytes
            _, first = np.unique(kk, axis=0, return_index=True)
            for i in first:
                kb = kk[i].tobytes()
                if kb in self.index:
                    continue
                for c, t in enumerate(self.sorted):
                    if np.abs(t - srt[i]).max() < 1e-9:
                        self.index[kb] = c
                        break
                else:
                    self.index[kb] = len(self.reps); self.reps.append(Vb[i]); self.sorted.append(srt[i]); self.found.append(0)
            for i in range(len(Vb)):
                self.found[self.index[kk[i].tobytes()]] += 1

    def match(self, psi):
        W, _ = self.one.wigner(psi)
        srt = np.sort(W.ravel())
        for c, t in enumerate(self.sorted):
            if np.abs(t - srt).max() < 1e-9:
                return c
        return None


def stab_of(one, L, G, mus):
    """every (v, g) with D(v) mu(g) L = phase L; and the largest overlap short of 1"""
    p = one.p
    Y = mus @ L
    y = np.arange(p)
    els, near = [], 0.0
    for vx in range(p):
        f = np.conj(L[(y + vx) % p])[None, :] * Y
        val = np.abs(np.fft.ifft(f, axis=1)) * p
        hit = val > 1 - 1e-7
        if (~hit).any():
            near = max(near, float(val[~hit].max()))
        for gg, xi in zip(*np.nonzero(hit)):
            els.append(((vx, int(xi)), int(gg)))
    return els, near


def name_group(As, p):
    n = len(As)
    orders = [morder(A, p, 2 * p + 4) for A in As]
    mo = max(orders)
    if any(o % p == 0 for o in orders):
        return f"order {n}, divisible by p"
    if mo == n:
        return f"cyclic {n}"
    if n == 24 and mo == 6:
        return "2T"
    if n == 48 and mo == 8:
        return "2O"
    if n == 120 and mo == 10:
        return "2I"
    if n % 4 == 0 and mo == n // 2 and sum(1 for o in orders if o == 2) == 1:
        return f"dicyclic {n}"
    return f"order {n}, largest element order {mo}"


def families(one, rng):
    """the lines the sorting allows, labelled; at p = 3 the qutrit T state and the Norell state are added by name"""
    p = one.p
    fam = []
    e0, pl = one.basis()
    fam.append(("stabilizer", e0))
    for s, v in zip("+-", fourier_states(one)):
        fam.append((f"Fourier {s} of E", v))
    for face in "+-":
        for v in torus_lines(one, face, rng):
            fam.append((f"torus {face}", v))
    two = np.zeros(p, complex); two[1] = 1
    for s in (1, -1):
        v = two.copy(); v[p - 1] = s; fam.append(("two-point", v / np.linalg.norm(v)))
    if p == 3:
        xi = np.exp(2j * np.pi / 9)
        fam.append(("T state (9th roots)", np.array([xi, 1, np.conj(xi)]) / math.sqrt(3)))
        fam.append(("Norell", np.array([-1, 2, -1], complex) / math.sqrt(6)))
        return fam
    for face in "+-":
        lines, _ = dicyclic(one, face, rng)
        for d in lines:
            fam.append((f"dicyclic {face} order {'/'.join(map(str, d['orders']))}", d["psi"]))
    for ex in exceptional(one, rng):
        for v in ex["lines"]:
            fam.append((ex["G"]["name"], v))
    for a in cube_classes(p):
        fam.append(("T state", t_state(one, a)))
    return fam


def brute(p, full, say, rng):
    t0 = time.time()
    one = One(p)
    G = sl2_all(p); nG = len(G)
    cidx = np.full(p ** 4, -1, np.int64); cidx[code(G, p)] = np.arange(nG)
    ident = int(cidx[code(np.eye(2, dtype=np.int64), p)][0])
    mus = np.array([one.mu(A) for A in G])
    if full:
        Ds = np.array([one.weyl((a, b)) for a in range(p) for b in range(p)])
        Us = (Ds[:, None] @ mus[None]).reshape(-1, p, p)
    else:
        Us = mus
    reps = class_reps(p, G, cidx, full)
    spaces, off = [], 0.0
    for U in Us:
        T, Z = scipy.linalg.schur(U, output="complex")
        lam = np.diag(T)
        off = max(off, float(np.abs(np.triu(T, 1)).max()))
        spaces.append([Z[:, idx] for idx in cluster(lam)])
    stacks = {}
    for sp in spaces:
        for B in sp:
            if B.shape[1] < p:
                stacks.setdefault(B.shape[1], []).append(B)
    stacks = {d: np.array(v) for d, v in stacks.items()}
    cl = Classes(one)
    near = 0.0
    for r in reps:
        for P in spaces[r]:
            d1 = P.shape[1]
            if d1 == 1:
                cl.add(P.T)
            elif d1 < p:
                PH = P.conj().T
                for d, Bs in stacks.items():
                    u, s, _ = np.linalg.svd(PH[None] @ Bs, full_matrices=False)
                    hit = s > 1 - 1e-9
                    if (~hit).any():
                        near = max(near, float(s[~hit].max()))
                    sel = np.nonzero(hit.sum(1) == 1)[0]
                    if sel.size:
                        V = (P @ u[sel, :, 0].T).T
                        cl.add(V / np.linalg.norm(V, axis=1, keepdims=True))
    fam = families(one, rng)
    labels = {}
    unmatched_fam = []
    for name, v in fam:
        c = cl.match(v)
        if c is None:
            unmatched_fam.append(name)
        else:
            labels.setdefault(c, set()).add(name)
    rows = []
    for c, L in enumerate(cl.reps):
        r = examine(one, L, spectrum=True)
        els, snear = stab_of(one, L, G, mus)
        weyl = sum(1 for v, g in els if g == ident and (v[0] or v[1]))
        image = sorted(set(g for v, g in els))
        fpf = fp = False
        for v, g in els:
            o = aff_order(v, G[g], p, 4 * p + 8)
            if o % p == 0:
                w, B = aff_power(v, G[g], o // p, p)
                if not (B == np.eye(2, dtype=np.int64)).all() or w.any():
                    if has_fixed_point(w, B, p):
                        fp = True
                    else:
                        fpf = True
        rows.append(dict(c=c, r=r, n=len(els), weyl=weyl, img=name_group(G[image], p), fpf=fpf, fp=fp, snear=snear,
                         labels=sorted(labels.get(c, [])), found=cl.found[c]))
    return dict(p=p, full=full, rows=rows, near=near, off=off, nreps=len(reps), N=len(Us), unmatched_fam=unmatched_fam,
                secs=time.time() - t0, cl=cl, one=one, G=G, mus=mus, Us=Us if full else None)


def orbits(res):
    """at p = 3, 5, 7: how many Clifford orbits each class of lines holds (the lines of one class found, split by orbit)"""
    one, Us = res["one"], res["Us"]
    p = one.p
    r0 = np.exp(2j * np.pi * np.random.default_rng(7).uniform(size=p))
    def canon(V):
        c = V @ r0
        V = V * (np.abs(c) / c)[:, None]
        return {x.tobytes() for x in np.round(V, 6) + (0.0 + 0.0j)}
    out = []
    for c, L in enumerate(res["cl"].reps):
        orb = canon(Us @ L)
        out.append(len(orb))
    return out


def partB(say, rng):
    say("Part B. Brute force: every line that is a one-line joint eigenspace of two Clifford operations")
    say("  A class is one multiset of Wigner values.  'stab' is the line's full stabilizer in the Clifford group (translations "
        "included); 'weyl' counts its translations; 'image' its image in SL(2, p); 'fpf' / 'fp': it holds an element of "
        "order p without / with a fixed point.  'margin' = S - (second eigenvalue of the sign operator): a strict local "
        "maximum exactly when > 0 (Lemma 1(b)).")
    ok = True
    summary = []
    for p in FULL + LIN:
        full = p in FULL
        res = brute(p, full, say, rng)
        G, mus = res["G"], res["mus"]
        # the Weil character: |Tr mu(h)|^2 = |ker(h - 1)| (p at h = 1, p for a transvection, 1 with no eigenvalue 1)
        tr = np.abs(np.trace(mus, axis1=1, axis2=2))
        want = np.empty(len(G))
        for i, A in enumerate(G):
            M = (A - np.eye(2, dtype=np.int64)) % p
            want[i] = p if not M.any() else (math.sqrt(p) if (M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]) % p == 0 else 1.0)
        wtr = float(np.abs(tr - want).max())
        orb = orbits(res) if full else None
        say(f"  p = {p} ({'whole Clifford group' if full else 'SL(2, p), the origin fixed'}): {res['N']} operations, "
            f"{res['nreps']} conjugacy classes; {len(res['rows'])} classes of lines; Schur off-diagonal {res['off']:.1e}, "
            f"largest cosine short of 1 {res['near']:.6f}; |Tr mu(h)| = |ker(h - 1)|^(1/2) to {wtr:.1e}  [{res['secs']:.0f} s]")
        zf_ok = True; outside = []; unlab = []; accidental = []; orbit_ok = True; snear = 0.0
        for _, _, row in sorted((-row["r"]["S"], i, row) for i, row in enumerate(res["rows"])):
            r = row["r"]
            snear = max(snear, row["snear"])
            z = "zeros" if r["zero"] else f"no zeros (min |W| p^2/S {r['zrel']:.2e})"
            spec = "" if r["zero"] else f"; margin {r['margin']:+.6f}, size margin {r['size']:+.6f}"
            lab = ", ".join(row["labels"]) if row["labels"] else "-"
            o = f", orbit {orb[row['c']]}" if orb else ""
            if orb:
                orbit_ok &= orb[row["c"]] * row["n"] == res["N"]
            say(f"    S = {r['S']:.6f} (rho {r['rho']:.4f}), {z}{spec}; stab {row['n']}, translations {row['weyl']}, image "
                f"{row['img']}, order-p element without / with a fixed point {row['fpf']} / {row['fp']}{o}; family: {lab}")
            if not r["zero"]:
                zf_ok &= r["strict"]
            forced = row["weyl"] > 0 or row["fp"] or row["fpf"]
            if r["zero"] and not (row["weyl"] > 0 or row["fp"] or (row["fpf"] and p % 3 == 2)):
                accidental.append(row)
            if not row["labels"] and not forced:
                unlab.append(row)
            old = any(l.split(" ")[0] in ("torus", "Fourier", "2T", "2O", "2I", "T", "Norell", "stabilizer", "two-point")
                      or "order 4" in l or "order 2" in l for l in row["labels"])
            if not (forced or old):
                outside.append(row)
        miss_ok = res["unmatched_fam"] == ([] if full else [x for x in res["unmatched_fam"] if x == "T state"])
        good = (zf_ok and not unlab and not accidental and orbit_ok and miss_ok and res["off"] < 1e-10
                and res["near"] < 1 - 1e-6 and snear < 1 - 1e-6 and wtr < 1e-9)
        ok &= good
        say(f"    every zero-free class a strict local maximum: {zf_ok};  every class in a family or with a translation or an "
            f"order-p element: {not unlab};  every zero forced by the stabilizer: {not accidental};  every family line met "
            f"by the search (the T states have stabilizers that move the origin): {miss_ok}"
            + (f";  orbit x stabilizer = {res['N']}: {orbit_ok}" if full else "")
            + f";  largest stabilizer overlap short of 1 {snear:.4f};  classes outside the addendum's families: {len(outside)}"
            + (" (" + "; ".join(", ".join(x["labels"]) for x in outside) + ")" if outside else "") + f"  {'ok' if good else 'FAIL'}")
        summary.append((p, zf_ok, outside, res))
    say("")
    return ok, summary


# ------------------------------------------------------------------------------------------------- Part C
def partC(say, rng):
    say(f"Part C. The families at every prime 5 <= p < {PC} (whole sign-operator spectrum below {PS})")
    ok = True
    stats = {}
    exc_dims = {}
    t0 = time.time()
    worst = dict(off=0.0, kmis=0.0, inv=0.0, near=0.0, crit=0.0, im=0.0)
    m_seen, orders_seen, fourier_bad, exc_bad, groups_bad = set(), set(), [], [], []
    fourier_second = {}
    for p in primerange(5, PC):
        one = One(p)
        spec = p < PS
        items = []
        fs = fourier_states(one)
        fW = [np.sort(one.wigner(v)[0].ravel()) for v in fs]
        for s, v in zip("+-", fs):
            items.append((f"Fourier {s} of E", v))
        for face in "+-":
            lines, info = dicyclic(one, face, rng)
            for nm in ("off", "kmis", "inv"):
                worst[nm] = max(worst[nm], info[nm])
            for d in lines:
                m_seen.add(d["m"]); orders_seen.add(tuple(d["orders"]))
                if d["orders"] == [2]:                                 # inside E: must be a Fourier state
                    srt = np.sort(one.wigner(d["psi"])[0].ravel())
                    if min(float(np.abs(srt - t).max()) for t in fW) > 1e-9:
                        fourier_bad.append((p, face, d["m"]))
                    continue
                lab = f"dicyclic {face}, characters of order {'/'.join(map(str, d['orders']))}"
                items.append((lab, d["psi"]))
        if p < 359:
            for ex in exceptional(one, rng):
                if ex["bad"]:
                    groups_bad.append((p, ex["G"]["name"], ex["G"]["order"]))
                    continue
                worst["near"] = max(worst["near"], ex["near"])
                exc_dims.setdefault(ex["G"]["name"], []).append((p, sorted(ex["dims"])))
                if ex["lines"] and p > 2 * ex["G"]["order"] - 1:
                    exc_bad.append((p, ex["G"]["name"]))
                for v in ex["lines"]:
                    items.append((ex["G"]["name"], v))
        if p % 3 == 1:
            for a in cube_classes(p):
                items.append(("T state", t_state(one, a)))
        # one line per multiset within a family at this prime (compared with a tolerance: rounding a million values
        # would split equal multisets at rounding edges)
        kept, srt_of = [], {}
        for lab, v in items:
            W, _ = one.wigner(v)
            t = np.sort(W.ravel()) * p * p
            if any(float(np.abs(t - u).max()) < 1e-7 for u in srt_of.get(lab, [])):
                continue
            srt_of.setdefault(lab, []).append(t)
            kept.append((lab, v))
        for lab, v in kept:
            r = examine(one, v, spectrum=spec)
            worst["im"] = max(worst["im"], r["im"])
            st = stats.setdefault(lab, dict(primes=set(), n=0, zero=0, zprimes=[], minrho=(np.inf, None), lemma2=0,
                                            minmargin=(np.inf, None), minsize=(np.inf, None), strict=0, nspec=0,
                                            fails=[], minz=(np.inf, None), rhos=[]))
            st["primes"].add(p); st["n"] += 1
            if r["zero"]:
                st["zero"] += 1; st["zprimes"].append(p)
                continue
            worst["crit"] = max(worst["crit"], r["crit"])
            st["rhos"].append((p, r["rho"], r["kurt"]))
            if r["zrel"] < st["minz"][0]:
                st["minz"] = (r["zrel"], p)
            if r["rho"] < st["minrho"][0]:
                st["minrho"] = (r["rho"], p)
            st["lemma2"] += r["lemma2"]
            if spec:
                st["nspec"] += 1
                st["strict"] += r["strict"]
                if lab.startswith("Fourier"):
                    fourier_second[(p, lab[8])] = (r["S"], r["second"], r["low"])
                if r["margin"] < st["minmargin"][0]:
                    st["minmargin"] = (r["margin"], p)
                if r["size"] < st["minsize"][0]:
                    st["minsize"] = (r["size"], p)
                if not r["strict"]:
                    st["fails"].append((p, r["S"], r["second"]))
            elif not r["lemma2"]:
                st["undecided"] = st.get("undecided", []) + [p]
    say(f"  [{time.time() - t0:.0f} s]  torus bases: off-diagonal {worst['off']:.1e}, character labels {worst['kmis']:.1e}, "
        f"w-stability {worst['inv']:.1e}; exceptional groups: largest cosine short of 1 {worst['near']:.6f}; sign operators: "
        f"M psi - S psi {worst['crit']:.1e}; imaginary parts {worst['im']:.1e}")
    nozero = True; allstrict = True; undecided_ok = True
    for lab in sorted(stats):
        st = stats[lab]
        nz = st["n"] - st["zero"]
        ps = sorted(st["primes"])
        und = st.get("undecided", [])
        nozero &= st["zero"] == 0
        allstrict &= not st["fails"] and st["strict"] == st["nspec"]
        undecided_ok &= not und or lab.startswith("Fourier")
        say(f"  {lab}: {st['n']} lines at {len(ps)} primes ({ps[0]}..{ps[-1]}); with zeros {st['zero']}"
            + (f" (at {st['zprimes'][:12]}{'...' if len(st['zprimes']) > 12 else ''})" if st["zero"] else "")
            + (f"; no zeros {nz}: smallest rho {st['minrho'][0]:.6f} (p = {st['minrho'][1]}), Lemma 2 holds for {st['lemma2']}, "
               f"smallest min|W| p^2/S {st['minz'][0]:.2e} (p = {st['minz'][1]})" if nz else "")
            + (f"; spectra {st['nspec']}: strict local maxima {st['strict']}, smallest margin {st['minmargin'][0]:.6f} "
               f"(p = {st['minmargin'][1]}), smallest size margin {st['minsize'][0]:+.6f} (p = {st['minsize'][1]})"
               if st["nspec"] else "")
            + (f"; NOT PASSING: {st['fails'][:8]}" if st["fails"] else "")
            + (f"; Lemma 2 undecided, no spectrum here, at {len(und)} primes from {und[0]} (Part E decides them)" if und else ""))
        late = [r for q, r, _ in st["rhos"] if q >= PC // 2]
        ku = [(k4, q) for q, _, k4 in st["rhos"]]
        kl = [k4 for q, _, k4 in st["rhos"] if q >= PC // 2]
        if ku:
            say(f"      kappa = p^4 sum W^4 (Holder: kappa < 2 gives Lemma 2): largest {max(ku)[0]:.4f} (p = {max(ku)[1]})"
                + (f", at p >= {PC // 2} from {min(kl):.4f} to {max(kl):.4f}" if kl else "")
                + (f";  rho at p >= {PC // 2}: from {min(late):.6f} to {max(late):.6f}, mean {np.mean(late):.6f} over "
                   f"{len(late)} lines" if late else ""))
    say("  exceptional groups, the dimensions of their one-character joint eigenspaces (1 = a line):")
    for name in sorted(exc_dims):
        with_line = [p for p, ds in exc_dims[name] if 1 in ds]
        say(f"    {name}: {len(exc_dims[name])} groups built (two traces, two classes each); a line at p = "
            f"{sorted(set(with_line))}")
    good = (worst["off"] < 1e-8 and worst["kmis"] < 1e-6 and worst["inv"] < 1e-8 and worst["near"] < 1 - 1e-6
            and worst["crit"] < 1e-8 and worst["im"] < 1e-12 and nozero and allstrict and undecided_ok
            and m_seen <= {1, 2, 3, 4} and orders_seen <= {(2,), (3,), (4,), (6,)} and not fourier_bad and not exc_bad
            and not groups_bad)
    ok &= good
    say(f"  no family line has a zero: {nozero};  every line with a spectrum is a strict local maximum: {allstrict};  lines "
        f"short of Lemma 2 without a spectrum are Fourier states only: {undecided_ok};  dicyclic lines occur only for index "
        f"m in {sorted(m_seen)} and characters of order {sorted(set(o for t in orders_seen for o in t))}, the order-2 ones "
        f"being the Fourier states: {not fourier_bad};  exceptional lines only at p <= 2|G| - 1: {not exc_bad};  every "
        f"group of the right order: {not groups_bad}  {'ok' if good else 'FAIL'}")
    say("")
    return ok, stats, fourier_second


# ------------------------------------------------------------------------------------------------- Part D
def partD(say):
    say(f"Part D. The T states psi_a = sum omega^(a x^3)|x>/sqrt p at every prime 5 <= p < {PD}: W takes the values "
        "K(2a, B)/p^2, K(A, B) = sum_y omega^(A y^3 + B y), each p times")
    ok = True
    w = dict(im=0.0, m2=0.0, m4=0.0)
    zero_bad, nz_bad = [], []
    hold = (np.inf, None); rmin = (np.inf, None); rmax = (0.0, None); kmin = (np.inf, None)
    for p in primerange(5, PD):
        y = np.arange(p, dtype=np.int64)
        for a in cube_classes(p):
            A = 2 * a % p
            K = np.fft.ifft(np.exp(2j * np.pi * ((A * ((y ** 3) % p)) % p) / p)) * p
            w["im"] = max(w["im"], float(np.abs(K.imag).max()) / math.sqrt(p))
            K = K.real
            w["m2"] = max(w["m2"], abs(float((K ** 2).sum()) / p ** 2 - 1))
            w["m4"] = max(w["m4"], abs(float((K ** 4).sum()) / (2 * p ** 3 - p * p) - 1))
            ak = np.abs(K)
            if p % 3 == 2:
                if ak[0] > 1e-8 or int((ak < 1e-7 * math.sqrt(p)).sum()) != 1:
                    zero_bad.append(p)
                continue
            if ak.min() / math.sqrt(p) < kmin[0]:
                kmin = (float(ak.min() / math.sqrt(p)), p)
            if ak.min() < 1e-8:
                nz_bad.append(p)
            S = float(ak.sum()) / p
            hb = p / math.sqrt(2 * p - 1)
            if S / hb < hold[0]:
                hold = (S / hb, p)
            r = S / math.sqrt(p)
            if r < rmin[0]:
                rmin = (r, p)
            if r > rmax[0]:
                rmax = (r, p)
    good = w["im"] < 1e-9 and w["m2"] < 1e-9 and w["m4"] < 1e-9 and not zero_bad and not nz_bad and hold[0] > 1
    ok &= good
    say(f"  K real to {w['im']:.1e} (relative to sqrt p); sum_B K^2 = p^2 to {w['m2']:.1e}; sum_B K^4 = 2p^3 - p^2 to "
        f"{w['m4']:.1e} (relative)")
    say(f"  p = 2 mod 3: K(2a, B) = 0 exactly at B = 0, so W vanishes at exactly p points, at every such prime: "
        f"{not zero_bad};  p = 1 mod 3: no zero at any of the "
        f"three classes: {not nz_bad} (smallest |K|/sqrt p {kmin[0]:.2e} at p = {kmin[1]})")
    say(f"  p = 1 mod 3: S / (p / sqrt(2p - 1)) >= {hold[0]:.6f} (p = {hold[1]}), so S > sqrt(p/2) (Lemma 2); rho from "
        f"{rmin[0]:.6f} (p = {rmin[1]}) to {rmax[0]:.6f} (p = {rmax[1]})  {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part E
def fourier_sl(p, k=1):
    """S_s and lambda_s = <phi_-s|M_s|phi_-s> in closed form for phi_s = (|0> + s|+>)/norm on one block of k qudits read as
    F_q, q = p^k (s = +1: theta = 0, K = 0; s = -1: theta = pi, K = -2, which needs q >= 5).  With
    Lambda = sum_j |cos(2 pi j/p)| = 1/sin(pi/(2p)) and c_s^2 = 1/(2(1 + s/sqrt q)):
    q S_s = 1 + 2(q - 1) c_s^2 (1 + 2s/sqrt q) + (2 c_s^2/sqrt q)(q - 1)((q/p) Lambda - 1), and lambda_s the same with -s
    in place of s and the last term subtracted."""
    q = p ** k; r = math.sqrt(q)
    G = (q / p) / math.sin(math.pi / (2 * p)) - 1
    c2 = {1: 1 / (2 * (1 + 1 / r)), -1: 1 / (2 * (1 - 1 / r))}
    S, lamE = {}, {}
    for s in (1, -1):
        S[s] = (1 + 2 * (q - 1) * c2[s] * (1 + 2 * s / r) + (2 * c2[s] / r) * (q - 1) * G) / q
        t = -s
        lamE[s] = (1 + 2 * (q - 1) * c2[t] * (1 + 2 * t / r) - (2 * c2[t] / r) * (q - 1) * G) / q
    return S, lamE


def fourier_B(p):
    """B = sum over c in F_p, c != +-1, of |sighat(c)|, exactly: 1/p at c = 0, 1/(p sin(pi|c|/2p)) at odd c,
    1/(p cos(pi|c|/2p)) at even c != 0, over the representatives |c| <= (p - 1)/2 (the Dirichlet kernel)"""
    c = np.arange(2, (p - 1) // 2 + 1)
    return 1 / p + 2 * float((1 / (p * np.sin(np.pi * c[c % 2 == 1] / (2 * p)))).sum()) \
        + 2 * float((1 / (p * np.cos(np.pi * c[c % 2 == 0] / (2 * p)))).sum())


def fourier_numbers(p):
    S, lamE = fourier_sl(p)
    return S, lamE, fourier_B(p)


def b_upper(p):
    """Jordan's inequality on [0, pi/4] (sin x >= (2 sqrt 2/pi) x) for odd c, cos >= 1/sqrt 2 for even c, plus 1/p at c = 0
    and |K|/p <= 2/p:  B + |K|/p <= (1 + ln((p - 1)/2))/sqrt 2 + 3/p"""
    return (1 + math.log((p - 1) / 2)) / math.sqrt(2) + 3 / p


def partE(say):
    say(f"Part E. Theorem F: the Fourier states phi_+- = (|0> +- |+>)/norm of E at every prime p >= 5.  Their sign "
        f"operators commute with the torus and with the Fourier transform, so the spectrum is S, lambda_E (on the other "
        f"Fourier state) and the mu_chi of TWO_LINE.md, Lemma B, each at most B + |K|/p in size.  Brute force below {PE}; "
        f"the closed forms at every prime below {PF}.")
    ok = True
    w = dict(S=0.0, lam=0.0, cross=0.0, crit=0.0, sh=0.0, over=-np.inf)
    second = {1: (np.inf, None), -1: (np.inf, None)}
    for p in primerange(5, PE):
        one = One(p)
        fs = fourier_states(one)
        S, lamE, B = fourier_numbers(p)
        j = np.arange(p)
        sh = np.abs(np.fft.fft(np.sign(np.cos(2 * np.pi * j / p)))) / p
        cc = np.minimum(j, p - j)
        want = np.full(p, 1 / p)
        od, ev = (cc % 2 == 1), (cc % 2 == 0) & (cc > 0)
        want[od] = 1 / (p * np.sin(np.pi * cc[od] / (2 * p)))
        want[ev] = 1 / (p * np.cos(np.pi * cc[ev] / (2 * p)))
        w["sh"] = max(w["sh"], float(np.abs(sh - want).max()))
        for s, phi, oth in ((1, fs[0], fs[1]), (-1, fs[1], fs[0])):
            W, _ = one.wigner(phi)
            M = one.sign_op(np.sign(W)); M = (M + M.conj().T) / 2
            w["S"] = max(w["S"], abs(float(np.abs(W).sum()) - S[s]))
            w["lam"] = max(w["lam"], abs(float(np.vdot(oth, M @ oth).real) - lamE[s]))
            w["cross"] = max(w["cross"], abs(complex(np.vdot(oth, M @ phi))))
            w["crit"] = max(w["crit"], float(np.abs(M @ phi - S[s] * phi).max()))
            lam = list(np.linalg.eigvalsh(M))
            lam.pop(int(np.argmin(np.abs(np.array(lam) - S[s]))))
            lam.pop(int(np.argmin(np.abs(np.array(lam) - lamE[s]))))
            K = 0 if s == 1 else 2
            w["over"] = max(w["over"], max(abs(x) for x in lam) - (B + K / p))
            top = max(max(lam), lamE[s])
            if S[s] - top < second[s][0]:
                second[s] = (S[s] - top, p)
    good = (w["S"] < 1e-9 and w["lam"] < 1e-9 and w["cross"] < 1e-9 and w["crit"] < 1e-9 and w["sh"] < 1e-12
            and w["over"] < 1e-9 and min(second[1][0], second[-1][0]) > 0)
    ok &= good
    say(f"  5 <= p < {PE}, brute force: S closed form {w['S']:.1e}; lambda_E closed form {w['lam']:.1e}; <phi_-+|M|phi_+-> "
        f"{w['cross']:.1e}; M phi = S phi {w['crit']:.1e}; |sighat(c)| closed forms {w['sh']:.1e}; every other eigenvalue "
        f"within B + |K|/p (largest excess {w['over']:+.1e});  smallest S - (second eigenvalue): phi_+ {second[1][0]:.6f} "
        f"(p = {second[1][1]}), phi_- {second[-1][0]:.6f} (p = {second[-1][1]})  {'ok' if good else 'FAIL'}")
    # the closed forms at every prime: lambda_E < S; S > B + |K|/p (exactly below 10^4, by the bound from 13 on)
    bad, lam_bad, low_bad, gap = [], [], [], {1: (np.inf, None), -1: (np.inf, None)}
    exact = {1: (np.inf, None), -1: (np.inf, None)}
    l2_last = {1: None, -1: None}
    lam_ratio = -np.inf
    g_prev, g_inc = None, True
    for p in primerange(5, PF):
        S, lamE, B = fourier_numbers(p) if p < 10 ** 4 else (fourier_numbers_fast(p) + (None,))
        bu = b_upper(p)
        for s in (1, -1):
            K = 0 if s == 1 else 2
            if abs(lamE[s]) >= S[s]:
                lam_bad.append((p, s))
            if p >= 11 or s == 1:
                lam_ratio = max(lam_ratio, lamE[s] * p)            # lambda_E < 1/p
            if 2 * S[s] ** 2 > p:
                l2_last[s] = p
            if B is not None:
                m = S[s] - (B + K / p)
                if m < exact[s][0]:
                    exact[s] = (m, p)
                if m <= 0:
                    bad.append((p, s))
            if p >= 13:
                if S[s] < 2 / math.pi * math.sqrt(p):
                    low_bad.append((p, s))
                d = S[s] - bu
                if d < gap[s][0]:
                    gap[s] = (d, p)
        if p >= 13:
            g = 2 / math.pi * math.sqrt(p) - bu
            if g <= 0 or (g_prev is not None and g <= g_prev):
                g_inc = False
            g_prev = g
    good = (not bad and not lam_bad and not low_bad and g_inc and lam_ratio < 1 and exact[1][0] > 0 and exact[-1][0] > 0
            and gap[1][0] > 0 and gap[-1][0] > 0)
    ok &= good
    say(f"  every prime 5 <= p < {PF}: |lambda_E| < S: {not lam_bad} (and lambda_E < 1/p except phi_- at 5 and 7: largest "
        f"p lambda_E {lam_ratio:.4f});  below 10^4, S - (B + |K|/p) >= {exact[1][0]:.6f} for phi_+ (p = {exact[1][1]}), "
        f"{exact[-1][0]:.6f} for phi_- (p = {exact[-1][1]});  from 13 on, S >= (2/pi) sqrt p: {not low_bad}, and "
        f"g(p) = (2/pi) sqrt p - ((1 + ln((p - 1)/2))/sqrt 2 + 3/p) positive and increasing at every prime: {g_inc} "
        f"(g(13) = {2 / math.pi * math.sqrt(13) - b_upper(13):.6f});  smallest S - bound {gap[1][0]:.6f} (phi_+, p = "
        f"{gap[1][1]}), {gap[-1][0]:.6f} (phi_-, p = {gap[-1][1]})  {'ok' if good else 'FAIL'}")
    # k >= 2: S against two_line.py's S formula, the largest mu from its exact tables, and the bound
    import two_line as tw
    wq = dict(S=0.0, over=-np.inf, n=0); mq = {1: (np.inf, None), -1: (np.inf, None)}
    for p in primerange(3, 60):
        T = tw.table(p)
        B = fourier_B(p)
        for k in range(2, 40):
            q = p ** k
            if q > 10 ** 7:
                break
            S, lamE = fourier_sl(p, k)
            for s in (1, -1):
                c = 1 / math.sqrt(2 * (1 + s / math.sqrt(q)))
                al, be = np.array([c], complex), np.array([s * c], complex)
                wq["S"] = max(wq["S"], abs(float(tw.S_formula(T, al, be, k)[0]) - S[s]))
                mu = float(tw.mu_max(T, al, be, k)[0])
                K = 0 if s == 1 else 2
                wq["over"] = max(wq["over"], mu - (B + K / q))
                d = S[s] - max(mu, lamE[s])
                if d < mq[s][0]:
                    mq[s] = (d, q)
                wq["size"] = min(wq.get("size", np.inf), S[s] - abs(lamE[s]), S[s] - (B + K / q))
                wq["n"] += 1
    up = all(2 / math.pi * p > b_upper(p) for p in primerange(5, PF))
    low = all(min(fourier_sl(p, k)[0].values()) >= 2 / math.pi * math.sqrt(p ** k)
              for p in primerange(3, 200) for k in range(2, 6))
    good = wq["S"] < 1e-9 and wq["over"] < 1e-9 and mq[1][0] > 0 and mq[-1][0] > 0 and up and low and wq["size"] > 0
    ok &= good
    say(f"  k >= 2 (q = p^k <= 10^7, p < 60; {wq['n']} cases): S closed form against two_line.py's S formula "
        f"{wq['S']:.1e}; largest mu (two_line.py's exact tables) within B + |K|/q (largest excess {wq['over']:+.1e}); smallest "
        f"S - max(mu, lambda_E): phi_+ {mq[1][0]:.6f} (q = {mq[1][1]}), phi_- {mq[-1][0]:.6f} (q = {mq[-1][1]}); smallest "
        f"S - max(|lambda_E|, B + |K|/q) {wq['size']:.6f};  "
        f"S >= (2/pi) sqrt q at k = 2..5, p < 200: {low}; (2/pi) p > (1 + ln((p - 1)/2))/sqrt 2 + 3/p at every prime "
        f"5 <= p < {PF}: {up}  {'ok' if good else 'FAIL'}")
    # the identities behind the proof: S + lambda and S - lambda in closed form, and the two lower bounds on S
    wi, lb_bad, r_seen = 0.0, [], []
    for p in primerange(3, PF):
        L = 1 / math.sin(math.pi / (2 * p))
        r_seen.append(2 - 2 * L / p)
        for k in ((1, 2, 3) if p < 1000 else (1,)):
            q = p ** k
            if q < 5:
                continue
            rq = math.sqrt(q)
            S, lamE = fourier_sl(p, k)
            want = {(1, 1): 2 - 2 * L / p, (1, -1): 2 * rq * L / p,
                    (-1, 1): 2 - 4 / q + 2 * L / p, (-1, -1): (2 / rq) * ((q / p) * L - 2)}
            for s in (1, -1):
                for t in (1, -1):
                    wi = max(wi, abs(S[s] + t * lamE[s] - want[(s, t)]) / max(1.0, S[s]))
            if S[1] < 2 / math.pi * rq + 1 - 2 / math.pi - 1e-12 or \
                    S[-1] < 2 / math.pi * rq + 1 + 2 / math.pi - 2 / rq - 2 / q - 1e-12:
                lb_bad.append(q)
    # p sin(pi/(2p)) rises with p, since sin x / x falls on (0, pi/2].  Past ~2 x 10^5 the steps are below one rounding
    # unit and the floating-point values jitter, so the rise is checked below 10^4 and the ceiling at every prime
    r_inc = (all(y > x for x, y in zip(r_seen[:1228], r_seen[1:1229])) and max(r_seen) < 2 - 4 / math.pi)
    good = wi < 1e-9 and not lb_bad and r_inc and abs(r_seen[0] - 2 / 3) < 1e-12
    ok &= good
    say(f"  the proof's identities, every prime 3 <= p < {PF} (k = 1; k = 2, 3 below 1000; q >= 5): S_+ + lambda_+ = "
        f"2 - 2 Lambda/p, S_+ - lambda_+ = 2 sqrt q Lambda/p, S_- + lambda_- = 2 - 4/q + 2 Lambda/p, S_- - lambda_- = "
        f"(2/sqrt q)((q/p) Lambda - 2), to {wi:.1e} (relative);  S_+ >= (2/pi) sqrt q + 1 - 2/pi and S_- >= (2/pi) sqrt q + "
        f"1 + 2/pi - 2/sqrt q - 2/q: {not lb_bad};  2 - 2 Lambda/p rises from 2/3 (p = 3) toward 2 - 4/pi = "
        f"{2 - 4 / math.pi:.6f} (the rise checked below 10^4, the ceiling at every prime): {r_inc}  {'ok' if good else 'FAIL'}")
    pl = max(primerange(PF - 1000, PF))
    Sl = fourier_numbers_fast(pl)[0]
    say(f"  Lemma 2 (2 S^2 > p) last holds at p = {l2_last[1]} for phi_+ and p = {l2_last[-1]} for phi_-; rho -> 2/pi = "
        f"{2 / math.pi:.6f} (at p = {pl}: phi_+ {Sl[1] / math.sqrt(pl):.6f}, phi_- {Sl[-1] / math.sqrt(pl):.6f})")
    say("")
    return ok


def fourier_numbers_fast(p):
    return fourier_sl(p)


# ------------------------------------------------------------------------------------------------- main
def main():
    below_normal()
    t00 = time.time()
    out = []

    def say(s=""):
        print(s, flush=True)
        out.append(s)

    rng = np.random.default_rng(20261230)
    say("one_qudit.py -- every Clifford-stabilizer state of one qudit of prime size p, sorted and tested (2026-12-30)")
    say("")
    parts = sys.argv[1:] or ["A", "B", "C", "D", "E"]
    okA = partA(say, rng) if "A" in parts else True
    okB = partB(say, rng)[0] if "B" in parts else True
    okC = partC(say, rng)[0] if "C" in parts else True
    okD = partD(say) if "D" in parts else True
    okE = partE(say) if "E" in parts else True
    allok = okA and okB and okC and okD and okE
    say(f"Part A {okA}, Part B {okB}, Part C {okC}, Part D {okD}, Part E {okE}")
    say(f"all checks hold: {allok}   [{time.time() - t00:.0f} s]")
    if not sys.argv[1:]:
        with open(os.path.join(HERE, "one_qudit_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
