import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score, recall_score
from orthojump import CellCover
from competitors import sepsolve_tuned
import scGeneFit.functions as sgf
from prep import load, fold
from fresh_lib import dense, marker_order
import scanpy as sc
def sel_all(X, y, n):
    codes = {t: i for i, t in enumerate(sorted(set(y)))}; yi = np.array([codes[t] for t in y])
    np.random.seed(0)
    P = {"cellcover": [int(i) for i in CellCover(X, y).select(n, certify=False).chosen],
         "sepsolve": sepsolve_tuned(X, y, n)[0], "scgenefit": [int(i) for i in sgf.get_markers(X.astype(float), yi, n, verbose=False)],
         "markers": marker_order(X, y, sorted(set(y)))(n), "top_mean": list(np.argsort(-X.mean(0))[:n])}
    P["random"] = [list(np.random.default_rng(s).choice(X.shape[1], n, replace=False)) for s in range(5)]
    return P
def fitpred(Xtr, ytr, Xte, p): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(Xtr[:, p], ytr).predict(Xte[:, p])
def scores(Xtr, ytr, Xte, yte, p, rare):
    pr = fitpred(Xtr, ytr, Xte, p); rec = recall_score(yte, pr, average=None, labels=sorted(set(yte)))
    m = np.isin(yte, rare)
    return dict(bacc=balanced_accuracy_score(yte, pr), worst=float(rec.min()),
                rare=balanced_accuracy_score(yte[m], pr[m]) if m.sum() else np.nan)
def avg(fn, P, key):
    out = {}
    for m, p in P.items():
        vals = [fn(pp) for pp in p] if m == "random" else [fn(p)]
        out[m] = float(np.nanmean([v[key] for v in vals]))
    return out
rows = []; which = sys.argv[1]
a = load(which); y_all = a.obs.celltype.astype(str).values
freq = {t: (y_all == t).mean() for t in set(y_all)}; rare = [t for t, f in freq.items() if f < 0.05]
rng = np.random.default_rng(0)
for n in (8, 16):
    # A2-A6: leave one donor out
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        y, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
        P = sel_all(X, y, n)
        Xdrop = Xte.copy(); nz = Xdrop > 0; Xdrop[nz & (rng.random(Xdrop.shape) < 0.3)] = 0
        for ang, Xt, key in (("A2", Xte, "bacc"), ("A3", Xdrop, "bacc"), ("A4", Xte, "worst"), ("A5", Xte, "rare")):
            for m, v in avg(lambda p: scores(X, y, Xt, yte, p, rare), P, key).items(): rows.append(dict(data=which, n=n, angle=ang, fold=d, method=m, score=v))
        keep = np.argsort(X.mean(0))[: int(0.95 * X.shape[1])]; Xk, Xtk = X[:, keep], Xte[:, keep]
        P6 = sel_all(Xk, y, n)
        for m, v in avg(lambda p: scores(Xk, y, Xtk, yte, p, rare), P6, "bacc").items(): rows.append(dict(data=which, n=n, angle="A6", fold=d, method=m, score=v))
        print(which, n, d, flush=True)
    # A1: random cell split, same donors
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(y_all)), y_all)):
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=2000); k = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, k].copy(), te[:, k].copy(); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        y, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
        P = sel_all(X, y, n)
        for m, v in avg(lambda p: scores(X, y, Xte, yte, p, rare), P, "bacc").items(): rows.append(dict(data=which, n=n, angle="A1", fold=str(f), method=m, score=v))
        print(which, n, "A1", f, flush=True)
json.dump(rows, open(f"/home/claude/angles/angles_{which}.json", "w"), default=float)
