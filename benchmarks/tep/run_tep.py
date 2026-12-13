import sys, json, numpy as np; sys.path[:0] = ['benchmarks/tep', 'benchmarks/hsi', 'benchmarks/fields']
from tepdata import tep
from run_hsi import mrmr, sfs_lda, score
from data import sharp_share, sample
from survival import gaps
from sklearn.feature_selection import f_classif, mutual_info_classif
from orthojump import CellCover
out = []
for allc in (False, True):
    X0, y0, g0, Xt0, yt0 = tep(allc)
    for seed in range(3):
        rng = np.random.default_rng(seed); Xs, ys = sample(X0, y0, 300, rng); Xt, yt = sample(Xt0, yt0, 500, rng)
        F, _ = f_classif(Xs, ys); F = np.nan_to_num(F); mi = mutual_info_classif(Xs, ys, random_state=0)
        orders = {'anova_f': list(np.argsort(-F)[:12]), 'mutual_info': list(np.argsort(-mi)[:12]), 'mrmr': mrmr(Xs, ys, 12, mi)}
        if not allc: orders['sfs_lda'] = sfs_lda(Xs, ys, 12)
        cc = CellCover(Xs, ys)
        for n in (4, 6, 8, 12):
            p = {m: o[:n] for m, o in orders.items()}; p['proofpanel'] = list(cc.greedy(n))
            for m, b in p.items():
                for clf in ('rf', 'svm'): out.append(dict(all=allc, seed=seed, k=n, method=m, clf=clf, bacc=score(Xs, ys, Xt, yt, b, clf)))
            for clf in ('rf', 'svm'):
                out.append(dict(all=allc, seed=seed, k=n, method='random', clf=clf, bacc=float(np.mean([score(Xs, ys, Xt, yt, list(rng.choice(52, n, replace=False)), clf) for _ in range(10)]))))
        if not allc and seed == 0:
            S, best = sharp_share(Xs, ys); g = gaps(Xs, ys, Xt, yt, list(cc.greedy(8)))
            out.append(dict(diag=True, S=S, survival_mean=float(np.mean([r['test'] for r in g])), survival_ge07=float(np.mean([r['test'] >= 0.7 for r in g])), train_mean=float(np.mean([r['train'] for r in g]))))
        print(allc, seed, flush=True); json.dump(out, open('benchmarks/tep/results.json', 'w'))
