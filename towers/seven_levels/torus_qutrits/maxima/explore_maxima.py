"""explore_maxima.py -- how high can sum|W| climb? A monotone search, and the torus states beside it (2026-12-30).

Exploration on opened ground: it decides nothing, and a search can miss the top.

The climb: replace psi by the top eigenvector of its own sign operator M_psi = (1/d) sum_u sign(W_psi(u)) A_u.  Each step can only
raise S = sum|W|:  S(psi') >= <psi'|M_psi|psi'> = lambda_max(M_psi) >= <psi|M_psi|psi> = S(psi).  It stops at a state that is the
top eigenvector of its own sign operator; with no Wigner zeros that is a local maximum (Lemma 1 of LOCAL_MAXIMA.md).

Part 1, for n qudits of size p (small d): many random starts; the distinct end values with their counts; the best, against
the best one-line torus state of the same size (over every signed cycle type, from ../cycles/blocks.py) and against the
best values known from rounds 3, 4 and 9 of ../../README.md (sections 5, 6 and 11; their negativity N is (S - 1)/2).
Part 2: Erew and Goldstein's qutrit eigenstates (strange, Norrell, T), their sign operators, and their products.
Part 3: round 9's best state on four qutrits, negativity 98/27 (S = 223/27), whose structure README section 11 leaves
open: found again by the climb, then its Wigner values, its sign operator's spectrum, and its brightest points.
Run from this folder:  python -I -B -X utf8 explore_maxima.py     (writes explore_maxima_out.txt; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sign_operator_check as so                # its imports put the other folders on the path
sc = so.sc
import blocks
from torus_lib import below_normal

KNOWN = {(3, 1): (5 / 3, "round 3"), (5, 1): (1 + 2 * 0.556677, "round 3, Jain and Prakash"), (7, 1): (1 + 2 * 0.732522, "round 3"),
         (11, 1): (1 + 2 * 1.032586, "round 3"), (13, 1): (1 + 2 * 1.168522, "round 4"), (3, 2): (25 / 9, "round 9"),
         (5, 2): (1 + 2 * 1.766937, "round 9"), (3, 3): (43 / 9, "round 9, the norm state"), (7, 2): (1 + 2 * 2.719253, "round 9"),
         (3, 4): (223 / 27, "round 9")}
RUNS = ((3, 1, 100), (5, 1, 200), (7, 1, 300), (11, 1, 300), (13, 1, 300), (3, 2, 500), (5, 2, 300), (3, 3, 300),
        (7, 2, 150), (3, 4, 100))


def climb(Q, psi, maxit=2000):
    S_old, n_it = -1.0, 0
    for n_it in range(1, maxit + 1):
        W = so.wigner(Q, psi).real
        S = float(np.abs(W).sum())
        if S - S_old < 1e-13:
            break
        M = so.sign_operator(Q, np.sign(W)); M = (M + M.conj().T) / 2
        lam, V = np.linalg.eigh(M)
        psi, S_old = V[:, -1], S
    W = so.wigner(Q, psi).real
    return float(np.abs(W).sum()), float(np.abs(W).min()) * Q.d ** 2, n_it, psi


def is_local_max(Q, psi, rng, moves=20):
    """no Wigner zeros, psi the top eigenvector of its sign operator with a gap, and random moves lower S"""
    d = Q.d
    W = so.wigner(Q, psi).real; S = float(np.abs(W).sum()); s = np.sign(W)
    M = so.sign_operator(Q, s); M = (M + M.conj().T) / 2
    lam, V = np.linalg.eigh(M)
    ok = float(np.abs(W).min()) * d * d > 1e-6 and abs(lam[-1] - S) < 1e-9 and lam[-2] < S - 1e-9
    for _ in range(moves):
        delta = rng.normal(size=d) + 1j * rng.normal(size=d)
        delta -= np.vdot(psi, delta) * psi; delta /= np.linalg.norm(delta)
        phi = (psi + 1e-4 * delta) / math.sqrt(1 + 1e-8)
        ok &= float(np.abs(so.wigner(Q, phi).real).sum()) < S
    return bool(ok)


def clifford_seeds(Q, rng, count):
    """eigenvectors of random Clifford unitaries: symmetric states, as starts"""
    seeds = []
    while len(seeds) < count:
        g = sc.random_symplectic(Q.n, rng, 6 * Q.n * Q.n)
        U = Q.clifford(g)[0]
        lam, V = np.linalg.eig(U)
        for j in range(Q.d):
            if np.sum(np.abs(lam - lam[j]) < 1e-6) == 1:                # a one-line eigenspace
                v = V[:, j] / np.linalg.norm(V[:, j]); seeds.append(v)
    return seeds[:count]


def best_torus(p, n):
    """the largest S of a one-line torus eigenstate on n qudits of size p, over every signed cycle type"""
    top = {}
    for k in range(1, n + 1):
        for sg, fn in (("+", blocks.stretch), ("-", blocks.turn)):
            top[(k, sg)] = float(np.max(fn(p, k)[2]))
    best, arg = 0.0, None
    for a in range(n + 1):
        for alpha in sc.partitions(a):
            for beta in sc.partitions(n - a):
                cyc = [(k, "+") for k in alpha] + [(k, "-") for k in beta]
                v = math.prod(top[c] for c in cyc)
                if v > best:
                    best, arg = v, " ".join(f"{k}{sg}" for k, sg in cyc)
    return best, arg


def part3(say):
    say("Part 3. Round 9's best state on four qutrits (negativity 98/27, S = 223/27), found again from Clifford-eigenvector starts.")
    sc.set_prime(3)
    Q = sc.Qudits(4); d = Q.d; P = 3
    rng = np.random.default_rng(4)
    psi, tries = None, 0
    while psi is None and tries < 300:
        for s0 in clifford_seeds(Q, rng, 5):
            tries += 1
            S0, z0, it0, end0 = climb(Q, s0)
            if abs(S0 - 223 / 27) < 1e-8:
                psi = end0; break
    if psi is None:
        say(f"  not reached in {tries} climbs")
        return
    W = so.wigner(Q, psi).real; S = float(np.abs(W).sum())
    n = np.round(W * d * 1840).astype(np.int64)
    vals, cnt = np.unique(n, return_counts=True)
    M = so.sign_operator(Q, np.sign(W)); M = (M + M.conj().T) / 2
    lam = np.linalg.eigvalsh(M)
    r = np.round(lam * 27).astype(np.int64)
    lv, lc = np.unique(r, return_counts=True)
    say(f"  reached after {tries} climbs:  S = {S:.12f}, 223/27 = {223 / 27:.12f};  a strict local maximum by random moves: "
        f"{is_local_max(Q, psi, rng, moves=40)}")
    say(f"  its Wigner values: 81 W = n/1840 with n an integer (largest misfit {np.abs(W * d * 1840 - n).max():.1e}); n and the number "
        f"of points: {dict(zip(vals.tolist(), cnt.tolist()))}")
    say(f"  its sign operator: 27 lambda an integer (largest misfit {np.abs(lam * 27 - r).max():.1e}); 27 lambda and multiplicities: "
        f"{dict(zip(lv.tolist(), lc.tolist()))}")
    D = Q.digits.astype(np.int64)
    i0, j0 = np.unravel_index(np.argmax(W), W.shape)
    c = np.concatenate([D[i0], D[j0]])
    I, J = np.nonzero(n == 517)
    V = (np.concatenate([D[I], D[J]], 1) - c) % P
    Vset = set(map(tuple, V.tolist())) | {(0,) * 8}
    closed = all(tuple(((a + b) % P).tolist()) in Vset for a in V for b in V)
    iso = all(int((a[:4] @ b[4:] - a[4:] @ b[:4]) % P) == 0 for a in V for b in V)
    say(f"  its brightest point, 81 W = 1, is a centre;  the 80 points with n = 517, with the centre: closed under addition (a "
        f"subspace of 81 points): {closed};  isotropic for the symplectic form: {iso};  so a Lagrangian subspace: {closed and iso}")


def main():
    below_normal()
    out = open(os.path.join(HERE, "explore_maxima_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    rng = np.random.default_rng(20261231)
    t0 = time.time()
    say("Part 1. The climb from random starts.  Columns: prime p; qudits n; dimension d; starts; distinct end values (to 1e-7) with "
        "counts, largest first; the best end value; the best one-line torus state of that size (its type); their difference.")
    say()
    for p, n, N in RUNS:
        sc.set_prime(p)
        Q = sc.Qudits(n); d = Q.d
        bt, arg = best_torus(p, n)
        for label, starts in (("random starts", None), ("Clifford-eigenvector starts", clifford_seeds(Q, rng, N))):
            ends = []
            for i in range(N):
                if starts is None:
                    psi = rng.normal(size=d) + 1j * rng.normal(size=d); psi /= np.linalg.norm(psi)
                else:
                    psi = starts[i]
                ends.append(climb(Q, psi))
            vals = np.array([e[0] for e in ends])
            groups = {}
            for e in ends:
                val = round(e[0], 7)
                g = groups.setdefault(val, [0, e[3]]); g[0] += 1
            tops = sorted(groups, reverse=True)
            checked = [is_local_max(Q, groups[k][1], rng) for k in tops[:6]]
            shown = ", ".join(f"{k:.7f} x{groups[k][0]}" for k in tops[:8]) + (f", ... ({len(tops)} values)" if len(tops) > 8 else "")
            say(f"  p = {p:2d}  n = {n}  d = {d:3d}  {N:4d} {label}:  {shown}")
            say(f"      best end value {vals.max():.10f} (rho {vals.max() / math.sqrt(d):.6f});  the six largest end values are "
                f"strict local maxima: {all(checked)} ({sum(checked)} of {len(checked)});  best torus state {bt:.10f} ({arg});  "
                f"best - torus = {vals.max() - bt:+.2e};  best known {KNOWN[(p, n)][0]:.6f} ({KNOWN[(p, n)][1]}), best - known = "
                f"{vals.max() - KNOWN[(p, n)][0]:+.2e};  median steps {int(np.median([e[2] for e in ends]))}   [{time.time() - t0:.0f} s]")
    say()
    say("Part 2. Erew and Goldstein's qutrit eigenstates: sum|W|, the eigenvalues of the sign operator, Lemma 2's bound, and products.")
    sc.set_prime(3)
    Q1, Q2 = sc.Qudits(1), sc.Qudits(2)
    xi = np.exp(2j * np.pi / 9)
    states = {"strange (|1> - |2>)/sqrt2": np.array([0, 1, -1]) / math.sqrt(2),
              "Norrell (-|0> + 2|1> - |2>)/sqrt6": np.array([-1, 2, -1]) / math.sqrt(6),
              "T (xi|0> + |1> + conj xi|2>)/sqrt3": np.array([xi, 1, np.conj(xi)]) / math.sqrt(3)}
    info = {}
    for name, v in states.items():
        v = v.astype(complex)
        W = so.wigner(Q1, v).real; S = float(np.abs(W).sum())
        M = so.sign_operator(Q1, np.sign(W)); M = (M + M.conj().T) / 2
        lam = np.linalg.eigvalsh(M)
        info[name] = (v, S, lam)
        say(f"  {name:38s} S = {S:.6f};  min |W| {np.abs(W).min():.4f};  eigenvalues of M {np.round(lam[::-1], 6)};  "
            f"|M v - S v| {np.linalg.norm(M @ v - S * v):.1e};  sqrt(3 - S^2) = {math.sqrt(3 - S * S):.6f}")
    names = list(states)
    for i in range(len(names)):
        for j in range(i, len(names)):
            v1, S1, _ = info[names[i]]; v2, S2, _ = info[names[j]]
            v = np.kron(v1, v2)
            W = so.wigner(Q2, v).real; S = float(np.abs(W).sum())
            M = so.sign_operator(Q2, np.sign(W)); M = (M + M.conj().T) / 2
            lam = np.linalg.eigvalsh(M)
            say(f"  {names[i].split()[0]:8s} x {names[j].split()[0]:8s}  S = {S:.6f} (= S1 S2: {abs(S - S1 * S2) < 1e-12});  "
                f"top eigenvalue of M {lam[-1]:.6f};  next {lam[-2]:.6f};  smallest {lam[0]:.6f};  "
                f"a strict local maximum: {abs(lam[-1] - S) < 1e-9 and lam[-2] < S - 1e-9}")
    say()
    part3(say)
    say()
    say(f"done   [{time.time() - t0:.0f} s]")


if __name__ == "__main__":
    main()
