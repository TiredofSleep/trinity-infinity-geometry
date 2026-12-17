import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/ext2", "/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc, anndata as ad
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.model_selection import StratifiedKFold
import plastic3_lib as P
B = 200
def stream_order(y, rng):
    vc = {t: (y == t).sum() for t in set(y)}; types = sorted(vc, key=lambda t: -vc[t]); types = [t for t in types if vc[t] >= 40]
    first, later = types[:3], types[3:]
    pool = list(rng.permutation(np.where(np.isin(y, first))[0])); order = pool[:B]; pool = pool[B:]
    intro = {t: 0 for t in first}; b = 1; pending = list(later)
    rest = {t: list(rng.permutation(np.where(y == t)[0])) for t in later}
    active_new = []
    while pool or any(rest.values()):
        if pending and b % 2 == 1: t = pending.pop(0); active_new.append(t); intro[t] = b
        src = pool + [i for t in active_new for i in rest[t]]
        if not src: b += 1; continue
        take = list(rng.choice(src, min(B, len(src)), replace=False)); order += take; ts = set(take)
        pool = [i for i in pool if i not in ts]
        for t in active_new: rest[t] = [i for i in rest[t] if i not in ts]
        b += 1
    return np.array(order), intro, types
def detected(lab, y, seen, t):
    m = seen[y[seen] == t]
    if len(m) == 0: return False
    for c in set(lab[m]) - {-1}:
        mem = seen[lab[seen] == c]
        if (y[mem] == t).mean() >= 0.6 and (lab[m] == c).mean() >= 0.5: return True
    return False
def organize_stream(X, order, snap):
    pca = PCA(30, random_state=0).fit(X); lab = np.full(len(X), -1); seen = order[:B]
    lab[seen] = KMeans(2, n_init=10, random_state=0).fit_predict(pca.transform(X[seen])); nxt = [2]
    snap(0, lab, seen)
    for bi, s in enumerate(range(B, len(order), B), start=1):
        seen = order[:s + B]
        nxt[0] = P.step(X, lab, seen, pca, nxt[0])
        snap(bi, lab, seen)
which = sys.argv[1]
from prep import load, fold
from fresh_lib import load_fresh, dense
if which in ("human", "mouse"):
    a = load(which); tr, _ = fold(a, f"{which}1", n_hvg=1000)
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values
    itr, _ = next(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall))
    tr = a[itr].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(1000, tr.n_vars - 1)); tr = tr[:, tr.var.highly_variable].copy()
X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
order, intro, types = stream_order(y, np.random.default_rng(0)); later = [t for t in types if intro[t] > 0]
det = {"v3": {}, "leiden": {}}
def snap(bi, lab, seen):
    for t in later:
        if t not in det["v3"] and bi >= intro[t] and detected(lab, y, seen, t): det["v3"][t] = bi - intro[t]
    pca = PCA(30, random_state=0).fit(X[seen]); A = ad.AnnData(pca.transform(X[seen])); sc.pp.neighbors(A, use_rep="X"); sc.tl.leiden(A, random_state=0)
    L = np.full(len(X), -1); L[seen] = A.obs.leiden.astype(int).values
    for t in later:
        if t not in det["leiden"] and bi >= intro[t] and detected(L, y, seen, t): det["leiden"][t] = bi - intro[t]
organize_stream(X, order, snap)
out = dict(data=which, introduced=later, intro=intro, v3=det["v3"], leiden=det["leiden"],
           v3_within3=float(np.mean([det["v3"].get(t, 99) <= 3 for t in later])), v3_ever=float(np.mean([t in det["v3"] for t in later])),
           leiden_within3=float(np.mean([det["leiden"].get(t, 99) <= 3 for t in later])))
print(json.dumps(out), flush=True); json.dump(out, open(f"/home/claude/ext2/openworld_{which}.json", "w"))
