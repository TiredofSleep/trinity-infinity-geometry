import sys, json, numpy as np, pandas as pd; sys.path[:0] = ['benchmarks/hsi', 'benchmarks/fields']
from run_hsi import mrmr, sfs_lda, score
from data import sample
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.feature_selection import f_classif, mutual_info_classif
from orthojump import CellCover
d = pd.read_csv('/home/claude/steel/s/steel.csv'); X = d[[f'V{i}' for i in range(1, 28)]].values.astype(float)
oh = d[[f'V{i}' for i in range(28, 34)]].values; y = np.where(oh.sum(1) > 0, oh.argmax(1), 6)
print(np.bincount(y)); out = []
for s, (tr, te) in enumerate(StratifiedShuffleSplit(5, test_size=0.5, random_state=0).split(X, y)):
    rng = np.random.default_rng(s); Xs, ys = sample(X[tr], y[tr], 300, rng); Xt, yt = X[te], y[te]
    F, _ = f_classif(Xs, ys); F = np.nan_to_num(F); mi = mutual_info_classif(Xs, ys, random_state=0)
    orders = {'anova_f': list(np.argsort(-F)[:8]), 'mutual_info': list(np.argsort(-mi)[:8]), 'mrmr': mrmr(Xs, ys, 8, mi), 'sfs_lda': sfs_lda(Xs, ys, 8)}
    cc = CellCover(Xs, ys)
    for n in (3, 4, 6, 8):
        p = {m: o[:n] for m, o in orders.items()}; p['proofpanel'] = list(cc.greedy(n))
        for m, b in p.items():
            for clf in ('rf', 'svm'): out.append(dict(seed=s, k=n, method=m, clf=clf, bacc=score(Xs, ys, Xt, yt, b, clf)))
        for clf in ('rf', 'svm'): out.append(dict(seed=s, k=n, method='random', clf=clf, bacc=float(np.mean([score(Xs, ys, Xt, yt, list(rng.choice(27, n, replace=False)), clf) for _ in range(10)]))))
    print(s, flush=True); json.dump(out, open('benchmarks/steel/results.json', 'w'))
