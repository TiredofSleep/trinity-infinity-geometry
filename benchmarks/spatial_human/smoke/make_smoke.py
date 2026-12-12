"""Synthetic files in the real layout of the human spatial test (NOT data): a plaque panel-1 h5ad and the four SEA-AD
caudate files, small, with the real column names, so every stage of the test can run end to end.

  python -I make_smoke.py OUT_DIR      (writes OUT_DIR/plaque/... and OUT_DIR/cah/...)
"""
import os
import sys

import anndata as ad
import numpy as np
import pandas as pd
import scipy.sparse as sps

out = sys.argv[1]
rng = np.random.default_rng(7)


def counts(n_cells, n_genes, labels, n_types):
    base = rng.uniform(0.05, 1.5, n_genes)
    prog = (rng.random((n_types, n_genes)) < 0.12) * rng.uniform(1.0, 3.0, (n_types, n_genes))
    return rng.poisson(base * np.exp(prog[labels])).astype(np.float64)


# plaque: 12 patients, 2 samples each (plaque / control for 4 of them), 16 types, 60 genes
os.makedirs(os.path.join(out, "plaque"), exist_ok=True)
types = [f"T{i:02d}" for i in range(16)]
rows = []
for p in range(1, 13):
    for cond in (["Plaque", "Control"] if p <= 4 else ["Plaque"]):
        w = np.r_[np.full(14, 0.068), 0.024, 0.024]
        rows += [(f"P{p}", cond, t) for t in rng.choice(16, 220, p=w / w.sum())]
obs = pd.DataFrame(rows, columns=["patient", "condition", "k"])
obs["original_sample"] = obs.patient + "_" + obs.condition
obs["final_low_level_celltype"] = [types[k] for k in obs.k]
obs["final_high_level_celltype"] = [types[k][:2] for k in obs.k]
obs["panel"] = "panel1"
X = counts(len(obs), 60, obs.k.values, 16)
var = pd.DataFrame(dict(HGNC=[f"GENE{i}" for i in range(60)]), index=[f"ENSG{i:011d}" for i in range(60)])
a = ad.AnnData(X, obs=obs.drop(columns="k").set_index(pd.Index([f"cell{i}" for i in range(len(obs))])), var=var)
a.layers["raw_counts"] = sps.csr_matrix(X)
a.write_h5ad(os.path.join(out, "plaque", "Panel1_cells_scale_10_asg_conf_0.75_final_data.h5ad"))

# cah: 10 donors (one never used), 15 subclasses, 60 genes; some cells not "Used in analysis"
os.makedirs(os.path.join(out, "cah"), exist_ok=True)
subclasses = [f"S{i:02d}" for i in range(15)]
donors = [f"H2{i}.33.00{i}" for i in range(10)]
rows = []
for j, d in enumerate(donors):
    for s in range(3):
        w = np.r_[np.full(13, 0.0723), 0.03, 0.03]
        for k in rng.choice(15, 160, p=w / w.sum()):
            rows.append((d, f"{d}.CX.CaH.0{s}", k, j < 9 and rng.random() < 0.9))
meta = pd.DataFrame(rows, columns=["donor_label", "brain_section_label", "k", "used"])
meta["cell_label"] = [f"1417{i:06d}_abc-1" for i in range(len(meta))]
X = counts(len(meta), 60, meta.k.values, 15).astype(np.uint32)
gene = pd.DataFrame(dict(gene_identifier=[f"ENSG{i:011d}" for i in range(60)], gene_symbol=[f"G{i}" for i in range(60)],
                         feature_types="Gene Expression", genome="GRCh38"))
order = rng.permutation(60)                        # the matrix's gene order differs from gene.csv's
m = ad.AnnData(sps.csr_matrix(X[:, order]), obs=pd.DataFrame(dict(brain_section_label=meta.brain_section_label.values),
                                                             index=meta.cell_label.values),
               var=pd.DataFrame(dict(gene_symbol=gene.gene_symbol.values[order]), index=gene.gene_identifier.values[order]))
m.write_h5ad(os.path.join(out, "cah", "CaH-Xenium-raw.h5ad"))
meta2 = meta.assign(**{"Used in analysis": np.where(meta.used, "True", "False")})
meta2[["cell_label", "brain_section_label", "donor_label", "Used in analysis"]].to_csv(
    os.path.join(out, "cah", "cell_metadata.csv"), index=False)
used = meta[meta.used]
pd.DataFrame(dict(cell_label=used.cell_label, Neighborhood="N", Subclass=[subclasses[k] for k in used.k],
                  Supertype="x", Neighborhood_conf=1.0, Subclass_conf=rng.uniform(0.6, 1.0, len(used)),
                  Supertype_conf=0.9, cluster_alias=1)).to_csv(os.path.join(out, "cah", "mmc_results.csv"), index=False)
gene.to_csv(os.path.join(out, "cah", "gene.csv"), index=False)
print("synthetic plaque", a.shape, "| synthetic cah", m.shape, "(not data)")
