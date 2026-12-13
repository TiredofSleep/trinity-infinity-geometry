import sys, json, numpy as np; sys.path.insert(0, 'benchmarks/fields'); sys.path.insert(0, 'benchmarks/hsi')
from data import *
from run_hsi import score
from survival import gaps
from orthojump import CellCover
def gas_g(train, test):
    P = [gas_batch(b) + (np.full(len(gas_batch(b)[1]), b),) for b in train]
    Xs = np.vstack([p[0] for p in P]); ys = np.concatenate([p[1] for p in P]); gs = np.concatenate([p[2] for p in P])
    _, _, Xt, yt = gas_split(train, test); ok = np.isin(ys, np.unique(yt)); return Xs[ok], ys[ok], gs[ok], Xt, yt
def har_g(k):
    X, y, s = har_all(); subj = np.array(sorted(set(s))); m = np.isin(s, subj[k::3]); return X[~m], y[~m], s[~m], X[m], y[m]
def samp(X, y, g, cap, rng):
    keep = np.concatenate([(lambda i: i if len(i) <= cap else rng.choice(i, cap, replace=False))(np.where(y == c)[0]) for c in np.unique(y)])
    return X[keep], y[keep], g[keep]
out = []
for ds, k, f in [('gas', k, lambda k=k: gas_g(*GAS_SPLITS[k])) for k in range(3)] + [('har', k, lambda k=k: har_g(k)) for k in range(3)]:
    Xs, ys, gs, Xt, yt = f(); Xs, ys, gs = samp(Xs, ys, gs, 300, np.random.default_rng(10 + k))
    arms = {'frozen': CellCover(Xs, ys), 'stable': CellCover(Xs, ys, groups=gs, min_group_cells=5)}
    for n in (4, 8, 16):
        for a, cc in arms.items():
            p = list(cc.greedy(n)); row = dict(ds=ds, run=k, k=n, arm=a, feats=[int(x) for x in p], svm=score(Xs, ys, Xt, yt, p, 'svm'), rf=score(Xs, ys, Xt, yt, p, 'rf'))
            if n == 8: g = gaps(Xs, ys, Xt, yt, p); row['heldout_gap'] = float(np.mean([r['test'] for r in g])); row['train_gap'] = float(np.mean([r['train'] for r in g]))
            out.append(row)
    print(ds, k, [(r['arm'], r['k'], round(r['svm'], 3)) for r in out if r['ds'] == ds and r['run'] == k], flush=True)
    json.dump(out, open('benchmarks/fields/stable.json', 'w'))
