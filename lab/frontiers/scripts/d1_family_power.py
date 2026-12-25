"""Family test, power (D1_REGISTRATION_FAMILY.md), on the opened first look only (conductors 100,000-199,999, the set
the chat's low-power run used). Nothing here reads sets S or C.
(1) Recomputes the chat's low-power numbers with the registered functions.
(2) Why classes cannot be drawn with replacement: with the profiles permuted inside cells (so no shape effect is
    left), with-replacement draws still give z well above 0, because a class drawn twice keeps its label and profile
    while the shuffle null splits the pair. An earlier power run drew with replacement; it overstated the power.
(3) The noise model. The noise of the three difference curves (optimal-, roundest- and thinnest-based, 15 bins each)
    is estimated jointly from 2,000 permutations of the profiles inside cells (conductor quintile x the three
    regulator quartiles). Check: subsamples of half the first look, drawn without replacement, against the model's
    prediction for them (noise scaled by sqrt(n0/n - 1), the observed curves as the truth).
(4) Power by simulation. The effects are the first look's difference curves, each shrunk so that its squared size
    loses the noise's expected share (|delta|^2 = |d|^2 - trace of its noise, never below 0). At size n the noise is
    scaled by sqrt(n0/n). Every simulated outcome is scored with the registered rules, against nulls drawn from the
    same model (independent draws for the chat's F3a null, joint draws for the overlap-keeping null).
Usage: python d1_family_power.py CLASSES_F.npz d1_curves_10_20.npz SIMS SIZE [SIZE ...]"""
import collections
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
import d1_family_test as T                                               # noqa: E402

C = np.load(sys.argv[1]); Z = np.load(sys.argv[2]); SIMS = int(sys.argv[3]); sizes = [int(s) for s in sys.argv[4:]]
pos = {l: i for i, l in enumerate(Z["label"])}; idx0 = np.array([pos[l] for l in C["label"]])
pr = Z["primes"].astype(float); edges = np.arange(0, 0.1501, 0.01); N = C["N"].astype(float); n0 = len(N)
assert np.array_equal(Z["N"][idx0], C["N"]), "conductors disagree"
assert 0.15 * N.max() <= 30000, "primes run out"                        # the file holds every prime below 30,000
U = Z["ap"][idx0].astype(np.float64) / np.sqrt(pr); cs = np.concatenate([np.zeros((n0, 1)), np.cumsum(U, 1)], 1)
ix = np.searchsorted(pr, edges[None, :] * N[:, None])
M = (np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1)) / np.maximum(ix[:, 1:] - ix[:, :-1], 1)
F = dict(N=N, U1=M, RAW=M, y={"optimal": C["y_opt"], "roundest": C["y_round"], "thinnest": C["y_thin"]},
         R={"optimal": C["R_opt"], "roundest": C["R_round"], "thinnest": C["R_thin"]})
sub = lambda D, s, prof=None: dict(N=D["N"][s], U1=(D["U1"] if prof is None else prof)[s], RAW=(D["U1"] if prof is None else prof)[s],
                                   y={r: D["y"][r][s] for r in T.REPS}, R={r: D["R"][r][s] for r in T.REPS})

# (1)
print(f"first look: {n0} classes (the chat's run: 5,996)")
z, c, agree = T.measure(F, T.SEED + 30)
print("  recomputed: " + ", ".join(f"{r} z {z[r][3]:.2f}" for r in T.REPS) + f"; F3a correlation {c['obs']:+.3f}; "
      f"independent null 2.5% {c['ind_lo']:+.3f}, 97.5% {c['ind_hi']:+.3f}; overlap-keeping null mean {c['joint_mean']:+.3f}, "
      f"2.5% {c['joint_lo']:+.3f}, 97.5% {c['joint_hi']:+.3f}   [chat: 1.8, 0.5, 2.4; +0.514, -0.525 to +0.525]", flush=True)

# (2)
rng = np.random.default_rng(777); cg = T.cells(F); perm = np.arange(n0)
for g in cg:
    perm[g] = g[rng.permutation(len(g))]
zs = []
for b in range(20):
    s = rng.integers(0, n0, n0); zb, _, _ = T.measure(sub(F, s, prof=M[perm]), 10 ** 6 + b, nulls=200)
    zs.append([zb[r][3] for r in T.REPS])
zs = np.array(zs)
print("old method, with-replacement draws of 5,996 classes from profiles with no shape effect (20 draws, 200 shuffles): "
      + ", ".join(f"{r} z {m:+.2f} +- {s:.2f}" for r, m, s in zip(T.REPS, zs.mean(0), zs.std(0))) + "   (a fair method gives about 0)", flush=True)

# (3) noise model
lab = {r: T.labels(F["N"], F["y"][r], F["R"][r]) for r in T.REPS}
E = np.empty((2000, 45)); p = np.arange(n0)
for k in range(2000):
    for g in cg:
        p[g] = g[rng.permutation(len(g))]
    E[k] = np.concatenate([T.diff(M[p], lab[r][0]) for r in T.REPS])
Sig = np.cov(E.T); w, V = np.linalg.eigh(Sig); A = V * np.sqrt(np.clip(w, 0, None))
d = np.concatenate([T.diff(M, lab[r][0]) for r in T.REPS]); blk = {r: slice(15 * k, 15 * k + 15) for k, r in enumerate(T.REPS)}
draw = lambda m, scale: (rng.standard_normal((m, 45)) @ A.T) * scale
rms = lambda X, r: np.sqrt((X[:, blk[r]] ** 2).mean(1))


def rowcorr(X, Y):
    X = X - X.mean(1, keepdims=True); Y = Y - Y.mean(1, keepdims=True)
    return (X * Y).sum(1) / np.sqrt((X * X).sum(1) * (Y * Y).sum(1))


def simulate(delta, n_sig, n_null, m):
    null = draw(20000, n_null); null2 = draw(20000, n_null)
    mu = {r: rms(null, r).mean() for r in T.REPS}; sd = {r: rms(null, r).std() for r in T.REPS}
    ind = rowcorr(null[:, blk["roundest"]], null2[:, blk["thinnest"]]); joint = rowcorr(null[:, blk["roundest"]], null[:, blk["thinnest"]])
    q = dict(ind_lo=np.quantile(ind, 0.025), ind_hi=np.quantile(ind, 0.975), ind_mean=ind.mean(),
             joint_lo=np.quantile(joint, 0.025), joint_hi=np.quantile(joint, 0.975), joint_mean=joint.mean())
    X = delta + draw(m, n_sig); zz = {r: (rms(X, r) - mu[r]) / sd[r] for r in T.REPS}
    cc = rowcorr(X[:, blk["roundest"]], X[:, blk["thinnest"]])
    return zz, cc, q


half = n0 // 2; zs = []
for b in range(100):
    s = rng.permutation(n0)[:half]; zb, _, _ = T.measure(sub(F, s), 2 * 10 ** 6 + b, nulls=400); zs.append([zb[r][3] for r in T.REPS])
zs = np.array(zs); zz, _, _ = simulate(d, np.sqrt(n0 / half - 1), np.sqrt(n0 / half), 4000)
print(f"noise-model check, {half} classes drawn without replacement (100 subsamples, 400 shuffles) against the model: "
      + "; ".join(f"{r} z {m:.2f} +- {s:.2f} vs {zz[r].mean():.2f} +- {zz[r].std():.2f}" for r, m, s in zip(T.REPS, zs.mean(0), zs.std(0))), flush=True)

# (4) power
delta = d.copy()
for r in T.REPS:
    v = d[blk[r]]; t = np.trace(Sig[blk[r], blk[r]]); f = np.sqrt(max(0.0, 1 - t / (v @ v))); delta[blk[r]] = f * v
    print(f"  {r}: observed |d|^2 {v @ v:.3e}, noise share {t:.3e}, kept {f:.2f} of its size", flush=True)
for n in sizes:
    zz, cc, q = simulate(delta, np.sqrt(n0 / n), np.sqrt(n0 / n), SIMS); tally = collections.Counter()
    for i in range(SIMS):
        zi = {r: (0.0, 0.0, 1.0, float(zz[r][i])) for r in T.REPS}; ci = dict(q, obs=float(cc[i]))
        for k, v in T.verdicts(zi, ci).items():
            tally[(k, v)] += 1
    print(f"size {n} ({SIMS} simulations): z optimal {zz['optimal'].mean():.2f} +- {zz['optimal'].std():.2f}, roundest "
          f"{zz['roundest'].mean():.2f} +- {zz['roundest'].std():.2f}, thinnest {zz['thinnest'].mean():.2f} +- {zz['thinnest'].std():.2f}; "
          f"F3a correlation {cc.mean():+.3f} +- {cc.std():.3f} (independent null 2.5% {q['ind_lo']:+.3f}; overlap-keeping null "
          f"{q['joint_lo']:+.3f} to {q['joint_hi']:+.3f}, mean {q['joint_mean']:+.3f})")
    dd = zz["thinnest"] - zz["roundest"]; print(f"   z thinnest - z roundest: {dd.mean():+.2f} +- {dd.std():.2f}")
    for k in ("F2", "F3a", "F3b", "rival", "F1_withdrawn"):
        print(f"   {k:13s} " + ", ".join(f"{v} {tally[(k, v)]}/{SIMS}" for v in ("held", "died", "not decided", "criterion met", "criterion not met")
                                        if tally[(k, v)]), flush=True)
