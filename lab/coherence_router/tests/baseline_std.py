"""A plain baseline from two textbook methods, thresholds fixed in advance:
  1. settled data -> 'settles'
  2. nearest-neighbour forecast (3 past values, first half predicts second half): skill < 0.5 -> 'noise'
  3. the 0-1 test for chaos (Gottwald and Melbourne): K > 0.5 -> 'chaotic', else 'periodic'
It has no label for predictable random processes."""
import numpy as np
def knn_skill(z, E=3, k=4):
    V = np.column_stack([z[E-1-i:len(z)-1-i] for i in range(E)]); t = z[E:]; h = len(t)//2
    L, Lt, Q, Qt = V[:h], t[:h], V[h:], t[h:]
    d = np.sqrt(((Q[:, None, :] - L[None])**2).sum(-1)); idx = np.argsort(d, 1)[:, :k]; dd = np.take_along_axis(d, idx, 1)
    wts = np.exp(-dd/np.maximum(dd[:, :1], 1e-12)); pred = (wts*Lt[idx]).sum(1)/wts.sum(1)
    return 1 - float(((pred - Qt)**2).mean())/max(float(Qt.var()), 1e-15)
def K01(z, rng, nc=30):
    N = len(z); n = np.arange(1, N//10 + 1); j = np.arange(1, N + 1); Ks = []
    for c in rng.uniform(np.pi/5, 4*np.pi/5, nc):
        p = np.cumsum(z*np.cos(j*c)); q = np.cumsum(z*np.sin(j*c))
        M = np.array([((p[m:] - p[:-m])**2 + (q[m:] - q[:-m])**2).mean() for m in n])
        D = M - z.mean()**2*(1 - np.cos(n*c))/(1 - np.cos(c)); Ks.append(np.corrcoef(n, D)[0, 1])
    return float(np.median(Ks))
def classify(series, rng):
    x = np.asarray(series, float); lo, hi = x.min(), x.max()
    if hi - lo < 1e-12: return "settles"
    z = (x - lo)/(hi - lo); half = z[len(z)//2:]
    if half.max() - half.min() < 0.02: return "settles"
    if knn_skill(z) < 0.5: return "noise"
    return "chaotic" if K01(z, rng) > 0.5 else "periodic"
