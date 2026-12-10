"""H45: hyperspectral band selection on held-out spatial blocks. See Addendum 36."""
import json, sys, time
import numpy as np, scipy.io as sio
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import cross_val_score, StratifiedKFold
from orthojump import CellCover

D = '/home/claude/hsi_data/'
SETS = {'indian_pines': ('Indian_pines_corrected.mat', 'indian_pines_corrected', 'Indian_pines_gt.mat', 'indian_pines_gt'),
        'salinas': ('Salinas_corrected.mat', 'salinas_corrected', 'Salinas_gt.mat', 'salinas_gt'),
        'pavia_u': ('PaviaU.mat', 'paviaU', 'PaviaU_gt.mat', 'paviaU_gt')}
BUDGETS = [4, 6, 8, 12]
KMAX = max(BUDGETS)


def load(name):
    f, k, g, gk = SETS[name]
    cube = sio.loadmat(D + f)[k].astype(np.float64)
    gt = sio.loadmat(D + g)[gk]
    return cube, gt


def masks(gt, offset):
    H, W = gt.shape
    bh, bw = H / 6, W / 6
    r = ((np.arange(H) + offset * bh / 3) // bh).astype(int)
    c = ((np.arange(W) + offset * bw / 3) // bw).astype(int)
    black = ((r[:, None] + c[None, :]) % 2 == 0)
    return black, ~black


def sample(X, y, cap, rng):
    keep = []
    for c in np.unique(y):
        i = np.where(y == c)[0]
        keep.append(i if len(i) <= cap else rng.choice(i, cap, replace=False))
    keep = np.concatenate(keep)
    return X[keep], y[keep]


def mrmr(X, y, k, mi):
    C = np.abs(np.corrcoef(X.T))
    sel = [int(np.argmax(mi))]
    while len(sel) < k:
        score = mi - C[:, sel].mean(1)
        score[sel] = -np.inf
        sel.append(int(np.argmax(score)))
    return sel


def sfs_lda(X, y, k):
    sel, rest = [], list(range(X.shape[1]))
    cv = StratifiedKFold(3, shuffle=True, random_state=0)
    for _ in range(k):
        best, bs = None, -1
        for j in rest:
            s = cross_val_score(LinearDiscriminantAnalysis(), X[:, sel + [j]], y, cv=cv, scoring='balanced_accuracy').mean()
            if s > bs:
                best, bs = j, s
        sel.append(best); rest.remove(best)
    return sel


def score(Xtr, ytr, Xte, yte, bands, clf):
    if clf == 'svm':
        m = make_pipeline(StandardScaler(), SVC(C=100, gamma='scale'))
    else:
        m = RandomForestClassifier(200, n_jobs=2, random_state=0)
    m.fit(Xtr[:, bands], ytr)
    return balanced_accuracy_score(yte, m.predict(Xte[:, bands]))


def run(name, out):
    cube, gt = load(name)
    H, W, B = cube.shape
    for offset in range(3):
        black, white = masks(gt, offset)
        for swap in range(2):
            sel_m, te_m = (black, white) if swap == 0 else (white, black)
            rng = np.random.default_rng(100 * offset + swap)
            ys, yt = gt[sel_m], gt[te_m]
            Xs, Xt = cube[sel_m], cube[te_m]
            ok = [c for c in np.unique(gt) if c != 0 and (ys == c).sum() >= 20 and (yt == c).sum() >= 20]
            Xs, ys = Xs[np.isin(ys, ok)], ys[np.isin(ys, ok)]
            Xt, yt = Xt[np.isin(yt, ok)], yt[np.isin(yt, ok)]
            Xs, ys = sample(Xs, ys, 300, rng)
            Xt, yt = sample(Xt, yt, 2000, rng)
            t0 = time.time()
            F, _ = f_classif(Xs, ys)
            mi = mutual_info_classif(Xs, ys, random_state=0)
            orders = {'anova_f': list(np.argsort(-F)[:KMAX]), 'mutual_info': list(np.argsort(-mi)[:KMAX]),
                      'mrmr': mrmr(Xs, ys, KMAX, mi), 'sfs_lda': sfs_lda(Xs, ys, KMAX)}
            cc = CellCover(Xs, ys)
            panels = {}
            for k in BUDGETS:
                p = {m: o[:k] for m, o in orders.items()}
                p['cellcover'] = list(cc.greedy(k))
                p['uniform'] = list(np.linspace(0, B - 1, k).round().astype(int))
                panels[k] = p
            for k in BUDGETS:
                for m, bands in panels[k].items():
                    for clf in ('svm', 'rf'):
                        out.append(dict(ds=name, offset=offset, swap=swap, k=k, method=m, clf=clf, classes=len(ok),
                                        bacc=score(Xs, ys, Xt, yt, bands, clf), bands=[int(b) for b in bands]))
                rs = [score(Xs, ys, Xt, yt, list(rng.choice(B, k, replace=False)), 'svm') for _ in range(10)]
                out.append(dict(ds=name, offset=offset, swap=swap, k=k, method='random', clf='svm', classes=len(ok), bacc=float(np.mean(rs))))
                if k == BUDGETS[0]:
                    out.append(dict(ds=name, offset=offset, swap=swap, k=B, method='all_bands', clf='svm', classes=len(ok),
                                    bacc=score(Xs, ys, Xt, yt, list(range(B)), 'svm')))
            print(name, offset, swap, f'{time.time()-t0:.0f}s', flush=True)
            json.dump(out, open('benchmarks/hsi/results.json', 'w'))


if __name__ == '__main__':
    out = []
    for n in sys.argv[1:] or SETS:
        run(n, out)
