"""H47: simulated multi-level, multiplexed qubit readout; budgeted time-bin selection (Addendum 38)."""
import sys, json, itertools, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/handoff_master/orthojump"); sys.path.insert(0, "/home/claude/handoff_master/orthojump/benchmarks/hsi")
import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from sklearn.metrics import balanced_accuracy_score as BA
from sklearn.feature_selection import f_classif, mutual_info_classif
from orthojump import CellCover
from run_hsi import mrmr, sfs_lda

NB, DT, TAU, T1 = 100, 0.02, 0.1, 20.0          # bins, us per bin, ring-up us, T1 us
PTS = np.array([1 + 0j, -0.2 + 0.9j, -0.5 + 0.6j])
SIG = 1.6                                         # per-bin noise; tuned below to ~95-97% 0/1 MF fidelity

def traces(states, rng, rot=0.0, noise=1.0):
    """states: (n,) ints 0..2. returns complex (n, NB) field for one resonator."""
    pts = PTS * np.exp(1j * np.deg2rad(rot)); n = len(states)
    s = states.copy(); flip = rng.random(n) < 0.01; s[flip] = np.where(s[flip] == 0, 1, 0)
    t = (np.arange(NB) + 1) * DT
    a = np.zeros((n, NB), complex); cur = np.zeros(n, complex); level = s.copy()
    # decay times
    nxt = np.where(level > 0, rng.exponential(T1 / np.maximum(level, 1)), np.inf)
    tt = 0.0
    for b in range(NB):
        tt = t[b]
        dec = tt >= nxt
        level = np.where(dec, level - 1, level)
        nxt = np.where(dec, np.where(level > 0, tt + rng.exponential(T1 / np.maximum(level, 1)), np.inf), nxt)
        target = pts[level]
        cur = target + (cur - target) * np.exp(-DT / TAU)
        a[:, b] = cur
    return a + noise * SIG * (rng.standard_normal((n, NB)) + 1j * rng.standard_normal((n, NB))) / np.sqrt(2)

def feats(a): return np.concatenate([a.real, a.imag], 1)

def make(scen, nper, rng, rot=0.0, noise=1.0):
    if scen == "A":
        y = np.repeat(np.arange(3), nper); return feats(traces(y, rng, rot, noise)), y
    pairs = list(itertools.product(range(3), range(3))); y = np.repeat(np.arange(9), nper)
    s1 = np.array([pairs[c][0] for c in y]); s2 = np.array([pairs[c][1] for c in y])
    a1 = traces(s1, rng, rot, noise); a2 = traces(s2, rng, rot, noise)
    c1 = a1 + 0.15 * (a2 - a2.mean()) ; c2 = a2 + 0.10 * (a1 - a1.mean())
    return np.concatenate([feats(c1), feats(c2)], 1), y

def mf(Xs, ys, Xt):
    mu = np.stack([Xs[ys == c].mean(0) for c in np.unique(ys)]); W = (mu[1:] - mu[0]).T
    return Xs @ W, Xt @ W

def boxcar(X, nch):
    parts = np.split(X, 2 * nch, axis=1); return np.stack([p.mean(1) for p in parts], 1)

def lda(Xs, ys, Xt, yt): return BA(yt, LDA().fit(Xs, ys).predict(Xt))

if __name__ == "__main__":
    # calibration check: 0/1 full-trace MF fidelity on scenario A, no drift
    rng = np.random.default_rng(99); X, y = make("A", 2000, rng); m = y < 2
    Xa, Xb = X[m][::2], X[m][1::2]; ya, yb = y[m][::2], y[m][1::2]
    print("calib 0/1 MF fidelity", round(lda(*mf(Xa, ya, Xb)[0:1], ya, mf(Xa, ya, Xb)[1], yb), 4) if False else None)
    A_, B_ = mf(Xa, ya, Xb); print("calib 0/1 MF fidelity", round(lda(A_, ya, B_, yb), 4), flush=True)
    out = []
    for scen in ("A", "B"):
        for seed in range(3):
            rng = np.random.default_rng(1000 + seed + (0 if scen == "A" else 50))
            Xs, ys = make(scen, 300, rng); Xt, yt = make(scen, 2000, rng, rot=3.0, noise=1.1)
            P = Xs.shape[1]; nch = 1 if scen == "A" else 2
            ref = {"matched_filter": lda(*mf(Xs, ys, Xt)[:1], ys, mf(Xs, ys, Xt)[1], yt),
                   "boxcar": lda(boxcar(Xs, nch), ys, boxcar(Xt, nch), yt), "all_bins": lda(Xs, ys, Xt, yt)}
            for m, v in ref.items(): out.append(dict(scen=scen, seed=seed, k=P, method=m, bacc=v))
            F, _ = f_classif(Xs, ys); mi = mutual_info_classif(Xs, ys, random_state=0)
            orders = {"anova_f": list(np.argsort(-F)[:16]), "mrmr": mrmr(Xs, ys, 16, mi), "sfs_lda": sfs_lda(Xs, ys, 16)}
            cc = CellCover(Xs, ys)
            for k in (4, 8, 16):
                p = {m: o[:k] for m, o in orders.items()}
                p["cellcover"] = list(cc.greedy(k)); p["uniform"] = list(np.linspace(0, P - 1, k).round().astype(int))
                for m, b in p.items():
                    out.append(dict(scen=scen, seed=seed, k=k, method=m, bacc=lda(Xs[:, b], ys, Xt[:, b], yt), bands=[int(x) for x in b]))
            print(scen, seed, {m: round(v, 3) for m, v in ref.items()}, flush=True)
            json.dump(out, open("benchmarks/qubit/results.json", "w"))
