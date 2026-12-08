import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from orthojump import CellCover

def cuts(X, y, types, delta=0.7, q=32):
    grid = np.quantile(X, np.linspace(0.02, 0.98, q), axis=0); G = X.shape[1]
    pa = {t: (X[y == t][:, None, :] > grid[None]).mean(0) for t in types}; out = {}
    for A in types:
        for B in types:
            if A == B: continue
            diff = pa[A] - pa[B]; k = np.abs(diff).argmax(0); D = np.abs(diff).max(0)
            ok = np.where(D >= min(delta, D.max()))[0]
            out[(A, B)] = (ok, (diff[k, np.arange(G)] > 0)[ok], grid[k, np.arange(G)][ok])
    return out
def ping(Xte, cutd, types, genes_mask=None):
    S = np.zeros((len(Xte), len(types)))
    for i, A in enumerate(types):
        acc = []
        for B in types:
            if A == B: continue
            ok, up, cut = cutd[(A, B)]
            if genes_mask is not None:
                keep = genes_mask[ok]; ok, up, cut = ok[keep], up[keep], cut[keep]
            if len(ok) == 0: acc.append(np.full(len(Xte), 0.5)); continue
            side = np.where(up[None], Xte[:, ok] > cut[None], Xte[:, ok] <= cut[None])
            acc.append(side.mean(1))
        S[:, i] = np.mean(acc, 0)
    return 1 - S.max(1)
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))

def evaluate(tag, Xtr, ytr, Xte, yte, rows):
    for hid in sorted(set(ytr)):
        if (yte == hid).sum() < 20 or (ytr == hid).sum() == 0: continue
        m = ytr != hid; Xk, yk = Xtr[m], ytr[m]; types = sorted(set(yk)); pos = (yte == hid).astype(int)
        cd = cuts(Xk, yk, types)
        panel = [int(g) for g in CellCover(Xk, yk).select(16, certify=False).chosen]; pm = np.zeros(Xk.shape[1], bool); pm[panel] = True
        s = {"ping_all": ping(Xte, cd, types), "ping_panel16": ping(Xte, cd, types, pm)}
        s["lr_all"] = 1 - lr().fit(Xk, yk).predict_proba(Xte).max(1)
        s["lr_panel16"] = 1 - lr().fit(Xk[:, panel], yk).predict_proba(Xte[:, panel]).max(1)
        pca = PCA(min(50, Xk.shape[1] - 1), random_state=0).fit(Xk)
        nn = NearestNeighbors(n_neighbors=10).fit(pca.transform(Xk)); s["knn_dist"] = nn.kneighbors(pca.transform(Xte))[0].mean(1)
        for k, v in s.items():
            rows.append(dict(data=tag[0], fold=tag[1], hidden=hid, method=k, auroc=float(roc_auc_score(pos, v))))
        print(tag, hid, {k: round(r["auroc"], 3) for k, r in zip(s, rows[-len(s):])}, flush=True)

rows = []; which = sys.argv[1]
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
    evaluate((which, str(fid)), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values,
             dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows)
json.dump(rows, open(f"/home/claude/ext2/openset_{which}.json", "w"))
