import sys, time, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, scipy.sparse as sps
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from panels_lib import load, fold, dense
from cc_lib import coverage_matrix, greedy
out = []
for species, donors in (("human", ("human1","human2","human3","human4")), ("mouse", ("mouse1","mouse2"))):
    a = load(species)
    for d in donors:
        tr, _ = fold(a, d); X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        C, w = coverage_matrix(X, y, sorted(set(y))); Cs = sps.csr_matrix(C.T.astype(np.float64)); G, I = C.shape
        A = sps.vstack([sps.hstack([-Cs, sps.eye(I), sps.eye(I)]), sps.hstack([sps.csr_matrix((I, G)), -sps.eye(I), sps.eye(I)]),
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * I))])]).tocsr()
        for n in (4, 8, 12, 16):
            ch, f, ub = greedy(C, w, n); b = np.concatenate([np.zeros(2 * I), [n]])
            c = -np.concatenate([np.zeros(G), w, 0.5 * w])
            r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs")
            row = dict(species=species, donor=d, n=n, greedy=f, online=ub, lp=-r.fun)
            if n == 8:
                t = time.time()
                m = milp(c, constraints=[LinearConstraint(A, -np.inf, b)], bounds=Bounds(0, 1),
                         integrality=np.concatenate([np.ones(G), np.zeros(2 * I)]), options={"time_limit": 60})
                row.update(ilp=-m.fun if m.x is not None else None, ilp_status=int(m.status), ilp_gap=m.mip_gap, ilp_sec=time.time() - t)
            out.append(row); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
json.dump(out, open("cc_lp_all.json", "w"), default=float)
