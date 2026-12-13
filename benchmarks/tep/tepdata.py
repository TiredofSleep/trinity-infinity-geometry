import numpy as np
D = '/home/claude/tep/fd/data/'
EXCL = (3, 9, 15)
def load(f):
    X = np.loadtxt(D + f)
    return X.T if X.shape[0] == 52 else X
def tep(include_all=False):
    classes = [c for c in range(22) if include_all or c not in EXCL]
    Xs, ys, gs, Xt, yt = [], [], [], [], []
    for c in classes:
        a = load(f'd{c:02d}.dat'); b = load(f'd{c:02d}_te.dat')
        b = b if c == 0 else b[160:]
        Xs.append(a); ys.append(np.full(len(a), c)); gs.append(np.arange(len(a)) * 4 // len(a))
        Xt.append(b); yt.append(np.full(len(b), c))
    return np.vstack(Xs), np.concatenate(ys), np.concatenate(gs), np.vstack(Xt), np.concatenate(yt)
