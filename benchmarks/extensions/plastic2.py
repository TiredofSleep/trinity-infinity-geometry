import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/ext2", "/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc, anndata as ad
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from sklearn.model_selection import StratifiedKFold
from openset_lib import cuts
TAU, DELTA, B = 0.7, 0.7, 200
def typ_stats(X, lab, cats, cd):
    st = {}
    for A in cats:
        m = X[lab == A]
        if len(cats) > 1:
            score = np.zeros(X.shape[1])
            for Bc in cats:
                if Bc == A: continue
                ok, up, cut = cd[(A, Bc)]; score[ok[up]] += 1
            sig = np.argsort(-score)[:20]
        else:
            sig = np.argsort(-m.mean(0))[:20]
        st[A] = (sig, np.quantile(m[:, sig], 0.05, axis=0), np.quantile(m[:, sig], 0.95, axis=0))
    return st
TYP = None
def fits(X, cd, cats):
    S = np.zeros((len(X), len(cats)))
    for i, A in enumerate(cats):
        acc = []
        for Bc in cats:
            if A == Bc: continue
            ok, up, cut = cd[(A, Bc)]
            acc.append(np.where(up[None], X[:, ok] > cut[None], X[:, ok] <= cut[None]).mean(1) if len(ok) else np.full(len(X), 0.5))
        S[:, i] = np.mean(acc, 0) if acc else 1.0
        if TYP is not None and A in TYP:
            sig, lo, hi = TYP[A]; S[:, i] = np.minimum(S[:, i], ((X[:, sig] >= lo) & (X[:, sig] <= hi)).mean(1))
    return S
def maxgap(X, a, b):
    grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
    pa = (X[a][:, None, :] > grid[None]).mean(0); pb = (X[b][:, None, :] > grid[None]).mean(0)
    return np.abs(pa - pb).max()
def organize(X, plastic, seed=0):
    rng = np.random.default_rng(seed); order = rng.permutation(len(X)); pca = PCA(30, random_state=0).fit(X)
    lab = np.full(len(X), -1); seen = order[:B]
    lab[seen] = KMeans(2, n_init=10, random_state=0).fit_predict(pca.transform(X[seen])); nxt = 2; hist = []
    for s in range(B, len(X) + B, B):
        new = order[s:s + B]; seen = order[:s + B]
        cats = sorted(set(lab[seen]) - {-1})
        if len(cats) >= 2:
            cd = cuts(X[lab >= 0], lab[lab >= 0].astype(str), [str(c) for c in cats], delta=DELTA)
            cd = {(int(a), int(b)): v for (a, b), v in cd.items()}
            global TYP; TYP = typ_stats(X, lab, cats, cd)
            target = seen if plastic else new
            F = fits(X[target], cd, cats); best = F.argmax(1)
            lab[target] = np.where(F.max(1) >= TAU, np.array(cats)[best], -1)
            if plastic:                       # merge categories with no sharp cut between them
                cats = sorted(set(lab[seen]) - {-1}); merged = True
                while merged and len(cats) > 1:
                    merged = False
                    for i in range(len(cats)):
                        for j in range(i + 1, len(cats)):
                            a, b = np.where(lab == cats[i])[0], np.where(lab == cats[j])[0]
                            if len(a) and len(b) and maxgap(X, a, b) < DELTA:
                                lab[b] = cats[i]; cats.remove(cats[j]); merged = True; break
                        if merged: break
        else:
            lab[new] = cats[0] if cats else -1
        pool = seen[lab[seen] == -1]
        if len(pool) >= 50:
            k = KMeans(2, n_init=10, random_state=0).fit_predict(pca.transform(X[pool]))
            big = np.bincount(k).argmax()
            if (k == big).sum() >= 30: lab[pool[k == big]] = nxt; nxt += 1
        hist.append(len(set(lab[seen]) - {-1}))
    cats = sorted(set(lab) - {-1})
    return lab, cats, hist
def label_test(Xtr, lab, cats, Xte):
    if len(cats) < 2: return np.zeros(len(Xte), int)
    cd = cuts(Xtr[lab >= 0], lab[lab >= 0].astype(str), [str(c) for c in cats], delta=DELTA); cd = {(int(a), int(b)): v for (a, b), v in cd.items()}
    global TYP; TYP = typ_stats(Xtr, lab, cats, cd)
    F = fits(Xte, cd, cats); return np.where(F.max(1) >= TAU, np.array(cats)[F.argmax(1)], -1)

which = sys.argv[1]
from prep import load, fold
from fresh_lib import load_fresh, dense
if which in ("human", "mouse"):
    a = load(which); tr, te = fold(a, f"{which}1", n_hvg=1000)
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values
    itr, ite = next(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall))
    tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(1000, tr.n_vars - 1))
    k = tr.var_names[tr.var.highly_variable]; tr, te = tr[:, k].copy(), te[:, k].copy()
Xtr, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32); ytr, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
out = dict(data=which, true_types=len(set(ytr)))
for mode in ("plastic", "static"):
    lab, cats, hist = organize(Xtr, mode == "plastic")
    pt = label_test(Xtr, lab, cats, Xte)
    out[mode] = dict(ari=float(adjusted_rand_score(yte, pt)), train_ari=float(adjusted_rand_score(ytr, lab)), n_cats=len(cats), unknown_test=float((pt == -1).mean()), cats_over_time=hist)
    print(which, mode, {k: v for k, v in out[mode].items() if k != "cats_over_time"}, flush=True)
pca = PCA(30, random_state=0).fit(Xtr); Zte = pca.transform(Xte)
out["kmeans_oracleK"] = float(adjusted_rand_score(yte, KMeans(len(set(ytr)), n_init=10, random_state=0).fit(pca.transform(Xtr)).predict(Zte)))
ade = ad.AnnData(Zte); sc.pp.neighbors(ade, use_rep="X"); sc.tl.leiden(ade, random_state=0)
out["leiden"] = float(adjusted_rand_score(yte, ade.obs.leiden.values)); out["leiden_n"] = int(ade.obs.leiden.nunique())
print(which, "kmeans(oracle K)", round(out["kmeans_oracleK"], 3), "leiden", round(out["leiden"], 3), out["leiden_n"], flush=True)
json.dump(out, open(f"/home/claude/ext2/plastic2_{which}.json", "w"))
