import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/fits", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from competitors import sepsolve_tuned
from bench_keel_lib import mrmr, load as kload
def score(Xtr, ytr, Xte, yte, p, clf):
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)) if clf == "lr" else RandomForestClassifier(200, random_state=0)
    return balanced_accuracy_score(yte, m.fit(Xtr[:, p], ytr).predict(Xte[:, p]))
def run(tag, Xtr, ytr, Xte, yte, sizes, rows):
    cc = CellCover(Xtr, ytr)
    for n in sizes:
        pool = [int(i) for i in cc.select(min(3 * n, Xtr.shape[1]), certify=False).chosen]
        P = {"cellcover": [int(i) for i in cc.select(n, certify=False).chosen],
             "sepsolve": sepsolve_tuned(Xtr, ytr, n)[0], "mrmr": mrmr(Xtr, ytr, n),
             "cc>sepsolve": [pool[i] for i in sepsolve_tuned(Xtr[:, pool], ytr, n)[0]],
             "cc>mrmr": [pool[i] for i in mrmr(Xtr[:, pool], ytr, n)]}
        for m, p in P.items():
            for clf in ("lr", "rf"): rows.append(dict(data=tag[0], fold=tag[1], n=n, method=m, clf=clf, bacc=float(score(Xtr, ytr, Xte, yte, p, clf))))
    print(tag, flush=True)
which = sys.argv[1]; rows = []
if which in ("human", "mouse", "muscle", "pbmc68k"):
    from prep import load, fold
    from fresh_lib import load_fresh, dense
    if which in ("human", "mouse"):
        a = load(which); sp = [(d, *fold(a, d)) for d in sorted(a.obs.donor.unique())]
    else:
        a = load_fresh(which); yall = a.obs.celltype.astype(str).values; sp = []
        for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
            tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
            k = tr.var_names[tr.var.highly_variable]; sp.append((f, tr[:, k].copy(), te[:, k].copy()))
    for fid, tr, te in sp:
        run((which, str(fid)), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, (8, 16), rows)
else:
    from fits_lib import neuron_feats
    X, y = (lambda d: (d[0].astype(np.float32), d[1].astype(str)))(load_digits(return_X_y=True)) if which == "digits" else kload(which)
    for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
        Htr, Hte, _ = neuron_feats(X[tr], y[tr], X[te]); keep = Htr.std(0) > 0
        run((which, str(f)), Htr[:, keep], y[tr], Hte[:, keep], y[te], (4, 8, 16), rows)
json.dump(rows, open(f"/home/claude/presort/presort_{which}.json", "w"))
