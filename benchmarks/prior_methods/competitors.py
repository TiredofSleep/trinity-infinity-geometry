import numpy as np, scipy.sparse as sps
from scipy.optimize import linprog
def sepsolve_highs(X, y, n, c=0.4):
    """Faithful HiGHS port of sepsolve.get_markers (LP relaxation, default c=0.4)."""
    X = np.asarray(X, dtype=np.float64); labs = list(dict.fromkeys(y)); d = X.shape[1]
    mu = {l: X[y == l].mean(0) for l in labs}
    var = {l: (((X[y == l] - mu[l]) ** 2).sum(0) / max(1, (y == l).sum() - 1)) for l in labs}
    pairs = [(i, j) for i in range(len(labs)) for j in range(i + 1, len(labs))]; m = len(pairs); s2 = c * c
    A, b = [], []
    for k, (i, j) in enumerate(pairs):
        li, lj = labs[i], labs[j]; diff = (mu[li] - mu[lj]) ** 2
        for s in (var[li], var[lj]):
            row = np.zeros(d + m); row[:d] = diff - 0.5 * s2 * s; row[d + k] = 0.5 * s.sum()
            A.append(-row); b.append(-0.25 * s2 * s.sum())            # >= -> <=
    obj = np.concatenate([np.zeros(d), np.ones(m)])
    Aeq = np.concatenate([np.ones(d), np.zeros(m)])[None]
    r = linprog(obj, A_ub=np.array(A), b_ub=np.array(b), A_eq=Aeq, b_eq=[n],
                bounds=[(0, 1)] * d + [(0, None)] * m, method="highs")
    x = r.x[:d]
    return sorted(range(d), key=lambda i: x[i], reverse=True)[:n]
def scgenefit(X, y, n):
    import scGeneFit.functions as f
    return [int(i) for i in f.get_markers(np.asarray(X, dtype=np.float64), np.asarray(y), n, verbose=False)]
def sepsolve_tuned(X, y, n, start=0.2, end=1.0, step=0.025, seed=0):
    """SepSolve's own optimize_c workflow (70/30 split, macro-F1 of LR), then get_markers on all training data."""
    from sklearn.model_selection import train_test_split
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.3, random_state=seed)
    best, best_c = -1, None
    for c in np.arange(start, end + 1e-9, step):
        mk = sepsolve_highs(Xa, ya, n, c)
        f1 = f1_score(yb, LogisticRegression(max_iter=1200).fit(Xa[:, mk], ya).predict(Xb[:, mk]), average="macro")
        if f1 > best: best, best_c = f1, c
    return sepsolve_highs(X, y, n, best_c), float(best_c)
