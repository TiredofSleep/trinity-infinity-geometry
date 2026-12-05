"""Gene panel benchmark on PBMC3k (2,638 cells, 1,838 genes, 8 cell types).
Pair rule: gene g separates types A,B if their "on" rates (expression above the gene mean) differ by >= DELTA.
Compares orthojump panels with marker, high-variance and random panels at equal size."""
import sys, os, warnings, json
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, anndata as ad
from itertools import combinations
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from orthojump import PairCover

DELTA = 0.4
a = ad.read_h5ad(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/stdata/pbmc3k.h5ad")
X = np.asarray(a.X); genes = np.array(a.var_names); y = a.obs["louvain"].astype(str).values
types = sorted(set(y)); T = len(types)
det = X > 0                                                   # "on" = above the gene's population mean (data are z-scored, technical effects regressed out)
frac = np.array([det[y == t].mean(0) for t in types])         # types x genes detection rate
pairs = list(combinations(range(T), 2))
sep = np.array([[abs(frac[i, g] - frac[j, g]) >= DELTA for (i, j) in pairs] for g in range(len(genes))])
pc1 = PairCover(genes, [(types[i], types[j]) for i, j in pairs], sep, k=1)
print(f"{len(y)} cells, {len(genes)} genes, {T} types, {len(pairs)} pairs; "
      f"pairs no gene can split at delta={DELTA}: {int((sep.sum(0)==0).sum())}")
print("separators available per pair (min / median):", int(sep.sum(0).min()), int(np.median(sep.sum(0))))
hardest = int(np.argmin(sep.sum(0))); print("hardest pair:", pc1.pairs[hardest], "with", int(sep.sum(0)[hardest]), "separating genes")

# exact minima and certificates
for k in (1, 2, 3):
    e = PairCover(genes, pc1.pairs, sep, k=k).exact()
    print(f"k={k}: minimum panel = {len(e.chosen)} genes (LP bound {e.lower_bound:.2f}) -> {', '.join(e.chosen)}")

def cv_acc(idx, binarize=True):
    Z = det[:, idx].astype(float) if binarize else X[:, idx]
    clf = LogisticRegression(max_iter=2000)
    return cross_val_score(clf, Z, y, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="balanced_accuracy").mean()
def weakest(idx): return int(sep[idx].sum(0).min())
def redundancy(idx):
    C = np.corrcoef(det[:, idx].T.astype(float)); n = len(idx)
    return float(np.nanmean(np.abs(C[~np.eye(n, dtype=bool)]))) if n > 1 else 0.0

# baselines
var_rank = np.argsort(-X.var(0))
tstat = np.array([(X[y == t].mean(0) - X[y != t].mean(0)) / (X.std(0) + 1e-9) for t in types])
order_by_type = [list(np.argsort(-tstat[i])) for i in range(T)]
def markers(n):
    out, ptr = [], [0]*T
    while len(out) < n:
        for i in range(T):
            while order_by_type[i][ptr[i]] in out: ptr[i] += 1
            out.append(order_by_type[i][ptr[i]]); ptr[i] += 1
            if len(out) == n: break
    return out
rng = np.random.default_rng(0)
rows = []
print(f"\n{'size':>4} {'method':<10} {'bal.acc(bin)':>12} {'bal.acc(cont)':>13} {'weakest pair':>12} {'redundancy':>10}")
for n in (4, 6, 8, 12, 16, 24):
    panels = {
        "orthojump": [genes.tolist().index(g) for g in pc1.best_with_budget(n).chosen],
        "markers": markers(n),
        "high-var": list(var_rank[:n]),
    }
    for name, idx in panels.items():
        r = dict(size=n, method=name, acc_bin=cv_acc(idx), acc_cont=cv_acc(idx, False), weakest=weakest(idx), red=redundancy(idx))
        rows.append(r)
        print(f"{n:>4} {name:<10} {r['acc_bin']:>12.3f} {r['acc_cont']:>13.3f} {r['weakest']:>12} {r['red']:>10.3f}")
    rr = [list(rng.choice(len(genes), n, replace=False)) for _ in range(10)]
    r = dict(size=n, method="random", acc_bin=np.mean([cv_acc(i) for i in rr]), acc_cont=np.mean([cv_acc(i, False) for i in rr]),
             weakest=float(np.mean([weakest(i) for i in rr])), red=float(np.mean([redundancy(i) for i in rr])))
    rows.append(r)
    print(f"{n:>4} {'random':<10} {r['acc_bin']:>12.3f} {r['acc_cont']:>13.3f} {r['weakest']:>12.1f} {r['red']:>10.3f}")
json.dump(rows, open(os.path.join(os.path.dirname(__file__), "pbmc_results.json"), "w"), indent=1, default=float)
