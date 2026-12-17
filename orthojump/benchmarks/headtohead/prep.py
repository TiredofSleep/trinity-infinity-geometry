import numpy as np, anndata as ad, scanpy as sc
def load(species):
    a = ad.read_h5ad(f'/home/claude/stdata/came_sd/raw-Baron_{species}.h5ad')
    vc = a.obs.cell_type1.value_counts(); a = a[a.obs.cell_type1.isin(vc[vc >= 15].index)].copy()
    a.obs['celltype'] = a.obs.cell_type1.astype(str).astype('category')
    sc.pp.normalize_total(a, target_sum=1e4); sc.pp.log1p(a)
    return a
def fold(a, donor, n_hvg=2000):
    tr = a[a.obs.donor != donor].copy(); te = a[a.obs.donor == donor].copy()
    sc.pp.highly_variable_genes(tr, n_top_genes=n_hvg)       # HVGs from training cells only
    keep = tr.var_names[tr.var.highly_variable]
    return tr[:, keep].copy(), te[:, keep].copy()
