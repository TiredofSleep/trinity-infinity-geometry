"""Shared code for the spatial test (PREREG_2026-12-08_spatial_heldout.md).

Reuses ../atlas/atlas_lib.py unchanged: the selection subsample (<= 500 cells per type, its seed), marker order, pair
sharpness and separators, scoring (LR, RF, kNN; balanced accuracy), the hardware-error guard, atomic saves and options.
What is new here: the two loaders, the one-time draw of at most 3,000 cells per type per animal, held-out-animal folds,
types kept without an HVG step (every panel gene is a candidate), and the classifiers' training draw (at most 2,000
cells per type from the training animals).

Data layout (DATA_DIR, default ~/orthojump_data/spatial; --data=DIR for the smoke test):
  zhuang/Zhuang-ABCA-<k>-raw.h5ad                                    k = 1..4 (ABC atlas, release 20230830)
  zhuang/Zhuang-ABCA-<k>_cell_metadata_with_cluster_annotation.csv   (metadata 20241115, views/)
  zhuang/gene.csv
  moffitt/Moffitt_and_Bambah-Mukku_et_al_merfish_all_cells.csv       (Dryad doi:10.5061/dryad.8t8s248)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ATLAS_DIR = os.path.join(os.path.dirname(HERE), "atlas")
sys.path.insert(0, ATLAS_DIR)
import atlas_lib as AL  # noqa: E402  (puts the repo's orthojump on sys.path; 2 BLAS threads)

import numpy as np  # noqa: E402
import scipy.sparse as sps  # noqa: E402

DATA_DIR = os.path.join(AL.DATA_DIR, "spatial")
DATASETS = ("zhuang", "moffitt")
DRAW_CAP, CLF_CAP, SEED2 = 3000, 2000, 20261208
CERT_SIZES = (8, 16)
ZHUANG_MICE = ("Zhuang-ABCA-1", "Zhuang-ABCA-2", "Zhuang-ABCA-3", "Zhuang-ABCA-4")
ZHUANG_TEST = ("Zhuang-ABCA-1", "Zhuang-ABCA-2", "Zhuang-ABCA-3")      # ABCA-4 (3 sections) always trains
MOFFITT_FILE = "Moffitt_and_Bambah-Mukku_et_al_merfish_all_cells.csv"
ZHUANG_COLS = ["cell_label", "brain_section_label", "donor_label", "class", "high_quality_transfer"]


def draw(labels, groups, cap, seed):
    """indices of at most `cap` cells per (group, label), drawn once with a fixed seed; sorted"""
    rng = np.random.default_rng(seed)
    labels, groups = np.asarray(labels).astype(str), np.asarray(groups).astype(str)
    idx = []
    for g in sorted(set(groups)):
        in_g = groups == g
        for t in sorted(set(labels[in_g])):
            ix = np.flatnonzero(in_g & (labels == t))
            idx.extend(ix if len(ix) <= cap else rng.choice(ix, cap, replace=False))
    return np.sort(np.asarray(idx, dtype=np.int64))


def take_rows(Xb, rows, n_obs, block=65536):
    """rows (sorted, unique) of a backed matrix, read in contiguous blocks (fast for sparse and dense storage alike,
    and memory stays at one block); returns CSR float32"""
    out, rows = [], np.asarray(rows)
    for start in range(0, n_obs, block):
        lo, hi = np.searchsorted(rows, [start, min(start + block, n_obs)])
        if lo == hi:
            continue
        chunk = Xb[start:min(start + block, n_obs)]
        chunk = chunk.tocsr() if sps.issparse(chunk) else sps.csr_matrix(np.asarray(chunk))
        out.append(chunk[rows[lo:hi] - start].astype(np.float32))
    return sps.vstack(out, format="csr")


def load(name, data_dir=None, say=print):
    """(AnnData with log values in X, obs celltype / donor / section / total_counts, var symbol; info dict)"""
    data_dir = data_dir or DATA_DIR
    return {"zhuang": load_zhuang, "moffitt": load_moffitt}[name](data_dir, say)


def load_zhuang(data_dir, say=print):
    """labels = WMB `class`; cells with high_quality_transfer True (all annotated cells of a mouse if that leaves under
    half); at most 3,000 cells per class per mouse; raw integer counts of the 1,122 genes in gene.csv; then
    normalize_total(1e4) and log1p, as the atlas tests"""
    import anndata as ad
    import pandas as pd
    import scanpy as sc
    d = os.path.join(data_dir, "zhuang")
    gene = pd.read_csv(os.path.join(d, "gene.csv"), dtype=str).set_index("gene_identifier")
    parts, info = [], {}
    for m in ZHUANG_MICE:
        meta = pd.read_csv(os.path.join(d, f"{m}_cell_metadata_with_cluster_annotation.csv"), usecols=ZHUANG_COLS,
                           dtype={"cell_label": str, "brain_section_label": str, "donor_label": str, "class": str,
                                  "high_quality_transfer": str})
        assert (meta.donor_label == m).all(), f"{m}: donor_label differs from the file's mouse"
        meta = meta[meta["class"].notna()]
        hq = meta.high_quality_transfer.str.strip().str.lower().eq("true").values
        rule = "high_quality_transfer" if hq.sum() >= 0.5 * len(meta) else "all annotated (under half high quality)"
        use = meta[hq] if rule == "high_quality_transfer" else meta
        pick = use.iloc[draw(use["class"].values, np.full(len(use), m), DRAW_CAP, SEED2)]
        a = ad.read_h5ad(os.path.join(d, f"{m}-raw.h5ad"), backed="r")
        rows = a.obs_names.get_indexer(pick.cell_label.values)
        assert (rows >= 0).all(), f"{m}: {int((rows < 0).sum())} labelled cells are missing from the matrix"
        order = np.argsort(rows, kind="stable")
        n_matrix = a.n_obs
        X = take_rows(a.X, rows[order], n_matrix)
        var_ids = list(a.var_names)
        sym = list(a.var["gene_symbol"].astype(str)) if "gene_symbol" in a.var else None
        a.file.close()
        pos = {g: i for i, g in enumerate(var_ids)}
        matched_by = "gene_identifier"
        if not any(g in pos for g in gene.index):                 # a matrix indexed by symbols instead
            pos, matched_by = {g: i for i, g in enumerate(sym or var_ids)}, "gene_symbol"
            ids = list(gene.gene_symbol)
        else:
            ids = list(gene.index)
        missing = [g for g in ids if g not in pos]
        assert not missing, f"{m}: {len(missing)} genes of gene.csv are not in the matrix, e.g. {missing[:3]}"
        X = X[:, [pos[g] for g in ids]]
        sample = X[: min(2000, X.shape[0])].toarray().ravel()
        assert np.allclose(sample, np.round(sample)), f"{m}: counts are not integers"
        pick = pick.iloc[order]
        obs = pd.DataFrame(dict(celltype=pick["class"].values, donor=m, section=pick.brain_section_label.values),
                           index=pick.cell_label.values)
        parts.append(ad.AnnData(X, obs=obs, var=pd.DataFrame(index=list(gene.index))))
        info[m] = dict(annotated=int(len(meta)), high_quality=int(hq.sum()), rule=rule, drawn=int(len(pick)),
                       classes=int(pick["class"].nunique()), sections=int(pick.brain_section_label.nunique()),
                       matrix_cells=int(n_matrix), genes_matched_by=matched_by)
        say(f"  {m}: {info[m]}")
    b = ad.concat(parts, axis=0)
    info["duplicate_cell_labels"] = int(b.obs_names.duplicated().sum())   # made unique if any (recorded)
    b.obs_names_make_unique()
    b.var["symbol"] = gene.loc[b.var_names, "gene_symbol"].astype(str).values
    tot = np.asarray(b.X.sum(1)).ravel()
    info["zero_count_cells_dropped"] = int((tot == 0).sum())
    b = b[tot > 0].copy()
    b.obs["total_counts"] = np.asarray(b.X.sum(1)).ravel()       # what normalize_total divides by (recorded only)
    sc.pp.normalize_total(b, target_sum=1e4)
    sc.pp.log1p(b)
    return b, info


def load_moffitt(data_dir, say=print):
    """labels = Cell_class without "Ambiguous"; at most 3,000 cells per class per animal; the panel genes (columns after
    Neuron_cluster_ID) without Fos and the blanks, and without any gene missing in a drawn cell; the published values
    (counts per cell volume x 1000) through log1p only"""
    import anndata as ad
    import pandas as pd
    df = pd.read_csv(os.path.join(data_dir, "moffitt", MOFFITT_FILE))
    cols = list(df.columns)
    genes = [c for c in cols[cols.index("Neuron_cluster_ID") + 1:] if not c.lower().startswith("blank") and c != "Fos"]
    df = df[df.Cell_class.notna() & (df.Cell_class.astype(str) != "Ambiguous")]
    df = df.iloc[draw(df.Cell_class.values, df.Animal_ID.values, DRAW_CAP, SEED2)]
    nan_any = df[genes].isna().any(axis=0)
    dropped = [g for g in genes if nan_any[g]]
    genes = [g for g in genes if not nan_any[g]]
    V = df[genes].to_numpy(dtype=np.float32)
    assert (V >= 0).all(), "negative values in the panel genes"
    obs = pd.DataFrame(dict(celltype=df.Cell_class.astype(str).values, donor=df.Animal_ID.astype(str).values,
                            section=(df.Animal_ID.astype(str) + "|" + df.Bregma.astype(str)).values),
                       index=df.Cell_ID.astype(str).values if "Cell_ID" in df else None)
    b = ad.AnnData(sps.csr_matrix(np.log1p(V)), obs=obs, var=pd.DataFrame(index=genes))
    b.uns["log1p"] = {"base": None}                               # as scanpy's log1p marks it (natural log)
    n_dup = int(b.obs_names.duplicated().sum())
    b.obs_names_make_unique()
    b.var["symbol"] = genes
    b.obs["total_counts"] = V.sum(1)                              # volume-normalized values (recorded only)
    info = dict(genes=len(genes), genes_dropped_missing=dropped, drawn=int(len(df)), duplicate_cell_ids=n_dup,
                classes=int(df.Cell_class.nunique()), animals=int(df.Animal_ID.nunique()))
    say(f"  moffitt: {info}")
    return b, info


def folds(name, a):
    """held-out animals: Zhuang, test mouse ABCA-1, -2, -3 in turn; Moffitt, GroupKFold(5) by animal"""
    donors = a.obs.donor.astype(str).values
    if name == "zhuang":
        return [(np.flatnonzero(donors != m), np.flatnonzero(donors == m)) for m in ZHUANG_TEST]
    from sklearn.model_selection import GroupKFold
    return list(GroupKFold(5).split(np.zeros(a.n_obs), groups=donors))


def fold_data(a, itr, ite):
    """kept types (>= 15 training cells, as the atlas tests); every gene; tr, te restricted to kept types"""
    tr = a[itr].copy()
    vc = tr.obs.celltype.value_counts()
    keep_types = sorted(vc[vc >= AL.MIN_CELLS].index)
    tr = tr[tr.obs.celltype.isin(keep_types)].copy()
    te = a[ite].copy()
    te = te[te.obs.celltype.isin(keep_types)].copy()
    return tr, te, keep_types


def clf_draw(tr):
    """the classifiers' training cells: at most 2,000 per type, seeded"""
    y = tr.obs.celltype.astype(str).values
    return draw(y, np.zeros(len(y)), CLF_CAP, SEED2)


def pick_folds(opts):
    """--folds=0,2 limits a run to those folds (so folds can run as separate processes, each with its own --out)"""
    return None if "folds" not in opts else {int(x) for x in opts["folds"].split(",")}


def read_all(folder, prefix, decisive):
    """merge every PREFIX*.json in a folder (a run split over processes writes one file each). A key found in two files
    must agree on its decisive fields (panels or selections), else this stops."""
    import glob
    import json
    out = {}
    for p in sorted(glob.glob(os.path.join(folder, prefix + "*.json"))):
        if p.endswith(".tmp"):
            continue
        for k, v in json.load(open(p)).items():
            if k == "_load":
                out.setdefault("_load", {}).update(v)
            elif k in out:
                assert all(out[k].get(d) == v.get(d) for d in decisive), f"{k} differs between files ({p})"
            else:
                out[k] = v
    return out
