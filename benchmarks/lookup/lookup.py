import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/fits", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold
from sklearn.decomposition import PCA
from orthojump import CellCover
from bench_keel_lib import load as kload
from fits_lib import neuron_feats
def knife(x, y, classes):
    grid = np.unique(np.quantile(x, np.linspace(0.02, 0.98, 32))); best, bt = -1, np.median(x)
    P = {c: x[y == c] for c in classes}
    for t in grid:
        f = np.array([(P[c] > t).mean() for c in classes]); s = np.abs(f[:, None] - f[None]).sum()
        if s > best: best, bt = s, t
    return bt
def p_at_10(Ktr, ytr, Kte, yte, rng):
    out = []
    for i in range(0, len(Kte), 256):
        D = (Kte[i:i + 256, None, :] != Ktr[None]).sum(2) + rng.random((min(256, len(Kte) - i), len(Ktr))) * 0.1
        nn = np.argpartition(D, 10, axis=1)[:, :10]; out.append((ytr[nn] == yte[i:i + 256, None]).mean(1))
    return float(np.concatenate(out).mean())
which = sys.argv[1]; rows = []
X, y = (lambda d: (d[0].astype(np.float32), d[1].astype(str)))(load_digits(return_X_y=True)) if which == "digits" else kload(which)
for f, (tr, te) in enumerate(StratifiedKFold(3, shuffle=True, random_state=0).split(X, y)):
    Htr, Hte, _ = neuron_feats(X[tr], y[tr], X[te]); keep = Htr.std(0) > 0; Htr, Hte = Htr[:, keep], Hte[:, keep]; ytr, yte = y[tr], y[te]
    classes = sorted(set(ytr)); mu, sd = Htr.mean(0), Htr.std(0) + 1e-9; Ztr, Zte = (Htr - mu) / sd, (Hte - mu) / sd
    cc = CellCover(Htr, ytr); pca = PCA(min(32, Htr.shape[1]), random_state=0).fit(Ztr)
    for b in (8, 16, 32):
        rng = np.random.default_rng(0); res = {}
        sel = [int(i) for i in cc.select(b, certify=False).chosen]; th = np.array([knife(Htr[:, j], ytr, classes) for j in sel])
        res["cellcover"] = p_at_10(Htr[:, sel] > th, ytr, Hte[:, sel] > th, yte, rng)
        res["pca_sign"] = p_at_10(pca.transform(Ztr)[:, :b] > 0, ytr, pca.transform(Zte)[:, :b] > 0, yte, rng)
        sh, rf = [], []
        for s in range(3):
            W = np.random.default_rng(100 + s).normal(size=(Ztr.shape[1], b)); sh.append(p_at_10(Ztr @ W > 0, ytr, Zte @ W > 0, yte, rng))
            j = np.random.default_rng(200 + s).choice(Htr.shape[1], b, replace=False); md = np.median(Htr[:, j], 0); rf.append(p_at_10(Htr[:, j] > md, ytr, Hte[:, j] > md, yte, rng))
        res["simhash"], res["random_median"] = float(np.mean(sh)), float(np.mean(rf))
        for m, v in res.items(): rows.append(dict(data=which, fold=f, bits=b, method=m, p10=v))
    print(which, f, flush=True)
json.dump(rows, open(f"/home/claude/lookup/lookup_{which}.json", "w"))
