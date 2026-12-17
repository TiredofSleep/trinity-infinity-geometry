"""check the spatial loaders against the synthetic source files: right cells, right genes, right counts
(called by smoke/smoke_test.sh: python -I -B smoke/check_loaders.py SPATIAL_DIR DATA_DIR)"""
import os, sys
sys.path.insert(0, sys.argv[1])
import spatial_lib as S
import anndata as ad, numpy as np, pandas as pd, scipy.sparse as sps
data = sys.argv[2]
a, info = S.load("zhuang", data)
print("zhuang:", a.shape, "types", a.obs.celltype.nunique(), info)
print("per mouse x class:\n", pd.crosstab(a.obs.donor, a.obs.celltype))
gene = pd.read_csv(os.path.join(data, "zhuang", "gene.csv")).set_index("gene_identifier")
assert list(a.var_names) == list(gene.index) and list(a.var.symbol) == list(gene.gene_symbol)
bad = 0
for m in S.ZHUANG_MICE:
    src = ad.read_h5ad(os.path.join(data, "zhuang", f"{m}-raw.h5ad"))
    src = src[:, list(gene.index)]
    cells = a.obs_names[a.obs.donor == m][:300]
    raw = src[list(cells)].X
    raw = raw.toarray() if sps.issparse(raw) else np.asarray(raw)
    exp = np.log1p(raw / raw.sum(1, keepdims=True) * 1e4)
    got = a[list(cells)].X.toarray()
    bad += int(not np.allclose(exp, got, atol=1e-4))
    meta = pd.read_csv(os.path.join(data, "zhuang", f"{m}_cell_metadata_with_cluster_annotation.csv")).set_index("cell_label")
    meta.index = meta.index.astype(str)
    assert (meta.loc[list(cells), "class"].values == a.obs.loc[cells, "celltype"].values).all(), m
    if info[m]["rule"] == "high_quality_transfer":
        assert (meta.loc[list(cells), "high_quality_transfer"].astype(str) == "True").all(), m
print("zhuang values match source:", bad == 0)
for name, (tr, te) in zip(range(3), S.folds("zhuang", a)):
    print(" fold", name, "test", sorted(set(a.obs.donor.values[te])), "train", sorted(set(a.obs.donor.values[tr])))
b, info = S.load("moffitt", data)
print("moffitt:", b.shape, info)
assert "Fos" not in b.var_names and not any(g.startswith("Blank") for g in b.var_names)
assert "Ambiguous" not in set(b.obs.celltype) and not np.isnan(b.X.toarray()).any()
df = pd.read_csv(os.path.join(data, "moffitt", S.MOFFITT_FILE)).set_index("Cell_ID")
c = list(b.obs_names[:200])
print("moffitt values match source:", np.allclose(np.log1p(df.loc[c, list(b.var_names)].values), b[c].X.toarray(), atol=1e-5))
for f, (tr, te) in enumerate(S.folds("moffitt", b)):
    assert not set(b.obs.donor.values[tr]) & set(b.obs.donor.values[te])
    print(" fold", f, "test animals", sorted(set(b.obs.donor.values[te])))
