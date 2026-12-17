import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from scipy.optimize import linprog
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.feature_selection import mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score, f1_score
from orthojump import CellCover
from competitors import sepsolve_tuned
from bench_keel_lib import mrmr
from prep import load, fold
from fresh_lib import load_fresh, dense, marker_order
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def acc(X, y, Xt, yt, p): return balanced_accuracy_score(yt, lr().fit(X[:, p], y).predict(Xt[:, p]))
def mrmr_from(X, y, n, base):
    rel = mutual_info_classif(X, y, random_state=0); rel = rel / (rel.max() + 1e-12); R = np.abs(np.nan_to_num(np.corrcoef(X.T))); ch = list(base)
    while len(ch) < n:
        s = rel - R[:, ch].mean(1); s[ch] = -np.inf; ch.append(int(s.argmax()))
    return ch
def sepsolve_fixed(X, y, n, base, c):
    X = np.asarray(X, float); labs = list(dict.fromkeys(y)); d = X.shape[1]
    mu = {l: X[y == l].mean(0) for l in labs}; var = {l: ((X[y == l] - mu[l]) ** 2).sum(0) / max(1, (y == l).sum() - 1) for l in labs}
    pairs = [(i, j) for i in range(len(labs)) for j in range(i + 1, len(labs))]; m = len(pairs); A, b = [], []
    for k, (i, j) in enumerate(pairs):
        diff = (mu[labs[i]] - mu[labs[j]]) ** 2
        for s in (var[labs[i]], var[labs[j]]):
            row = np.zeros(d + m); row[:d] = diff - 0.5 * c * c * s; row[d + k] = 0.5 * s.sum(); A.append(-row); b.append(-0.25 * c * c * s.sum())
    bounds = [(1, 1) if g in base else (0, 1) for g in range(d)] + [(0, None)] * m
    r = linprog(np.concatenate([np.zeros(d), np.ones(m)]), A_ub=np.array(A), b_ub=np.array(b), A_eq=np.concatenate([np.ones(d), np.zeros(m)])[None], b_eq=[n], bounds=bounds, method="highs")
    x = r.x[:d].copy(); x[list(base)] = 2; return list(np.argsort(-x)[:n])
def sepsolve_fixed_tuned(X, y, n, base):
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.3, random_state=0); best, bc = -1, 0.4
    for c in np.arange(0.2, 1.0001, 0.05):
        p = sepsolve_fixed(Xa, ya, n, base, c); f = f1_score(yb, lr().fit(Xa[:, p], ya).predict(Xb[:, p]), average="macro")
        if f > best: best, bc = f, c
    return sepsolve_fixed(X, y, n, base, bc)
def truncate(order, cost, B):
    out, s = [], 0.0
    for g in order:
        if s + cost[g] > B: break
        out.append(int(g)); s += cost[g]
    return out
def run(tag, X, y, Xt, yt, rows):
    cc = CellCover(X, y); mk = marker_order(X, y, sorted(set(y)))
    base = list(np.argsort(-X.var(0))[:16])
    rows.append(dict(mode="addon", data=tag[0], fold=tag[1], a=0, method="base", bacc=float(acc(X, y, Xt, yt, base))))
    for a in (4, 8):
        n = 16 + a; P = {"cellcover": cc.greedy(n, fixed=base), "markers": base + [g for g in mk(n + 16) if g not in base][:a],
                         "mrmr": mrmr_from(X, y, n, base), "sepsolve": sepsolve_fixed_tuned(X, y, n, set(base))}
        for m, p in P.items(): rows.append(dict(mode="addon", data=tag[0], fold=tag[1], a=a, method=m, bacc=float(acc(X, y, Xt, yt, p))))
    pct = X.mean(0).argsort().argsort() / (X.shape[1] - 1); cost = 1 + 4 * pct
    keep = np.argsort(X.mean(0))[: int(0.95 * X.shape[1])]; cck = CellCover(X[:, keep], y)
    for B in (8, 16):
        P = {"cellcover_cost": cc.greedy_cost(cost, B), "cellcover_plain": truncate(cc.greedy(40), cost, B), "markers": truncate(mk(60), cost, B),
             "mrmr": truncate(mrmr(X, y, 40), cost, B), "sepsolve": truncate(sepsolve_tuned(X, y, 40)[0], cost, B),
             "cellcover_ceiling": truncate([int(keep[i]) for i in cck.greedy(40)], cost, B)}
        for m, p in P.items(): rows.append(dict(mode="cost", data=tag[0], fold=tag[1], B=B, method=m, ngenes=len(p), spent=float(cost[p].sum()), bacc=float(acc(X, y, Xt, yt, p)) if p else 0.0))
    print(tag, flush=True)
which = sys.argv[1]; rows = []
if which in ("human", "mouse"):
    a = load(which)
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d); run((which, d), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows)
else:
    a = load_fresh(which); yall = a.obs.celltype.astype(str).values
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1)); k = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, k].copy(), te[:, k].copy()
        run((which, str(f)), dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values, rows)
json.dump(rows, open(f"/home/claude/modes/modes_{which}.json", "w"), default=float)
