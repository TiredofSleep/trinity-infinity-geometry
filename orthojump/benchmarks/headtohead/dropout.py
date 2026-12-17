"""H5: robustness to failed probes. Remove 1 gene (every choice) or 2 genes (20 random pairs) from a panel,
retrain on the reference, score the held-out donor. Report baseline, worst single drop, mean 2-gene drop."""
import sys, json, os, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
sys.path.insert(0, "/home/claude/handoff_master/orthojump")
import numpy as np
from itertools import combinations
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import PairCover
from panels_lib import load, fold, dense, ks_gap, marker_order, DELTA

SIZES = (12, 16, 24)
S = json.load(open("/home/claude/hh/spapros_sel.json")) if os.path.exists("/home/claude/hh/spapros_sel.json") else {}
out = []
for species, donors in (("human", ("human1", "human2", "human3", "human4")), ("mouse", ("mouse1", "mouse2"))):
    a = load(species)
    for d in donors:
        tr, te = fold(a, d)
        X = dense(tr.X).astype(np.float32); Xte = dense(te.X).astype(np.float32)
        y = tr.obs.celltype.astype(str).values; yte = te.obs.celltype.astype(str).values
        types = sorted(set(y)); genes = list(tr.var_names)
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0); pairs = list(combinations(range(len(types)), 2))
        D = np.stack([ks_gap(X[y == types[i]], X[y == types[j]], grid) for i, j in pairs], 1)
        sep = D >= np.minimum(DELTA, D.max(0)); mk = marker_order(X, y, types)
        def acc(p):
            m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(X[:, p], y)
            return balanced_accuracy_score(yte, m.predict(Xte[:, p]))
        rng = np.random.default_rng(0)
        for n in SIZES:
            panels = {"markers": mk(n)}
            for k in (1, 2):
                edge = [int(g) for g in PairCover(list(range(len(genes))), pairs, sep, k=k).greedy(budget=n).chosen]
                panels[f"hybrid_k{k}"] = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
            sk = f"{species}|{d}|{n}"
            if sk in S: panels["spapros"] = [genes.index(g) for g in S[sk]["sel"]]
            for m, p in panels.items():
                base = acc(p)
                single = [acc([g for g in p if g != x]) for x in p]
                twos = [acc([g for g in p if g not in pr]) for pr in (rng.choice(p, 2, replace=False) for _ in range(20))]
                out.append(dict(species=species, donor=d, size=n, method=m, base=base, worst1=base - min(single),
                                mean1=base - np.mean(single), mean2=base - np.mean(twos), worst2=base - min(twos),
                                weakest_pair=int(sep[p].sum(0).min())))
            print(species, d, n, flush=True)
json.dump(out, open("/home/claude/hh/dropout.json", "w"), indent=0)
