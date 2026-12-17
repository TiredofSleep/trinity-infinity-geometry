import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/angles", "/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, pandas as pd, scanpy as sc
from scipy.stats import kendalltau
from sklearn.model_selection import StratifiedKFold
from prep import load, fold
from fresh_lib import dense
from xspecies_lib import xsplit
exec(open("/home/claude/angles/angles.py").read().split("def sel_all")[0])
exec("def fitpred" + open("/home/claude/angles/angles.py").read().split("def fitpred")[1].split("rows = []; which")[0])
SPA = json.load(open("sp_angles.json")); SPD = json.load(open("/home/claude/hh/spapros_sel.json")); rows = []
def idx(genes, sel): gi = {g: i for i, g in enumerate(genes)}; return [gi[g] for g in sel if g in gi]
for which in ("human", "mouse"):
    a = load(which); y_all = a.obs.celltype.astype(str).values; freq = {t: (y_all == t).mean() for t in set(y_all)}; rare = [t for t, f in freq.items() if f < 0.05]
    rng = np.random.default_rng(0)
    for d in sorted(a.obs.donor.unique()):
        tr, te = fold(a, d); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32); y, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
        genes = list(tr.var_names); Xdrop = Xte.copy(); nz = Xdrop > 0; Xdrop[nz & (rng.random(Xdrop.shape) < 0.3)] = 0
        # NOTE: rng consumed identically per fold as angles.py only for n=8 pass; dropout mask differs -> A3 for SpaPROS uses its own mask (stated)
        k = f"{which}|{d}|16"
        if k in SPD:
            p = idx(genes, SPD[k]["sel"])
            for ang, Xt, key in (("A2", Xte, "bacc"), ("A3", Xdrop, "bacc"), ("A4", Xte, "worst"), ("A5", Xte, "rare")):
                rows.append(dict(data=which, n=16, angle=ang, fold=d, method="spapros", score=float(scores(X, y, Xt, yte, p, rare)[key])))
        k6 = f"A6|{which}|{d}"
        if k6 in SPA:
            keep = np.argsort(X.mean(0))[: int(0.95 * X.shape[1])]; g6 = [genes[i] for i in keep]
            p = idx(g6, SPA[k6]); rows.append(dict(data=which, n=16, angle="A6", fold=d, method="spapros", score=float(scores(X[:, keep], y, Xte[:, keep], yte, p, rare)["bacc"])))
    for f, (itr, ite) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(y_all)), y_all)):
        k1 = f"A1|{which}|{f}"
        if k1 not in SPA: continue
        tr, te = a[itr].copy(), a[ite].copy(); sc.pp.highly_variable_genes(tr, n_top_genes=2000); kk = tr.var_names[tr.var.highly_variable]
        tr, te = tr[:, kk].copy(), te[:, kk].copy(); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        p = idx(list(tr.var_names), SPA[k1]); rows.append(dict(data=which, n=16, angle="A1", fold=str(f), method="spapros", score=float(scores(X, tr.obs.celltype.astype(str).values, Xte, te.obs.celltype.astype(str).values, p, rare)["bacc"])))
for src, dst in (("mouse", "human"), ("human", "mouse")):
    k7 = f"A7|{src}->{dst}"
    if k7 in SPA:
        tr, te = xsplit(src, dst); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
        p = idx(list(tr.var_names), SPA[k7]); rows.append(dict(data=f"{src}->{dst}", n=16, angle="A7", method="spapros", score=float(scores(X, tr.obs.celltype.astype(str).values, Xte, te.obs.celltype.astype(str).values, p, [])["bacc"])))
json.dump(rows, open("sp_scores.json", "w"), default=float)
allr = pd.DataFrame(sum([json.load(open(f)) for f in ("angles_human.json", "angles_mouse.json")], []) + [r for r in rows if r["angle"] != "A7"])
a7 = pd.DataFrame(json.load(open("a7.json")) + [r for r in rows if r["angle"] == "A7"])
a7["data"] = a7.data.map({"mouse->human": "human", "human->mouse": "mouse"}); allr = pd.concat([allr, a7])
g = allr[allr.n == 16].groupby(["data", "angle", "method"]).score.mean().unstack("method")
print(g.round(3).to_string())
taus = {}
for d, sub in g.groupby(level="data"):
    base = sub.xs("A1", level="angle").iloc[0]
    for ang in ("A2", "A3", "A4", "A5", "A6", "A7"):
        taus.setdefault(ang, []).append(kendalltau(base, sub.xs(ang, level="angle").iloc[0])[0])
mt = {a: round(float(np.mean(v)), 2) for a, v in taus.items()}; print("\nKendall tau vs A1 at n=16 (SpaPROS included):", mt, "-> < 0.8:", sum(v < 0.8 for v in mt.values()))
print("\ntop per angle:\n", g.idxmax(axis=1).unstack("angle").to_string())
