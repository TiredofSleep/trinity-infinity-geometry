import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np
from orthojump import CellCover
from prep import load, fold
from panels_lib import dense
a = load("human"); tr, _ = fold(a, "human1")
cc = CellCover(dense(tr.X), tr.obs.celltype.astype(str).values, names=list(tr.var_names))
P = json.load(open("panels.json"))["human|human1"]["panels"]["16"]; S = json.load(open("spapros_sel.json"))["human|human1|16"]["sel"]
for name, panel in (("markers", P["markers"]), ("SpaPROS", S), ("CellCover", cc.select(16, certify=False).chosen)):
    r = cc.audit(panel)
    print(f"\n{name} (16 genes): proven {100*r['ratio']:.1f}% of best possible; coverage {r['coverage']:.3f}")
    print("  worst pairs:", [(f"{a}->{b}", round(v, 2)) for (a, b), v in r["worst_pairs"][:3]])
    print("  best swaps:", [(s["drop"], s["add"], round(s["gain"], 2)) for s in r["swaps"][:3]])
