"""no_zeros.py -- no Wigner zeros when the stabilizer's order is prime to p; the dicyclic lines far out (2026-12-30)

Theorem P (NO_ZEROS.md).  Let psi span a one-line joint eigenspace of a group G of Clifford operations on n qudits of odd
prime size p, with |G| prime to p.  A translation moves G into Sp(2n, p), and -1 may be added to it.  Then
    p^n W(u) = (1/|G|) sum_(h in G) conj<psi|mu(h)|psi> Tr(mu(h) A_u),
and each term is congruent to its value at u = 0 modulo a prime above p.  For h != -1 with -h fixing no vector,
Tr(mu(h) A_u) is Tr(mu(h) A_0) times a p-th root of unity.  When -h fixes a space of dimension 2e > 0, both traces are 0 or
p^e in size.  So p^n W(u) = p^n W(0) = +-1 modulo that prime, and W never vanishes.  ONE_QUDIT.md left the dicyclic lines
of orders 3, 4 and 6 open above p = 1000.  With no zeros, each is a strict local maximum once S > sqrt(p/2) (Lemma 2 of
LOCAL_MAXIMA.md).

Part A  one qudit, 3 <= p <= 23: every line of ONE_QUDIT.md's families, with its stabilizer in SL(2, p) and its full
        stabilizer in the Clifford group, translations included (one_qudit.stab_of).  For every line, the projector sum
        over the full stabilizer and the Wigner function it gives.  For the stabilizers in SL(2, p) of order prime to p:
        the projector sum, the Wigner function it gives, each term's residue, and p W(0) = +-1.  Also Tr mu(h) = +-1 for
        every h != 1 of order prime to p (det-1 normalization, p >= 5).  The lines whose stabilizers have order divisible
        by p are the control, and their zeros are counted.
Part B  two qudits of sizes 3, 5 and 7, and three qutrits: random symplectic elements.  For orders prime to p, every
        one-line eigenspace is tested with G = <h, -1>: the projector sum, each term (|Tr| = 0 or p^e when -h fixes a
        space of dimension 2e), and no zeros.  For orders divisible by p, the lines are the control.
Part C  the dicyclic lines of orders 3, 4 and 6 at every prime 5 <= p < PC, by fast constructions.  The stretch torus's lines
        come from multiplicative characters and a Gauss sum, with a closed form for W.  The turn torus's lines come from
        the torus generator, applied through the Fourier transform, with its det-1 scalar.  Below PV both are compared
        with one_qudit.py's lines.  Reported: S, rho, Lemma 2 and the smallest |W|.
Part D  the stretch torus's dicyclic lines from the closed form at every prime 5 <= p < PD, and at primes just above 10^6.
Run from this folder:  python -I -B -X utf8 no_zeros.py   (writes no_zeros_out.txt; below-normal priority, WORKERS workers)
"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import multiprocessing as mp
import numpy as np
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, os.path.join(TQ, "cycles"), os.path.join(TQ, "primes"), HERE):
    sys.path.insert(0, _d)
import one_qudit as oq
import structure_check_p as sc
from torus_lib import below_normal

PA = (3, 5, 7, 11, 13, 17, 19, 23)
PB = ((3, 2, 80), (5, 2, 60), (7, 2, 30), (3, 3, 40))
PC = 3000
PV = 400
PW = 100
PD = 2 * 10 ** 5
NEAR = 10 ** 6
WORKERS = 4


# ------------------------------------------------------------------------------------------------- Part A
def traces_A(one, U):
    """T[x, m] = Tr(U A_(x,m)), with A_(x,m) = sum_b omega^(m (b - x)) |2x - b><b| as in one_qudit.py"""
    p = one.p; x = np.arange(p)
    R = U[x[None, :], (2 * x[:, None] - x[None, :]) % p]          # R[x, b] = U[b, 2x - b]
    T = np.fft.ifft(R, axis=-1) * p                                 # sum_b R[x, b] omega^(m b)
    return T * one.root(-(x[:, None] * x[None, :]))


def det1(U, N, p):
    """the multiple c U with (c U)^N = 1 and det(c U) = 1, for U of projective order N prime to p"""
    UN = np.linalg.matrix_power(U, N)
    lamN = np.trace(UN) / U.shape[0]
    a = pow(p, -1, N); b = (1 - a * p) // N
    return (1 / np.linalg.det(U)) ** a * (1 / lamN) ** b * U, float(np.abs(UN - lamN * np.eye(U.shape[0])).max())


def partA(say):
    say("Part A. One qudit, 3 <= p <= 23: the projector sum, each term's residue, and the control")
    say("  For each line of ONE_QUDIT.md's families: its stabilizer G in SL(2, p), and the dimension of its joint eigenspace "
        "(the trace of the projector sum).  For the one-line ones with |G| prime to p: 'proj' is "
        "the projector sum against |psi><psi|, 'W' the Wigner function it gives against the direct one, 'unit' how far "
        "|Tr mu(h) A_0| is from 1 and |Tr mu(h) A_u / Tr mu(h) A_0| from 1, 'root' how far that ratio is from a p-th root "
        "of unity (h != -1), '-1' how far Tr mu(-1) A_u is from p [u = 0], 'centre' how far |p W(0)| is from 1.  'full': "
        "the same projector sum over each line's full stabilizer in the Clifford group, translations included "
        "(one_qudit.stab_of), for every line.")
    ok = True
    for p in PA:
        t0 = time.time()
        one = oq.One(p)
        G = oq.sl2_all(p)
        mus = np.array([one.mu(A) for A in G])
        orders = np.array([oq.morder(A, p, 2 * p + 4) for A in G])
        eye = np.eye(2, dtype=np.int64)
        minus = int(np.nonzero(((G + eye) % p == 0).all(axis=(1, 2)))[0][0])
        trbad = ntr = 0; scal = 0.0; trvals = set()
        allterm = dict(unit=0.0, root=0.0); nall = 0
        for i, (U, o) in enumerate(zip(mus, orders)):
            if o % p == 0 or o == 1:
                continue
            if p >= 5:
                U0, e = det1(U, int(o), p)
                scal = max(scal, e)
                t = complex(np.trace(U0)); ntr += 1
                trvals.add(int(round(t.real)) if abs(t.imag) < 1e-9 else None)
                trbad += int(min(abs(t - 1), abs(t + 1)) > 1e-9)
            if i != minus:
                T = traces_A(one, U); nall += 1
                r = T / T[0, 0]
                allterm["unit"] = max(allterm["unit"], abs(abs(T[0, 0]) - 1), float(np.abs(np.abs(r) - 1).max()))
                kk = np.angle(r) * p / (2 * np.pi)
                allterm["root"] = max(allterm["root"], float(np.abs(kk - np.rint(kk)).max()))
        rng = np.random.default_rng(p)
        fam = oq.families(one, rng)
        worst = dict(proj=0.0, W=0.0, unit=0.0, root=0.0, minus=0.0, centre=0.0)
        kinds, control, loose = {}, {}, {}
        zeros_prime = 0
        full = dict(proj=0.0, W=0.0, trace=0.0); full_near = 0.0; nfull = 0; moved = {}; same_full = True
        for name, psi in fam:
            lam = np.einsum("i,gij,j->g", np.conj(psi), mus, psi)
            stab = np.nonzero(np.abs(np.abs(lam) - 1) < 1e-9)[0]
            W, _ = one.wigner(psi)
            zero = bool(np.abs(W).min() < 1e-12)
            els, near = oq.stab_of(one, psi, G, mus)               # full stabilizer: every (v, g) with D(v) mu(g) psi ~ psi
            Pf = np.zeros((p, p), complex)
            for v, gi in els:
                U = one.weyl(v) @ mus[gi]
                Pf += np.conj(np.vdot(psi, U @ psi)) * U
            Pf /= len(els)
            full["proj"] = max(full["proj"], float(np.abs(Pf - np.outer(psi, np.conj(psi))).max()))
            full["W"] = max(full["W"], float(np.abs(np.fft.ifft(Pf[one.xp, one.xm], axis=-1) - W).max()))
            full["trace"] = max(full["trace"], abs(float(np.trace(Pf).real) - 1))
            full_near = max(full_near, near); nfull += 1
            if any(v != (0, 0) for v, _ in els):
                moved.setdefault(name, [set(), 0, 0]); moved[name][0].add(len(els))
                moved[name][1] += 1; moved[name][2] += int(zero)
            Pj = np.einsum("g,gij->ij", np.conj(lam[stab]), mus[stab]) / len(stab)
            dim = float(np.trace(Pj).real)
            if abs(dim - 1) > 1e-6:                        # not pinned by its stabilizer in SL(2, p)
                c = loose.setdefault(name, [0, 0, set(), set()])
                c[0] += 1; c[1] += int(zero); c[2].add(len(stab)); c[3].add(int(round(dim)))
                continue
            if (orders[stab] % p == 0).any():
                c = control.setdefault(name, [0, 0, set()])
                c[0] += 1; c[1] += int(zero); c[2].add(len(stab))
                continue
            k = kinds.setdefault(name, [0, set()]); k[0] += 1; k[1].add(len(stab))
            zeros_prime += int(zero)
            same_full &= (len(els) == len(stab))
            worst["proj"] = max(worst["proj"], float(np.abs(Pj - np.outer(psi, np.conj(psi))).max()))
            Wf = np.zeros((p, p), complex)
            for i in stab:
                T = traces_A(one, mus[i])
                Wf += np.conj(lam[i]) * T
                if i == minus:
                    worst["minus"] = max(worst["minus"], float(np.abs(T.ravel()[1:]).max()), abs(abs(T[0, 0]) - p))
                else:
                    r = T / T[0, 0]
                    worst["unit"] = max(worst["unit"], abs(abs(T[0, 0]) - 1), float(np.abs(np.abs(r) - 1).max()))
                    kk = np.angle(r) * p / (2 * np.pi)
                    worst["root"] = max(worst["root"], float(np.abs(kk - np.rint(kk)).max()))
            Wf /= p * len(stab)
            worst["W"] = max(worst["W"], float(np.abs(Wf - W).max()))
            worst["centre"] = max(worst["centre"], abs(abs(p * W[0, 0]) - 1))
        good = (max(worst.values()) < 1e-9 and max(allterm.values()) < 1e-9 and zeros_prime == 0 and trbad == 0
                and scal < 1e-9 and kinds and any(c[1] for c in control.values())
                and max(full.values()) < 1e-9 and full_near < 1 - 1e-3)
        ok &= good
        kl = "; ".join(f"{n} x{v[0]} (|G| {'/'.join(map(str, sorted(v[1])))})" for n, v in kinds.items())
        cl = "; ".join(f"{n} x{v[0]} (|G| {'/'.join(map(str, sorted(v[2])))}, {v[1]} with zeros)" for n, v in control.items())
        ll = "; ".join(f"{n} x{v[0]} (|G| {'/'.join(map(str, sorted(v[2])))}, joint eigenspace of dimension "
                       f"{'/'.join(map(str, sorted(v[3])))}, {v[1]} with zeros)" for n, v in loose.items())
        trs = (f"Tr mu(h) over the {ntr} elements h != 1 of order prime to p: values {sorted(v for v in trvals if v is not None)}, "
               f"{trbad} off +-1 (scalar check {scal:.0e})" if p >= 5 else "Tr mu(h): not checked at p = 3 (no det-1 normalization)")
        say(f"  p = {p}: |SL(2, p)| = {len(G)}; {trs}  [{time.time() - t0:.0f} s]")
        say(f"    every h != +-1 of order prime to p ({nall} elements): unit {allterm['unit']:.1e}, root {allterm['root']:.1e}")
        say(f"    stabilizer order prime to p: {kl}")
        say(f"      zeros {zeros_prime};  worst " + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))
        say(f"    control, stabilizer order divisible by p: {cl}")
        ml = "; ".join(f"{n} x{v[1]} (|stab| {'/'.join(map(str, sorted(v[0])))}, {v[2]} with zeros)" for n, v in moved.items())
        say(f"    full stabilizers, translations included, all {nfull} lines: proj {full['proj']:.1e}, W {full['W']:.1e}, "
            f"|trace - 1| {full['trace']:.1e} (largest overlap short of 1: {full_near:.3f});  with elements that move the "
            f"origin: {ml};  for every line with stabilizer order prime to p, the full stabilizer is the one in SL(2, p): "
            f"{same_full}")
        if ll:
            say(f"    not one-line for their stabilizer in SL(2, p), so their full stabilizers leave SL(2, p) "
                f"(the T states, Theorem S (c); at p = 3 also the Norell state): {ll}")
        say(f"    {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part B
def fixdim(g, p):
    """dimension of ker(g - 1) over F_p, by row reduction"""
    M = ((np.asarray(g, np.int64) - np.eye(g.shape[0], dtype=np.int64)) % p).copy()
    rows, cols = M.shape; r = 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if M[i, c] % p), None)
        if piv is None:
            continue
        M[[r, piv]] = M[[piv, r]]
        M[r] = M[r] * pow(int(M[r, c]), -1, p) % p
        for i in range(rows):
            if i != r and M[i, c]:
                M[i] = (M[i] - M[i, c] * M[r]) % p
        r += 1
    return cols - r


def partB(say):
    say("Part B. Several qudits: random symplectic elements h, with G = <h, -1> when the order of h is prime to p")
    say("  'proj', 'W', 'unit' and 'root' as in Part A.  'p-divisible' counts the terms where -g fixes a space of "
        "dimension 2e > 0, 'size' how far each such |Tr mu(g) A_u| is from 0 or p^e, and 'rou' how far each nonzero "
        "conj<psi|mu(g)|psi> Tr(mu(g) A_u)/p^e is from a root of unity of order dividing 4 p |G|.")
    ok = True
    rng = np.random.default_rng(20261230)
    for p, n, trials in PB:
        t0 = time.time()
        sc.set_prime(p)
        Q = sc.Qudits(n); d = Q.d
        om = np.exp(2j * np.pi / p)
        dig = Q.digits
        txb = ((2 * dig[:, None, :] - dig[None, :, :]) % p) @ Q.w
        ip = (dig @ dig.T) % p
        F, back = om ** ip, om ** ((-ip) % p)

        def tr_A(U):
            R = U[np.arange(d)[None, :], txb]                     # R[x, b] = U[b, 2x - b]
            return (R @ F.T) * back                               # sum_b omega^<m, b - x> U[b, 2x - b]

        I2 = np.eye(2 * n, dtype=np.int64)
        Um1, e1 = Q.clifford((-I2) % p)
        cerr = e1
        nel = nlines = zeros = ndiv = 0; worst = dict(proj=0.0, W=0.0, unit=0.0, root=0.0, size=0.0, rou=0.0)
        ctl = [0, 0, 0]; minrel = np.inf
        for _ in range(trials):
            h = sc.random_symplectic(n, rng, 4 * n + 4)
            o = sc.mat_order(h, 10 ** 5)
            U, e = Q.clifford(h)
            cerr = max(cerr, e)
            lam, Z = np.linalg.eig(U)
            groups = []
            for j in range(d):
                for g in groups:
                    if abs(lam[g[0]] - lam[j]) < 1e-6:
                        g.append(j); break
                else:
                    groups.append([j])
            ones = [g[0] for g in groups if len(g) == 1]
            if o % p == 0:
                ctl[0] += 1
                for j in ones:
                    psi = Z[:, j] / np.linalg.norm(Z[:, j])
                    W = tr_A(np.outer(psi, np.conj(psi))).real / d
                    ctl[1] += 1; ctl[2] += int(np.abs(W).min() < 1e-12)
                continue
            if not ones:
                continue
            nel += 1
            els, seen = [], set()
            Uh = np.eye(d, dtype=complex); gh = I2.copy()
            for _j in range(o):
                for g, Ug in ((gh, Uh), ((-gh) % p, Uh @ Um1)):
                    kb = g.tobytes()
                    if kb not in seen:
                        seen.add(kb); els.append((g.copy(), Ug.copy()))
                Uh = U @ Uh; gh = h @ gh % p
            terms = []
            for g, Ug in els:
                T = tr_A(Ug)
                terms.append((fixdim((-g) % p, p), T))
            for j in ones:
                nlines += 1
                psi = Z[:, j] / np.linalg.norm(Z[:, j])
                Pr = np.outer(psi, np.conj(psi))
                W = tr_A(Pr) / d
                lg = [np.vdot(psi, Ug @ psi) for g, Ug in els]
                Pj = sum(np.conj(l) * Ug for l, (g, Ug) in zip(lg, els)) / len(els)
                worst["proj"] = max(worst["proj"], float(np.abs(Pj - Pr).max()))
                Wf = sum(np.conj(l) * T for l, (e2, T) in zip(lg, terms)) / (d * len(els))
                M = 4 * p * len(els)
                for l, (e2, T) in zip(lg, terms):
                    if e2:
                        z = np.conj(l) * T / p ** (e2 // 2)
                        z = z[np.abs(z) > 0.5]
                        kk = np.angle(z) * M / (2 * np.pi)
                        worst["rou"] = max(worst["rou"], float(np.abs(kk - np.rint(kk)).max()) if z.size else 0.0)
                worst["W"] = max(worst["W"], float(np.abs(Wf - W).max()))
                zeros += int(np.abs(W).min() < 1e-12)
                minrel = min(minrel, float(np.abs(W.real).min() * d * d))
            for e2, T in terms:
                if e2 == 0:
                    r = T / T[0, 0]
                    worst["unit"] = max(worst["unit"], abs(abs(T[0, 0]) - 1), float(np.abs(np.abs(r) - 1).max()))
                    kk = np.angle(r) * p / (2 * np.pi)
                    worst["root"] = max(worst["root"], float(np.abs(kk - np.rint(kk)).max()))
                else:
                    ndiv += 1
                    a = np.abs(T)
                    worst["size"] = max(worst["size"], float(np.minimum(a, np.abs(a - p ** (e2 // 2))).max()))
        good = max(worst.values()) < 1e-9 and zeros == 0 and nlines > 0 and cerr < 1e-9 and ctl[2] > 0
        ok &= good
        say(f"  p = {p}, {n} qudits: {nel} elements of order prime to p with one-line eigenspaces, {nlines} lines, "
            f"zeros {zeros} (smallest |W| D^2 {minrel:.3e}); p-divisible terms {ndiv};  worst "
            + ", ".join(f"{k} {v:.1e}" for k, v in worst.items())
            + f";  control: {ctl[0]} elements of order divisible by p, {ctl[1]} lines, {ctl[2]} with zeros  "
            f"[{time.time() - t0:.0f} s]  {'ok' if good else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- the fast constructions
def taupow(e, p):
    """tau^e for integer arrays e, with tau = omega^((p + 1)/2)"""
    h = (p + 1) // 2
    return np.exp(2j * np.pi * ((np.asarray(e, np.int64) % p) * h % p) / p)


def fast_mu(h, p):
    """v -> mu(h) v up to a scalar.  For h = [[a, b], [c, d]] with b != 0 the kernel of one_qudit.py's mu is
    tau^((d x'^2 - 2 x x' + a x^2)/b): a chirp, a Fourier transform read at x'/b, and a chirp.  For b = 0 it is
    tau^(c x'^2 / a) v(x'/a)."""
    a, b, c, d = (int(t) % p for t in np.asarray(h).ravel())
    x = np.arange(p, dtype=np.int64)
    if b:
        bi = pow(b, -1, p)
        pre, post, idx = taupow(a * x * x % p * bi, p), taupow(d * x * x % p * bi, p), (x * bi) % p
        return lambda v: post * np.fft.fft(pre * v, axis=-1)[..., idx] / math.sqrt(p)
    ai = pow(a, -1, p)
    ph, idx = taupow(c * x * x % p * ai, p), (x * ai) % p
    return lambda v: ph * v[..., idx]


def dft_det_exp(p):
    """det of the unitary matrix exp(-2 pi i x k / p)/sqrt(p) is i^e: from its eigenvalue multiplicities (McClellan and
    Parks), with 1 = i^0, i = i^1, -1 = i^2, -i = i^3"""
    m = p // 4
    mult = {0: m + 1, 2: m, 3: m, 1: m} if p % 4 == 1 else {0: m + 1, 2: m + 1, 3: m + 1, 1: m}
    return sum(e * k for e, k in mult.items()) % 4


def fast_det_exp(h, p):
    """det of fast_mu(h) is i^e: the chirps have det 1 (sum x^2 = 0 mod p for p >= 5), and the read-out x' -> x'/b is a
    permutation of sign (b/p), by Zolotarev's lemma"""
    a, b = int(h[0, 0]) % p, int(h[0, 1]) % p
    leg = lambda y: 0 if pow(y, (p - 1) // 2, p) == 1 else 2
    return (leg(b) + dft_det_exp(p)) % 4 if b else leg(a)


def turn_vectors(p, ks, rng):
    """the turn torus's eigenvectors psi_k, mu_0(g) psi_k = exp(2 pi i k / N) psi_k, for the det-1 representation mu_0"""
    g, N, w = oq.torus(p, "-")
    U = fast_mu(g, p)
    v0 = rng.normal(size=p) + 1j * rng.normal(size=p)
    v = v0.copy()
    for _ in range(N):
        v = U(v)
    lamN = np.vdot(v0, v) / np.vdot(v0, v0)
    resid = float(np.abs(v - lamN * v0).max() / np.abs(v0).max())
    # U^N = lamN I gives lamN^p = det(U)^N, a fourth root of unity, so lamN is a (4p)-th root of unity: snap it.
    dexp = fast_det_exp(g, p)
    mexp = int(round(np.angle(lamN) * 4 * p / (2 * np.pi))) % (4 * p)
    snap = abs(lamN - np.exp(2j * np.pi * mexp / (4 * p)))
    a = pow(p, -1, N); b = (1 - a * p) // N
    E = (-a * dexp * p - b * mexp) % (4 * p)                   # c = (1/det U)^a (1/lamN)^b = exp(2 pi i E / 4p)
    cpow = lambda j: np.exp(2j * np.pi * (E * j % (4 * p)) / (4 * p))
    lam = {k: np.exp(2j * np.pi * k / N) for k in ks}
    acc = {k: np.zeros(p, complex) for k in ks}
    v = v0.copy()
    for j in range(N):
        cj = cpow(j)
        for k in ks:
            acc[k] += np.exp(-2j * np.pi * (k * j % N) / N) * cj * v
        v = U(v)
    out, eig = {}, 0.0
    c = cpow(1)
    for k in ks:
        psi = acc[k] / np.linalg.norm(acc[k])
        eig = max(eig, float(np.abs(c * U(psi) - lam[k] * psi).max()))
        out[k] = psi
    return out, dict(g=g, N=N, w=w, lam=lam, resid=max(resid, snap), eig=eig)


def lines_in(basis, ks, info, m, p):
    """inside V = span{psi_k : k in ks}, an eigenspace of g^m: the one-line eigenspaces of w g^j, j < m"""
    P = np.stack([basis[k] for k in ks], 1)
    Uw = fast_mu(info["w"], p)
    UwP = np.stack([Uw(P[:, i]) for i in range(P.shape[1])], 1)
    B0 = P.conj().T @ UwP
    inv = float(np.abs(UwP - P @ B0).max())
    out = []
    for j in range(m):
        B = B0 * np.array([info["lam"][k] ** j for k in ks])[None, :]
        ev, V = np.linalg.eig(B)
        for i in range(len(ev)):
            if int(np.sum(np.abs(ev - ev[i]) < 1e-6)) == 1:
                v = P @ V[:, i]
                out.append(v / np.linalg.norm(v))
    return out, inv


def wig_stats(psi, p, chunk=256):
    """S, the smallest |W|, sum W and sum W^2, from the Wigner function in blocks of rows"""
    x = np.arange(p)
    S = sw = sw2 = 0.0; zmin = np.inf
    for x0 in range(0, p, chunk):
        xs = x[x0:x0 + chunk]
        f = np.conj(psi[(xs[:, None] - x[None, :]) % p]) * psi[(xs[:, None] + x[None, :]) % p]
        W = np.fft.ifft(f, axis=1).real
        aW = np.abs(W)
        S += aW.sum(); zmin = min(zmin, float(aW.min())); sw += W.sum(); sw2 += (W ** 2).sum()
    return S, zmin, sw, sw2


def powers_index(p):
    """the smallest z whose powers z^0, ..., z^(p-2) are all different (z^k = 1 only at k = 0), with the list of its powers
    and the index table ind[z^k] = k.  The list is built by doubling: z^L, ..., z^(2L-1) is the first block times z^L."""
    for z in range(2, p):
        pw = np.array([1, z], np.int64)
        while len(pw) < p - 1:
            pw = np.concatenate([pw, pw * (int(pw[-1]) * z % p) % p])
        pw = pw[:p - 1]
        if np.count_nonzero(pw == 1) == 1:
            ind = np.full(p, -1, np.int64); ind[pw] = np.arange(p - 1)
            return z, pw, ind
    raise RuntimeError("no element of order p - 1")


def stretch_sums(p, r, tables=None):
    """chi (with chi(z) = e^(2 pi i/r)), P(n), B(n), G(chi), G(chi^2), chi(-1) and eps for the closed form below"""
    z, pw, ind = tables if tables is not None else powers_index(p)
    t = np.arange(p, dtype=np.int64)
    chi = np.zeros(p, complex); chi[1:] = np.exp(2j * np.pi * (ind[1:] % r) / r)
    inv = np.zeros(p, np.int64); inv[1:] = pw[(-ind[1:]) % (p - 1)]
    ok = (t != 1) & (t != p - 1)
    q = np.zeros(p, np.int64); q[ok] = (1 + t[ok]) * inv[(1 - t[ok]) % p] % p
    P = (np.fft.ifft(np.where(ok, 2 * chi[q].real, 0.0)) * p).real
    B = np.fft.ifft(chi[(1 - t * t) % p]) * p
    G = np.fft.ifft(chi)[1] * p
    G2 = np.fft.ifft(chi * chi)[1] * p
    cm1 = chi[p - 1].real
    eps = 1.0 if cm1 > 0 else 1j
    return chi, P, B, G, G2, cm1, eps


def stretch_pointwise(p, r, one, code_lines):
    """the closed form's W at every point, for every line (j, s) it describes, against the direct Wigner function; and
    whether each such line is one of one_qudit.py's dicyclic lines.  Returns (worst |W - W_closed|, all matched, lines)"""
    chi, P, B, G, G2, cm1, eps = stretch_sums(p, r)
    x = np.arange(p)
    n = (x[:, None] * x[None, :]) % p
    pairs = [(j, s) for j in (0, 1) for s in (1, -1)] if r == 4 else [(j, -(-1) ** j) for j in (0, 1, 2)]
    worst, matched = 0.0, True
    for j, s in pairs:
        kap = s * G * np.exp(-2j * np.pi * j / r) / (eps * math.sqrt(p))
        phi = (chi + kap * np.conj(chi)) / math.sqrt(2 * (p - 1))
        Wc = (P[n] + 2 * (np.conj(kap) * (chi ** 2)[:, None] * B[n]).real) / (2 * p * (p - 1))
        Wc[0, 1:] = (-2 * cm1 + 2 * (np.conj(kap) * cm1 * np.conj(chi[1:]) ** 2 * G2).real) / (2 * p * (p - 1))
        Wc[0, 0] = cm1 / p
        W, _ = one.wigner(phi)
        worst = max(worst, float(np.abs(W - Wc).max()))
        matched &= any(abs(abs(np.vdot(phi, v)) - 1) < 1e-8 for v in code_lines)
    return worst, matched, len(pairs)


def stretch_closed(p, r, tables=None):
    """the stretch torus's dicyclic lines in span{f_chi, f_chibar}, chi of order r = 4 or 6 with chi(z) = e^(2 pi i/r),
    f_chi = chi/sqrt(p - 1) off 0.  The line is (f_chi + kappa f_chibar)/sqrt 2 with kappa = s G(chi) chibar(z)^j /
    (eps sqrt p), eps^2 = chi(-1).  Order 4: j = 0, 1 (two classes).  Order 6: j = 0 with s = -1, the eigenvalue of w that
    the Legendre line does not have (one class).  With n = x m:
      x != 0:  2 p (p - 1) W = P(n) + 2 Re(conj(kappa) chi(x)^2 B(n)),
               P(n) = sum_(t != +-1) 2 Re chi((1 + t)/(1 - t)) omega^(n t),  B(n) = sum_t chi(1 - t^2) omega^(n t);
      x = 0:   W(0, 0) = chi(-1)/p,  2 p (p - 1) W(0, m) = -2 chi(-1) + 2 Re(conj(kappa) chi(-1) chibar(m)^2 G(chi^2)).
    For fixed n, chi(x)^2 runs over the (r/2)-th roots of unity, each (p - 1)/(r/2) times."""
    chi, P, B, G, G2, cm1, eps = stretch_sums(p, r, tables)
    half = r // 2
    zs = np.exp(2j * np.pi * np.arange(half) / half)
    rp = math.sqrt(p)
    kaps = [G / (eps * rp), G * np.exp(-2j * np.pi / 4) / (eps * rp)] if r == 4 else [-G / (eps * rp)]
    mult = (p - 1) / half
    den = 2 * p * (p - 1)
    out = []
    for kap in kaps:
        vals = P[:, None] + 2 * (np.conj(kap) * zs[None, :] * B[:, None]).real
        col = -2 * cm1 + 2 * (np.conj(kap) * cm1 * np.conj(zs) * G2).real
        S = (np.abs(vals).sum() + np.abs(col).sum()) * mult / den + 1 / p
        sw = (vals.sum() + col.sum()) * mult / den + cm1 / p
        sw2 = ((vals ** 2).sum() + (col ** 2).sum()) * mult / den ** 2 + 1 / p ** 2
        zmin = min(float(np.abs(vals).min()), float(np.abs(col).min())) / den
        out.append(dict(S=float(S), sum1=abs(sw - 1), w2=abs(sw2 * p - 1), zrel=zmin * p * p / S))
    return out


TURN = (("order 3", 3, lambda N: [0, N // 3, 2 * N // 3], lambda N: N % 3 == 0),
        ("order 6", 3, lambda N: [N // 6, 5 * N // 6], lambda N: N % 6 == 0),
        ("order 4", 2, lambda N: [N // 4, 3 * N // 4], lambda N: N % 4 == 0))


def classes(stats, tol=1e-9):
    """one entry per distinct S"""
    out = []
    for i in np.argsort([d["S"] for d in stats], kind="stable"):
        s = stats[i]
        if not out or abs(s["S"] - out[-1]["S"]) > tol * max(1.0, s["S"]):
            out.append(s)
    return out


def partC_prime(p):
    """every dicyclic line of orders 3, 4 and 6 at p; below PV also one_qudit.py's lines for comparison"""
    rng = np.random.default_rng(p)
    res = dict(p=p, fam={}, cmp={}, worst=0.0)
    for r in (6, 4):
        if (p - 1) % r == 0:
            lab = "stretch, order " + ("3" if r == 6 else "4")
            res["fam"][lab] = classes(stretch_closed(p, r))
    N = p + 1
    want = [f for f in TURN if f[3](N)]
    if want:
        ks = sorted(set(k for f in want for k in f[2](N)))
        basis, info = turn_vectors(p, ks, rng)
        res["worst"] = max(info["resid"], info["eig"])
        for name, m, kf, _ in want:
            lines, inv = lines_in(basis, kf(N), info, m, p)
            res["worst"] = max(res["worst"], inv)
            st = []
            for psi in lines:
                S, zmin, sw, sw2 = wig_stats(psi, p)
                st.append(dict(S=float(S), sum1=abs(sw - 1), w2=abs(sw2 * p - 1), zrel=zmin * p * p / S))
            res["fam"]["turn, " + name] = classes(st)
    if p < PV:
        one = oq.One(p)
        for face, tag in (("+", "stretch"), ("-", "turn")):
            lines = oq.dicyclic(one, face, rng)[0]
            for d in lines:
                if d["orders"] in ([3], [4], [6]):
                    lab = f"{tag}, order {d['orders'][0]}"
                    res["cmp"].setdefault(lab, set()).add(round(float(np.abs(one.wigner(d["psi"])[0]).sum()), 8))
            if face == "+" and p < PW:
                res["pw"] = [stretch_pointwise(p, r, one, [d["psi"] for d in lines]) for r in (6, 4) if (p - 1) % r == 0]
    return res


def _init():
    below_normal()


def partC(say, pool):
    say(f"Part C. The dicyclic lines of orders 3, 4 and 6 at every prime 5 <= p < {PC}, by the fast constructions")
    say(f"  A class is one value of S.  Below {PV} the classes are compared with one_qudit.py's lines (dense eigenvectors).  "
        "'rel. min |W|' is the smallest |W| over its mean; Theorem P says it is never 0.")
    t0 = time.time()
    res = pool.map(partC_prime, list(primerange(5, PC)), chunksize=1)
    labels = ["stretch, order 3", "stretch, order 4", "turn, order 3", "turn, order 4", "turn, order 6"]
    agg = {l: dict(primes=0, classes=0, rho=(9.0, 0), rho_hi=(9.0, 0), l2_hi=0, n_hi=0, zrel=(9.0, 0), norm=0.0, l2=0)
           for l in labels}
    cmp_ok = cmp_n = 0; worst = 0.0; bad_cmp = []
    pw_err, pw_ok, pw_n, pw_p = 0.0, True, 0, 0
    for R in res:
        p = R["p"]
        worst = max(worst, R["worst"])
        if R.get("pw"):
            pw_p += 1
            for e, m, k in R["pw"]:
                pw_err = max(pw_err, e); pw_ok &= m; pw_n += k
        for l, cl in R["fam"].items():
            a = agg[l]; a["primes"] += 1; a["classes"] += len(cl)
            for s in cl:
                rho = s["S"] / math.sqrt(p)
                a["rho"] = min(a["rho"], (rho, p))
                if p > 1000:
                    a["rho_hi"] = min(a["rho_hi"], (rho, p)); a["n_hi"] += 1; a["l2_hi"] += int(2 * s["S"] ** 2 > p)
                a["l2"] += int(2 * s["S"] ** 2 > p)
                a["zrel"] = min(a["zrel"], (s["zrel"], p))
                a["norm"] = max(a["norm"], s["sum1"], s["w2"])
        if p < PV:
            for l in labels:
                mine = sorted(round(s["S"], 8) for s in R["fam"].get(l, []))
                ref = sorted(R["cmp"].get(l, set()))
                if mine or ref:
                    cmp_n += 1; same = mine == ref; cmp_ok += int(same)
                    if not same:
                        bad_cmp.append((p, l, mine, ref))
    ok = cmp_ok == cmp_n and worst < 1e-9 and not bad_cmp and pw_ok and pw_err < 1e-12 and pw_n > 0
    say(f"  {'family':18s} {'primes':>6s} {'classes':>7s} {'smallest rho':>20s} {'Lemma 2':>8s} {'smallest rho, p > 1000':>24s} "
        f"{'Lemma 2, p > 1000':>18s} {'rel. min |W|':>20s}")
    for l in labels:
        a = agg[l]
        good = a["l2_hi"] == a["n_hi"] and a["norm"] < 1e-9 and a["zrel"][0] > 0
        ok &= good
        say(f"  {l:18s} {a['primes']:6d} {a['classes']:7d} {a['rho'][0]:10.6f} ({a['rho'][1]:5d}) {a['l2']:4d}/{a['classes']:<4d}"
            f" {a['rho_hi'][0]:12.6f} ({a['rho_hi'][1]:5d})     {a['l2_hi']:5d}/{a['n_hi']:<5d}      "
            f"{a['zrel'][0]:9.2e} ({a['zrel'][1]:5d})")
    say(f"  the closed form at every point, for every line it describes, at the {pw_p} primes below {PW} with a stretch "
        f"family: {pw_n} lines, worst |W - W_closed| {pw_err:.1e}; every one is one of one_qudit.py's dicyclic lines: {pw_ok}")
    say(f"  below {PV}: {cmp_ok} of {cmp_n} (prime, family) pairs have the same classes as one_qudit.py"
        + (f"; differ: {bad_cmp[:4]}" if bad_cmp else "")
        + f";  largest residual of the turn torus's construction {worst:.1e};  sum W = 1 and p sum W^2 = 1 to "
        f"{max(a['norm'] for a in agg.values()):.1e}  [{time.time() - t0:.0f} s]  {'ok' if ok else 'FAIL'}")
    say("")
    return ok


# ------------------------------------------------------------------------------------------------- Part D
def partD_prime(p):
    tables = powers_index(p)
    out = {}
    for r in (6, 4):
        if (p - 1) % r == 0:
            out["order " + ("3" if r == 6 else "4")] = stretch_closed(p, r, tables)
    return p, out


def partD(say, pool):
    say(f"Part D. The stretch torus's dicyclic lines from the closed form, at every prime 5 <= p < {PD} and just above "
        f"{NEAR}")
    t0 = time.time()
    ps = [p for p in primerange(5, PD) if (p - 1) % 4 == 0 or (p - 1) % 6 == 0]
    near = [p for p in primerange(NEAR, NEAR + 400) if (p - 1) % 12 == 0][:4]
    res = pool.map(partD_prime, ps + near, chunksize=8)
    bands = [(5, 1000), (1000, 10 ** 4), (10 ** 4, 10 ** 5), (10 ** 5, PD), (NEAR, 2 * NEAR)]
    ok = True
    for fam in ("order 3", "order 4"):
        lines = l2 = hi = l2hi = 0; norm = 0.0; zr = (9.0, 0); band = {b: [9.0, 0.0, 0] for b in bands}
        near100 = [9.0, 0.0]
        for p, out in res:
            for s in out.get(fam, []):
                lines += 1; l2 += int(2 * s["S"] ** 2 > p)
                if p > 1000:
                    hi += 1; l2hi += int(2 * s["S"] ** 2 > p)
                norm = max(norm, s["sum1"], s["w2"]); zr = min(zr, (s["zrel"], p))
                rho = s["S"] / math.sqrt(p)
                for b in bands:
                    if b[0] <= p < b[1]:
                        v = band[b]; v[0] = min(v[0], rho); v[1] = max(v[1], rho); v[2] += 1
                if 99000 <= p <= 101000:
                    near100[0] = min(near100[0], rho); near100[1] = max(near100[1], rho)
        good = l2hi == hi and norm < 1e-8 and zr[0] > 0
        ok &= good
        bl = ";  ".join(f"[{b[0]}, {b[1]}): {band[b][2]} lines, rho {band[b][0]:.6f} to {band[b][1]:.6f}" for b in bands if band[b][2])
        say(f"  stretch, {fam}: {lines} lines, {l2} with S > sqrt(p/2); above 1000: {l2hi} of {hi};  sum W = 1 and "
            f"p sum W^2 = 1 to {norm:.1e};  smallest rel. min |W| {zr[0]:.2e} (p = {zr[1]})  {'ok' if good else 'FAIL'}")
        say(f"    {bl}")
        if near100[1] > 0:
            say(f"    primes 99000 to 101000: rho {near100[0]:.6f} to {near100[1]:.6f}")
    say(f"  primes just above {NEAR}: {near}  [{time.time() - t0:.0f} s]")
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

    say("no_zeros.py -- no Wigner zeros when the stabilizer's order is prime to p; the dicyclic lines far out (2026-12-30)")
    say("")
    parts = sys.argv[1:] or ["A", "B", "C", "D"]
    okA = partA(say) if "A" in parts else True
    okB = partB(say) if "B" in parts else True
    okC = okD = True
    if "C" in parts or "D" in parts:
        with mp.Pool(WORKERS, initializer=_init) as pool:
            okC = partC(say, pool) if "C" in parts else True
            okD = partD(say, pool) if "D" in parts else True
    allok = okA and okB and okC and okD
    res = {"A": okA, "B": okB, "C": okC, "D": okD}
    say(", ".join(f"Part {k} {res[k] if k in parts else 'not run'}" for k in "ABCD"))
    say(f"{'all checks hold' if len(set(parts) & set('ABCD')) == 4 else 'the checks run hold'}: {allok}   "
        f"[{time.time() - t00:.0f} s]")
    if not sys.argv[1:]:
        with open(os.path.join(HERE, "no_zeros_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
