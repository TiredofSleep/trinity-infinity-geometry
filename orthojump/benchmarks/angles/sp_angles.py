import sys, json, os, time, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/angles", "/home/claude/hh"): sys.path.insert(0, p)
import numpy as np
np.in1d = np.isin
import scanpy as sc, spapros as sp
from sklearn.model_selection import StratifiedKFold
from prep import load, fold
from xspecies_lib import xsplit
out = "/home/claude/angles/sp_angles.json"; done = json.load(open(out)) if os.path.exists(out) else {}
def run(key, ad_):
    if key in done: return
    t = time.time(); s = sp.se.ProbesetSelector(ad_, n=16, celltype_key="celltype", verbosity=0, save_dir=None, n_jobs=2); s.select_probeset()
    done[key] = list(s.probeset.index[s.probeset.selection]); json.dump(done, open(out, "w")); print(key, round(time.time() - t), flush=True)
for src, dst in (("mouse", "human"), ("human", "mouse")):
    tr, _ = xsplit(src, dst); run(f"A7|{src}->{dst}", tr)
for which in ("mouse", "human"):
    a = load(which)
    for d in sorted(a.obs.donor.unique()):
        tr, _ = fold(a, d); X = tr.X.toarray() if hasattr(tr.X, "toarray") else tr.X
        keep = np.argsort(np.asarray(X.mean(0)).ravel())[: int(0.95 * tr.n_vars)]; run(f"A6|{which}|{d}", tr[:, keep].copy())
    y = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(y)), y)):
        tr = a[itr].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=2000); run(f"A1|{which}|{f}", tr[:, tr.var.highly_variable].copy())
