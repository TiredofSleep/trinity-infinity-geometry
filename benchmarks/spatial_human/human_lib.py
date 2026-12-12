"""Shared code for the human spatial test (PREREG_2026-12-11_human_spatial.md).

Reuses ../spatial/spatial_lib.py unchanged (the one-time draw, block reads of backed matrices, kept types, merged
outputs) and through it ../atlas/atlas_lib.py (selection subsample, marker order, pair sharpness, scoring, guard,
options). What is new here: the two loaders, held-out-donor folds (GroupKFold(3) by donor), and this test's seed.

Data layout (DATA_DIR, default ~/orthojump_data/spatial_human; --data=DIR for the smoke test):
  plaque/Panel1_cells_scale_10_asg_conf_0.75_final_data.h5ad   (Pauli et al. 2025, Zenodo 17526248, CC BY 4.0)
  cah/CaH-Xenium-raw.h5ad, cah/cell_metadata.csv, cah/mmc_results.csv, cah/gene.csv
                                                                (SEA-AD caudate Xenium, ABC atlas 20261201, CC BY-NC 4.0)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPATIAL_DIR = os.path.join(os.path.dirname(HERE), "spatial")
sys.path.insert(0, SPATIAL_DIR)
import spatial_lib as S  # noqa: E402  (imports atlas_lib: the repo's orthojump on sys.path; 2 BLAS threads)

import numpy as np  # noqa: E402

AL = S.AL
ATLAS_DIR = S.ATLAS_DIR
DATA_DIR = os.path.join(AL.DATA_DIR, "spatial_human")
DATASETS = ("plaque", "cah")
DECIDES = "plaque"                     # the open-licence dataset decides every verdict; cah is a comparison
DRAW_CAP, CLF_CAP, SEED = 3000, 2000, 20261211
CERT_SIZES = (8, 16)
N_FOLDS = 3
PLAQUE_FILE = "Panel1_cells_scale_10_asg_conf_0.75_final_data.h5ad"
PLAQUE_LABEL = "final_low_level_celltype"          # 16 types: the coarsest level with >= 15 (the others: 8 and 55)
CAH_LABEL = "Subclass"

draw, take_rows, fold_data, pick_folds, read_all = S.draw, S.take_rows, S.fold_data, S.pick_folds, S.read_all


def load(name, data_dir=None, say=print):
    """(AnnData with log values in X, obs celltype / donor / section / total_counts, var symbol; info dict)"""
    data_dir = data_dir or DATA_DIR
    return {"plaque": load_plaque, "cah": load_cah}[name](data_dir, say)


def _finish(b, info, say, name):
    """drop cells with no counts (they cannot be normalized; counted), record totals, normalize_total(1e4), log1p"""
    import scanpy as sc
    tot = np.asarray(b.X.sum(1)).ravel()
    info["zero_count_cells_dropped"] = int((tot == 0).sum())
    b = b[tot > 0].copy()
    b.obs["total_counts"] = np.asarray(b.X.sum(1)).ravel()
    sc.pp.normalize_total(b, target_sum=1e4)
    sc.pp.log1p(b)
    info.update(cells=int(b.n_obs), genes=int(b.n_vars), types=int(b.obs.celltype.nunique()),
                donors=int(b.obs.donor.nunique()))
    say(f"  {name}: {info}")
    return b, info


def _gene_names(ids, symbols):
    """symbols as names when they are unique and non-empty, else the identifiers"""
    sym = [str(s) for s in symbols]
    ok = len(set(sym)) == len(sym) and all(s and s.lower() != "nan" for s in sym)
    return (sym if ok else [str(i) for i in ids]), ("symbol" if ok else "identifier")


def load_plaque(data_dir, say=print):
    """panel 1 (the cell-defining panel, 314 genes); label = final_low_level_celltype; raw integer counts in X (checked);
    at most 3,000 cells per type per patient (seed 20261211); then normalize_total(1e4) and log1p"""
    import anndata as ad
    import pandas as pd
    a = ad.read_h5ad(os.path.join(data_dir, "plaque", PLAQUE_FILE), backed="r")
    lab = a.obs[PLAQUE_LABEL].astype(str).values
    patient = a.obs["patient"].astype(str).values
    sample = a.obs["original_sample"].astype(str).values
    ok = (lab != "nan") & (lab != "")
    idx = np.flatnonzero(ok)
    pick = idx[draw(lab[idx], patient[idx], DRAW_CAP, SEED)]
    X = take_rows(a.X, pick, a.n_obs)
    names, kind = _gene_names(a.var_names, a.var["HGNC"].values)
    n_matrix = a.n_obs
    a.file.close()
    sample_vals = X[: min(2000, X.shape[0])].toarray().ravel()
    assert np.allclose(sample_vals, np.round(sample_vals)), "plaque: X is not integer counts"
    obs = pd.DataFrame(dict(celltype=lab[pick], donor=patient[pick], section=sample[pick]))
    obs.index = [f"c{i}" for i in pick]
    b = ad.AnnData(X, obs=obs, var=pd.DataFrame(index=names))
    b.var["symbol"] = names
    info = dict(matrix_cells=int(n_matrix), labelled=int(ok.sum()), drawn=int(len(pick)), gene_names=kind,
                samples=int(len(set(sample[pick]))))
    return _finish(b, info, say, "plaque")


def load_cah(data_dir, say=print):
    """cells "Used in analysis"; label = MapMyCells Subclass (15 types: the coarsest level with >= 15; the others have
    7 and 65); raw integer counts of the 464 genes in gene.csv; at most 3,000 cells per type per donor (seed 20261211);
    then normalize_total(1e4) and log1p"""
    import anndata as ad
    import pandas as pd
    d = os.path.join(data_dir, "cah")
    cm = pd.read_csv(os.path.join(d, "cell_metadata.csv"),
                     usecols=["cell_label", "brain_section_label", "donor_label", "Used in analysis"], dtype=str)
    mm = pd.read_csv(os.path.join(d, "mmc_results.csv"), usecols=["cell_label", CAH_LABEL, CAH_LABEL + "_conf"],
                     dtype={"cell_label": str, CAH_LABEL: str})
    gene = pd.read_csv(os.path.join(d, "gene.csv"), dtype=str)
    used = cm[cm["Used in analysis"].str.strip().str.lower() == "true"]
    m = used.merge(mm, on="cell_label", how="inner", validate="one_to_one")
    m = m[m[CAH_LABEL].notna()]
    pick = m.iloc[draw(m[CAH_LABEL].values, m.donor_label.values, DRAW_CAP, SEED)]
    a = ad.read_h5ad(os.path.join(d, "CaH-Xenium-raw.h5ad"), backed="r")
    rows = a.obs_names.get_indexer(pick.cell_label.values)
    assert (rows >= 0).all(), f"cah: {int((rows < 0).sum())} labelled cells are missing from the matrix"
    order = np.argsort(rows, kind="stable")
    n_matrix = a.n_obs
    X = take_rows(a.X, rows[order], n_matrix)
    var_ids = list(a.var_names)
    a.file.close()
    pos = {g: i for i, g in enumerate(var_ids)}
    missing = [g for g in gene.gene_identifier if g not in pos]
    assert not missing, f"cah: {len(missing)} genes of gene.csv are not in the matrix, e.g. {missing[:3]}"
    X = X[:, [pos[g] for g in gene.gene_identifier]]
    sample_vals = X[: min(2000, X.shape[0])].toarray().ravel()
    assert np.allclose(sample_vals, np.round(sample_vals)), "cah: counts are not integers"
    pick = pick.iloc[order]
    names, kind = _gene_names(gene.gene_identifier.values, gene.gene_symbol.values)
    obs = pd.DataFrame(dict(celltype=pick[CAH_LABEL].values, donor=pick.donor_label.values,
                            section=pick.brain_section_label.values), index=pick.cell_label.values)
    b = ad.AnnData(X, obs=obs, var=pd.DataFrame(index=names))
    b.var["symbol"] = names
    conf = pd.to_numeric(m[CAH_LABEL + "_conf"], errors="coerce")
    info = dict(matrix_cells=int(n_matrix), used_in_analysis=int(len(used)), labelled=int(len(m)),
                drawn=int(len(pick)), gene_names=kind, subclass_conf_ge_half=float((conf >= 0.5).mean()),
                sections=int(pick.brain_section_label.nunique()))
    return _finish(b, info, say, "cah")


def folds(name, a):
    """held-out donors: GroupKFold(3) by donor (deterministic: groups go, largest first, to the smallest fold)"""
    from sklearn.model_selection import GroupKFold
    donors = a.obs.donor.astype(str).values
    return list(GroupKFold(N_FOLDS).split(np.zeros(a.n_obs), groups=donors))


def clf_draw(tr):
    """the classifiers' training cells: at most 2,000 per type, seeded"""
    y = tr.obs.celltype.astype(str).values
    return draw(y, np.zeros(len(y)), CLF_CAP, SEED)
