"""Shared pieces of the second cytometry test (PREREG_2026-12-12_cytometry_second.md): Samusik_all, two folds of 5 mice.

Reused unchanged from ../cytometry/cyto_lib.py (the Levine test): fold_data (kept populations), draw (seeded per-
population caps), mrmr, sepsolve (its own c-tuning), fill (completion by an order), classifier and score (LR, RF, kNN;
balanced accuracy), and through it ../atlas/atlas_lib.py (gentle priority, 2 BLAS threads, Guard, marker_order,
pair_sharpness). New here:
  - load: samusik_all.npz (written once by fetch_samusik.py), arcsinh(x / 5) of the type markers, gated cells only;
  - folds: mice ordered by sample number; fold 0 selects and trains on mice 1-5 and tests on 6-10, fold 1 the reverse;
  - SEED 20261212 for the selection subsample, the classifiers' training draw and the random panels;
  - the certificate: the default's LP with identical items merged (the package no longer carries the merge; this is
    the copy from tag first-cuts-tested, checked against ProofPanel._lp on toys by c2_smoke.py);
  - the near-duplicate count (the author's addition).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "cytometry"))
import cyto_lib as CL  # noqa: E402  (the Levine test's library, unchanged; puts atlas_lib and the repo on sys.path)

import numpy as np  # noqa: E402
import scipy.sparse as sps  # noqa: E402

AL = CL.AL
DATA_DIR = CL.DATA_DIR                      # ~/orthojump_data/cytometry
NAME, FILE = "samusik_all", "samusik_all.npz"
BUDGETS = CL.BUDGETS                        # 4, 6, 8, 12
COFACTOR = CL.COFACTOR                      # arcsinh(x / 5)
SEED = 20261212
CAP_SEL, CAP_CLF, N_RANDOM = CL.CAP_SEL, CL.CAP_CLF, CL.N_RANDOM   # 500, 2000, 5
UNASSIGNED = CL.UNASSIGNED
LP_SECONDS = 3600                           # the registered limit per certificate LP
R_DUP = 0.8                                 # near-duplicates: Pearson r >= 0.8 on the selection subsample
# the shape fixed at the pick (6b5fd50), checked when the file is converted
EXPECT = dict(labelled=514386, populations=24, type_markers=39, samples=10)

fold_data, draw, mrmr, sepsolve, fill, score = CL.fold_data, CL.draw, CL.mrmr, CL.sepsolve, CL.fill, CL.score


def mouse_number(sample_id):
    """the mouse's number in a sample id: the last integer in it (HDCytoData's ids carry 01-10)."""
    found = re.findall(r"\d+", str(sample_id))
    assert found, f"no number in sample id {sample_id!r}"
    return int(found[-1])


def load(data_dir=None, say=print):
    """arcsinh(x / 5) of the type markers, for the gated cells only."""
    path = os.path.join(data_dir or DATA_DIR, FILE)
    z = np.load(path, allow_pickle=False)
    cls = z["marker_class"].astype(str)
    keep_cols = np.where(cls == "type")[0]
    pop = z["population"].astype(str)
    lab = pop != UNASSIGNED
    X = np.arcsinh(z["X"][lab][:, keep_cols].astype(np.float64) / COFACTOR).astype(np.float32)
    # A3: the names are the assay's column names (the "channels" key: Ter119, CD45.2, ...); the converter's "markers"
    # key holds Samusik's metal tags only ("(In113)Di"), which carry no antibody name.
    d = dict(X=np.ascontiguousarray(X), y=pop[lab], donor=z["donor"].astype(str)[lab],
             markers=[str(m) for m in z["channels"].astype(str)[keep_cols]])
    mice = sorted({str(x) for x in d["donor"]}, key=mouse_number)
    info = dict(file=FILE, cells=int(len(pop)), labelled=int(lab.sum()), markers=len(keep_cols),
                populations=int(len(set(d["y"]))), mice=mice,
                per_mouse={m: int((d["donor"] == m).sum()) for m in mice})
    say(f"{NAME}: {info['cells']} cells, {info['labelled']} gated in {info['populations']} populations, "
        f"{info['markers']} type markers, {len(mice)} mice")
    return d, info


def folds(d):
    """two folds by mice: sorted by sample number, the first half against the second; both directions decide."""
    mice = sorted({str(x) for x in d["donor"]}, key=mouse_number)
    assert len(mice) >= 2 and len({mouse_number(m) for m in mice}) == len(mice), mice
    h = len(mice) // 2
    a, b = mice[:h], mice[h:]
    ia, ib = np.where(np.isin(d["donor"], a))[0], np.where(np.isin(d["donor"], b))[0]
    return [(ia, ib), (ib, ia)]


# ---------------------------------------------------------------- the certificate: the default's LP, items merged

def merged_items(pp):
    """the distinct cut patterns (columns of pp.C; items no measurement cuts are dropped) as a sparse patterns x
    measurements matrix, with each pattern's summed item weight. Identical items give identical LP constraints, so
    merging them leaves the LP optimum unchanged. (ProofPanel._merged_items of 0.3.3, tag first-cuts-tested.)"""
    C = pp.C
    kept = np.where(C.any(0))[0]
    if not len(kept):
        return sps.csr_matrix((0, C.shape[0])), np.zeros(0)
    rows = np.ascontiguousarray(np.packbits(C[:, kept], axis=0).T)
    _, first, inv = np.unique(rows.view(np.dtype((np.void, rows.shape[1]))).ravel(), return_index=True,
                              return_inverse=True)
    wu = np.bincount(inv.ravel(), weights=pp.w[kept], minlength=len(first))
    g, u = np.nonzero(C[:, kept[first]])
    return sps.csr_matrix((np.ones(len(g)), (u, g)), shape=(len(first), C.shape[0])), wu


def default_lp_merged(pp, n, time_limit=LP_SECONDS):
    """the default's LP relaxation (first cut 1, second 0.5; ProofPanel._lp) with identical items merged; the bound on
    the best phase-1 value of any n-measurement panel. None if the solver stops without an optimum."""
    from scipy.optimize import linprog
    P, wu = merged_items(pp)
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


# ---------------------------------------------------------------- the near-duplicate count (recorded)

def _target(name):
    """a marker's target: its name up to the first bracket (dropping a metal tag such as "(Nd142)Di"), lower case,
    letters and digits only."""
    return re.sub(r"[^a-z0-9]", "", str(name).split("(")[0].lower())


def near_duplicates(X, names, panel):
    """pairs of the panel's markers that correlate at Pearson r >= R_DUP on X (the selection subsample, arcsinh), or
    that measure the same target."""
    idx = [names.index(g) for g in panel]
    Z = X[:, idx].astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.nan_to_num(np.atleast_2d(np.corrcoef(Z, rowvar=False)), nan=0.0)
    found = []
    for i in range(len(panel)):
        for j in range(i + 1, len(panel)):
            same = _target(panel[i]) == _target(panel[j])
            if r[i, j] >= R_DUP or same:
                found.append(dict(a=panel[i], b=panel[j], r=round(float(r[i, j]), 3), same_target=bool(same)))
    return dict(count=len(found), pairs=found)


def read_all(directory, prefix):
    """merge every prefix*.json in a directory (keys other than _load must not repeat)."""
    import glob
    import json
    out = {}
    for p in sorted(glob.glob(os.path.join(directory, prefix + "*.json"))):
        for k, v in json.load(open(p)).items():
            if k != "_load":
                assert k not in out, f"{k} in two {prefix} files"
                out[k] = v
    return out
