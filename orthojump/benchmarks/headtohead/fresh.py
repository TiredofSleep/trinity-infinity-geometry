"""Frozen cell-cover recipe on fresh datasets (Addendum 4). Stratified 5-fold, genes from training folds only."""
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/hh"); sys.path.insert(0, "/home/claude/handoff_master/orthojump")
import numpy as np, pandas as pd, anndata as ad, scanpy as sc, scipy.sparse as sps
from itertools import combinations
from scipy.optimize import milp, LinearConstraint, Bounds
from sklearn.model_selection import StratifiedKFold
from orthojump import PairCover
from panels_lib import dense, ks_gap, marker_order
from cc_lib import coverage_matrix
from evaluate_lib import score

def load_fresh(name):
    if name == "muscle":
        base = "/home/claude/zjufanlab/scdeepsort/train/mouse/mouse_Muscle1102"
        X = pd.read_csv(base + "_data.gz", index_col=0)               # genes x cells
        lab = pd.read_csv(base + "_celltype.csv", index_col=1)["Cell_type"]
        a = ad.AnnData(sps.csr_matrix(X.T.values.astype(np.float32)), obs=pd.DataFrame(index=X.columns), var=pd.DataFrame(index=X.index))
        a.obs["celltype"] = lab.loc[a.obs_names].astype(str).values
    else:
        r = sc.datasets.pbmc68k_reduced()
        a = ad.AnnData(sps.csr_matrix(r.layers["counts"].astype(np.float32)), obs=r.obs[["bulk_labels"]].copy(), var=pd.DataFrame(index=r.var_names))
        a.obs["celltype"] = a.obs.bulk_labels.astype(str)
    vc = a.obs.celltype.value_counts(); a = a[a.obs.celltype.isin(vc[vc >= 15].index)].copy()
    a.obs["celltype"] = a.obs.celltype.astype("category")
    sc.pp.filter_genes(a, min_cells=3); sc.pp.normalize_total(a, target_sum=1e4); sc.pp.log1p(a)
    return a

def frozen(C, w, n, conv_frac=0.01):
    cnt = np.zeros(C.shape[1]); ch = []; Cf = C.astype(np.float32); geo = False; W = w.sum()
    for _ in range(n):
        if not geo:
            mult = w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))
            gain = Cf @ mult.astype(np.float32); gain[ch] = -1
            if gain.max() < conv_frac * W: geo = True
        if geo:
            gain = Cf @ (w * 0.5 ** cnt).astype(np.float32); gain[ch] = -1
        g = int(gain.argmax()); ch.append(g); cnt += C[g]
    if n <= 8:
        Cs = sps.csr_matrix(C.T.astype(np.float64)); G, I = C.shape
        A = sps.vstack([sps.hstack([-Cs, sps.eye(I), sps.eye(I)]), sps.hstack([sps.csr_matrix((I, G)), -sps.eye(I), sps.eye(I)]),
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * I))])]).tocsr()
        b = np.concatenate([np.zeros(2 * I), [n]]); c = -np.concatenate([np.zeros(G), w, 0.5 * w])
        m = milp(c, constraints=[LinearConstraint(A, -np.inf, b)], bounds=Bounds(0, 1),
                 integrality=np.concatenate([np.ones(G), np.zeros(2 * I)]), options={"time_limit": 60})
        if m.x is not None: ch = [int(g) for g in np.where(m.x[:G] > 0.5)[0]][:n]
    return ch

rows, sel = [], {}
for name in ("muscle", "pbmc68k"):
    a = load_fresh(name); yall = a.obs.celltype.astype(str).values
    print(name, a.shape, a.obs.celltype.nunique(), "types", flush=True)
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr, te = a[itr].copy(), a[ite].copy()
        sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); keep = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, keep].copy(), te[:, keep].copy()
        X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values; types = sorted(set(y)); genes = list(tr.var_names)
        C, w = coverage_matrix(X, y, types); mk = marker_order(X, y, types)
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0); pairs = list(combinations(range(len(types)), 2))
        D = np.stack([ks_gap(X[y == types[i]], X[y == types[j]], grid) for i, j in pairs], 1); sep = D >= np.minimum(0.7, D.max(0))
        for n in (8, 16):
            edge = [int(g) for g in PairCover(list(range(len(genes))), pairs, sep, k=1).greedy(budget=n).chosen]
            P = {"frozen": frozen(C, w, n), "markers": mk(n), "hybrid": edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]}
            for m, p in P.items():
                g = [genes[i] for i in p]; sel[f"{name}|{f}|{n}|{m}"] = g
                for clf in ("lr", "rf"):
                    rows.append(dict(data=name, fold=f, size=n, method=m, clf=clf, bacc=float(score(tr, te, g, clf))))
        print(name, "fold", f, flush=True)
json.dump(rows, open("/home/claude/hh/fresh.json", "w")); json.dump(sel, open("/home/claude/hh/fresh_sel.json", "w"))
r = pd.DataFrame(rows)
for clf in ("lr", "rf"):
    print(f"\n== {clf}"); print(r[r["clf"] == clf].pivot_table(index=["data", "size"], columns="method", values="bacc").round(3).to_string())
t = r.pivot_table(index=["data", "size", "fold", "clf"], columns="method", values="bacc")
for m in ("markers", "hybrid"):
    d = t.frozen - t[m]; print(f"frozen vs {m}: wins {int((d > 0).sum())}/{len(d)}, mean {d.mean():+.3f}")
