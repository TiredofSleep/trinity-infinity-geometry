"""Direction 2 (same as d2_magic_geometry.py, but the k-points are processed in pieces of 96 so memory stays
under about 1 GB; the numbers are the same). Chiral continuum model of twisted bilayer graphene (Tarnopolsky, Kruchkov, Vishwanath 2019).
For each coupling alpha (alpha is proportional to 1/twist angle) compute, for the sublattice-A band:
  width   = largest band energy over the moire zone (0 means perfectly flat)
  C       = winding (Chern) number of the band
  G       = (1/2pi) * integral of trace of the quantum metric    (theorem: G >= |C|)
  excess  = G - |C|   (0 means the band sits exactly on the minimum the winding allows)
Twist angle shown uses angle = 1.09 deg * 0.586 / alpha, a standard conversion, labelled approximate.
Usage: python3 d2_magic_geometry.py [mesh] [cutoff]"""
import numpy as np, sys
mesh = int(sys.argv[1]) if len(sys.argv) > 1 else 30
cut = float(sys.argv[2]) if len(sys.argv) > 2 else 4.2
q = np.array([[0, -1], [np.sqrt(3)/2, .5], [-np.sqrt(3)/2, .5]]); ph = np.exp(1j*np.array([0, 2*np.pi/3, -2*np.pi/3]))
b1, b2 = q[1]-q[0], q[2]-q[0]
G = np.array([i*b1 + j*b2 for i in range(-12, 13) for j in range(-12, 13)]); G = G[np.linalg.norm(G, axis=1) <= cut*np.linalg.norm(b1)]
n = len(G); key = {tuple(np.round(g, 6)): i for i, g in enumerate(G)}
T12 = np.zeros((n, n), complex); T21 = np.zeros((n, n), complex)       # layer couplings in plane-wave basis
for i, g in enumerate(G):
    for j in range(3):
        t = key.get(tuple(np.round(g + q[0] - q[j], 6)));               # layer-2 momentum k+g+q1 -> layer-1 k+g+q1-qj
        if t is not None: T12[t, i] = ph[j]
        t = key.get(tuple(np.round(g + q[j] - q[0], 6)))                # layer-1 k+g -> layer-2 lattice
        if t is not None: T21[t, i] = ph[j]
def D(ks, a):
    m = np.zeros((len(ks), 2*n, 2*n), complex)
    p1 = ks[:, None, :] + G[None]; p2 = p1 + q[0]
    idx = np.arange(n)
    m[:, idx, idx] = p1[..., 0] + 1j*p1[..., 1]; m[:, n+idx, n+idx] = p2[..., 0] + 1j*p2[..., 1]
    m[:, :n, n:] = a*T12; m[:, n:, :n] = a*T21
    return m
CH = 96                                                              # k-points per piece: keeps memory under ~1 GB
def band(ks, a):
    S, V = [], []
    for i in range(0, len(ks), CH):
        u, s, vh = np.linalg.svd(D(ks[i:i+CH], a)); S.append(s[:, -1]); V.append(vh[:, -1, :].conj())
    return np.concatenate(S), np.concatenate(V)
s, t = np.meshgrid((np.arange(mesh)+.5)/mesh, (np.arange(mesh)+.5)/mesh); ks = s.reshape(-1, 1)*b1 + t.reshape(-1, 1)*b2
cell = abs(b1[0]*b2[1]-b1[1]*b2[0]); dA = cell/mesh**2; d = 2e-3
ov = lambda x, y: np.einsum('ki,ki->k', x.conj(), y)
def row(a):
    e, u0 = band(ks, a); _, ux = band(ks+[d, 0], a); _, uy = band(ks+[0, d], a); _, uxy = band(ks+[d, d], a)
    trg = ((1-abs(ov(u0, ux))**2) + (1-abs(ov(u0, uy))**2))/d**2
    F = -np.angle(ov(u0, ux)*ov(ux, uxy)*ov(uxy, uy)*ov(uy, u0))/d**2
    return e.max(), F.sum()*dA/(2*np.pi), trg.sum()*dA/(2*np.pi), np.abs(F).sum()*dA/(2*np.pi)
print(f"plane waves per layer {n}, mesh {mesh}x{mesh}")
print(" alpha  angle(deg)   width      C       G     excess  G-int|F|")
al = sorted(set(np.round(np.concatenate([np.arange(.30, .951, .05), [.56, .575, .58, .586, .59, .60, .615], np.arange(2.0, 2.45, .05), [2.221]]), 4)))
for a in al:
    w, C, Gm, absF = row(a); print(f"{a:6.3f}  {1.09*.586/a:8.3f}  {w:9.5f}  {C:6.3f}  {Gm:6.3f}  {Gm-abs(round(C)):7.3f}  {Gm-absF:7.3f}", flush=True)
