import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import StratifiedKFold
from orthojump import CellCover

def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def build(X, y, classes, m, depth=0):
    if len(classes) == 1: return dict(leaf=classes[0])
    mask = np.isin(y, classes); Xs, ys = X[mask], y[mask]
    C = np.stack([Xs[ys == c].mean(0) for c in classes]); C = (C - C.mean(0)) / (C.std(0) + 1e-9)
    grp = KMeans(2, n_init=10, random_state=0).fit_predict(C) if len(classes) > 2 else np.array([0, 1])
    if grp.min() == grp.max(): grp = np.arange(len(classes)) % 2
    g_of = {c: int(grp[i]) for i, c in enumerate(classes)}; yg = np.array([g_of[c] for c in ys]).astype(str)
    feats = [int(f) for f in CellCover(Xs, yg).select(m, certify=False).chosen]
    clf = lr().fit(Xs[:, feats], yg)
    kids = [[c for c in classes if g_of[c] == k] for k in (0, 1)]
    return dict(feats=feats, clf=clf, kids=[build(X, y, k, m, depth + 1) for k in kids])
def predict(tree, x):
    used = set(); node = tree
    while "leaf" not in node:
        used.update(node["feats"]); k = int(node["clf"].predict(x[node["feats"]][None])[0]); node = node["kids"][k]
    return node["leaf"], len(used)

def predict_soft(tree, x, conf=0.8, beam=3):
    paths = [(1.0, tree)]; used = set(); done = []
    while paths:
        nxt = []
        for p, node in paths:
            if "leaf" in node: done.append((p, node["leaf"])); continue
            used.update(node["feats"]); pr = node["clf"].predict_proba(x[node["feats"]][None])[0]
            cls = list(node["clf"].classes_); order = np.argsort(-pr)
            take = order[:1] if pr.max() >= conf else order
            for j in take: nxt.append((p * pr[j], node["kids"][int(cls[j])]))
        nxt.sort(key=lambda t: -t[0]); paths = nxt[:beam]
    return max(done, key=lambda t: t[0])[1], len(used)

def run(tag, Xtr, ytr, Xte, yte, rows):
    cc = CellCover(Xtr, ytr)
    for c in (2, 3, 4, 6, 8, 12, 16, 24):
        if c > Xtr.shape[1]: continue
        p = [int(f) for f in cc.select(c, certify=False).chosen] if c <= 8 else cc.greedy(c)
        pr = lr().fit(Xtr[:, p], ytr).predict(Xte[:, p])
        rows.append(dict(data=tag[0], fold=tag[1], method="fixed", m=None, cost=c, bacc=float(balanced_accuracy_score(yte, pr))))
    for m in (1, 2, 3):
        t = build(Xtr, ytr, sorted(set(ytr)), m); out = [predict(t, x) for x in Xte]
        rows.append(dict(data=tag[0], fold=tag[1], method="tree", m=m, cost=float(np.mean([o[1] for o in out])),
                         bacc=float(balanced_accuracy_score(yte, [o[0] for o in out]))))
        so = [predict_soft(t, x) for x in Xte]
        rows.append(dict(data=tag[0], fold=tag[1], method="soft", m=m, cost=float(np.mean([o[1] for o in so])),
                         bacc=float(balanced_accuracy_score(yte, [o[0] for o in so]))))

rows = []
which = sys.argv[1]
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
        run((which, str(fid)), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values,
            dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows); print(which, fid, flush=True)
else:
    from bench_keel_lib import load as kload
    X, y = kload(which)
    for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
        run((which, str(f)), X[tr], y[tr], X[te], y[te], rows); print(which, f, flush=True)
json.dump(rows, open(f"soft_{which}.json", "w"))
