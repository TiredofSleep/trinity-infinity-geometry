"""Sensitivity of CellCover to delta (greedy selection for speed). Same splits as before; LR."""
import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, pandas as pd, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from orthojump import CellCover
from prep import load, fold
from fresh_lib import load_fresh, dense
from evaluate_lib import score
rows = []
def splits(which):
    if which in ("human", "mouse"):
        a = load(which)
        for d in sorted(a.obs.donor.unique()): yield d, *fold(a, d)
    else:
        a = load_fresh(which); yall = a.obs.celltype.astype(str).values
        for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
            tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
            keep = tr.var_names[tr.var.highly_variable]; yield f, tr[:, keep].copy(), te[:, keep].copy()
for which in ("human", "mouse", "muscle", "pbmc68k"):
    for fid, tr, te in splits(which):
        X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values; genes = list(tr.var_names)
        for dlt in (0.5, 0.6, 0.7, 0.8):
            cc = CellCover(X, y, names=genes, delta=dlt)
            for n in (8, 16):
                g = [genes[i] for i in cc.greedy(n)]
                rows.append(dict(data=which, fold=str(fid), delta=dlt, size=n, bacc=float(score(tr, te, g, "lr"))))
        print(which, fid, flush=True)
json.dump(rows, open("delta_sens.json", "w"))
r = pd.DataFrame(rows); print(r.pivot_table(index=["data", "size"], columns="delta", values="bacc").round(3).to_string())
t = r.pivot_table(index=["data", "size"], columns="delta", values="bacc"); print("max spread across delta per row:", (t.max(1) - t.min(1)).round(3).tolist())
