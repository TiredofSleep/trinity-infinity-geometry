"""Dictionary check at the next zoom level. Three-part code for p-level parts: |x> -> sum_k |k, k+x, k+2x> / sqrt(p).
Claim to test (p = 5): the messages stored with three-way (Markov) gap exactly zero are the p(p+1) = 30 stabilizer
states, i.e. the 30 lines of the 5 x 5 grid of 5-torsion points. Exploratory; p = 3 was proved by Claude Code."""
import sys, numpy as np
from scipy.optimize import minimize
p = int(sys.argv[1]); starts = int(sys.argv[2]); w = np.exp(2j*np.pi/p); rng = np.random.default_rng(5)
L = np.zeros((p, p, p, p), complex)
for x in range(p):
    for k in range(p): L[x, k, (k+x) % p, (k+2*x) % p] = 1/np.sqrt(p)
def S(r):
    e = np.linalg.eigvalsh(r); e = e[e > 1e-13]; return float(-(e*np.log2(e)).sum())
def gap(c):
    c = c/np.linalg.norm(c); T = np.tensordot(c, L, 1)
    rAB = np.einsum('abc,xyc->abxy', T, T.conj()).reshape(p*p, p*p); rA = np.einsum('abc,xbc->ax', T, T.conj()); rB = np.einsum('abc,ayc->by', T, T.conj())
    e, v = np.linalg.eigh(rAB); M = ((v*np.sqrt(np.clip(e, 0, None))) @ v.conj().T).reshape(p, p, p, p)
    return S(np.einsum('abxy,cbzy->axcz', M, M.conj()).reshape(p*p, p*p)) - (S(rA) + S(rB) - S(rAB))
inv2 = pow(2, -1, p); k = np.arange(p)
stab = [np.eye(p)[i].astype(complex) for i in range(p)] + [w**((a*k*k*inv2 + b*k) % p)/np.sqrt(p) for a in range(p) for b in range(p)]
print(f"p = {p}: {len(stab)} stabilizer states; largest gap among them {max(abs(gap(s)) for s in stab):.2e}")
rnd = [gap(rng.normal(size=p) + 1j*rng.normal(size=p)) for _ in range(500)]
print(f"500 random messages: gap min {min(rnd):.3f}, median {np.median(rnd):.3f}, max {max(rnd):.3f} bits")
hit = other = stuck = 0
for _ in range(starts):
    r = minimize(lambda x: gap(x[:p] + 1j*x[p:]), rng.normal(size=2*p), method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-12, maxiter=8000, maxfev=8000))
    c = r.x[:p] + 1j*r.x[p:]; c /= np.linalg.norm(c); ov = max(abs(np.vdot(s, c)) for s in stab)
    if r.fun < 1e-5: hit += ov > 0.999; other += ov <= 0.999
    else: stuck += 1
print(f"{starts} searches for a zero: reached gap < 1e-5 at a stabilizer state {hit}, at some other state {other}, stalled above zero {stuck}")
