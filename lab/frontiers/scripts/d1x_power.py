"""Part B power (D1_REGISTRATION_FAMILY.md), on the opened first look only (Cremona, conductors 100,000-199,999,
number 1 of every rank-2 class). Nothing here reads set X.
(1) Recomputes the chat's two values (z 3.1 with a_p/sqrt p, 1.5 with raw a_p).
(2) Why curves cannot be drawn with replacement: with the profiles permuted inside strata (no shape effect left),
    with-replacement draws still give z well above 0. An earlier power run drew with replacement; it overstated the power.
(3) The noise model: the two difference curves (a_p/sqrt p and raw a_p, 15 bins each, the same labels) under 2,000
    joint permutations of the profiles inside strata. Check: half-size subsamples without replacement against the model.
(4) Power by simulation at the size of the fresh set: effects shrunk as in d1_family_power.py, noise scaled by sqrt(n0/n).
    This is a rough guide only: set X is a different population (Stein-Watkins curves, conductors 2.0-2.5 million),
    and its bins hold about ten times as many primes per curve as the first look's.
Usage: python d1x_power.py d1_curves_10_20.npz SIMS SIZE"""
import ctypes
import os
import sys
from ctypes import wintypes

import numpy as np

k32 = ctypes.WinDLL("kernel32", use_last_error=True)                     # below-normal priority (standing rule)
k32.GetCurrentProcess.restype = wintypes.HANDLE
k32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]; k32.SetPriorityClass.restype = wintypes.BOOL
assert k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1x_test as X                                                     # noqa: E402

Z = np.load(sys.argv[1]); SIMS, n = int(sys.argv[2]), int(sys.argv[3])
N = Z["N"].astype(float); R = Z["reg"]; h = Z["h"]; pr = Z["primes"].astype(float); n0 = len(N)
assert 0.15 * N.max() <= 30000, "primes run out"                        # the file holds every prime below 30,000
a, c, b = X.elongation(h.min(1), h.max(1), np.sqrt(np.clip(h.min(1) * h.max(1) - R, 0, None))); y = np.sqrt(R) / a
edges = np.arange(0, 0.1501, 0.01); P = {}
for name, f in (("U1", lambda A: A / np.sqrt(pr)), ("RAW", lambda A: A)):
    out = np.zeros((n0, 15))
    for s in range(0, n0, 4000):
        A = f(Z["ap"][s:s + 4000].astype(np.float64)); cs = np.concatenate([np.zeros((len(A), 1)), np.cumsum(A, 1)], 1)
        ix = np.searchsorted(pr, edges[None, :] * N[s:s + 4000, None])
        out[s:s + 4000] = (np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1)) / np.maximum(ix[:, 1:] - ix[:, :-1], 1)
    P[name] = out

# (1)
(_, _, _, zu), (_, _, _, zr) = X.both(N, y, R, P["U1"], P["RAW"], X.SEED + 100)
print(f"first look, {n0} curves: z a_p/sqrt(p) {zu:.2f}, z raw a_p {zr:.2f}   [chat: 3.1 and 1.5]", flush=True)

# (2)
rng = np.random.default_rng(2612); lab, groups = X.labels(y, [(N, 10), (R, 5)]); perm = np.arange(n0)
for g in groups:
    perm[g] = g[rng.permutation(len(g))]
zs = []
for d in range(10):
    s = rng.integers(0, n0, n0)
    (_, _, _, a1), (_, _, _, a2) = X.both(N[s], y[s], R[s], P["U1"][perm][s], P["RAW"][perm][s], 7000 + d, 200); zs.append((a1, a2))
zs = np.array(zs)
print(f"old method, with-replacement draws of {n0} curves from profiles with no shape effect (10 draws, 200 shuffles): "
      f"z a_p/sqrt(p) {zs[:, 0].mean():+.2f} +- {zs[:, 0].std():.2f}, raw {zs[:, 1].mean():+.2f} +- {zs[:, 1].std():.2f}   (a fair method gives about 0)", flush=True)

# (3)
diff = lambda Mx, L: Mx[L == 2].mean(0) - Mx[L == 0].mean(0)
E = np.empty((2000, 30)); p = np.arange(n0)
for k in range(2000):
    for g in groups:
        p[g] = g[rng.permutation(len(g))]
    E[k] = np.concatenate([diff(P["U1"][p], lab), diff(P["RAW"][p], lab)])
Sig = np.cov(E.T); w, V = np.linalg.eigh(Sig); A = V * np.sqrt(np.clip(w, 0, None))
dvec = np.concatenate([diff(P["U1"], lab), diff(P["RAW"], lab)]); blk = {"U1": slice(0, 15), "RAW": slice(15, 30)}
draw = lambda m, scale: (rng.standard_normal((m, 30)) @ A.T) * scale
rms = lambda Xs, k: np.sqrt((Xs[:, blk[k]] ** 2).mean(1))


def simulate(delta, n_sig, n_null, m):
    null = draw(20000, n_null); Xs = delta + draw(m, n_sig)
    return {k: (rms(Xs, k) - rms(null, k).mean()) / rms(null, k).std() for k in blk}


half = n0 // 2; zs = []
for d in range(40):
    s = np.sort(rng.permutation(n0)[:half])
    (_, _, _, a1), (_, _, _, a2) = X.both(N[s], y[s], R[s], P["U1"][s], P["RAW"][s], 8000 + d, 400); zs.append((a1, a2))
zs = np.array(zs); zz = simulate(dvec, np.sqrt(n0 / half - 1), np.sqrt(n0 / half), 4000)
print(f"noise-model check, {half} curves drawn without replacement (40 subsamples, 400 shuffles) against the model: "
      f"a_p/sqrt(p) z {zs[:, 0].mean():.2f} +- {zs[:, 0].std():.2f} vs {zz['U1'].mean():.2f} +- {zz['U1'].std():.2f}; "
      f"raw z {zs[:, 1].mean():.2f} +- {zs[:, 1].std():.2f} vs {zz['RAW'].mean():.2f} +- {zz['RAW'].std():.2f}", flush=True)

# (4)
delta = dvec.copy()
for k in blk:
    v = dvec[blk[k]]; t = np.trace(Sig[blk[k], blk[k]]); f = np.sqrt(max(0.0, 1 - t / (v @ v))); delta[blk[k]] = f * v
    print(f"  {k}: observed |d|^2 {v @ v:.3e}, noise share {t:.3e}, kept {f:.2f} of its size", flush=True)
zz = simulate(delta, np.sqrt(n0 / n), np.sqrt(n0 / n), SIMS); v = [X.verdicts(float(u), float(r)) for u, r in zip(zz["U1"], zz["RAW"])]
dd = zz["U1"] - zz["RAW"]
print(f"size {n} ({SIMS} simulations): z a_p/sqrt(p) {zz['U1'].mean():.2f} +- {zz['U1'].std():.2f}, z raw {zz['RAW'].mean():.2f} +- "
      f"{zz['RAW'].std():.2f}; difference {dd.mean():+.2f} +- {dd.std():.2f}")
for k in ("B1", "B2"):
    print(f"   {k}: " + ", ".join(f"{w} {sum(1 for t in v if t[k] == w)}/{SIMS}" for w in ("held", "died", "not decided")), flush=True)
