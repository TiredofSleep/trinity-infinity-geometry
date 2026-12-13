"""H52: deep-split auditor (Addendum 43)."""
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path[:0] = ["benchmarks/fields", "benchmarks/hsi", "benchmarks/tep", "/home/claude/hh"]
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import balanced_accuracy_score as BA

def gini(y, cls):
    if len(y) == 0: return 0.0
    p = np.array([(y == c).mean() for c in cls]); return 1 - (p ** 2).sum()
def gain(y, left, cls):
    n = len(y)
    if n == 0 or left.all() or (~left).all(): return 0.0
    return gini(y, cls) - left.mean() * gini(y[left], cls) - (~left).mean() * gini(y[~left], cls)
def scores(tree, X, y, g):
    t = tree.tree_; cls = np.unique(y); paths = tree.decision_path(X).tocsc(); s = np.ones(t.node_count)
    for node in range(t.node_count):
        if t.children_left[node] == -1: continue
        idx = paths[:, node].nonzero()[0]; left = X[idx, t.feature[node]] <= t.threshold[node]
        G = gain(y[idx], left, cls)
        if G <= 0: s[node] = 0; continue
        r = []
        for gg in np.unique(g[idx]):
            m = g[idx] == gg
            if m.sum() >= 5: r.append(np.clip(gain(y[idx][m], left[m], cls) / G, 0, 1))
        s[node] = min(r) if len(r) >= 2 else 1.0
    return s
def predict(tree, X, s, tau):
    t = tree.tree_; out = np.empty(len(X), dtype=tree.classes_.dtype)
    for i, x in enumerate(X):
        n = 0
        while t.children_left[n] != -1 and s[n] >= tau:
            n = t.children_left[n] if x[t.feature[n]] <= t.threshold[n] else t.children_right[n]
        out[i] = tree.classes_[np.argmax(t.value[n][0])]
    return out
def cv(fn, X, y, opts):
    sk = StratifiedKFold(3, shuffle=True, random_state=0); best, bs = None, -1
    for o in opts:
        v = np.mean([BA(y[te], fn(X[tr], y[tr], tr, X[te], o)) for tr, te in sk.split(X, y)])
        if v > bs: best, bs = o, v
    return best
def run(Xs, ys, gs, Xt, yt):
    res = {}
    full = DecisionTreeClassifier(random_state=0).fit(Xs, ys); res["unpruned"] = BA(yt, full.predict(Xt))
    def aud(Xa, ya, ia, Xb, tau):
        tr = DecisionTreeClassifier(random_state=0).fit(Xa, ya); return predict(tr, Xb, scores(tr, Xa, ya, gs[ia]), tau)
    tau = cv(aud, Xs, ys, [0, 0.1, 0.25, 0.5]); res["auditor"] = BA(yt, predict(full, Xt, scores(full, Xs, ys, gs), tau)); res["tau"] = tau
    alphas = np.unique(np.quantile(full.cost_complexity_pruning_path(Xs, ys).ccp_alphas, np.linspace(0, 0.95, 10)))
    a = cv(lambda Xa, ya, ia, Xb, al: DecisionTreeClassifier(random_state=0, ccp_alpha=al).fit(Xa, ya).predict(Xb), Xs, ys, alphas)
    res["ccp"] = BA(yt, DecisionTreeClassifier(random_state=0, ccp_alpha=a).fit(Xs, ys).predict(Xt))
    l = cv(lambda Xa, ya, ia, Xb, m: DecisionTreeClassifier(random_state=0, min_samples_leaf=m).fit(Xa, ya).predict(Xb), Xs, ys, [1, 5, 20])
    res["min_leaf"] = BA(yt, DecisionTreeClassifier(random_state=0, min_samples_leaf=l).fit(Xs, ys).predict(Xt))
    return res
def samp(X, y, g, cap, rng):
    keep = np.concatenate([(lambda i: i if len(i) <= cap else rng.choice(i, cap, replace=False))(np.where(y == c)[0]) for c in np.unique(y)]); return X[keep], y[keep], g[keep]
out = []
def rec(ds, k, Xs, ys, gs, Xt, yt):
    r = run(Xs, ys, gs, Xt, yt); out.append(dict(ds=ds, run=str(k), **r)); print(ds, k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()}, flush=True)
    json.dump(out, open("benchmarks/auditor/results.json", "w"))
from run_stable import gas_g, har_g
from data import GAS_SPLITS, sample
for k in range(3):
    Xs, ys, gs, Xt, yt = gas_g(*GAS_SPLITS[k]); Xs, ys, gs = samp(Xs, ys, gs, 300, np.random.default_rng(10 + k)); rec("gas", k, Xs, ys, gs, Xt, yt)
for k in range(3):
    Xs, ys, gs, Xt, yt = har_g(k); Xs, ys, gs = samp(Xs, ys, gs, 300, np.random.default_rng(10 + k)); rec("har", k, Xs, ys, gs, Xt, yt)
from tepdata import tep
X0, y0, g0, Xt0, yt0 = tep()
for s in range(3):
    rng = np.random.default_rng(s); Xs, ys, gs = samp(X0, y0, g0, 300, rng); Xt, yt = sample(Xt0, yt0, 500, rng); rec("tep", s, Xs, ys, gs, Xt, yt)
from prep import load, fold
from panels_lib import dense
a = load("human")
for d in ("human1", "human2", "human3", "human4"):
    tr, te = fold(a, d); X = dense(tr.X).astype(np.float32); Xt = dense(te.X).astype(np.float32)
    y = tr.obs.celltype.astype(str).values; yt = te.obs.celltype.astype(str).values; g = tr.obs.donor.astype(str).values
    keep = np.isin(yt, np.unique(y)); rec("pancreas", d, X, y, g, Xt[keep], yt[keep])
import run_hsi as H
cube, gt = H.load("indian_pines"); R, C = np.indices(gt.shape); blk = (R * 3 // gt.shape[0]) * 3 + (C * 3 // gt.shape[1])
for offset in range(3):
    black, white = H.masks(gt, offset)
    for swap in range(2):
        sel_m, te_m = (black, white) if swap == 0 else (white, black); rng = np.random.default_rng(100 * offset + swap)
        ys, yt = gt[sel_m], gt[te_m]; Xs, Xt = cube[sel_m], cube[te_m]; gs = blk[sel_m]
        ok = [c for c in np.unique(gt) if c != 0 and (ys == c).sum() >= 20 and (yt == c).sum() >= 20]
        m = np.isin(ys, ok); Xs, ys, gs = samp(Xs[m], ys[m], gs[m], 300, rng); m = np.isin(yt, ok); Xt, yt = H.sample(Xt[m], yt[m], 500, rng)
        rec("indian_pines", f"{offset}{swap}", Xs, ys, gs, Xt, yt)
