import sys, json, time, numpy as np; sys.path.insert(0, 'benchmarks/fields'); sys.path.insert(0, 'benchmarks/hsi')
from data import *
from run_hsi import mrmr, sfs_lda, score
from sklearn.feature_selection import f_classif, mutual_info_classif
from orthojump import CellCover
out = []
runs = [('gas', k, lambda k=k: gas_split(*GAS_SPLITS[k])) for k in range(3)] + [('har', k, lambda k=k: har_split(k)) for k in range(3)]
for ds, k, f in runs:
    t0 = time.time(); rng = np.random.default_rng(10 + k)
    Xs, ys, Xt, yt = f(); Xs, ys = sample(Xs, ys, 300, rng); P = Xs.shape[1]
    F, _ = f_classif(Xs, ys); F = np.nan_to_num(F); mi = mutual_info_classif(Xs, ys, random_state=0)
    orders = {'anova_f': list(np.argsort(-F)[:16]), 'mutual_info': list(np.argsort(-mi)[:16]), 'mrmr': mrmr(Xs, ys, 16, mi), 'sfs_lda': sfs_lda(Xs, ys, 16)}
    cc = CellCover(Xs, ys)
    for n in (4, 8, 16):
        p = {m: o[:n] for m, o in orders.items()}; p['proofpanel'] = list(cc.greedy(n))
        for m, b in p.items():
            for clf in ('svm', 'rf'):
                out.append(dict(ds=ds, run=k, k=n, method=m, clf=clf, bacc=score(Xs, ys, Xt, yt, b, clf), feats=[int(x) for x in b]))
        rs = [score(Xs, ys, Xt, yt, list(rng.choice(P, n, replace=False)), 'svm') for _ in range(10)]
        out.append(dict(ds=ds, run=k, k=n, method='random', clf='svm', bacc=float(np.mean(rs))))
    out.append(dict(ds=ds, run=k, k=P, method='all', clf='svm', bacc=score(Xs, ys, Xt, yt, list(range(P)), 'svm')))
    print(ds, k, f'{time.time()-t0:.0f}s', flush=True); json.dump(out, open('benchmarks/fields/results.json', 'w'))
