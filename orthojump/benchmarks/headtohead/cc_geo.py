import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, pandas as pd
from panels_lib import load, fold, dense
from cc_lib import coverage_matrix
from evaluate_lib import score
def geo_greedy(C, w, n, decay=0.5):
    cnt = np.zeros(C.shape[1]); ch = []; Cf = C.astype(np.float32)
    for _ in range(n):
        gain = Cf @ (w * decay ** cnt).astype(np.float32); gain[ch] = -1
        g = int(gain.argmax()); ch.append(g); cnt += C[g]
    return ch
rows = []
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, te = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        genes = list(tr.var_names); C, w = coverage_matrix(X, y, sorted(set(y)))
        for n in (8, 12, 16, 24):
            g = [genes[i] for i in geo_greedy(C, w, n)]
            for clf in ("lr", "rf"):
                rows.append(dict(species=species, donor=d, size=n, method="cell_cover_geo", clf=clf, bacc=float(score(tr, te, g, clf))))
        print(species, d, flush=True)
json.dump(rows, open("cc_geo.json", "w"))
