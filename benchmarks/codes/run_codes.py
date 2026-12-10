"""H46: robustness to one failed marker (Addendum 37)."""
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/handoff_master/orthojump"); sys.path.insert(0, "/home/claude/hh")
sys.path.insert(0, "/home/claude/handoff_master/orthojump/benchmarks/hsi")
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score as BA
from orthojump import CellCover

def evaluate(Xs, ys, Xt, yt, p, mk):
    p = list(p)
    full = mk().fit(Xs[:, p], ys); base = BA(yt, full.predict(Xt[:, p]))
    known, silent = [], []
    for j, g in enumerate(p):
        q = [x for x in p if x != g]
        known.append(BA(yt, mk().fit(Xs[:, q], ys).predict(Xt[:, q])))
        Xd = Xt[:, p].copy(); Xd[:, j] = np.quantile(Xs[:, g], 0.01)
        silent.append(BA(yt, full.predict(Xd)))
    return dict(base=base, known_mean=float(np.mean(known)), known_worst=float(np.min(known)), silent_mean=float(np.mean(silent)))

def pancreas(out):
    from prep import load, fold
    from panels_lib import dense, marker_order
    S = json.load(open("/home/claude/hh/spapros_sel.json"))
    a = load("human")
    for d in ("human1", "human2", "human3", "human4"):
        tr, te = fold(a, d)
        X = dense(tr.X).astype(np.float32); Xt = dense(te.X).astype(np.float32)
        y = tr.obs.celltype.astype(str).values; yt = te.obs.celltype.astype(str).values
        genes = list(tr.var_names); types = sorted(set(y)); mk_order = marker_order(X, y, types)
        cc = CellCover(X, y)
        for n in (8, 16):
            panels = {"cc_default": cc.greedy(n), "cc_code": cc.greedy(n, second=1.0), "markers": mk_order(n)}
            k = f"human|{d}|{n}"
            if k in S: panels["spapros"] = [genes.index(g) for g in S[k]["sel"]]
            for m, p in panels.items():
                r = evaluate(X, y, Xt, yt, p, lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)))
                out.append(dict(data="pancreas", run=d, k=n, method=m, **r)); print(out[-1], flush=True)
            json.dump(out, open("benchmarks/codes/pancreas.json", "w"))

def hsi(out):
    import run_hsi as H
    R = json.load(open("benchmarks/hsi/results.json"))
    saved = {(x["ds"], x["offset"], x["swap"], x["k"], x["method"]): x["bands"] for x in R if x["clf"] == "svm" and "bands" in x}
    for name in H.SETS:
        cube, gt = H.load(name)
        for offset in range(3):
            black, white = H.masks(gt, offset)
            for swap in range(2):
                sel_m, te_m = (black, white) if swap == 0 else (white, black)
                rng = np.random.default_rng(100 * offset + swap)
                ys, yt = gt[sel_m], gt[te_m]; Xs, Xt = cube[sel_m], cube[te_m]
                ok = [c for c in np.unique(gt) if c != 0 and (ys == c).sum() >= 20 and (yt == c).sum() >= 20]
                Xs, ys = Xs[np.isin(ys, ok)], ys[np.isin(ys, ok)]; Xt, yt = Xt[np.isin(yt, ok)], yt[np.isin(yt, ok)]
                Xs, ys = H.sample(Xs, ys, 300, rng); Xt, yt = H.sample(Xt, yt, 500, rng)
                cc = H.CellCover(Xs, ys)
                for n in (8, 12):
                    panels = {"cc_default": cc.greedy(n), "cc_code": cc.greedy(n, second=1.0)}
                    for m in ("uniform", "mrmr", "sfs_lda"): panels[m] = saved[(name, offset, swap, n, m)]
                    for m, p in panels.items():
                        r = evaluate(Xs, ys, Xt, yt, p, lambda: make_pipeline(StandardScaler(), SVC(C=100, gamma="scale")))
                        out.append(dict(data=name, run=f"{offset}{swap}", k=n, method=m, **r))
                print(name, offset, swap, flush=True)
                json.dump(out, open("benchmarks/codes/hsi.json", "w"))

if __name__ == "__main__":
    out = []; {"pancreas": pancreas, "hsi": hsi}[sys.argv[1]](out)
