import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"/home/claude/hh")
import numpy as np
from itertools import combinations
from scipy.optimize import milp, LinearConstraint, Bounds
from panels_lib import *
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, _ = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values; types = sorted(set(y))
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0); pairs = list(combinations(range(len(types)), 2))
        D = np.stack([ks_gap(X[y == types[i]], X[y == types[j]], grid) for i, j in pairs], 1)
        sep = (D >= np.minimum(DELTA, D.max(0))).T.astype(float)
        out = []
        for k in (1,2,3):
            kf = np.minimum(k, sep.sum(1))
            r = milp(np.ones(sep.shape[1]), constraints=[LinearConstraint(sep, lb=kf, ub=np.inf)], bounds=Bounds(0,1), integrality=np.ones(sep.shape[1]), options={"time_limit": 600})
            out.append((k, int(round(r.fun)), r.status, round(r.mip_gap if r.mip_gap is not None else -1, 4)))
        print(species, d, out, flush=True)
