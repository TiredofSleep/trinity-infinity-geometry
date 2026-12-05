import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, scipy.sparse as sps, pandas as pd
from scipy.optimize import milp, LinearConstraint, Bounds
from panels_lib import load, fold, dense
from cc_lib import coverage_matrix, greedy, value
from evaluate_lib import score
rows = []; panels = {}
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, te = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        genes = list(tr.var_names); C, w = coverage_matrix(X, y, sorted(set(y)))
        for n in (8, 12, 16, 24):
            ch, f, _ = greedy(C, w, n); pan = {"cell_cover": ch}
            if n == 8:
                Cs = sps.csr_matrix(C.T.astype(np.float64)); G, I = C.shape
                A = sps.vstack([sps.hstack([-Cs, sps.eye(I), sps.eye(I)]), sps.hstack([sps.csr_matrix((I, G)), -sps.eye(I), sps.eye(I)]),
                                sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * I))])]).tocsr()
                b = np.concatenate([np.zeros(2 * I), [n]]); c = -np.concatenate([np.zeros(G), w, 0.5 * w])
                m = milp(c, constraints=[LinearConstraint(A, -np.inf, b)], bounds=Bounds(0, 1),
                         integrality=np.concatenate([np.ones(G), np.zeros(2 * I)]), options={"time_limit": 60})
                pan["cell_cover_ilp"] = [int(g) for g in np.where(m.x[:G] > 0.5)[0]]
            for meth, p in pan.items():
                g = [genes[i] for i in p]; panels[f"{species}|{d}|{n}|{meth}"] = g
                obj = value(C[p].sum(0), w)
                for clf in ("lr", "rf"):
                    rows.append(dict(species=species, donor=d, size=n, method=meth, clf=clf, bacc=float(score(tr, te, g, clf)), obj=obj))
            print(species, d, n, flush=True)
json.dump(rows, open("cc_eval.json", "w")); json.dump(panels, open("cc_panels.json", "w"))
