import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from itertools import combinations
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from competitors import sepsolve_tuned
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def pc(yt, yp, A, B):
    m = np.isin(yt, [A, B]); return float(((yt == A) & (yp == B) | (yt == B) & (yp == A)).sum() / max(m.sum(), 1))
def run(tag, X, y, Xt, yt, rows):
    cc = CellCover(X, y); classes = cc.classes; nA = {c: (y == c).sum() for c in classes}; blocks, s = {}, 0
    for a in classes:
        for b in classes:
            if a == b: continue
            blocks[(a, b)] = slice(s, s + nA[a]); s += nA[a]
    sd = X.std(0) + 1e-9; mk = marker_order(X, y, classes)
    P = {"cellcover": [int(i) for i in cc.select(8, certify=False).chosen], "markers": mk(8), "sepsolve": [int(i) for i in sepsolve_tuned(X, y, 8)[0]]}
    for m, p in P.items():
        cvp = cross_val_predict(lr(), X[:, p], y, cv=StratifiedKFold(3, shuffle=True, random_state=0))
        pairs = [(A, B) for A, B in combinations(classes, 2) if (yt == A).any() and (yt == B).any()]
        flagged = sorted(pairs, key=lambda q: -pc(y, cvp, *q))[:3]
        base_pred = lr().fit(X[:, p], y).predict(Xt[:, p]); base_bacc = balanced_accuracy_score(yt, base_pred); cnt = cc.C[p].sum(0)
        out = np.setdiff1d(np.arange(X.shape[1]), p); generic = [g for g in cc.greedy(9) if g not in p]
        generic = generic[0] if generic else int(out[0])
        for A, B in flagged:
            idx = np.r_[np.arange(blocks[(A, B)].start, blocks[(A, B)].stop), np.arange(blocks[(B, A)].start, blocks[(B, A)].stop)]
            unc = (cnt[idx] == 0).astype(float) * cc.w[idx]
            lm = int(out[np.argmax(cc.C[out][:, idx].astype(float) @ unc)])
            ct = int(out[np.argmax(np.abs(X[y == A][:, out].mean(0) - X[y == B][:, out].mean(0)) / sd[out])])
            fixes = {"lossmap": [lm], "contrast": [ct], "generic": [generic], "random": [list(np.random.default_rng(s).choice(out, 1)) for s in range(5)]}
            before = pc(yt, base_pred, A, B)
            for f, gs in fixes.items():
                gl = gs if f == "random" else [gs]
                red, dba = [], []
                for g in gl:
                    q = p + [int(np.ravel(g)[0])]; pr = lr().fit(X[:, q], y).predict(Xt[:, q])
                    red.append(before - pc(yt, pr, A, B)); dba.append(balanced_accuracy_score(yt, pr) - base_bacc)
                rows.append(dict(data=tag[0], fold=tag[1], panel=m, pair=f"{A}|{B}", fix=f, before=before, reduction=float(np.mean(red)), d_bacc=float(np.mean(dba))))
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
json.dump(rows, open(f"/home/claude/fix/fix_{which}.json", "w"), default=float)
