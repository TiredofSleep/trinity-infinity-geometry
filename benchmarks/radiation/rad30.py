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
E = np.linspace(0, 3000, 513)[:-1] + 3000 / 1024           # channel centres, keV
LINES = {"Am-241": [(59.5, 1)], "Ba-133": [(81, .6), (356, 1), (303, .3)], "Co-57": [(122, 1), (136, .1)], "Tc-99m": [(140, 1)],
         "I-131": [(364, 1), (637, .1)], "Cs-137": [(662, 1)], "Co-60": [(1173, 1), (1332, 1)], "Na-22": [(511, 1.8), (1275, 1)],
         "Ir-192": [(317, 1), (468, .6), (604, .1)], "Ra-226": [(352, .4), (609, 1), (1120, .3), (1764, .3)],
         "Th-232": [(239, .6), (583, .4), (911, .3), (2614, .5)], "K-40": [(1461, 1)], "U-235": [(186, 1), (144, .2)],
         "Eu-152": [(122, 1), (344, .5), (1408, .4), (964, .3)], "background": []}
def mu(e): return 0.6 * (np.maximum(e, 30) / 100.0) ** -0.8           # crude attenuation per shielding unit
def spectrum(src, rng, shield, gain, counts):
    s = np.zeros_like(E)
    for e0, w in LINES[src]:
        e = e0 * (1 + gain); fw = 0.07 * e * np.sqrt(662 / e); sd = fw / 2.355; att = np.exp(-mu(e0) * shield)
        s += w * att * np.exp(-0.5 * ((E - e) / sd) ** 2) / sd
        ec = e * (1 - 1 / (1 + 2 * e / 511)); s += w * att * 2.5 * (E < ec) / max(ec, 1)
    bg = np.exp(-E / 400) / 400 + 0.05 * np.exp(-0.5 * ((E - 1461) / 40) ** 2) / 40 + 0.03 * np.exp(-0.5 * ((E - 609) / 25) ** 2) / 25
    sig = 0.0 if src == "background" else 1.0
    lam = sig * s / max(s.sum(), 1e-9) * 0.6 + bg / bg.sum() * (0.4 if sig else 1.0)
    return rng.poisson(lam / lam.sum() * counts).astype(float)
def make(rng, nper, shield, gain, counts):
    X, y = [], []
    for src in LINES:
        for _ in range(nper):
            sp = spectrum(src, rng, rng.uniform(*shield), rng.uniform(-gain, gain), rng.uniform(*counts))
            X.append(np.log1p(1000 * sp / max(sp.sum(), 1))); y.append(src)
    return np.array(X, np.float32), np.array(y)
rng = np.random.default_rng(0)
Xtr, ytr = make(rng, 300, (0, 2), 0.01, (2000, 20000))
Xin, yin = make(np.random.default_rng(1), 100, (0, 2), 0.01, (2000, 20000))
Xsh, ysh = make(np.random.default_rng(2), 100, (2, 4), 0.03, (1000, 5000))
keep = (Xtr.std(0) > 0) & (E >= 30); ch = np.where(keep)[0]; Xtr, Xin, Xsh = Xtr[:, keep], Xin[:, keep], Xsh[:, keep]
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
            v = float(np.mean([balanced_accuracy_score(yt, lr().fit(Xtr[:, q], ytr).predict(Xt[:, q])) for q in ps]))
            rows.append(dict(k=k, method=m, cond=cond, bacc=v, keV=[] if m == "random" else [round(float(E[ch[i]])) for i in p]))
    print("k", k, {m: round(r["bacc"], 3) for m, r in ((r["method"], r) for r in rows if r["k"] == k and r["cond"] == "shifted")}, flush=True)
json.dump(rows, open("/home/claude/rad/rad_30kev.json", "w"))
