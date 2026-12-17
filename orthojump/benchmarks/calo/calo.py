import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from scipy.special import gammainc
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from bench_keel_lib import anova, mi, mrmr
from competitors import sepsolve_tuned
L_EDGES = np.array([0, 6, 16, 25, 42, 59])          # X0 boundaries (HCAL layers ~ 1 lambda = 17 X0 each)
xx, yy = np.meshgrid(np.arange(7) - 3, np.arange(7) - 3); R = np.sqrt(xx ** 2 + yy ** 2)
def lateral(width): w = np.exp(-R / width); return w / w.sum()
def em_long(E, t0, rng):
    b = 0.5; a = 1 + b * (np.log(E / 0.02) - 0.5); edges = np.clip(L_EDGES - t0, 0, None)
    cdf = gammainc(a, b * edges); return np.diff(cdf)
def shower(cls, E, rng, pu, calib):
    dep = np.zeros((5, 7, 7)); track = 0.0
    if cls in ("electron", "photon"):
        t0 = 0 if cls == "electron" else rng.exponential(9 / 7); fr = em_long(E, t0, rng) * rng.normal(1, .03)
        for l in range(5): dep[l] += E * max(fr[l], 0) * lateral(0.45 + 0.05 * l) * rng.gamma(30, 1 / 30, (7, 7))
        track = 1.0 if cls == "electron" else 0.0
    elif cls == "muon":
        for l in range(5): dep[l, 3, 3] += rng.gamma(4, 0.3 / 4) * (L_EDGES[l + 1] - L_EDGES[l]) / 6
        track = 1.0
    else:
        t0 = rng.exponential(17); fem = rng.beta(2, 3); prof = np.zeros(5)
        for l in range(5):
            lo, hi = L_EDGES[l], L_EDGES[l + 1]
            if hi <= t0: dep[l, 3, 3] += 0.03 * (hi - lo); continue
            s = max(lo, t0); prof[l] = np.exp(-(s - t0) / 25) - np.exp(-(hi - t0) / 25)
        prof = prof / max(prof.sum(), 1e-9) * E * rng.normal(0.85, 0.12)
        for l in range(5):
            if prof[l] > 0: dep[l] += prof[l] * (fem * lateral(0.6) + (1 - fem) * lateral(1.4)) * rng.gamma(4, 1 / 4, (7, 7))
        track = 1.0 if cls == "charged pion" else 0.0
    dep += rng.exponential(pu * 0.05, dep.shape); dep *= calib[:, None, None]
    tot = dep.sum(); ep = (tot / (E * rng.normal(1, 0.02))) if track else 0.0
    return np.concatenate([[ep], np.log1p(100 * dep.ravel() / tot)]).astype(np.float32)
CLS = ["electron", "photon", "charged pion", "muon", "neutral hadron"]
def make(seed, n, Er, pu, drift):
    rng = np.random.default_rng(seed); X, y = [], []
    for c in CLS:
        for _ in range(n):
            calib = 1 + rng.uniform(-drift, drift, 5); X.append(shower(c, rng.uniform(*Er), rng, pu, calib)); y.append(c)
    return np.array(X), np.array(y)
Xtr, ytr = make(0, 400, (10, 50), 0.2, 0.0); Xin, yin = make(1, 150, (10, 50), 0.2, 0.0); Xsh, ysh = make(2, 150, (50, 100), 0.6, 0.05)
keep = Xtr.std(0) > 0; Xtr, Xin, Xsh = Xtr[:, keep], Xin[:, keep], Xsh[:, keep]; names = np.array(["E/p"] + [f"L{l}({i},{j})" for l in range(5) for i in range(-3, 4) for j in range(-3, 4)])[keep]
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
rows = []
for k in (4, 8, 16):
    P = {"cellcover": [int(i) for i in CellCover(Xtr, ytr).select(k, certify=False).chosen], "anova": anova(Xtr, ytr, k), "mi": mi(Xtr, ytr, k),
         "mrmr": mrmr(Xtr, ytr, k), "sepsolve": sepsolve_tuned(Xtr, ytr, k)[0], "top_mean": list(np.argsort(-Xtr.mean(0))[:k]),
         "uniform": list(np.linspace(0, Xtr.shape[1] - 1, k).round().astype(int))}
    P["random"] = [list(np.random.default_rng(s).choice(Xtr.shape[1], k, replace=False)) for s in range(5)]
    for m, p in P.items():
        for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
            ps = p if m == "random" else [p]
            rows.append(dict(k=k, method=m, cond=cond, bacc=float(np.mean([balanced_accuracy_score(yt, lr().fit(Xtr[:, q], ytr).predict(Xt[:, q])) for q in ps])), cells=[] if m == "random" else list(names[p])))
    print("k", k, flush=True)
json.dump(rows, open("/home/claude/calo/calo.json", "w"))
import pandas as pd
r = pd.DataFrame(rows); print(r.pivot_table(index=["cond", "k"], columns="method", values="bacc").round(3).to_string())
m = r.groupby(["cond", "method"]).bacc.mean().unstack(); print("\nmean over k:\n", m.round(3).to_string())
print("kill:", [x for x in m.columns if x != "cellcover" and all(m.loc[c, x] > m.loc[c, "cellcover"] for c in ("in", "shifted"))] or "none")
for meth in ("cellcover", "mrmr"): print(meth, "k=8 cells:", r[(r.k == 8) & (r.method == meth) & (r.cond == "in")].cells.iloc[0])
