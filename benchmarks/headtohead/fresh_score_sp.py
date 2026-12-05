import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, pandas as pd, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from fresh_lib import load_fresh
from evaluate_lib import score
S = json.load(open("fresh_spapros.json")); rows = []
for name in ("muscle", "pbmc68k"):
    a = load_fresh(name); yall = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        if f > 1: continue
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
        keep = tr.var_names[tr.var.highly_variable]; tr, te = tr[:, keep].copy(), te[:, keep].copy()
        for n in (8, 16):
            k = f"{name}|{f}|{n}"
            if k not in S: continue
            for clf in ("lr", "rf"): rows.append(dict(data=name, fold=f, size=n, method="spapros", clf=clf, bacc=float(score(tr, te, S[k], clf))))
r = pd.DataFrame(json.load(open("fresh.json")) + rows); json.dump(r.to_dict("records"), open("fresh_all.json", "w"))
r2 = r[r.fold <= 1]
for clf in ("lr", "rf"):
    print(f"\n== {clf} (folds 0-1, where SpaPROS ran)"); print(r2[r2["clf"] == clf].pivot_table(index=["data", "size"], columns="method", values="bacc").round(3).to_string())
t = r2.pivot_table(index=["data", "size", "fold", "clf"], columns="method", values="bacc").dropna()
d = t.frozen - t.spapros; print(f"\nfrozen vs spapros: wins {int((d > 0).sum())}/{len(d)}, mean {d.mean():+.3f}, per-cell:", d.round(3).tolist())
