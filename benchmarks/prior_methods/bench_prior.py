import sys, json, time, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, pandas as pd, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from competitors import sepsolve_highs, sepsolve_tuned, scgenefit
from orthojump import CellCover
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
from evaluate_lib import score
which = sys.argv[1]; rows = []
def splits():
    if which in ("human", "mouse"):
        a = load(which); donors = sorted(a.obs.donor.unique())
        for d in donors:
            tr, te = fold(a, d); yield d, tr, te
    else:
        a = load_fresh(which); yall = a.obs.celltype.astype(str).values
        for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
            tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
            keep = tr.var_names[tr.var.highly_variable]; yield f, tr[:, keep].copy(), te[:, keep].copy()
for fid, tr, te in splits():
    X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values; genes = list(tr.var_names); types = sorted(set(y))
    cc = CellCover(X, y, names=genes); mk = marker_order(X, y, types)
    for n in (8, 16):
        P = {}; T = {}
        t = time.time(); P["cellcover"] = cc.select(n, certify=False).chosen; T["cellcover"] = time.time() - t
        t = time.time(); P["sepsolve_c0.4"] = [genes[i] for i in sepsolve_highs(X, y, n)]; T["sepsolve_c0.4"] = time.time() - t
        t = time.time(); s, cbest = sepsolve_tuned(X, y, n); P["sepsolve_tuned"] = [genes[i] for i in s]; T["sepsolve_tuned"] = time.time() - t
        t = time.time(); P["scgenefit"] = [genes[i] for i in scgenefit(X, y, n)]; T["scgenefit"] = time.time() - t
        P["markers"] = [genes[i] for i in mk(n)]; T["markers"] = 0
        for m, g in P.items():
            for clf in ("lr", "rf"):
                rows.append(dict(data=which, fold=str(fid), size=n, method=m, clf=clf, bacc=float(score(tr, te, g, clf)), sec=T[m], c=cbest if m == "sepsolve_tuned" else None))
    print(which, fid, flush=True)
json.dump(rows, open(f"prior_{which}.json", "w"))
