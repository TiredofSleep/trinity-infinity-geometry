"""Synthetic stand-ins for the Zhuang and Moffitt files, in the real layout, to smoke-test the spatial scripts.
python -I -B smoke/synth_spatial.py OUTDIR      (called by smoke/smoke_test.sh)
Traps on purpose: matrix genes in another order than gene.csv; unannotated cells in the matrix; one mouse stored dense;
one mouse with under half high_quality_transfer; one class above the 3,000 cap; a class found only in one mouse;
Moffitt: Fos, blanks, "Ambiguous", and two genes missing (NaN) in some animals."""
import os
import sys

import anndata as ad
import numpy as np
import pandas as pd
import scipy.sparse as sps

out = sys.argv[1]
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- Zhuang-like
G = 160
ids = [f"ENSMUSG{100000 + i:011d}" for i in range(G)]
sym = [f"Gene{i}" for i in range(G)]
z = os.path.join(out, "zhuang")
os.makedirs(z, exist_ok=True)
pd.DataFrame(dict(gene_identifier=ids, gene_symbol=sym, name=[f"gene {i}" for i in range(G)],
                  mapped_ncbi_identifier=[f"NCBIGene:{i}" for i in range(G)])).to_csv(os.path.join(z, "gene.csv"),
                                                                                       index=False)
classes = [f"{i + 1:02d} Class{i + 1}" for i in range(9)]
base = rng.gamma(0.6, 1.5, G)
prof = []
for c in range(len(classes)):
    lam = base * rng.lognormal(0, 0.4, G)
    mk = rng.choice(G, 7, replace=False)
    lam[mk] *= rng.uniform(4, 12, 7)
    prof.append(lam)
counts = {  # cells per class per mouse
    "Zhuang-ABCA-1": [3500, 600, 400, 300, 250, 200, 150, 100, 0],
    "Zhuang-ABCA-2": [800, 300, 200, 200, 150, 100, 80, 60, 0],
    "Zhuang-ABCA-3": [700, 250, 200, 150, 120, 90, 70, 50, 40],     # Class9 only here
    "Zhuang-ABCA-4": [200, 80, 60, 40, 30, 25, 20, 12, 0],
}
for k, (m, ns) in enumerate(counts.items()):
    labs = np.repeat(classes, ns)
    n_ann = len(labs)
    n_extra = n_ann // 4                                          # unannotated cells in the matrix only
    size = rng.lognormal(0, 0.3, n_ann + n_extra)
    lam = np.vstack([prof[classes.index(c)] for c in labs] + [base[None].repeat(n_extra, 0)]) * size[:, None]
    Xc = rng.poisson(lam).astype(np.float32)
    cell = np.array([f"{k + 1}{i:09d}" for i in range(n_ann + n_extra)])
    perm = rng.permutation(n_ann + n_extra)
    Xc, cell = Xc[perm], cell[perm]
    gperm = rng.permutation(G)                                     # matrix genes in another order
    var = pd.DataFrame(dict(gene_symbol=np.array(sym)[gperm]), index=np.array(ids)[gperm])
    X = Xc[:, gperm]
    a = ad.AnnData(X if m == "Zhuang-ABCA-2" else sps.csr_matrix(X), obs=pd.DataFrame(index=cell), var=var)
    a.write_h5ad(os.path.join(z, f"{m}-raw.h5ad"))
    ann_cells = np.array([f"{k + 1}{i:09d}" for i in range(n_ann)])
    sections = rng.integers(0, 6 if m != "Zhuang-ABCA-4" else 3, n_ann)
    hq_rate = 0.3 if m == "Zhuang-ABCA-3" else 0.9
    meta = pd.DataFrame(dict(cell_label=ann_cells, brain_section_label=[f"{m}.{s:03d}" for s in sections],
                             feature_matrix_label=m, donor_label=m, donor_genotype="wt", donor_sex="M",
                             cluster_alias=1, x=rng.random(n_ann), y=rng.random(n_ann), z=0.0,
                             subclass_confidence_score=rng.random(n_ann), cluster_confidence_score=rng.random(n_ann),
                             high_quality_transfer=np.where(rng.random(n_ann) < hq_rate, "True", "False"),
                             abc_sample_id="x", neurotransmitter="", **{"class": labs}, subclass=labs, supertype=labs,
                             cluster=labs))
    meta.sample(frac=1, random_state=k).to_csv(os.path.join(z, f"{m}_cell_metadata_with_cluster_annotation.csv"),
                                               index=False)

# ---------------------------------------------------------------- Moffitt-like
mo = os.path.join(out, "moffitt")
os.makedirs(mo, exist_ok=True)
genes = [f"Mg{i}" for i in range(110)] + ["Fos"] + [f"Blank_{i}" for i in range(1, 6)]
mclasses = ["Astrocyte", "Excitatory", "Inhibitory", "OD Mature 1", "OD Immature 1", "Microglia", "Endothelial 1",
            "Ambiguous"]
mb = rng.gamma(0.6, 2.0, len(genes))
mprof = []
for c in mclasses:
    lam = mb * rng.lognormal(0, 0.4, len(genes))
    mk = rng.choice(110, 6, replace=False)
    lam[mk] *= rng.uniform(4, 12, 6)
    mprof.append(lam)
rows = []
for an in range(1, 9):
    ns = rng.integers(40, 160, len(mclasses))
    for ci, c in enumerate(mclasses):
        for _ in range(ns[ci]):
            vol = rng.lognormal(0, 0.2)
            v = rng.poisson(mprof[ci]) / vol
            rows.append([f"id-{an}-{len(rows)}", an, "Male", "Naive", float(rng.choice([0.16, 0.06, -0.04])),
                         rng.random(), rng.random(), c, "" if c != "Inhibitory" else "I-1", *v])
df = pd.DataFrame(rows, columns=["Cell_ID", "Animal_ID", "Animal_sex", "Behavior", "Bregma", "Centroid_X",
                                 "Centroid_Y", "Cell_class", "Neuron_cluster_ID", *genes])
df.loc[df.Animal_ID.isin([2, 5]), ["Mg3", "Mg7"]] = np.nan          # two genes not measured in two animals
df.to_csv(os.path.join(mo, "Moffitt_and_Bambah-Mukku_et_al_merfish_all_cells.csv"), index=False)
print("written to", out)
