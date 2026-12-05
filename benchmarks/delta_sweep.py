import sys, os, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, anndata as ad
from itertools import combinations
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from orthojump import PairCover
a = ad.read_h5ad("/home/claude/stdata/pbmc3k.h5ad"); X = np.asarray(a.X); genes = np.array(a.var_names)
y = a.obs["louvain"].astype(str).values; types = sorted(set(y)); det = X > 0
frac = np.array([det[y == t].mean(0) for t in types]); pairs = list(combinations(range(len(types)), 2))
D = np.array([[abs(frac[i, g] - frac[j, g]) for (i, j) in pairs] for g in range(len(genes))])
cv = StratifiedKFold(5, shuffle=True, random_state=0)
acc = lambda idx: cross_val_score(LogisticRegression(max_iter=2000), X[:, idx], y, cv=cv, scoring="balanced_accuracy").mean()
print("delta  size  bal.acc(cont)  weakest")
for delta in (0.4, 0.5, 0.6, 0.7):
    sep = D >= delta
    if (sep.sum(0) == 0).any(): print(f"{delta:.1f}  some pair unsplittable at this delta ({int((sep.sum(0)==0).sum())} pairs) -> floor applied"); sep = D >= np.minimum(delta, D.max(0))
    pc = PairCover(genes, pairs, sep, k=1)
    for n in (8, 12, 16):
        idx = [genes.tolist().index(g) for g in pc.best_with_budget(n).chosen]
        print(f"{delta:.1f}  {n:>4}  {acc(idx):>13.3f}  {int(sep[idx].sum(0).min()):>7}")
