"""Direction 1, extend 5, POST-HOC part 2 (2026-12-24, after d1_posthoc_closeness.py; exploratory, decides nothing).
Question, stated before this ran: is the discriminant effect (z 26 at fixed conductor, regulator and smallest height)
torsion or the sign of the discriminant (the number of real components), which travel with |disc|?
Same statistic, 500 permutations, seed 20261235.  Usage: python d1_posthoc_closeness2.py C.npz RAW_DIR LO HI
"""
import ast
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402

K.NPERM = 500
D = T.load(sys.argv[1])
Z = np.load(sys.argv[1])
labels = [str(x) for x in Z["label"]]
lab, ld, sg = [], [], []
for k in range(int(sys.argv[3]), int(sys.argv[4])):
    with open(os.path.join(sys.argv[2], f"cd{k}"), encoding="utf-8") as f:
        for line in f:
            c = line.split()
            if len(c) > 45 and c[28] == "2" and c[2] == "1":
                dd = K.disc(ast.literal_eval(c[10]))
                lab.append(c[0]); ld.append(np.log(abs(float(dd)))); sg.append(1.0 if dd > 0 else 0.0)
assert lab == labels
lD, pos = np.array(ld), np.array(sg)
N, M, reg, y, tors = D["N"], D["M"], D["reg"], D["y"], Z["tors"].astype(int)
lN, lR, lA, lLD = np.log(N), np.log(reg), np.log(np.sqrt(reg) / y), np.log(lD)
rng = np.random.default_rng(20261235)


def run(controls, extra, name, sel=None):
    s = np.ones(len(N), bool) if sel is None else sel
    X = np.hstack([K.design([c[s] for c in controls])] + [e[s].reshape(s.sum(), -1) for e in extra])
    Q = K.orth(X)
    t = lLD[s]; Ms = M[s]
    tt, Mt = t - Q @ (Q.T @ t), Ms - Q @ (Q.T @ Ms)
    ss, sd = tt @ tt, tt.std()
    obs = float(np.sqrt((((tt @ Mt) / ss * sd) ** 2).mean()))
    null = np.empty(K.NPERM)
    for i in range(0, K.NPERM, 50):
        P = rng.permuted(np.tile(tt, (50, 1)), axis=1)
        null[i:i + 50] = np.sqrt((((P @ Mt) / ss * sd) ** 2).mean(1))
    print(f"  {name:70s} n {s.sum():6d}  z {(obs - null.mean()) / null.std():6.1f}", flush=True)


print(f"POST-HOC part 2, exploratory. Discriminant positive (two real components) {pos.mean():.3f}; torsion orders "
      + ", ".join(f"{t}: {(tors == t).sum()}" for t in sorted(set(tors.tolist()))))
base = [lN, lR, lA]
tind = np.column_stack([(tors == t).astype(float) for t in sorted(set(tors.tolist()))[1:]])
run(base, [], "log log|disc| | s(log N), s(log Reg), s(log A)")
run(base, [tind], "  + torsion-order indicators")
run(base, [pos], "  + sign of the discriminant")
run(base, [tind, pos], "  + both")
run(base, [], "  trivial torsion only", tors == 1)
run(base, [], "  trivial torsion, discriminant positive", (tors == 1) & (pos == 1))
run(base, [], "  trivial torsion, discriminant negative", (tors == 1) & (pos == 0))
