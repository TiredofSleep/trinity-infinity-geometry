"""Direction 3, every level (asked by the 25 December handoff): the zero-gap messages of the three-part code at every odd number of levels d.
Code (Cleve, Gottesman and Lo 1999): message psi = sum_x f(x)|x> goes to sum_x f(x)|x~>,
|x~> = (1/sqrt d) sum_k |k, k+x, k+2x>  (arithmetic mod d, d odd). Gap = reflected entropy minus mutual information
between parts A and B (the Markov gap), in bits.

Claim (proved in the accompanying text; checked here):
  gap(psi) = H(Xi) - log2 d,   Xi(u) = |<psi| D_u |psi>|^2 / d  for the d^2 displacements D_u = X^u1 Z^u2,
i.e. the gap is the Shannon entropy of the message's displacement distribution minus log2 d (the alpha = 1
stabilizer entropy). Hence gap = 0 exactly on the stabilizer states, which number d * sigma(d)
(sigma = sum of divisors = the number of index-d sublattices of Z^2), and the largest gap is (1 - 1/d) log2(d + 1).
Checks: (1) direct gap vs formula on random messages; (2) every stabilizer state from every Lagrangian subgroup
(Hermite normal forms, cross-checked by brute force for small d) has gap 0, and the count is d * sigma(d);
(3) the 3-level colour singlet reaches the bound 4/3 bits. Usage: python d3_every_level.py"""
import itertools, numpy as np

def code_state(f, d):
    T = np.zeros((d, d, d), complex)
    for x in range(d):
        for k in range(d): T[k, (k + x) % d, (k + 2 * x) % d] += f[x]
    return T / np.sqrt(d)

def H(p): p = p[p > 1e-15]; return float(-(p * np.log2(p)).sum())

def gap_direct(f, d):
    f = f / np.linalg.norm(f); T = code_state(f, d)
    A = T.reshape(d * d, d); rAB = A @ A.conj().T                       # rho_AB, rows (a,b)
    rA = np.einsum('abc,xbc->ax', T, T.conj()); rB = np.einsum('abc,ayc->by', T, T.conj())
    e, v = np.linalg.eigh(rAB); M = (v * np.sqrt(np.clip(e, 0, None))) @ v.conj().T   # canonical purification
    Psi = M.reshape(d, d, d, d)                                          # [a, b, a*, b*]
    rAAs = np.einsum('abxy,cbzy->axcz', Psi, Psi.conj()).reshape(d * d, d * d)
    ev = lambda r: np.clip(np.linalg.eigvalsh(r), 0, None)
    return H(ev(rAAs)) - (H(ev(rA)) + H(ev(rB)) - H(ev(rAB)))

def xi(f, d):                    # Xi[delta, k] = |sum_t f(t) conj f(t + delta) w^(k t)|^2 / d
    f = f / np.linalg.norm(f)
    G = np.array([f * np.roll(f, -dl).conj() for dl in range(d)])     # G[delta, t] = f(t) conj f(t + delta)
    return d * np.abs(np.fft.ifft(G, axis=1)) ** 2                    # ifft(G)[k] = (1/d) sum_t G[t] w^(k t)

def gap_formula(f, d): return H(xi(f, d).ravel()) - np.log2(d)

def sigma(n): return sum(q for q in range(1, n + 1) if n % q == 0)

def lagrangians_hnf(d):          # index-d sublattices of Z^2, rows (a, b), (0, c) with a c = d, 0 <= b < c
    out = []
    for a in range(1, d + 1):
        if d % a: continue
        c = d // a
        for b in range(c):
            gens = [(a % d, b % d), (0, c % d)]
            S = {((i * a) % d, (i * b + j * c) % d) for i in range(d) for j in range(d)}
            out.append((gens, frozenset(S)))
    return out

def lagrangians_brute(d):        # every subgroup of order d of Z_d^2 (all are isotropic: checked)
    found = set()
    pts = [(i, j) for i in range(d) for j in range(d)]
    for u, v in itertools.combinations_with_replacement(pts, 2):
        S = {((i * u[0] + j * v[0]) % d, (i * u[1] + j * v[1]) % d) for i in range(d) for j in range(d)}
        if len(S) == d: found.add(frozenset(S))
    return found

def disp(u, d):
    w = np.exp(2j * np.pi / d); X = np.roll(np.eye(d), 1, axis=0); Z = np.diag(w ** np.arange(d))
    return np.linalg.matrix_power(X, u[0] % d) @ np.linalg.matrix_power(Z, u[1] % d)

rng = np.random.default_rng(20261225)
print("(1) direct gap vs formula on random messages")
for d in (3, 5, 7, 9, 15):
    diffs = []
    for _ in range(40 if d < 15 else 8):
        f = rng.normal(size=d) + 1j * rng.normal(size=d); diffs.append(abs(gap_direct(f, d) - gap_formula(f, d)))
    print(f"  d = {d:2d}: largest |direct - formula| = {max(diffs):.1e} bits", flush=True)
print("(2) stabilizer states: count and gap")
for d in (3, 5, 7, 9, 15, 25, 27):
    L = lagrangians_hnf(d)
    sets = {S for _, S in L}
    iso = all((u[0] * v[1] - u[1] * v[0]) % d == 0 for _, S in L for u in S for v in S)
    line = f"  d = {d:2d}: Lagrangian subgroups {len(sets)} (sigma(d) = {sigma(d)}), all isotropic: {iso}"
    if d <= 15: line += f", brute force agrees: {lagrangians_brute(d) == sets}"
    states, gmax, gdir = [], 0.0, 0.0
    for gens, S in L:
        Op = sum((rng.normal() + 1j * rng.normal()) * disp(g, d) for g in gens)
        ev, vec = np.linalg.eig(Op)
        assert len(np.unique(np.round(ev, 7))) == d, "degenerate joint eigenbasis"
        for i in range(d):
            f = vec[:, i] / np.linalg.norm(vec[:, i]); states.append(f)
            assert int((xi(f, d) > 1e-9).sum()) == d                 # support of Xi = the subgroup, d points
            gmax = max(gmax, abs(gap_formula(f, d)))
    for f in states[:: max(1, len(states) // 60)] if d <= 15 else []:
        gdir = max(gdir, abs(gap_direct(f, d)))
    G = np.array(states); ov = np.abs(G.conj() @ G.T); np.fill_diagonal(ov, 0)
    print(line, flush=True); print(f"         stabilizer states {len(states)} = d*sigma(d) = {d * sigma(d)}: {len(states) == d * sigma(d)}; "
                       f"distinct: {ov.max() < 0.999}; largest |gap| by formula {gmax:.1e}" + (f", direct on a sample {gdir:.1e}" if d <= 15 else ""))
print("(3) the largest gap, (1 - 1/d) log2(d + 1)")
f = np.array([0, 1, -1], complex) / np.sqrt(2)
print(f"  d = 3, colour singlet (0, 1, -1)/sqrt 2: direct {gap_direct(f, 3):.6f}, formula {gap_formula(f, 3):.6f}, bound {(2/3)*2:.6f} bits")
for d in (5, 9, 27):
    worst = max(gap_formula(rng.normal(size=d) + 1j * rng.normal(size=d), d) for _ in range(300))
    print(f"  d = {d:2d}: 300 random messages, largest gap {worst:.3f}; bound {(1 - 1/d) * np.log2(d + 1):.3f} bits")
