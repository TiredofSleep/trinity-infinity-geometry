import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, pandas as pd
from panels_lib import load, fold, dense, marker_order
from evaluate_lib import score
GRID_Q = np.linspace(0.02, 0.98, 32)
def cell_cover(X, y, types, n, second=0.5):
    grid = np.quantile(X, GRID_Q, axis=0); T = len(types); idx = [np.where(y == t)[0] for t in types]
    cols, wts = [], []                                  # coverage columns: genes x items
    above = [(X[ix][:, None, :] > grid[None]) for ix in idx]          # n_t x 32 x G
    pa = [a.mean(0) for a in above]
    for A in range(T):
        for B in range(T):
            if A == B: continue
            diff = pa[A] - pa[B]                       # >0: A sits above at that cut
            k = np.abs(diff).argmax(0); G = X.shape[1]
            up = diff[k, np.arange(G)] > 0; cut = grid[k, np.arange(G)]
            xa = X[idx[A]]
            D = np.abs(diff).max(0); ok = D >= min(0.7, D.max())
            cov = np.where(up[None], xa > cut[None], xa <= cut[None]) & ok[None]   # cells of A x genes, real cuts only
            cols.append(cov); wts.append(np.full(len(idx[A]), 1.0 / len(idx[A])))
    C = np.concatenate(cols, 0).T; w = np.concatenate(wts)             # genes x items
    cnt = np.zeros(C.shape[1]); chosen = []
    for _ in range(n):
        gain = (C * (w * np.where(cnt == 0, 1.0, np.where(cnt == 1, second, 0.0)))[None]).sum(1)
        gain[chosen] = -1; g = int(gain.argmax()); chosen.append(g); cnt += C[g]
    cov1 = float((w * (cnt >= 1)).sum() / w.sum())
    return chosen, cov1, C, w
S = json.load(open("spapros_sel.json")); P = json.load(open("panels.json")); rows = []
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, te = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        types = sorted(set(y)); genes = list(tr.var_names)
        for n in (8, 16):
            ch, cov1, _, _ = cell_cover(X, y, types, n)
            pan = {"cell_cover": [genes[g] for g in ch], "markers": P[f"{species}|{d}"]["panels"][str(n)]["markers"],
                   "hybrid": P[f"{species}|{d}"]["panels"][str(n)]["hybrid"]}
            if f"{species}|{d}|{n}" in S: pan["spapros"] = S[f"{species}|{d}|{n}"]["sel"]
            for m, g in pan.items():
                rows.append(dict(species=species, donor=d, size=n, method=m, bacc=float(score(tr, te, g, "lr")), train_cov=cov1 if m == "cell_cover" else None))
            print(species, d, n, "train item coverage", round(cov1, 3), flush=True)
json.dump(rows, open("cellcover_v2.json", "w"))
r = pd.DataFrame(rows)
print(r.pivot_table(index=["species", "size"], columns="method", values="bacc").round(3).to_string())
t = r.pivot_table(index=["species","size","donor"], columns="method", values="bacc")
print("cell_cover - markers per donor:\n", (t.cell_cover - t.markers).round(3).to_string())
