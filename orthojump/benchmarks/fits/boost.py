import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from competitors import sepsolve_tuned
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
READERS = {"lr": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
           "hgb": lambda: HistGradientBoostingClassifier(random_state=0),
           "mlp": lambda: make_pipeline(StandardScaler(), MLPClassifier((64,), max_iter=800, random_state=0)),
           "knn": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(15))}
SP = json.load(open("/home/claude/hh/spapros_sel.json")); SPf = json.load(open("/home/claude/hh/fresh_spapros.json"))
which = sys.argv[1]; rows = []
if which in ("human", "mouse"):
    a = load(which); sp = [(d, *fold(a, d)) for d in sorted(a.obs.donor.unique())]
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values; sp = []
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
        k = tr.var_names[tr.var.highly_variable]; sp.append((str(f), tr[:, k].copy(), te[:, k].copy()))
for fid, tr, te in sp:
    X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32); y, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
    genes = list(tr.var_names); gi = {g: i for i, g in enumerate(genes)}; cc = CellCover(X, y); mk = marker_order(X, y, sorted(set(y)))
    for n in (8, 16):
        P = {"cellcover": [int(i) for i in cc.select(n, certify=False).chosen], "sepsolve": sepsolve_tuned(X, y, n)[0], "markers": mk(n)}
        key = f"{which}|{fid}|{n}"
        if key in SP: P["spapros"] = [gi[g] for g in SP[key]["sel"] if g in gi]
        if key in SPf: P["spapros"] = [gi[g] for g in SPf[key] if g in gi]
        for m, p in P.items():
            for r, mkr in READERS.items():
                rows.append(dict(data=which, fold=fid, n=n, panel=m, reader=r, bacc=float(balanced_accuracy_score(yte, mkr().fit(X[:, p], y).predict(Xte[:, p])))))
    print(which, fid, flush=True)
json.dump(rows, open(f"/home/claude/boost/boost_{which}.json", "w"))
