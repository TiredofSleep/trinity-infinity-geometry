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
F = np.linspace(0.5, 200, 256)
TER = {  # level, alpha, damping (harmonic decay per order)
 "concrete": (1.0, 1.0, 0.08), "asphalt": (1.2, 1.0, 0.10), "tile": (0.9, 0.9, 0.08), "grass": (0.6, 1.6, 0.35),
 "gravel": (1.8, 0.6, 0.18), "sand": (0.7, 1.4, 0.45), "mud": (0.5, 1.8, 0.50), "carpet": (0.5, 1.2, 0.30), "ice": (0.4, 0.9, 0.06)}
def gauss(c, w): return np.exp(-0.5 * ((F - c) / w) ** 2)
def spec(t, rng, speed, fbody, gain):
    lvl, a, dmp = TER[t]; lvl *= rng.uniform(.85, 1.15); a += rng.uniform(-.1, .1)
    s = lvl * F ** (-a)
    fs = 2 * speed
    for h in range(1, 41):
        s += 3 * lvl * np.exp(-dmp * h) * gauss(h * fs, 0.3 + 0.02 * h * fs) * (h * fs) ** (-0.5)
    if t == "asphalt": s += 0.02 * lvl * gauss(60, 12)
    if t == "tile": s += 0.05 * lvl * gauss(speed / 0.3, 0.4)
    if t == "mud": s += 0.6 * lvl * gauss(5, 1.5)
    if t == "ice":
        for _ in range(rng.poisson(3)): s += 0.01 * rng.uniform(.5, 2) * gauss(rng.uniform(10, 190), rng.uniform(5, 30))
    s *= (1 + 2.5 * gauss(fbody, 6)) * gain
    s *= rng.gamma(8, 1 / 8, size=F.shape)
    return np.log(s + 1e-9)
def make(seed, n, speed, fbody, gain):
    rng = np.random.default_rng(seed); X, y = [], []
    for t in TER:
        for _ in range(n): X.append(spec(t, rng, rng.uniform(*speed), fbody, rng.uniform(*gain))); y.append(t)
    return np.array(X, np.float32), np.array(y)
Xtr, ytr = make(0, 300, (0.5, 1.0), 45, (0.9, 1.1)); Xin, yin = make(1, 100, (0.5, 1.0), 45, (0.9, 1.1)); Xsh, ysh = make(2, 100, (1.0, 1.5), 55, (0.7, 1.3))
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
rows = []
for k in (4, 8, 16):
    P = {"cellcover": [int(i) for i in CellCover(Xtr, ytr).select(k, certify=False).chosen], "anova": anova(Xtr, ytr, k), "mi": mi(Xtr, ytr, k),
         "mrmr": mrmr(Xtr, ytr, k), "sepsolve": sepsolve_tuned(Xtr, ytr, k)[0], "top_mean": list(np.argsort(-Xtr.mean(0))[:k]),
         "uniform": list(np.linspace(0, 255, k).round().astype(int))}
    P["random"] = [list(np.random.default_rng(s).choice(256, k, replace=False)) for s in range(5)]
    for m, p in P.items():
        for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
            ps = p if m == "random" else [p]
            rows.append(dict(k=k, method=m, cond=cond, bacc=float(np.mean([balanced_accuracy_score(yt, lr().fit(Xtr[:, q], ytr).predict(Xt[:, q])) for q in ps])),
                             hz=[] if m == "random" else [round(float(F[i]), 1) for i in p]))
    print("k", k, flush=True)
json.dump(rows, open("/home/claude/robot/robot.json", "w"))
import pandas as pd
r = pd.DataFrame(rows); print(r.pivot_table(index=["cond", "k"], columns="method", values="bacc").round(3).to_string())
m = r.groupby(["cond", "method"]).bacc.mean().unstack(); print("\nmean over k:\n", m.round(3).to_string())
print("kill:", [x for x in m.columns if x != "cellcover" and all(m.loc[c, x] > m.loc[c, "cellcover"] for c in ("in", "shifted"))] or "none")
for meth in ("cellcover", "mrmr"): print(meth, "k=8 bands (Hz):", r[(r.k == 8) & (r.method == meth) & (r.cond == "in")].hz.iloc[0])
