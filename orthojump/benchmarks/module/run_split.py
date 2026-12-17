import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path[:0] = ["/home/claude/handoff_master/orthojump", "/home/claude/handoff_master/orthojump/benchmarks/hsi", "/home/claude/hh"]
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score as BA
from orthojump import CellCover
from run_hsi import mrmr

def split_pick(X, y, B):
    cls = np.unique(y); C = len(cls); G = max(2, round(np.sqrt(C)))
    Z = StandardScaler().fit_transform(X); cent = np.stack([Z[y == c].mean(0) for c in cls])
    grp = fcluster(linkage(cent, "ward"), G, "maxclust"); gmap = dict(zip(cls, grp))
    b1 = max(4, round(B / 4)); yg = np.array([gmap[v] for v in y])
    picks = list(CellCover(X, yg).greedy(b1))
    multi = [g for g in np.unique(grp) if (grp == g).sum() >= 2]
    rest = B - b1
    if multi:
        w = np.array([(grp == g).sum() - 1 for g in multi], float); raw = rest * w / w.sum()
        alloc = np.maximum(2, np.floor(raw)).astype(int)
        while alloc.sum() < rest: alloc[np.argmax(raw - alloc)] += 1
        while alloc.sum() > rest and (alloc > 2).any(): alloc[np.argmax(alloc)] -= 1
        for g, a in zip(multi, alloc):
            m = np.isin(y, [c for c in cls if gmap[c] == g])
            for f in CellCover(X[m], y[m]).greedy(int(a)):
                if f not in picks: picks.append(f)
    flat = list(CellCover(X, y).greedy(B))
    for f in flat:
        if len(picks) >= B: break
        if f not in picks: picks.append(f)
    return picks[:B], flat

def run(name, Xs, ys, Xt, yt, mk, out, extra=None, tag=""):
    rng = np.random.default_rng(len(out))
    F, _ = f_classif(Xs, ys); F = np.nan_to_num(F); mi = mutual_info_classif(Xs, ys, random_state=0); mr = mrmr(Xs, ys, 32, mi)
    sc = lambda b: BA(yt, mk().fit(Xs[:, b], ys).predict(Xt[:, b]))
    for B in (16, 32):
        sp, fl = split_pick(Xs, ys, B)
        P = {"split": sp, "flat": fl, "mrmr": mr[:B], "anova_f": list(np.argsort(-F)[:B])}
        if extra: P["markers"] = extra(B)
        for m, b in P.items(): out.append(dict(ds=name, run=tag, k=B, method=m, bacc=sc(list(b))))
        out.append(dict(ds=name, run=tag, k=B, method="random", bacc=float(np.mean([sc(list(rng.choice(Xs.shape[1], B, replace=False))) for _ in range(5)]))))
    json.dump(out, open("benchmarks/module/split.json", "w")); print(name, tag, flush=True)

out = []
svm = lambda: make_pipeline(StandardScaler(), SVC(C=100, gamma="scale"))
lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
from prep import load, fold
from panels_lib import dense, marker_order
a = load("human")
for d in ("human1", "human2", "human3", "human4"):
    tr, te = fold(a, d); X = dense(tr.X).astype(np.float32); Xt = dense(te.X).astype(np.float32)
    y = tr.obs.celltype.astype(str).values; yt = te.obs.celltype.astype(str).values
    keep = np.isin(yt, np.unique(y)); Xt, yt = Xt[keep], yt[keep]
    mo = marker_order(X, y, sorted(set(y)))
    run("pancreas", X, y, Xt, yt, lr, out, extra=mo, tag=d)
import run_hsi as H
for name in H.SETS:
    cube, gt = H.load(name)
    for offset in range(3):
        black, white = H.masks(gt, offset)
        for swap in range(2):
            sel_m, te_m = (black, white) if swap == 0 else (white, black); rng = np.random.default_rng(100 * offset + swap)
            ys, yt = gt[sel_m], gt[te_m]; Xs, Xt = cube[sel_m], cube[te_m]
            ok = [c for c in np.unique(gt) if c != 0 and (ys == c).sum() >= 20 and (yt == c).sum() >= 20]
            Xs, ys = Xs[np.isin(ys, ok)], ys[np.isin(ys, ok)]; Xt, yt = Xt[np.isin(yt, ok)], yt[np.isin(yt, ok)]
            Xs, ys = H.sample(Xs, ys, 300, rng); Xt, yt = H.sample(Xt, yt, 500, rng)
            run(name, Xs, ys, Xt, yt, svm, out, tag=f"{offset}{swap}")
