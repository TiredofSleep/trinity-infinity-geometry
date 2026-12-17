import sys, json, os, time, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np
np.in1d = np.isin
import scanpy as sc, spapros as sp
from sklearn.model_selection import StratifiedKFold
from fresh_lib import load_fresh
out = "fresh_spapros.json"; done = json.load(open(out)) if os.path.exists(out) else {}
for name in ("muscle", "pbmc68k"):
    a = load_fresh(name); yall = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        if f > 1: continue
        tr = a[itr].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); tr = tr[:, tr.var.highly_variable].copy()
        for n in (8, 16):
            key = f"{name}|{f}|{n}"
            if key in done: continue
            t = time.time(); s = sp.se.ProbesetSelector(tr, n=n, celltype_key="celltype", verbosity=0, save_dir=None, n_jobs=2)
            s.select_probeset(); done[key] = list(s.probeset.index[s.probeset.selection])
            json.dump(done, open(out, "w")); print(key, round(time.time() - t), flush=True)
