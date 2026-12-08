import sys
for p in ("/home/claude/hh",): sys.path.insert(0, p)
import numpy as np, scanpy as sc
from prep import load
def xsplit(src, dst):
    a, b = load(src), load(dst)
    shared_t = sorted(set(a.obs.celltype.astype(str)) & set(b.obs.celltype.astype(str)))
    a = a[a.obs.celltype.astype(str).isin(shared_t)].copy(); b = b[b.obs.celltype.astype(str).isin(shared_t)].copy()
    a.var_names = [g.upper() for g in a.var_names]; b.var_names = [g.upper() for g in b.var_names]
    a = a[:, ~a.var_names.duplicated()].copy(); b = b[:, ~b.var_names.duplicated()].copy()
    g = sorted(set(a.var_names) & set(b.var_names)); a, b = a[:, g].copy(), b[:, g].copy()
    sc.pp.highly_variable_genes(a, n_top_genes=2000); k = a.var_names[a.var.highly_variable]
    return a[:, k].copy(), b[:, k].copy()
