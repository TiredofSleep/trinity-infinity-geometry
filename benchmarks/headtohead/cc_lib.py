import numpy as np
GRID_Q = np.linspace(0.02, 0.98, 32)
def coverage_matrix(X, y, types, delta=0.7):
    grid = np.quantile(X, GRID_Q, axis=0); idx = [np.where(y == t)[0] for t in types]; G = X.shape[1]
    pa = [(X[ix][:, None, :] > grid[None]).mean(0) for ix in idx]
    cols, wts = [], []
    for A in range(len(types)):
        xa = X[idx[A]]
        for B in range(len(types)):
            if A == B: continue
            diff = pa[A] - pa[B]; k = np.abs(diff).argmax(0)
            up = diff[k, np.arange(G)] > 0; cut = grid[k, np.arange(G)]
            D = np.abs(diff).max(0); ok = D >= min(delta, D.max())
            cols.append(np.where(up[None], xa > cut[None], xa <= cut[None]) & ok[None])
            wts.append(np.full(len(idx[A]), 1.0 / len(idx[A])))
    return np.concatenate(cols, 0).T, np.concatenate(wts)   # genes x items, item weights
def value(cnt, w, second=0.5):
    return float((w * ((cnt >= 1) + second * (cnt >= 2))).sum())
def greedy(C, w, n, second=0.5):
    """Greedy with the online bound: OPT <= f(S_t) + sum of top-n marginal gains at S_t (any t)."""
    cnt = np.zeros(C.shape[1]); chosen = []; best_ub = np.inf
    Cf = C.astype(np.float32)
    for t in range(n + 1):
        mult = w * np.where(cnt == 0, 1.0, np.where(cnt == 1, second, 0.0))
        gain = Cf @ mult.astype(np.float32); gain[chosen] = 0
        f = value(cnt, w, second)
        best_ub = min(best_ub, f + np.sort(gain)[-n:].sum())
        if t == n: break
        g = int(gain.argmax()); chosen.append(g); cnt += C[g]
    return chosen, value(cnt, w, second), best_ub
