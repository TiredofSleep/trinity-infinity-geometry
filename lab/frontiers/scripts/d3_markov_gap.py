"""Direction 3. Markov gap (reflected entropy minus mutual information) of three-part pure states.
Gap = 0  : the state is, up to local changes, built from pairwise links plus GHZ-type blocks.
Gap > 0  : three-way structure of the kind holographic states are required to have.
All entropies in bits. Seeded; no data needed."""
import numpy as np
rng = np.random.default_rng(20261223)
def S(r):
    w = np.linalg.eigvalsh(r); w = w[w > 1e-13]; return float(-(w*np.log2(w)).sum())
def gap(psi, d):
    T = psi.reshape(d, d, d)                                  # A,B,C
    rAB = np.einsum('abc,xyc->abxy', T, T.conj()).reshape(d*d, d*d)
    rA = np.einsum('abc,xbc->ax', T, T.conj()); rB = np.einsum('abc,ayc->by', T, T.conj())
    I = S(rA) + S(rB) - S(rAB)
    w, v = np.linalg.eigh(rAB); w = np.clip(w, 0, None)
    M = ((v*np.sqrt(w)) @ v.conj().T).reshape(d, d, d, d)     # canonical purification, indices a b a* b*
    rAA = np.einsum('abxy,cbzy->axcz', M, M.conj()).reshape(d*d, d*d)
    SR = S(rAA); return SR - I, SR, I
def ket(d, *idx):
    v = np.zeros(d**3); v[np.ravel_multi_index(idx, (d,)*3)] = 1; return v
out = []
ghz2 = (ket(2,0,0,0)+ket(2,1,1,1))/np.sqrt(2)
w2 = (ket(2,0,0,1)+ket(2,0,1,0)+ket(2,1,0,0))/np.sqrt(3)
L = [(ket(3,0,0,0)+ket(3,1,1,1)+ket(3,2,2,2))/np.sqrt(3),
     (ket(3,0,1,2)+ket(3,1,2,0)+ket(3,2,0,1))/np.sqrt(3),
     (ket(3,0,2,1)+ket(3,1,0,2)+ket(3,2,1,0))/np.sqrt(3)]
eps = sum(s*ket(3,*p) for p, s in [((0,1,2),1),((1,2,0),1),((2,0,1),1),((0,2,1),-1),((2,1,0),-1),((1,0,2),-1)])/np.sqrt(6)
for name, psi, d in [("GHZ, two-level parts", ghz2, 2), ("W, two-level parts", w2, 2),
                     ("code word for message 0 (GHZ, three-level)", L[0], 3), ("colour singlet", eps, 3)]:
    g, sr, i = gap(psi, d); out.append(f"{name:48s} gap {g:7.4f}   reflected {sr:6.4f}   mutual {i:6.4f}")
gs = []
for _ in range(2000):
    c = rng.normal(size=3) + 1j*rng.normal(size=3); c /= np.linalg.norm(c)
    gs.append(gap(sum(ci*Li for ci, Li in zip(c, L)), 3)[0])
gs = np.array(gs)
out.append(f"code, 2000 random messages: gap min {gs.min():.4f}  median {np.median(gs):.4f}  max {gs.max():.4f}  share below 0.001: {(gs<1e-3).mean():.3f}")
eq = sum(L)/np.sqrt(3); out.append(f"code, equal mix of the three messages: gap {gap(eq,3)[0]:.4f}")
for (a, b) in [(1, 1j), (1, 1)]:
    two = (a*L[0] + b*L[1]); two = two/np.linalg.norm(two)
    out.append(f"code, message 0 + ({b})*message 1: gap {gap(two,3)[0]:.4f}")
hs = []
for _ in range(2000):
    v = rng.normal(size=27) + 1j*rng.normal(size=27); hs.append(gap(v/np.linalg.norm(v), 3)[0])
hs = np.array(hs); out.append(f"random three-level states (2000): gap min {hs.min():.4f}  median {np.median(hs):.4f}  max {hs.max():.4f}")
print("\n".join(out))
