import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def stability(X, y, k, B=20):
    cnt, rk = np.zeros(X.shape[1]), [[] for _ in range(X.shape[1])]
    for s in range(B):
        idx, _ = next(StratifiedShuffleSplit(1, train_size=0.8, random_state=s).split(X, y))
        for r, g in enumerate(CellCover(X[idx], y[idx]).greedy(k)): cnt[g] += 1; rk[g].append(r)
    mr = np.array([np.mean(v) if v else 1e9 for v in rk])
    return sorted(range(X.shape[1]), key=lambda g: (-cnt[g], mr[g]))[:k]
def evaluate(name, Xtr, ytr, tests, ks, rows, fold="x"):
    cc = CellCover(Xtr, ytr)
    for k in ks:
        P = {"single": [int(i) for i in cc.select(k, certify=False).chosen], "stability": stability(Xtr, ytr, k)}
        for m, p in P.items():
            for cond, (Xt, yt) in tests.items():
                rows.append(dict(data=name, fold=fold, k=k, cond=cond, method=m, bacc=float(balanced_accuracy_score(yt, lr().fit(Xtr[:, p], ytr).predict(Xt[:, p])))))
    print(name, fold, flush=True)
which = sys.argv[1]; rows = []
if which in ("calo", "robot", "rad"):
    src = {"calo": "/home/claude/calo/calo.py", "robot": "/home/claude/robot/robot.py", "rad": "/home/claude/rad/rad30.py"}[which]
    exec(open(src).read().split("def lr():")[0])
    evaluate(which, Xtr, ytr, {"in": (Xin, yin), "shifted": (Xsh, ysh)}, (4, 8, 16), rows)
else:
    from prep import load, fold
    from fresh_lib import dense
    a = load(which)
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d)
        evaluate(which, dense(tr.X).astype(np.float32), tr.obs.celltype.astype(str).values, {"A2": (dense(te.X).astype(np.float32), te.obs.celltype.astype(str).values)}, (8, 16), rows, fold=d)
json.dump(rows, open(f"/home/claude/stab/stab_{which}.json", "w"))
