import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/angles", "/home/claude/prior", "/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from xspecies_lib import xsplit
from fresh_lib import dense
exec(open("/home/claude/angles/angles.py").read().split("rows = []; which")[0])
rows = []
for src, dst in (("mouse", "human"), ("human", "mouse")):
    tr, te = xsplit(src, dst); X, Xte = dense(tr.X).astype(np.float32), dense(te.X).astype(np.float32)
    y, yte = tr.obs.celltype.astype(str).values, te.obs.celltype.astype(str).values
    for n in (8, 16):
        P = sel_all(X, y, n)
        for m, v in avg(lambda p: scores(X, y, Xte, yte, p, []), P, "bacc").items(): rows.append(dict(data=f"{src}->{dst}", n=n, angle="A7", method=m, score=v))
        print(src, dst, n, flush=True)
json.dump(rows, open("/home/claude/angles/a7.json", "w"), default=float)
