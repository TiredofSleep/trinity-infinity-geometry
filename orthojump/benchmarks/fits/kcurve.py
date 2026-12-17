import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/ext2", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from orthojump import CellCover
from bench_keel_lib import load as kload, anova, mrmr
from openset_lib import cuts, ping
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def trunk(Xtr, ytr):
    sc = StandardScaler().fit(Xtr); m = MLPClassifier((256,), max_iter=300, random_state=0).fit(sc.transform(Xtr), ytr)
    act = lambda Z: np.maximum(0, sc.transform(Z) @ m.coefs_[0] + m.intercepts_[0]).astype(np.float32)
    return m, sc, act
which = sys.argv[1]
X, y = (lambda d: (d[0].astype(np.float32), d[1].astype(str)))(load_digits(return_X_y=True)) if which == "digits" else kload(which)
A, B = [], []
for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
    m, sc, act = trunk(X[tr], y[tr]); Htr, Hte = act(X[tr]), act(X[te]); ytr, yte = y[tr], y[te]
    keep = Htr.std(0) > 0; Htr, Hte = Htr[:, keep], Hte[:, keep]
    cls = sorted(set(ytr)); C = np.stack([Htr[ytr == c].mean(0) for c in cls]); C = (C - C.mean(0)) / (C.std(0) + 1e-9)
    grp = dict(zip(cls, KMeans(4, n_init=10, random_state=0).fit_predict(C))); gtr = np.array([grp[c] for c in ytr]).astype(str)
    experts = {g: lr().fit(Htr[gtr == str(g)], ytr[gtr == str(g)]) if len(set(ytr[gtr == str(g)])) > 1 else ytr[gtr == str(g)][0] for g in set(grp.values())}
    def route_eval(feats):
        r = lr().fit(Htr[:, feats], gtr).predict(Hte[:, feats]).astype(int)
        pred = np.array([experts[g].predict(Hte[i:i + 1])[0] if not isinstance(experts[g], str) else experts[g] for i, g in enumerate(r)])
        return balanced_accuracy_score(yte, pred)
    A.append(dict(data=which, fold=f, method="dense", k=Htr.shape[1], bacc=route_eval(list(range(Htr.shape[1])))))
    for k in (8, 16, 32, 64, 128):
        k = min(k, Htr.shape[1])
        sel = {"cellcover": [int(i) for i in CellCover(Htr, gtr).select(k, certify=False).chosen], "mrmr": mrmr(Htr, gtr, k)}
        for meth, s in sel.items(): A.append(dict(data=which, fold=f, method=meth, k=k, bacc=route_eval(s)))
        A.append(dict(data=which, fold=f, method="random", k=k, bacc=float(np.mean([route_eval(list(np.random.default_rng(s).choice(Htr.shape[1], k, replace=False))) for s in range(3)]))))
    print(which, "A fold", f, flush=True)
json.dump(dict(A=A), open(f"/home/claude/neur/kcurve_{which}.json", "w"), default=float)
