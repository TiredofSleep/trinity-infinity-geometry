"""sign_operator_check.py -- every one-line torus eigenstate is a strict local maximum of sum|W|, checked from scratch (2026-12-30).

For every signed cycle type of n qudits of prime size p, the torus's joint eigenvectors are built exactly as in
../primes/structure_check_p.py: Clifford unitaries from symplectic matrices over F_p, then the joint eigenspaces.  For each
one-line eigenstate psi of dimension d:
    W   its Wigner function from the n-qudit definition (checked: real, sum 1, sum W^2 = 1/d);
    M   its sign operator, M = (1/d) sum_u sign(W(u)) A_u, built from the same kernel, so that
        <phi|M|phi> = sum_u sign(W_psi(u)) W_phi(u) for every phi (checked on a random phi);
and the checks
    (a) no zeros: the smallest |W| relative to the mean |W| = S/d^2;
    (b) M psi = S psi: psi is a critical point (the symmetry argument), and tr M^2 = d;
    (c) psi is the top eigenvector of M, with a gap; for one cycle, every other eigenvalue has |lambda| <= sqrt(d - S^2) (Lemma 2);
    (d) random small moves psi -> (psi + eps delta)/sqrt(1 + eps^2), delta orthogonal to psi: S drops, by exactly the quadratic
        form's amount eps^2 (<delta|M|delta> - S)/(1 + eps^2) (the signs are checked unchanged, so the two agree up to rounding:
        the misfit is checked in absolute terms, below 1e-12);
    (e) the one-line values agree with the face pages' formulas (../cycles/blocks.py), as products over the cycles.
Run from this folder:  python -I -B -X utf8 sign_operator_check.py     (writes sign_operator_check_out.txt; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, os.path.join(TQ, "cycles"), os.path.join(TQ, "primes")):
    sys.path.insert(0, _d)
import structure_check_p as sc
import blocks
from torus_lib import below_normal

SIZES = ((3, 5), (5, 3), (7, 2), (11, 2), (13, 2), (17, 2), (19, 1), (23, 1))
NMOVES = 6


_PHASE = {}


def phase(Q):
    """tau^(-<x, m>), tau = omega^((p + 1)/2): it turns structure_check_p's kernel into the real Wigner function"""
    tag = (sc.P, Q.n)
    if tag not in _PHASE:
        _PHASE[tag] = sc.TAU ** (((-(Q.digits @ Q.digits.T)) % sc.P).astype(float))
    return _PHASE[tag]


def wigner(Q, psi):
    """W[x, m] = d^-1 sum_y conj psi(x + y) psi(-y) omega^(-<m, y>) tau^(-<m, x>) = d^-1 sum_w conj psi(x/2 + w) psi(x/2 - w)
    omega^(-<m, w>): the n-qudit Wigner function at position x/2 (complex type, real up to rounding; sum_abs_w drops the
    phase because it only needs |W|)"""
    d, n, p = Q.d, Q.n, sc.P
    Fm = np.conj(psi[Q.plus]) * psi[Q.neg][None, :]
    G = scipy.fft.fftn(Fm.reshape((d,) + (p,) * n), axes=tuple(range(1, n + 1)), workers=3).reshape(d, d)
    return G * phase(Q) / d


def sign_operator(Q, s):
    """M with <phi|M|phi> = sum_{x,m} s[x, m] W_phi[x, m]:  M[a, b] = ifft_m(s[a + b, m] tau^(-<m, a + b>))[b]"""
    d, n, p = Q.d, Q.n, sc.P
    Sh = scipy.fft.ifftn((s * phase(Q)).reshape((d,) + (p,) * n), axes=tuple(range(1, n + 1)), workers=3).reshape(d, d)
    return Sh[Q.plus, np.arange(d)[None, :]]


def check_state(Q, psi, rng, single):
    d = Q.d
    W = wigner(Q, psi); Wr = W.real
    S = float(np.abs(Wr).sum())
    r = dict(imag=float(np.abs(W.imag).max()), sum1=abs(float(Wr.sum()) - 1), w2=abs(float((Wr ** 2).sum()) - 1 / d))
    r["zrel"] = float(np.abs(Wr).min()) * d * d / S
    s = np.sign(Wr)
    M = sign_operator(Q, s)
    r["herm"] = float(np.abs(M - M.conj().T).max())
    M = (M + M.conj().T) / 2
    r["resid"] = float(np.linalg.norm(M @ psi - S * psi))
    lam, V = np.linalg.eigh(M)
    r["tr2"] = abs(float((lam ** 2).sum()) - d)
    r["top"] = abs(float(lam[-1]) - S)
    r["ov"] = 1 - abs(complex(np.vdot(V[:, -1], psi)))
    r["gap"] = (S - float(lam[-2])) / S
    other = float(np.abs(lam[:-1]).max())
    r["cs"] = other - math.sqrt(max(d - S * S, 0.0)) if single else -1.0        # Lemma 2: must be <= 0
    r["rho"] = S / math.sqrt(d)
    worst_up, worst_fit = -np.inf, 0.0                                           # (d) random moves
    for _ in range(NMOVES):
        delta = rng.normal(size=d) + 1j * rng.normal(size=d)
        delta -= np.vdot(psi, delta) * psi; delta /= np.linalg.norm(delta)
        eps = 1e-4
        while True:
            phi = (psi + eps * delta) / math.sqrt(1 + eps * eps)
            Wp = wigner(Q, phi).real
            if (np.sign(Wp) == s).all():
                break
            eps /= 4
        dS = float(np.abs(Wp).sum()) - S
        pred = eps * eps / (1 + eps * eps) * (float(np.vdot(delta, M @ delta).real) - S)
        worst_up = max(worst_up, dS / (eps * eps * S))
        worst_fit = max(worst_fit, abs(dS - pred))
    r["up"], r["fit"] = worst_up, worst_fit
    return S, r


def run_prime(p, NMAX, say, rng):
    sc.set_prime(p)
    t0 = time.time()
    face = {}
    for k in range(1, NMAX + 1):
        for sg, fn in (("+", blocks.stretch), ("-", blocks.turn)):
            reps, wts, S, _ = fn(p, k)
            face[(k, sg)] = np.repeat(S, wts)
    gens = {(k, sg): sc.cycle_generator(k, sg) for k in range(1, NMAX + 1) for sg in "+-"}
    names = ("imag", "sum1", "w2", "herm", "resid", "tr2", "top", "ov", "fit")
    total = {nm: 0.0 for nm in names}; total.update(zrel=np.inf, gap=np.inf, cs=-np.inf, up=-np.inf, rho=np.inf, dS=0.0)
    nstates = 0; allok = True
    for n in range(1, NMAX + 1):
        Q = sc.Qudits(n)
        h = sc.random_symplectic(n, rng, 6 * n * n); hinv = sc.sp_inverse(h)
        for a in range(n + 1):
            for alpha in sc.partitions(a):
                for beta in sc.partitions(n - a):
                    cyc = [(k, "+") for k in alpha] + [(k, "-") for k in beta]
                    name = " ".join(f"{k}{sg}" for k, sg in cyc)
                    vals_pred = np.array([1.0])
                    for k, sg in cyc:
                        vals_pred = (vals_pred[:, None] * face[(k, sg)][None, :]).ravel()
                    vals_pred.sort()
                    Gs, start = [], 0
                    for k, sg in cyc:
                        Gs.append(sc.embed(gens[(k, sg)][0], start, k, n)); start += k
                    for conj in ((False, True) if n <= 2 else (False,)):
                        G2 = [(h @ G @ hinv) % p for G in Gs] if conj else Gs
                        Us = [Q.clifford(G)[0] for G in G2]
                        Z, groups, resid = sc.joint_eigenspaces(Us, rng)
                        lines = [g[0] for g in groups if len(g) == 1]
                        vals, worst = [], dict(total)
                        for k in names:
                            worst[k] = 0.0
                        worst.update(zrel=np.inf, gap=np.inf, cs=-np.inf, up=-np.inf, rho=np.inf)
                        for j in lines:
                            S, r = check_state(Q, Z[:, j], rng, single=len(cyc) == 1)
                            vals.append(S)
                            for k in names:
                                worst[k] = max(worst[k], r[k])
                            worst["zrel"] = min(worst["zrel"], r["zrel"]); worst["gap"] = min(worst["gap"], r["gap"])
                            worst["cs"] = max(worst["cs"], r["cs"]); worst["up"] = max(worst["up"], r["up"])
                            worst["rho"] = min(worst["rho"], r["rho"])
                        vals = np.sort(np.array(vals))
                        dS = float(np.abs(vals - vals_pred).max()) if len(vals) == len(vals_pred) else np.inf
                        phi = rng.normal(size=Q.d) + 1j * rng.normal(size=Q.d); phi /= np.linalg.norm(phi)   # the kernel identity
                        sgn = np.sign(wigner(Q, Z[:, lines[0]]).real)
                        kern = abs(float(np.vdot(phi, sign_operator(Q, sgn) @ phi).real) - float((sgn * wigner(Q, phi).real).sum()))
                        ok = (dS < 1e-9 and worst["imag"] < 1e-12 and worst["sum1"] < 1e-12 and worst["w2"] < 1e-12
                              and worst["zrel"] > 1e-6 and worst["herm"] < 1e-12 and worst["resid"] < 1e-9 and worst["tr2"] < 1e-8
                              and worst["top"] < 1e-9 and worst["ov"] < 1e-9 and worst["gap"] > 1e-6 and worst["cs"] <= 1e-9
                              and worst["up"] < 0 and worst["fit"] < 1e-12 and kern < 1e-12 and resid < 1e-8)
                        allok &= ok; nstates += len(lines)
                        for k in names:
                            total[k] = max(total[k], worst[k])
                        for k, f in (("zrel", min), ("gap", min), ("cs", max), ("up", max), ("rho", min)):
                            total[k] = f(total[k], worst[k])
                        total["dS"] = max(total["dS"], dS)
                        say(f"  p = {p:2d}  n = {n}  {name:14s} {'conj' if conj else 'built':5s} {len(lines):4d} lines;  "
                            f"min |W|/mean {worst['zrel']:.2e};  |M psi - S psi| {worst['resid']:.1e};  top = S {worst['top']:.1e}, "
                            f"gap {worst['gap']:.3f};  Lemma 2 slack {(-worst['cs']) if worst['cs'] > -1 else float('nan'):.3f};  "
                            f"moves: largest rise / (eps^2 S) {worst['up']:.3f}, misfit {worst['fit']:.1e};  "
                            f"min rho {worst['rho']:.4f};  |S - formula| {dS:.1e}  {'ok' if ok else 'FAIL'}")
        say(f"p = {p}, n = {n} done   [{time.time() - t0:.0f} s]")
    say(f"p = {p}: {nstates} one-line states.  Worst: imag W {total['imag']:.1e}, |sum W - 1| {total['sum1']:.1e}, "
        f"|sum W^2 - 1/d| {total['w2']:.1e}, smallest |W|/mean {total['zrel']:.2e}, |M psi - S psi| {total['resid']:.1e}, "
        f"|tr M^2 - d| {total['tr2']:.1e}, top - S {total['top']:.1e}, smallest relative gap {total['gap']:.4f}, "
        f"Lemma 2 (largest other |lambda| - sqrt(d - S^2), one cycle) {total['cs']:.4f}, largest rise {total['up']:.4f}, "
        f"misfit {total['fit']:.1e}, |S - formula| {total['dS']:.1e};  all ok: {allok}")
    say()
    return allok, nstates, total


def main():
    below_normal()
    out = open(os.path.join(HERE, "sign_operator_check_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    rng = np.random.default_rng(20261230)
    t0 = time.time()
    say("Every one-line torus eigenstate: its sign operator, its Wigner zeros, and small moves.  Columns: prime; qudits; type; "
        "frame (built, or conjugated by a random symplectic matrix); number of one-line states; smallest |W| over the mean |W|; "
        "how far psi is from an eigenvector of M with eigenvalue S; whether S is M's top eigenvalue, and the relative gap to the "
        "next; Lemma 2's slack sqrt(d - S^2) - (largest other |eigenvalue|) for single cycles; the largest change of S under "
        "random moves, over eps^2 S (negative = S drops), and its absolute misfit to the quadratic form; the smallest rho = S/sqrt(d); "
        "the largest difference from the face pages' formulas.")
    say()
    allok, total, zmin, rmin = True, 0, np.inf, np.inf
    for p, NMAX in SIZES:
        ok, ns, t = run_prime(p, NMAX, say, rng)
        allok &= ok; total += ns; zmin = min(zmin, t["zrel"]); rmin = min(rmin, t["rho"])
    say(f"{total} one-line states in all; smallest |W| over the mean |W|: {zmin:.3e}; smallest rho: {rmin:.6f}")
    say(f"all checks passed: {allok}   [{time.time() - t0:.0f} s]")
    assert allok


if __name__ == "__main__":
    main()
