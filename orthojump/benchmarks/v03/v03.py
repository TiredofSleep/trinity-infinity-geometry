import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/angles", "/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from competitors import sepsolve_tuned
from bench_keel_lib import mrmr
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
from xspecies_lib import xsplit
def acc(X, y, Xt, yt, p): return balanced_accuracy_score(yt, make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(X[:, p], y).predict(Xt[:, p]))
def run(tag, X, y, Xt, yt, groups, rows):
    for n in (8, 16):
        P = {"v0.3": [int(i) for i in CellCover(X, y, groups=groups).select(n, certify=False).chosen],
             "v0.2": [int(i) for i in CellCover(X, y).select(n, certify=False).chosen],
             "markers": marker_order(X, y, sorted(set(y)))(n), "mrmr": mrmr(X, y, n), "sepsolve": sepsolve_tuned(X, y, n)[0]}
        for m, p in P.items(): rows.append(dict(data=tag[0], angle=tag[1], fold=tag[2], n=n, method=m, bacc=float(acc(X, y, Xt, yt, p))))
    print(tag, flush=True)
which = sys.argv[1]; rows = []
if which in ("human", "mouse"):
    a = load(which)
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d); X, Xt = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        y, yt = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values; g = tr.obs.donor.astype(str).values
        if len(set(g)) < 2: g = np.random.default_rng(0).integers(0, 2, len(y))
        run((which, "A2", d), X, y, Xt, yt, g, rows)
        keep = np.argsort(X.mean(0))[: int(0.95 * X.shape[1])]; run((which, "A6", d), X[:, keep], y, Xt[:, keep], yt, g, rows)
    src, dst = (which, "human" if which == "mouse" else "mouse")
    tr, te = xsplit(src, dst); X, Xt = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
    run((f"{src}->{dst}", "A7", "x"), X, tr.obs.celltype.astype(str).values, Xt, te.obs.celltype.astype(str).values, tr.obs.donor.astype(str).values, rows)
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); k = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, k].copy(), te[:, k].copy(); X, Xt = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        run((which, "5fold", str(f)), X, tr.obs.celltype.astype(str).values, Xt, te.obs.celltype.astype(str).values, np.random.default_rng(0).integers(0, 2, len(X)), rows)
json.dump(rows, open(f"/home/claude/v03/v03_{which}.json", "w"))
