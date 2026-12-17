"""Shared code for the fresh skin test of "first cuts first" (PREREG_2026-12-12_first_cuts_first.md; the protocol is
the human spatial test's except where stated). default_lp_merged uses ProofPanel._merged_items, which left the
package with first_cuts in 0.3.4: it runs at 32cc80b through the tag first-cuts-tested (note added 12 December
2026, after the results).

Reuses ../spatial_human/human_lib.py and, through it, ../spatial/spatial_lib.py and ../atlas/atlas_lib.py: the one-time
draw, kept types, merged outputs, the selection subsample, the markers order, pair sharpness, scoring, the guard and the
options. What is new here:
  - the skin loader;
  - this test's seed (20261212);
  - the default's LP with identical items merged, for "where it finishes".

Data (DATA_DIR, default ~/orthojump_data/skin_merfish; --data=DIR for the smoke test):
  merfish.integrated_annotated.h5ad  (Restrepo et al., Nat Genet 2026; Zenodo 16795569, CC BY 4.0)
The atlas was measured with two gene panels. 434 genes are on both; 62 are only on NSv1 (6 donors) and 66 only on NSv2
(16 donors). The test uses the 434 measured in every cell (--genes=both, the default; amendment A2 of the registration).
--genes=all keeps all 562 and is not the registered test.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "spatial_human"))
import human_lib as H  # noqa: E402  (imports spatial_lib and atlas_lib: the repo's orthojump on sys.path; 2 BLAS threads)

import numpy as np  # noqa: E402
import scipy.sparse as sps  # noqa: E402

S, AL = H.S, H.AL
ATLAS_DIR = H.ATLAS_DIR
DATA_DIR = os.path.join(AL.DATA_DIR, "skin_merfish")
FILE = "merfish.integrated_annotated.h5ad"
MD5 = "8d11329603920a3ec599a2bf6df3b9a6"
LABEL = "cell_type.detailed"
DROP = ("Doublet", "Unknown")                     # the author's decision of 12 December 2026
DRAW_CAP, CLF_CAP, SEED = 3000, 2000, 20261212
N_FOLDS = 3
CERT_SIZES = (8, 16)
LP_SECONDS = 3600
GENE_SETS = ("both", "all")
GENES_DEFAULT = "both"                            # amendment A2: the genes on both panels

draw, fold_data, pick_folds, read_all = S.draw, S.fold_data, S.pick_folds, S.read_all


def _col(node):
    """an obs or var column of an h5ad file read with h5py: categorical (categories + codes) or plain strings"""
    import h5py
    if isinstance(node, h5py.Group):
        cats = np.array([c.decode() if isinstance(c, bytes) else str(c) for c in node["categories"][()]], dtype=object)
        return cats[node["codes"][()]].astype(str)
    return np.array([c.decode() if isinstance(c, bytes) else str(c) for c in node[()]], dtype=object).astype(str)


def load(data_dir=None, genes=GENES_DEFAULT, say=print):
    """(AnnData with log values in X, obs celltype / donor / section / gene_panel / total_counts; info dict).
    Cells: the detailed labels, Doublet and Unknown dropped. Values: raw integer counts (layers['counts'], checked) of
    the chosen genes, at most 3,000 cells per type per donor (seed 20261212), then normalize_total(1e4) and log1p on
    those genes (human_lib._finish)."""
    import anndata as ad
    import h5py
    import pandas as pd
    assert genes in GENE_SETS, f"genes must be one of {GENE_SETS}"
    path = os.path.join(data_dir or DATA_DIR, FILE)
    with h5py.File(path, "r") as f:
        o, v = f["obs"], f["var"]
        lab, donor = _col(o[LABEL]), _col(o["donor_id"])
        cell_panel, section = _col(o["gene_panel"]), _col(o["sample_id"])
        names, gene_panel = _col(v[v.attrs.get("_index", "_index")]), _col(v["gene_panel"])
        ok = ~np.isin(lab, DROP)
        idx = np.flatnonzero(ok)
        pick = idx[draw(lab[idx], donor[idx], DRAW_CAP, SEED)]
        c = f["layers"]["counts"]
        shape = tuple(int(s) for s in c.attrs["shape"])
        M = sps.csr_matrix((c["data"][()], c["indices"][()], c["indptr"][()]), shape=shape)
    X = M[pick].astype(np.float32)
    del M
    other = {}                                    # A2's check: a panel-only gene in the other panel's cells
    for gp, cp in (("NSv1", "NSv2"), ("NSv2", "NSv1")):
        part = X[np.flatnonzero(cell_panel[pick] == cp)][:, np.flatnonzero(gene_panel == gp)]
        other[f"{gp}-only genes in {cp} cells"] = int(np.count_nonzero(part.data))
    cols = np.flatnonzero(gene_panel == "Both") if genes == "both" else np.arange(len(names))
    X = X[:, cols].tocsr()
    vals = X.data[: min(200_000, X.nnz)]
    assert np.allclose(vals, np.round(vals)), "skin: layers['counts'] is not integer counts"
    obs = pd.DataFrame(dict(celltype=lab[pick], donor=donor[pick], section=section[pick], gene_panel=cell_panel[pick]))
    obs.index = [f"c{i}" for i in pick]
    b = ad.AnnData(X, obs=obs, var=pd.DataFrame(index=list(names[cols])))
    b.var["symbol"] = list(names[cols])
    b.var["gene_panel"] = list(gene_panel[cols])
    info = dict(matrix_cells=int(shape[0]), labelled_kept=int(ok.sum()), dropped=int((~ok).sum()), drawn=int(len(pick)),
                gene_set=genes, panel_genes=int(len(cols)), other_panel_nonzeros=other,
                cells_by_panel={str(p): int((cell_panel[pick] == p).sum()) for p in sorted(set(cell_panel[pick]))})
    return H._finish(b, info, say, "skin")


def folds(a):
    """held-out donors: GroupKFold(3) by donor (deterministic, as in the human spatial test)"""
    from sklearn.model_selection import GroupKFold
    donors = a.obs.donor.astype(str).values
    return list(GroupKFold(N_FOLDS).split(np.zeros(a.n_obs), groups=donors))


def clf_draw(tr):
    """the classifiers' training cells: at most 2,000 per type, seeded with this test's seed"""
    y = tr.obs.celltype.astype(str).values
    return draw(y, np.zeros(len(y)), CLF_CAP, SEED)


def default_lp_merged(pp, n, time_limit=LP_SECONDS):
    """the default's LP relaxation (first cut 1, second 0.5; ProofPanel._lp) with identical items merged. Identical
    items have identical constraints, so the optimum is unchanged. None if the solver stops without an optimum."""
    from scipy.optimize import linprog
    P, wu = pp._merged_items()
    G, U = pp.C.shape[0], P.shape[0]
    if U == 0:
        return 0.0
    eye = sps.eye(U)
    A = sps.vstack([sps.hstack([-P, eye, eye]),                                          # z1 + z2 <= the item's cuts
                    sps.hstack([sps.csr_matrix((U, G)), -eye, eye]),                       # z2 <= z1
                    sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * U))])]).tocsr()
    b = np.concatenate([np.zeros(2 * U), [n]])
    c = -np.concatenate([np.zeros(G), wu, 0.5 * wu])
    r = linprog(c, A_ub=A, b_ub=b, bounds=(0, 1), method="highs", options={"time_limit": float(time_limit)})
    return -r.fun if r.status == 0 else None
