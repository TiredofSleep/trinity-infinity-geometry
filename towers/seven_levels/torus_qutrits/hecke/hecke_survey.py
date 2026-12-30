"""hecke_survey.py -- the Hecke states (the turn: a non-split torus of SL(2, F_q)) on one qudit of size q = p^k, every
one of them compared with the Haar mean (2026-12-28).

The states are round 11's (../../oscillator_states.py), built over F_q instead of F_p: the eigenvectors of the chirp
U = sum_(x,y) w^Tr(tau/4 (x^2 + y^2) - x y) |x><y| / sqrt q, with w = e^(2 pi i/p) and Tr the trace to F_p.  This is a
Clifford unitary whose symplectic map is S = [[tau/2, 1], [tau^2/4 - 1, tau/2]], and tau is the first element (in index
order) for which S has order q + 1, so S generates a non-split torus.  F_q comes from ../threshold/fieldp.py.  The
Wigner function is round 11's, over F_q: W(x, xi) = (1/q) sum_y conj psi(x + y) psi(x - y) w^Tr(2 xi y).

Checks, at every size: U is unitary; its q eigenvalues are distinct, so every eigenvector is one line; every
eigenvector's W sums to 1, its squares to 1/q (Moyal), it is real, and it takes at most q + 2 distinct values (a state
that the torus fixes up to phase is constant on the torus's circles).  At the primes given with --check, the smallest
and mean S/sqrt p must equal round 11's logged values (../../oscillator_states_run.log, 6 decimals).  The edge: the cat
(|1> - |-1>)/sqrt 2 must have S = 1 + (1/p) sum_(j mod p) |cos(2 pi j/p)|.

Run:  python -I -B -X utf8 hecke_survey.py OUTNAME p:k p:k ...   (each field given as its prime p and degree k, so
      q = p^k is never factored; fieldp certifies the field; writes OUTNAME)
"""
import math, os, sys, time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "threshold")); sys.path.insert(0, os.path.dirname(HERE))
import fieldp
from torus_lib import below_normal, haar_mean


class Arith:
    def __init__(self, p, k):
        F = fieldp.Field(p, k)
        self.F, self.p, self.k, self.q = F, p, k, F.q
        q, C, wts, lg, ex = F.q, F.coords, F.wts, F.lg, F.ex
        self.add = ((C[:, None, :] + C[None, :, :]) % p) @ wts
        self.neg = ((-C) % p) @ wts
        self.sub = self.add[:, self.neg]                       # sub[a, b] = a - b
        x = np.arange(q)
        acc = np.zeros((q, k), np.int64)
        for i in range(k):
            xi = np.where(x == 0, 0, ex[(np.maximum(lg[x], 0) * p ** i) % (q - 1)])
            acc = (acc + C[xi]) % p
        assert (acc[:, 1:] == 0).all(), "the trace must land in F_p"
        self.tr = acc[:, 0]
        self.one = F.one
        self.elt = lambda n: (n % p) * p ** (k - 1)            # the integer n as an element of F_p inside F_q

    def mul(self, a, b):
        lg, ex, q = self.F.lg, self.F.ex, self.q
        a, b = np.asarray(a), np.asarray(b)
        r = ex[(np.maximum(lg[a], 0) + np.maximum(lg[b], 0)) % (q - 1)]
        return np.where((a == 0) | (b == 0), 0, r)

    def inv(self, a):
        assert a != 0
        return int(self.F.ex[(-self.F.lg[a]) % (self.q - 1)])

    def smul(self, a, b):
        return int(self.mul(a, b))

    def mat_mul(self, A, B):
        (a, b), (c, d) = A
        (e, f), (g, h) = B
        ad, m = self.add, self.smul
        return ((int(ad[m(a, e), m(b, g)]), int(ad[m(a, f), m(b, h)])),
                (int(ad[m(c, e), m(d, g)]), int(ad[m(c, f), m(d, h)])))

    def mat_order(self, S, limit):
        I = ((self.one, 0), (0, self.one))
        M = S
        for n in range(1, limit + 1):
            if M == I:
                return n
            M = self.mat_mul(M, S)
        return None


def chirp(A):
    q, p = A.q, A.p
    half, inv4 = A.inv(A.elt(2)), A.inv(A.elt(4))
    for tau in range(q):
        a = A.smul(tau, half)
        c = int(A.sub[A.smul(A.smul(tau, tau), inv4), A.one])
        S = ((a, A.one), (c, a))
        if A.mat_order(S, 2 * (q + 1)) == q + 1:
            break
    else:
        raise RuntimeError("no generator of a non-split torus")
    x = np.arange(q)
    sq = A.mul(x, x)
    s2 = A.add[sq[:, None], sq[None, :]]
    m1 = A.mul(A.smul(tau, inv4), s2)
    xy = A.mul(x[:, None], x[None, :])
    U = np.exp(2j * np.pi * A.tr[A.sub[m1, xy]] / p) / math.sqrt(q)
    return tau, U


def wigner_setup(A):
    q, p, k = A.q, A.p, A.k
    two = A.elt(2)
    xi = np.arange(q)
    L = np.stack([A.tr[A.mul(A.mul(two, xi), p ** (k - 1 - j))] for j in range(k)], axis=1)   # Tr(2 xi t^j)
    return L @ A.F.wts


def wigner(P, A, lidx):
    """W[s, x, xi] for the rows P[s] (states), by one k-dimensional Fourier transform per x"""
    q, p, k = A.q, A.p, A.k
    f = P.conj()[:, A.add] * P[:, A.sub]                       # conj psi(x + y) psi(x - y)
    g = scipy.fft.ifftn(f.reshape((len(P), q) + (p,) * k), axes=tuple(range(2, 2 + k)), workers=3)
    g = g.reshape(len(P), q, q)[:, :, lidx]
    return g.real, float(np.abs(g.imag).max())


def run_size(p, k, say):
    t0 = time.time()
    A = Arith(p, k)
    q = A.q
    tau, U = chirp(A)
    unitary = np.allclose(U @ U.conj().T, np.eye(q), atol=1e-10)
    ev, V = np.linalg.eig(U)
    V = V / np.linalg.norm(V, axis=0, keepdims=True)
    d = np.abs(ev[:, None] - ev[None, :]) + 4 * np.eye(q)
    gap = float(d.min())
    ortho = np.allclose(V.conj().T @ V, np.eye(q), atol=1e-8)
    lidx = wigner_setup(A)
    H = haar_mean(q)
    S = np.empty(q); par = np.empty(q); worst = dict(sum1=0.0, sum2=0.0, imag=0.0, levels=0)
    B = max(1, min(16, int(4e6 // (q * q))))
    for i in range(0, q, B):
        W, im = wigner(V.T[i:i + B], A, lidx)
        S[i:i + B] = np.abs(W).sum(axis=(1, 2))
        par[i:i + B] = q * W[:, 0, 0]
        worst["sum1"] = max(worst["sum1"], float(np.abs(W.sum(axis=(1, 2)) - 1).max()))
        worst["sum2"] = max(worst["sum2"], float(np.abs((W ** 2).sum(axis=(1, 2)) - 1 / q).max()) * q)
        worst["imag"] = max(worst["imag"], im)
        for j, w in enumerate(W):
            if (i + j) % max(1, q // 8) == 0:                 # about eight states per size
                worst["levels"] = max(worst["levels"], np.unique(np.round(w * q ** 1.5, 6)).size)
    cat = np.zeros((1, q), complex); cat[0, A.one] = 1 / math.sqrt(2); cat[0, A.neg[A.one]] = -1 / math.sqrt(2)
    Wc, _ = wigner(cat, A, lidx)
    S_cat = float(np.abs(Wc).sum())
    S_cat_formula = 1 + sum(abs(math.cos(2 * math.pi * j / p)) for j in range(p)) / p
    ok = (unitary and ortho and gap > 1e-6 and worst["sum1"] < 1e-9 and worst["sum2"] < 1e-9 and worst["imag"] < 1e-9
          and worst["levels"] <= q + 2 and abs(S_cat - S_cat_formula) < 1e-9)
    ratio = S / H
    lose = np.flatnonzero(ratio < 1)
    say(f"{q:6d} {p:5d} {k:2d} {tau:6d} {q:6d} {lose.size:6d}   {ratio.min():9.6f}   {(S / math.sqrt(q)).min():9.6f}"
        f"   {(S / math.sqrt(q)).mean():9.6f}   {S_cat:8.6f}   {worst['levels']:6d}   {'ok' if ok else 'FAIL'}"
        f"   [{time.time() - t0:5.1f} s]")
    return dict(q=q, ok=ok, lose=[(int(j), int(round(par[j])), float(ratio[j])) for j in lose],
                minS=float((S / math.sqrt(q)).min()), meanS=float((S / math.sqrt(q)).mean()), minratio=float(ratio.min()))


def main():
    below_normal()
    outname = sys.argv[1]
    fields = sorted((int(a.split(":")[0]) ** int(a.split(":")[1]), int(a.split(":")[0]), int(a.split(":")[1]))
                    for a in sys.argv[2:])
    out = []
    def say(s=""):
        print(s, flush=True); out.append(s)
    say("the Hecke states (a non-split torus of SL(2, F_q)): every eigenvector of the chirp, against the Haar mean")
    say("columns: q, p, k, tau, states, losing states, min S/Haar mean, min S/sqrt q, mean S/sqrt q, edge cat S, "
        "most distinct W values (about eight states checked per size), checks")
    res = [run_size(p, k, say) for _, p, k in fields]
    say()
    log = {}
    for line in open(os.path.join(HERE, "..", "..", "oscillator_states_run.log"), encoding="utf-8"):
        f = line.split()
        if len(f) >= 10 and f[0] == "TORUS" and f[2] == "nonsplit":
            log[int(f[1])] = (float(f[8]), float(f[6]))
    for r in res:
        if r["q"] in log:
            mn, me = log[r["q"]]
            agree = abs(r["minS"] - mn) < 2e-6 and abs(r["meanS"] - me) < 2e-6
            say(f"round 11 check at p = {r['q']}: min S/sqrt p {r['minS']:.6f} (logged {mn:.6f}), mean {r['meanS']:.6f} "
                f"(logged {me:.6f}): {'agree' if agree else 'DISAGREE'}")
            r["ok"] = r["ok"] and agree
    say()
    for r in res:
        for j, eps, rt in r["lose"]:
            say(f"  q = {r['q']:5d}: state {j:5d}  parity {eps:+d}   S / Haar mean = {rt:.6f}")
    losing = [r["q"] for r in res if r["lose"]]
    say()
    say(f"sizes with a losing Hecke state: {losing}")
    say(f"all checks passed: {all(r['ok'] for r in res)}")
    open(os.path.join(HERE, outname), "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
