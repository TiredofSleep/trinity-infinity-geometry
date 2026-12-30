"""structure_check.py -- the product rule, checked directly on n qutrits (2026-12-29).

For every signed cycle type of n = 1 .. NMAX qutrits this builds the torus as symplectic matrices over F_3, one generator per
cycle, block diagonal: a + cycle of length k is diag(z, 1/z) on F_q^2, q = 3^k, z a generator of F_q^*; a - cycle is
[[0, -1], [1, tau]] of order q + 1.  F_q^2 is read as F_3^(2k) with the coordinates of x in the basis 1, t, .., t^(k-1)
and the coordinates Tr(xi t^i) of xi (the trace-dual basis), so the form Tr(x xi' - xi x') becomes the standard one.
It then builds the Clifford unitaries of the generators from scratch:
    Y = sum_u D(g u)|0><0|D(u)^+  =  sum_u tau^(x'.xi' - x.xi) |x'><x|,      (x', xi') = g(x, xi),
which commutes with the Weyl operators as U_g must, so Y = c U_g (c != 0 because <0|U_g|0> != 0).  It finds the torus's
joint eigenspaces, and for each one-line eigenspace computes sum|W| from the n-qutrit Wigner function itself,
    sum_u |W(u)| = (1/d) sum_{x, xi} |sum_y conj(psi(y + x)) psi(-y) omega^(xi.y)|,      d = 3^n.
Each type is done twice: as built, and conjugated by a random symplectic matrix (a product of random transvections).
Predictions, from the face pages' formulas (blocks.py): eigenspace dimensions = products of the cycles' dimensions (a +
cycle: q - 2 lines and one plane; a - cycle: q lines), and the one-line values = all products of the cycles' values.
Run from this folder:  python -I -B -X utf8 structure_check.py [NMAX]      (NMAX = 5 by default; writes structure_check_out.txt)"""
import itertools, math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft
import scipy.linalg

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, HERE):
    sys.path.insert(0, _d)
import fieldp
from torus_lib import below_normal
import blocks

OMEGA = np.exp(2j * np.pi / 3)
TAU = OMEGA ** 2                                       # tau^2 = omega: tau = omega^(1/2), as 2^(-1) = 2 mod 3


class SmallField:
    """F_q, q = 3^k, by fieldp: element indices, coordinates on 1, t, .., t^(k-1)"""
    def __init__(self, k):
        F = fieldp.Field(3, k)
        self.k, self.q = k, 3 ** k
        self.coords, self.lg, self.ex = F.coords, F.lg, F.ex
        self.wts = 3 ** np.arange(k - 1, -1, -1)
        self.one = int(F.one)

    def idx(self, v):
        return int(np.dot(np.asarray(v) % 3, self.wts))

    def add(self, a, b):
        return self.idx(self.coords[a] + self.coords[b])

    def neg(self, a):
        return self.idx(-self.coords[a])

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return int(self.ex[(self.lg[a] + self.lg[b]) % (self.q - 1)])

    def inv(self, a):
        return int(self.ex[(-self.lg[a]) % (self.q - 1)])

    def tr(self, a):
        s, b = 0, a
        for _ in range(self.k):
            s = self.add(s, b)
            b = self.mul(self.mul(b, b), b)
        c = self.coords[s]
        assert not c[1:].any(), "the trace must lie in F_3"
        return int(c[0])


def block_matrix(K, A):
    """the 2k x 2k matrix over F_3 of (x, xi) -> (a x + b xi, c x + d xi), A = ((a, b), (c, d)) over F_q"""
    k, q = K.k, K.q
    tpow = [3 ** (k - 1 - j) for j in range(k)]                  # the index of t^j
    L = {}
    for xi in range(q):
        L[tuple(K.tr(K.mul(xi, tpow[i])) for i in range(k))] = xi
    def Lof(xi):
        return [K.tr(K.mul(xi, tpow[i])) for i in range(k)]
    (a, b), (c, d) = A
    G = np.zeros((2 * k, 2 * k), np.int64)
    for j in range(k):
        x = tpow[j]
        G[:k, j] = K.coords[K.mul(a, x)]; G[k:, j] = Lof(K.mul(c, x))
        e = [0] * k; e[j] = 1
        xi = L[tuple(e)]
        G[:k, k + j] = K.coords[K.mul(b, xi)]; G[k:, k + j] = Lof(K.mul(d, xi))
    return G % 3


def Jmat(m):
    J = np.zeros((2 * m, 2 * m), np.int64)
    J[:m, m:] = np.eye(m, dtype=np.int64); J[m:, :m] = -np.eye(m, dtype=np.int64)
    return J


def is_symplectic(g):
    m = g.shape[0] // 2
    return ((g.T @ Jmat(m) @ g - Jmat(m)) % 3 == 0).all()


def mat_order(g, limit):
    I = np.eye(g.shape[0], dtype=np.int64); M = g.copy(); n = 1
    while not (M == I).all():
        M = M @ g % 3; n += 1
        assert n <= limit
    return n


def cycle_generator(k, sign):
    """the generator of the cycle's torus, as a 2k x 2k matrix over F_3, and its order"""
    K = SmallField(k); q = K.q; one = K.one
    if sign == "+":
        z = int(K.ex[1])
        A = ((z, 0), (0, K.inv(z)))
        g = block_matrix(K, A)
        assert mat_order(g, q - 1) == q - 1
        return g, q - 1
    for tau in range(q):                                           # [[0, -1], [1, tau]], of order q + 1
        A = ((0, K.neg(one)), (one, tau))
        g = block_matrix(K, A)
        try:
            if mat_order(g, q + 1) == q + 1:
                return g, q + 1
        except AssertionError:
            pass
    raise RuntimeError("no generator of order q + 1")


def embed(g, start, k, n):
    """the 2n x 2n matrix acting as g on the qutrits start .. start + k - 1 and as the identity elsewhere"""
    G = np.eye(2 * n, dtype=np.int64)
    pos = list(range(start, start + k)) + list(range(n + start, n + start + k))
    G[np.ix_(pos, pos)] = g
    return G


def random_symplectic(n, rng, steps):
    J = Jmat(n); h = np.eye(2 * n, dtype=np.int64)
    for _ in range(steps):
        v = rng.integers(0, 3, 2 * n)
        if not v.any():
            continue
        c = int(rng.integers(1, 3))
        T = (np.eye(2 * n, dtype=np.int64) + c * np.outer(v, v @ J)) % 3       # u -> u + c (v^T J u) v
        h = T @ h % 3
    assert is_symplectic(h)
    return h


def sp_inverse(h):
    m = h.shape[0] // 2
    J = Jmat(m)
    return (-J @ h.T @ J) % 3


class Qutrits:
    def __init__(self, n):
        self.n, self.d = n, 3 ** n
        self.w = 3 ** np.arange(n - 1, -1, -1)
        self.digits = np.array(list(itertools.product(range(3), repeat=n)), np.int64).reshape(self.d, n)
        self.phase = np.array(list(itertools.product(range(3), repeat=2 * n)), np.int64).reshape(self.d ** 2, 2 * n)
        Yd = self.digits
        self.plus = ((Yd[:, None, :] + Yd[None, :, :]) % 3) @ self.w          # [x, y] -> index of y + x
        self.neg = ((-Yd) % 3) @ self.w

    def weyl(self, u):
        n, d = self.n, self.d
        x, xi = np.asarray(u[:n]) % 3, np.asarray(u[n:]) % 3
        D = np.zeros((d, d), complex)
        ys = self.digits
        tgt = ((ys + x) % 3) @ self.w
        ph = TAU ** ((-int(x @ xi)) % 3) * OMEGA ** (((ys + x) % 3) @ xi % 3)
        D[tgt, np.arange(d)] = ph
        return D

    def clifford(self, g):
        n, d = self.n, self.d
        u = self.phase; gu = u @ g.T % 3
        ph = (np.sum(gu[:, :n] * gu[:, n:], 1) - np.sum(u[:, :n] * u[:, n:], 1)) % 3
        Y = np.zeros((d, d), complex)
        np.add.at(Y, (gu[:, :n] @ self.w, u[:, :n] @ self.w), TAU ** ph)
        c = math.sqrt(np.trace(Y @ Y.conj().T).real / d)
        U = Y / c
        err = np.abs(U @ U.conj().T - np.eye(d)).max()
        for i in range(2 * n):                                     # U D(e) U^+ = D(g e) on the basis vectors
            e = np.zeros(2 * n, np.int64); e[i] = 1
            err = max(err, np.abs(U @ self.weyl(e) @ U.conj().T - self.weyl(g @ e % 3)).max())
        return U, err

    def sum_abs_w(self, psi):
        d = self.d
        Fm = np.conj(psi[self.plus]) * psi[self.neg][None, :]
        G = np.abs(scipy.fft.fftn(Fm.reshape((d,) + (3,) * self.n), axes=tuple(range(1, self.n + 1)))).reshape(d, d)
        return G.sum() / d, (G ** 2).sum() / d ** 2


def joint_eigenspaces(Us, rng):
    """orthonormal joint eigenvectors of commuting unitaries, grouped by their eigenvalue tuples"""
    d = Us[0].shape[0]
    A = sum(complex(rng.normal(), rng.normal()) * U for U in Us)
    T, Z = scipy.linalg.schur(A, output="complex")
    lam = np.array([[np.vdot(Z[:, j], U @ Z[:, j]) for U in Us] for j in range(d)])
    resid = max(np.abs(U @ Z - Z * lam[:, i][None, :]).max() for i, U in enumerate(Us))
    groups = []
    for j in range(d):
        for g in groups:
            if np.abs(lam[g[0]] - lam[j]).max() < 1e-6:
                g.append(j); break
        else:
            groups.append([j])
    return Z, groups, resid


def partitions(n, maxpart=None):
    maxpart = n if maxpart is None else maxpart
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def main():
    below_normal()
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = open(os.path.join(HERE, "structure_check_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    rng = np.random.default_rng(20261229)
    t0 = time.time()
    face = {}
    for k in range(1, NMAX + 1):                                   # the face pages' values, one per character
        for sg, fn in (("+", blocks.stretch), ("-", blocks.turn)):
            reps, wts, S, err0 = fn(3, k)
            face[(k, sg)] = np.repeat(S, wts)
    gens = {}
    for k in range(1, NMAX + 1):
        for sg in "+-":
            g, order = cycle_generator(k, sg)
            assert is_symplectic(g)
            gens[(k, sg)] = (g, order)
    say("the torus of every signed cycle type, built over F_3 and checked against the product rule")
    say("columns: type; conjugated?; group order; eigenspace dimensions (as predicted?); one-line states; "
        "max |S - predicted| over them; worst Clifford error; worst eigen residual; |sum W^2 - 1/d| worst")
    allok = True; worst = dict(S=0.0, cliff=0.0, resid=0.0, w2=0.0)
    for n in range(1, NMAX + 1):
        Q = Qutrits(n)
        h = random_symplectic(n, rng, 6 * n * n)
        hinv = sp_inverse(h)
        ntypes = 0
        for a in range(n + 1):
            for alpha in partitions(a):
                for beta in partitions(n - a):
                    cyc = [(k, "+") for k in alpha] + [(k, "-") for k in beta]
                    ntypes += 1
                    name = " ".join(f"{k}{sg}" for k, sg in cyc)
                    # predictions
                    dims_pred = [1]; vals_pred = np.array([1.0])
                    for k, sg in cyc:
                        q = 3 ** k
                        dl = [1] * (q - 2) + [2] if sg == "+" else [1] * q
                        dims_pred = [x * y for x in dims_pred for y in dl]
                        vals_pred = (vals_pred[:, None] * face[(k, sg)][None, :]).ravel()
                    dims_pred.sort(); vals_pred.sort()
                    Gs, start, order = [], 0, 1
                    for k, sg in cyc:
                        g, o = gens[(k, sg)]
                        Gs.append(embed(g, start, k, n)); start += k; order *= o
                    for conj in (False, True):
                        G2 = [(h @ G @ hinv) % 3 for G in Gs] if conj else Gs
                        assert all(is_symplectic(G) for G in G2)
                        Us, cerr = [], 0.0
                        for G in G2:
                            U, e = Q.clifford(G); Us.append(U); cerr = max(cerr, e)
                        comm = max(np.abs(U1 @ U2 - U2 @ U1).max() for U1 in Us for U2 in Us)
                        Z, groups, resid = joint_eigenspaces(Us, rng)
                        dims = sorted(len(g) for g in groups)
                        lines = [g[0] for g in groups if len(g) == 1]
                        vals, w2 = [], 0.0
                        for j in lines:
                            s, s2 = Q.sum_abs_w(Z[:, j]); vals.append(s); w2 = max(w2, abs(s2 - 1 / Q.d))
                        vals = np.sort(np.array(vals))
                        dims_ok = dims == dims_pred
                        dS = float(np.abs(vals - vals_pred).max()) if dims_ok else float("inf")
                        ok = dims_ok and dS < 1e-9 and cerr < 1e-9 and comm < 1e-9 and resid < 1e-8 and w2 < 1e-12
                        allok &= ok
                        worst["S"] = max(worst["S"], dS); worst["cliff"] = max(worst["cliff"], cerr, comm)
                        worst["resid"] = max(worst["resid"], resid); worst["w2"] = max(worst["w2"], w2)
                        dsum = {x: dims.count(x) for x in sorted(set(dims))}
                        say(f"  n = {n}  {name:14s} {'conj' if conj else 'as built':8s} |T| = {order:6d}  dims {dsum} "
                            f"{'as predicted' if dims_ok else 'NOT AS PREDICTED'};  {len(lines):4d} lines, "
                            f"max |S - pred| {dS:.1e};  Clifford {max(cerr, comm):.1e}, resid {resid:.1e}, "
                            f"W^2 {w2:.1e}  {'ok' if ok else 'FAIL'}")
        say(f"n = {n}: {ntypes} types, each as built and conjugated   [{time.time() - t0:.0f} s]")
    say()
    say(f"worst over everything: |S - predicted| {worst['S']:.2e}, Clifford relations {worst['cliff']:.2e}, "
        f"eigen residual {worst['resid']:.2e}, |sum W^2 - 1/d| {worst['w2']:.2e}")
    say(f"all checks passed: {allok}   [{time.time() - t0:.0f} s]")
    assert allok


if __name__ == "__main__":
    main()
