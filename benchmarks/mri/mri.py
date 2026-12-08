import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from bench_keel_lib import anova, mi, mrmr
from competitors import sepsolve_tuned
T = {"white matter": (830, 80, .70), "grey matter": (1330, 110, .80), "CSF": (4000, 2000, 1.0), "fat": (380, 130, .90),
     "muscle": (1410, 50, .70), "blood": (1650, 275, .85), "lesion": (1200, 120, .80), "edema": (1500, 150, .90), "tumor": (1500, 100, .85)}
TR = np.geomspace(100, 6000, 20); TE = np.geomspace(5, 300, 20); grid = [(tr, te) for tr in TR for te in TE]
TRv = np.array([g[0] for g in grid]); TEv = np.array([g[1] for g in grid])
def make(rng, n, gain, t1shift, sd):
    X, y = [], []
    for name, (t1, t2, pd) in T.items():
        T1 = t1 * (1 + t1shift) * rng.uniform(.9, 1.1, n); T2 = t2 * rng.uniform(.9, 1.1, n); PD = pd * rng.uniform(.95, 1.05, n); G = rng.uniform(*gain, n)
        S = (PD * G)[:, None] * (1 - np.exp(-TRv[None] / T1[:, None])) * np.exp(-TEv[None] / T2[:, None])
        X.append(np.abs(S + rng.normal(0, sd, S.shape) + 1j * rng.normal(0, sd, S.shape))); y += [name] * n
    return np.vstack(X).astype(np.float32), np.array(y)
Xtr, ytr = make(np.random.default_rng(0), 400, (.8, 1.2), 0, .02)
Xin, yin = make(np.random.default_rng(1), 150, (.8, 1.2), 0, .02)
Xsh, ysh = make(np.random.default_rng(2), 150, (.6, 1.4), .08, .03)
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
rows = []
for k in (2, 3, 4, 6):
    P = {"cellcover": [int(i) for i in CellCover(Xtr, ytr).select(k, certify=False).chosen], "anova": anova(Xtr, ytr, k), "mi": mi(Xtr, ytr, k),
         "mrmr": mrmr(Xtr, ytr, k), "sepsolve": sepsolve_tuned(Xtr, ytr, k)[0], "top_mean": list(np.argsort(-Xtr.mean(0))[:k]),
         "uniform": list(np.linspace(0, Xtr.shape[1] - 1, k).round().astype(int))}
    P["random"] = [list(np.random.default_rng(s).choice(Xtr.shape[1], k, replace=False)) for s in range(5)]
    for m, p in P.items():
        for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
            ps = p if m == "random" else [p]
            v = float(np.mean([balanced_accuracy_score(yt, lr().fit(Xtr[:, q], ytr).predict(Xt[:, q])) for q in ps]))
            rows.append(dict(k=k, method=m, cond=cond, bacc=v, settings=[] if m == "random" else [(round(float(TRv[i])), round(float(TEv[i]))) for i in p]))
    print("k", k, flush=True)
json.dump(rows, open("/home/claude/mri/mri.json", "w"))
import pandas as pd
r = pd.DataFrame(rows); m = r.groupby(["cond", "method"]).bacc.mean().unstack(); print(r.pivot_table(index=["cond", "k"], columns="method", values="bacc").round(3).to_string()); print("\nmean over k:\n", m.round(3).to_string())
print("kill (beats CellCover on both):", [x for x in m.columns if x != "cellcover" and all(m.loc[c, x] > m.loc[c, "cellcover"] for c in ("in", "shifted"))] or "none")
for meth in ("cellcover", "mrmr"): print(meth, "k=3 settings (TR, TE ms):", r[(r.k == 3) & (r.method == meth) & (r.cond == "in")].settings.iloc[0])
