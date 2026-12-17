import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from itertools import combinations
from scipy.stats import spearmanr
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from orthojump import CellCover
from competitors import sepsolve_tuned
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def pair_conf(ytrue, ypred, A, B):
    m = np.isin(ytrue, [A, B]); return float(((ytrue == A) & (ypred == B) | (ytrue == B) & (ypred == A)).sum() / max(m.sum(), 1))
def run(tag, X, y, Xt, yt, rows):
    cc = CellCover(X, y); classes = cc.classes; nA = {c: (y == c).sum() for c in classes}
    blocks, s = {}, 0
    for a in classes:
        for b in classes:
            if a == b: continue
            blocks[(a, b)] = slice(s, s + nA[a]); s += nA[a]
    mk = marker_order(X, y, classes)
    for n in (8, 16):
        P = {"cellcover": [int(i) for i in cc.select(n, certify=False).chosen], "markers": mk(n), "sepsolve": [int(i) for i in sepsolve_tuned(X, y, n)[0]]}
        for m, p in P.items():
            cnt = cc.C[p].sum(0); pred_t = lr().fit(X[:, p], y).predict(Xt[:, p])
            cvp = cross_val_predict(lr(), X[:, p], y, cv=StratifiedKFold(3, shuffle=True, random_state=0))
            Z = StandardScaler().fit(X[:, p]); mu = {c: Z.transform(X[y == c][:, p]).mean(0) for c in classes}
            pairs = [(A, B) for A, B in combinations(classes, 2) if (yt == A).any() and (yt == B).any()]
            lm = [1 - 0.5 * ((cnt[blocks[(A, B)]] >= 1).mean() + (cnt[blocks[(B, A)]] >= 1).mean()) for A, B in pairs]
            cd = [-np.linalg.norm(mu[A] - mu[B]) for A, B in pairs]
            cv = [pair_conf(y, cvp, A, B) for A, B in pairs]
            act = [pair_conf(yt, pred_t, A, B) for A, B in pairs]
            r = lambda v: float(spearmanr(v, act).correlation) if np.std(act) > 0 and np.std(v) > 0 else np.nan
            top = lambda v: len(set(np.argsort(v)[-5:]) & set(np.argsort(act)[-5:])) / 5
            rows.append(dict(data=tag[0], fold=tag[1], n=n, panel=m, npairs=len(pairs), rho_lossmap=r(lm), rho_centroid=r(cd), rho_innercv=r(cv),
                             top5_lossmap=top(lm), top5_centroid=top(cd), top5_innercv=top(cv)))
    print(tag, flush=True)
which = sys.argv[1]; rows = []
if which in ("human", "mouse"):
    a = load(which)
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d); run((which, d), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows)
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); k = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, k].copy(), te[:, k].copy()
        run((which, str(f)), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows)
json.dump(rows, open(f"/home/claude/lossmap/lm_{which}.json", "w"), default=float)
