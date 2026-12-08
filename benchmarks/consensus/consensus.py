import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from bench_keel_lib import mrmr
from competitors import sepsolve_tuned
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
def consensus(sets, k):
    sc = {}
    for s in sets:
        for r, g in enumerate(s): sc.setdefault(int(g), []).append(r)
    return sorted(sc, key=lambda g: -(len(sc[g]) * 1000 - np.mean(sc[g])))[:k]
def evaluate(name, Xtr, ytr, tests, ks, rows, fold="x"):
    cc = CellCover(Xtr, ytr)
    for k in ks:
        P = {"cellcover": [int(i) for i in cc.select(k, certify=False).chosen], "sepsolve": [int(i) for i in sepsolve_tuned(Xtr, ytr, k)[0]], "mrmr": [int(i) for i in mrmr(Xtr, ytr, k)]}
        P["consensus"] = consensus(list(P.values()), k)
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
json.dump(rows, open(f"/home/claude/consensus/cons_{which}.json", "w"))
