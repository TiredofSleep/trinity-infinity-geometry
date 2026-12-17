"""Audit the HIPC / Stanford HIMC DC-mono-NK tube (7 channels) on PBMC3k (RNA reference)."""
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/handoff_master/orthojump")
import numpy as np, anndata as ad, scipy.sparse as sp
from orthojump.report import analyze, render_html
a = ad.read_h5ad("/home/claude/stdata/pbmc3k.h5ad"); r = a.raw
X = r.X.toarray() if sp.issparse(r.X) else np.asarray(r.X); names = list(r.var_names)
lab = a.obs.louvain.astype(str).values
keep = lab != "Megakaryocytes"
job = {"CD4 T cells": "Lineage+ (T/B)", "CD8 T cells": "Lineage+ (T/B)", "B cells": "Lineage+ (T/B)"}
y = np.array([job.get(l, l) for l in lab])[keep]; X = X[keep]
gi = {g: i for i, g in enumerate(names)}
dump = X[:, [gi["CD3E"], gi["CD19"], gi["MS4A1"]]].sum(1, keepdims=True)
expr = (X > 0).mean(0) >= 0.01
cols = np.where(expr)[0]
X2 = np.hstack([X[:, cols], dump]); n2 = [names[i] for i in cols] + ["LIN_DUMP(CD3E+CD19+MS4A1)"]
tube = ["NCAM1", "IL3RA", "ITGAX", "FCGR3A", "LIN_DUMP(CD3E+CD19+MS4A1)", "CD14", "HLA-DRA"]
res = analyze(X2, y, n2, n=7, panel=tube)
json.dump(res, open("benchmarks/audits/pbmc_hipc.json", "w"), default=str, indent=1)
open("benchmarks/audits/pbmc_hipc.html", "w").write(render_html(res, "ProofPanel audit: HIPC DC/mono/NK tube", "PBMC3k (10x, one donor; RNA)"))
print(json.dumps({k: res[k] for k in res if k not in ("confusion", "pairs")}, default=str)[:3000])
