import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from itertools import combinations
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def acc(X, y, Xt, yt, p): return balanced_accuracy_score(yt, lr().fit(X[:, p], y).predict(Xt[:, p]))
SUBSETS = [s for r in (2, 3, 4) for s in combinations(range(4), r)]
def f1_panel(X, y, k, on, groups):
    cc = CellCover(X, y, delta=0.8 if 0 in on else 0.7, n_cuts=16 if 3 in on else 32)
    return cc.greedy(k, conv_frac=0.05 if 2 in on else 0.01, second=0.75 if 1 in on else 0.5)
def f2_panel(X, y, k, on, groups):
    cc = CellCover(X, y, groups=groups if 0 in on else None)
    if 1 not in on and k <= 8 and 2 not in on and 3 not in on:
        return [int(i) for i in cc.select(k, certify=False).chosen]
    return cc.greedy(k, conv_frac=0.0 if 2 in on else 0.01, second=0.0 if 3 in on else 0.5)
def f3_panel(X, y, k, on, groups, blocks):
    idx = np.concatenate([blocks[g] for g in on]); sub = CellCover(X[:, idx], y).greedy(min(k, len(idx)))
    return [int(idx[i]) for i in sub]
def converge(panels, X, y, k):
    cnt = np.zeros(X.shape[1]); rk = [[] for _ in range(X.shape[1])]
    for p in panels:
        for r, g in enumerate(p): cnt[g] += 1; rk[g].append(r)
    mr = np.array([np.mean(v) if v else 1e9 for v in rk]); freq = cnt / len(panels)
    fr = sorted(range(X.shape[1]), key=lambda g: (-cnt[g], mr[g]))[:k]
    wt = CellCover(X, y).greedy(k, prior=0.25 + freq)
    return fr, wt
def tune_delta(X, y, k, groups):
    def splits():
        if groups is not None and len(set(groups)) >= 2:
            for g in sorted(set(groups)): yield groups != g, groups == g
        else:
            a, b = next(StratifiedKFold(2, shuffle=True, random_state=0).split(X, y)); m = np.zeros(len(y), bool); m[a] = True; yield m, ~m; yield ~m, m
    sc = {d: [] for d in (0.5, 0.6, 0.7, 0.8, 0.9)}
    for tr, va in splits():
        if len(set(y[va])) < 2: continue
        for d in sc: sc[d].append(acc(X[tr], y[tr], X[va], y[va], CellCover(X[tr], y[tr], delta=d).greedy(k)))
    d = max(sc, key=lambda d: (np.mean(sc[d]), -abs(d - 0.7))); return [int(i) for i in CellCover(X, y, delta=d).select(k, certify=False).chosen], d
def evaluate(name, X, y, tests, ks, rows, fold, groups, blocks):
    for k in ks:
        P = {"frozen": [int(i) for i in CellCover(X, y).select(k, certify=False).chosen]}
        for fam, fn in (("F1", lambda on: f1_panel(X, y, k, on, groups)), ("F2", lambda on: f2_panel(X, y, k, on, groups)), ("F3", lambda on: f3_panel(X, y, k, on, groups, blocks))):
            panels = [fn(on) for on in SUBSETS]; fr, wt = converge(panels, X, y, k); P[f"{fam}_freq"], P[f"{fam}_weighted"] = fr, wt
        P["T_delta"], dsel = tune_delta(X, y, k, groups)
        for m, p in P.items():
            for cond, (Xt, yt) in tests.items(): rows.append(dict(data=name, fold=fold, k=k, cond=cond, method=m, bacc=float(acc(X, y, Xt, yt, p)), delta=dsel if m == "T_delta" else None))
    print(name, fold, flush=True)
which = sys.argv[1]; rows = []
if which in ("calo", "robot", "rad"):
    src = {"calo": "/home/claude/calo/calo.py", "robot": "/home/claude/robot/robot.py", "rad": "/home/claude/rad/rad30.py"}[which]
    exec(open(src).read().split("def lr():")[0])
    blocks = np.array_split(np.arange(Xtr.shape[1]), 4)
    evaluate(which, Xtr, ytr, {"in": (Xin, yin), "shifted": (Xsh, ysh)}, (4, 8, 16), rows, "x", np.random.default_rng(0).integers(0, 2, len(ytr)), blocks)
else:
    from prep import load, fold
    from fresh_lib import dense
    a = load(which)
    for dn in sorted(a.obs.donor.unique()):
        tr, te = fold(a, dn); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        g = tr.obs.donor.astype(str).values
        if len(set(g)) < 2: g = np.random.default_rng(0).integers(0, 2, len(y))
        blocks = np.array_split(np.argsort(X.mean(0)), 4)
        evaluate(which, X, y, {"A2": (dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values)}, (8, 16), rows, dn, g, blocks)
json.dump(rows, open(f"/home/claude/combo/combo_{which}.json", "w"), default=float)
