"""Third zoom, sampled: three-part code with 27-level parts. A 27-level system has 40 maximal commuting subgroups
(36 cyclic, 4 not), 27 stabilizer states each: 1,080 in all. This checks three states from every subgroup (120 states)
and 20 random messages. It does not search for other zeros (too large for chat). Exploratory."""
import numpy as np
p = 27; w = np.exp(2j*np.pi/p); rng = np.random.default_rng(27)
L = np.zeros((p, p, p, p), complex)
for x in range(p):
    for k in range(p): L[x, k, (k+x) % p, (k+2*x) % p] = 1/np.sqrt(p)
def S(r):
    e = np.linalg.eigvalsh(r); e = e[e > 1e-13]; return float(-(e*np.log2(e)).sum())
def gap(c):
    c = c/np.linalg.norm(c); T = np.tensordot(c, L, 1); A = T.reshape(p*p, p); rAB = A @ A.conj().T
    B = T.reshape(p, p*p); rA = B @ B.conj().T; C = T.transpose(1, 0, 2).reshape(p, p*p); rB = C @ C.conj().T
    e, v = np.linalg.eigh(rAB); M = ((v*np.sqrt(np.clip(e, 0, None))) @ v.conj().T).reshape(p, p, p, p).transpose(0, 2, 1, 3).reshape(p*p, p*p)
    return S(M @ M.conj().T) - (S(rA) + S(rB) - S(rAB))
X = np.roll(np.eye(p), 1, axis=0).astype(complex); Z = np.diag(w**np.arange(p)); W = lambda a, b: np.linalg.matrix_power(X, a % p) @ np.linalg.matrix_power(Z, b % p)
def joint(ops):
    A = sum(rng.normal()*O for O in ops); ev, vec = np.linalg.eig(A); assert len(np.unique(np.round(ev, 5))) == p, "degenerate"
    for O in ops:                                              # confirm each is a joint eigenvector
        for i in (0, 9, 20): v = vec[:, i]; assert np.allclose(O @ v, (v.conj() @ O @ v)/(v.conj() @ v)*v, atol=1e-7)
    return [vec[:, i] for i in (0, 9, 20)]
g_c, g_n = [], []
for a, b in [(1, b) for b in range(27)] + [(3*k, 1) for k in range(9)]: g_c += [gap(v) for v in joint([W(a, b)])]
for u in [(1, 0), (0, 1), (1, 1), (1, 2)]: g_n += [gap(v) for v in joint([W(3*u[0], 3*u[1]), W(9, 0), W(0, 9)])]
print(f"36 cyclic subgroups, 3 states each: gap max {max(np.abs(g_c)):.2e}")
print(f"4 non-cyclic subgroups, 3 states each: gap max {max(np.abs(g_n)):.2e}")
rnd = [gap(rng.normal(size=p) + 1j*rng.normal(size=p)) for _ in range(20)]
print(f"20 random messages: gap min {min(rnd):.3f}, max {max(rnd):.3f} bits")
print("counts if every stabilizer state is a zero and nothing else is: 3 -> 12, 9 -> 117, 27 -> 1080 (ratios 9.75, 9.23, tending to 9)")
