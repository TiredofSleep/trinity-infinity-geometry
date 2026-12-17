"""Is the recursive knife tree fractal? Split nodes recursively (re-centred PCA per node, k-means 2, keep the split
only if both halves >= 30 and some gene has a real cut >= 0.7). Record per depth: nodes, mean size, mean best gap,
size ratio child/parent. Null: each gene shuffled independently (marginals kept, joint structure destroyed)."""
import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/ext2", "/home/claude/prior", "/home/claude/hh"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from plastic3_lib import maxgap
def grow(X, idx, depth, rec, maxd=10):
    if len(idx) < 60 or depth >= maxd: return
    Z = PCA(min(20, len(idx) - 1, X.shape[1]), random_state=0).fit_transform(X[idx])
    k = KMeans(2, n_init=5, random_state=0).fit_predict(Z); a, b = idx[k == 0], idx[k == 1]
    if min(len(a), len(b)) < 30: return
    g = maxgap(X, a, b)
    if g < 0.7: return
    rec.append(dict(depth=depth, size=len(idx), gap=float(g), ratio=float(max(len(a), len(b)) / len(idx))))
    grow(X, a, depth + 1, rec, maxd); grow(X, b, depth + 1, rec, maxd)
from prep import load
from fresh_lib import load_fresh, dense
out = {}
for which in ("pbmc68k", "human"):
    a = load_fresh(which) if which == "pbmc68k" else load(which)
    sc.pp.highly_variable_genes(a, n_top_genes=min(1000, a.n_vars - 1)); X = dense(a[:, a.var.highly_variable].X).astype(np.float32)
    rng = np.random.default_rng(0); Xn = np.column_stack([rng.permutation(X[:, j]) for j in range(X.shape[1])])
    for tag, M in (("real", X), ("null", Xn)):
        rec = []; grow(M, np.arange(len(M)), 0, rec); out[f"{which}|{tag}"] = rec
        d = {}
        for r in rec: d.setdefault(r["depth"], []).append(r)
        print(which, tag, "splits", len(rec), "max depth", max(d) if d else -1)
        for k in sorted(d): print(f"   depth {k}: nodes {len(d[k]):3d}  mean size {np.mean([r['size'] for r in d[k]]):7.0f}  mean gap {np.mean([r['gap'] for r in d[k]]):.3f}  bigger-child share {np.mean([r['ratio'] for r in d[k]]):.2f}")
json.dump(out, open("fractal.json", "w"))
