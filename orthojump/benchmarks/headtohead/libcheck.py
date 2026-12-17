import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh"); sys.path.insert(0, "/home/claude/handoff_master/orthojump")
import numpy as np, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from fresh_lib import load_fresh, dense
from orthojump import CellCover
sel = json.load(open("fresh_sel.json"))
a = load_fresh("muscle"); yall = a.obs.celltype.astype(str).values
itr, ite = next(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall))
tr = a[itr].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); tr = tr[:, tr.var.highly_variable].copy()
cc = CellCover(dense(tr.X), tr.obs.celltype.astype(str).values, names=list(tr.var_names))
for n in (8, 16):
    r = cc.select(n); print(n, r.report()); print("   same panel as benchmark:", set(r.chosen) == set(sel[f"muscle|0|{n}|frozen"]))
