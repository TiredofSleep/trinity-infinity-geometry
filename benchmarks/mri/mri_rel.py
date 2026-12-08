import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/ext2", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from itertools import combinations
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from bench_keel_lib import anova, mi, mrmr
from competitors import sepsolve_tuned
T = {"white matter": (830, 80, .70), "grey matter": (1330, 110, .80), "CSF": (4000, 2000, 1.0), "fat": (380, 130, .90),
     "muscle": (1410, 50, .70), "blood": (1650, 275, .85), "lesion": (1200, 120, .80), "edema": (1500, 150, .90), "tumor": (1500, 100, .85)}
TR = np.geomspace(100, 6000, 10); TE = np.geomspace(5, 300, 10); TRv = np.repeat(TR, 10); TEv = np.tile(TE, 10)
def make(rng, n, gain, t1shift, sd):
    X, y = [], []
    for name, (t1, t2, pd) in T.items():
        T1 = t1 * (1 + t1shift) * rng.uniform(.9, 1.1, n); T2 = t2 * rng.uniform(.9, 1.1, n); PD = pd * rng.uniform(.95, 1.05, n); G = rng.uniform(*gain, n)
        S = (PD * G)[:, None] * (1 - np.exp(-TRv[None] / T1[:, None])) * np.exp(-TEv[None] / T2[:, None])
        X.append(np.abs(S + rng.normal(0, sd, S.shape) + 1j * rng.normal(0, sd, S.shape))); y += [name] * n
    return np.log(np.vstack(X) + 1e-3).astype(np.float32), np.array(y)
Xtr, ytr = make(np.random.default_rng(0), 400, (.8, 1.2), 0, .02)
Xin, yin = make(np.random.default_rng(1), 150, (.8, 1.2), 0, .02)
Xsh, ysh = make(np.random.default_rng(2), 150, (.6, 1.4), .08, .03)
sub = np.concatenate([np.where(ytr == c)[0][:150] for c in T]); Xs, ys = Xtr[sub], ytr[sub]
pairs = list(combinations(range(100), 2)); Xp = np.stack([Xs[:, i] - Xs[:, j] for i, j in pairs], 1)
Cp, w = CellCover(Xp, ys).C, CellCover(Xp, ys).w if False else (None, None)
ccp = CellCover(Xp, ys); Cp, w = ccp.C, ccp.w            # pair-features x items
pid = {p: q for q, p in enumerate(pairs)}
def cc_ratio(k):
    S = [int(CellCover(Xs, ys).select(1, certify=False).chosen[0])]; cnt = np.zeros(Cp.shape[1]); W = w.sum(); geo = False
    while len(S) < k:
        best, bg = None, -1
        mult = w * (0.5 ** cnt if geo else np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0)))
        for s in range(100):
            if s in S: continue
            rows = [pid[(min(s, t), max(s, t))] for t in S]; c_new = Cp[rows].sum(0)
            g = float((mult * (c_new > 0)).sum()) if not geo else float((w * (0.5 ** cnt - 0.5 ** (cnt + c_new))).sum())
            if g > bg: best, bg = s, g
        if not geo and bg < 0.01 * W: geo = True
        cnt += Cp[[pid[(min(best, t), max(best, t))] for t in S]].sum(0); S.append(best)
    return S
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def acc(p, Xt, yt): return balanced_accuracy_score(yt, lr().fit(Xtr[:, p], ytr).predict(Xt[:, p]))
rows = []
for k in (2, 3, 4, 6):
    P = {"cc_ratio": cc_ratio(k), "cc_plain": [int(i) for i in CellCover(Xs, ys).select(k, certify=False).chosen], "mrmr": mrmr(Xs, ys, k),
         "sepsolve": sepsolve_tuned(Xs, ys, k)[0], "anova": anova(Xs, ys, k), "mi": mi(Xs, ys, k), "uniform": list(np.linspace(0, 99, k).round().astype(int))}
    for m, p in P.items():
        for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)): rows.append(dict(k=k, method=m, cond=cond, bacc=float(acc(p, Xt, yt)), settings=[(round(float(TRv[i])), round(float(TEv[i]))) for i in p]))
    for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
        rows.append(dict(k=k, method="random", cond=cond, bacc=float(np.mean([acc(list(np.random.default_rng(s).choice(100, k, replace=False)), Xt, yt) for s in range(5)])), settings=[]))
    print("k", k, flush=True)
import adaptive_lib as A
t = A.build(Xs, ys, sorted(set(ys)), 1)
for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
    out = [A.predict(t, x) for x in Xt]; rows.append(dict(k=float(np.mean([o[1] for o in out])), method="cc_tree", cond=cond, bacc=float(balanced_accuracy_score(yt, [o[0] for o in out])), settings=[]))
json.dump(rows, open("/home/claude/mri/mri_rel.json", "w"))
import pandas as pd
r = pd.DataFrame(rows); f = r[r.method != "cc_tree"]
print(f.pivot_table(index=["cond", "k"], columns="method", values="bacc").round(3).to_string())
m = f.groupby(["cond", "method"]).bacc.mean().unstack(); print("\nmean over k:\n", m.round(3).to_string())
print("\ncc_tree:", r[r.method == "cc_tree"][["cond", "k", "bacc"]].round(3).to_string(index=False))
print("kill (mRMR beats cc_ratio on both):", all(m.loc[c, "mrmr"] > m.loc[c, "cc_ratio"] for c in ("in", "shifted")))
for meth in ("cc_ratio", "mrmr"): print(meth, "k=3:", f[(f.k == 3) & (f.method == meth) & (f.cond == "in")].settings.iloc[0])
