import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np
from panels_lib import load, fold, dense
from cc_lib import coverage_matrix, greedy
out = []
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, _ = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        C, w = coverage_matrix(X, y, sorted(set(y)))
        for n in (4, 6, 8, 12, 16):
            ch, f, ub = greedy(C, w, n)
            out.append(dict(species=species, donor=d, n=n, f=f, ub=ub, ratio=f / ub, fmax=1.5 * w.sum()))
            print(species, d, n, f"value {f:.3f}  upper bound {ub:.3f}  (max possible {1.5*w.sum():.0f})  greedy/bound {f/ub:.4f}", flush=True)
json.dump(out, open("cc_cert.json", "w"), default=float)
