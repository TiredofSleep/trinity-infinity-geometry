import numpy as np, pandas as pd
G = '/home/claude/fields/'
def gas_batch(b):
    X, y = [], []
    for l in open(f'{G}gas/Dataset/batch{b}.dat'):
        p = l.split()
        if not p: continue
        y.append(int(p[0].split(';')[0])); v = np.zeros(128)
        for t in p[1:]:
            i, x = t.split(':'); v[int(i) - 1] = float(x)
        X.append(v)
    return np.array(X), np.array(y)
def gas_split(train, test):
    Xs, ys = zip(*[gas_batch(b) for b in train]); Xt, yt = zip(*[gas_batch(b) for b in test])
    Xs, ys, Xt, yt = np.vstack(Xs), np.concatenate(ys), np.vstack(Xt), np.concatenate(yt)
    ok = [c for c in np.unique(ys) if (ys == c).sum() >= 20 and (yt == c).sum() >= 20]
    return Xs[np.isin(ys, ok)], ys[np.isin(ys, ok)], Xt[np.isin(yt, ok)], yt[np.isin(yt, ok)]
GAS_SPLITS = [((1, 2, 3), (4, 5, 6)), ((1, 2, 3, 4, 5), (6, 7, 8, 9, 10)), ((1, 2, 3, 4, 5, 6, 7), (8, 9, 10))]
def har_all():
    d = pd.concat([pd.read_csv(f'{G}har/dataset/train.csv'), pd.read_csv(f'{G}har/dataset/test.csv')])
    return d.drop(columns=['subject', 'Activity']).values.astype(float), d.Activity.values, d.subject.values
def har_split(k):
    X, y, s = har_all(); subj = np.array(sorted(set(s))); held = subj[k::3]
    m = np.isin(s, held); return X[~m], y[~m], X[m], y[m]
def sample(X, y, cap, rng):
    keep = np.concatenate([(lambda i: i if len(i) <= cap else rng.choice(i, cap, replace=False))(np.where(y == c)[0]) for c in np.unique(y)])
    return X[keep], y[keep]
def sharp_share(X, y, delta=0.7):
    """share of class pairs whose best single feature has two-sample KS D >= delta"""
    cls = np.unique(y); best = []
    S = np.sort(X, 0)
    for i in range(len(cls)):
        for j in range(i + 1, len(cls)):
            A, B = np.sort(X[y == cls[i]], 0), np.sort(X[y == cls[j]], 0)
            grid = np.quantile(np.vstack([A, B]), np.linspace(0, 1, 65), axis=0)
            Fa = np.stack([(A <= g).mean(0) for g in grid]); Fb = np.stack([(B <= g).mean(0) for g in grid])
            best.append(np.abs(Fa - Fb).max(0).max())
    best = np.array(best); return float((best >= delta).mean()), best
