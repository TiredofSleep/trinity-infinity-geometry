import sys, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/hh", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, scanpy as sc, json
from prep import load
from orthojump.report import analyze, render_html
a = load("human")
sc.pp.highly_variable_genes(a, n_top_genes=2000)
expert = ["INS", "GCG", "SST", "PPY", "KRT19", "PRSS1", "PECAM1", "COL1A1"]
keep = sorted(set(a.var_names[a.var.highly_variable]) | set(g for g in expert if g in a.var_names))
b = a[:, keep].copy()
r = analyze(b.X, b.obs.celltype.astype(str).values, list(b.var_names), n=8, panel=expert, groups=None)
open("sample_report.html", "w").write(render_html(r, "Panel design report: human pancreas, 8 genes", "Baron et al. 2016 human pancreas (public), all 4 donors"))
json.dump(r, open("sample_report.json", "w"), indent=1, default=float)
c, u = r["cellcover"], r["user"]
print("CellCover:", c["genes"], "ratio", round(c["ratio"], 4), "bacc_cv", round(c["bacc_cv"], 3))
print("Expert:", u["genes"], "missing", u["missing"], "ratio", round(u["ratio"], 4), "bacc_cv", round(u["bacc_cv"], 3))
print("CC blind spots:", [(p["a"], p["b"], round(p["confusion"], 3), p["fix"], p.get("fix_alt")) for p in c["flagged"]])
print("Expert blind spots:", [(p["a"], p["b"], round(p["confusion"], 3), p["fix"]) for p in u["flagged"]])
print("Expert best swaps:", u["swaps"][:3])
