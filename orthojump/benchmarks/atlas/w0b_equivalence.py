"""W0b (check, replaces W0; see the registration's note): is the library's frozen recipe the handoff's frozen recipe?

W0 as registered could not run: scanpy 1.12.6 bundles a pbmc68k_reduced without the raw-counts layer the handoff used,
and its log values are not exact rescaled counts. So this compares the two implementations on identical data:
  - library:  orthojump.CellCover(X, y, genes, delta=0.7).select(n)
  - handoff:  frozen(C, w, n) copied unchanged from ../headtohead/fresh.py, on cc_lib.coverage_matrix(X, y, types)
on the bundled pbmc68k_reduced with counts recovered approximately (expm1 of raw, divided by each cell's smallest
nonzero value, rounded), the handoff's stratified 5-fold split, 8 and 16 genes. Pass = identical panels on all 10.
The overlap with ../headtohead/fresh_sel.json is shown for information only (the input data differ slightly).

  python -I w0b_equivalence.py      (writes w0b_equivalence.log)
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

sys.path.insert(0, os.path.join(L.REPO, "benchmarks", "headtohead"))
import anndata as ad  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scanpy as sc  # noqa: E402
import scipy.sparse as sps  # noqa: E402
from scipy.optimize import Bounds, LinearConstraint, milp  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

from cc_lib import coverage_matrix  # noqa: E402  (pure module from the handoff)
from orthojump import CellCover  # noqa: E402


def frozen(C, w, n, conv_frac=0.01):            # copied unchanged from ../headtohead/fresh.py
    cnt = np.zeros(C.shape[1]); ch = []; Cf = C.astype(np.float32); geo = False; W = w.sum()
    for _ in range(n):
        if not geo:
            mult = w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))
            gain = Cf @ mult.astype(np.float32); gain[ch] = -1
            if gain.max() < conv_frac * W: geo = True
        if geo:
            gain = Cf @ (w * 0.5 ** cnt).astype(np.float32); gain[ch] = -1
        g = int(gain.argmax()); ch.append(g); cnt += C[g]
    if n <= 8:
        Cs = sps.csr_matrix(C.T.astype(np.float64)); G, I = C.shape
        A = sps.vstack([sps.hstack([-Cs, sps.eye(I), sps.eye(I)]), sps.hstack([sps.csr_matrix((I, G)), -sps.eye(I), sps.eye(I)]),
                        sps.hstack([sps.csr_matrix(np.ones((1, G))), sps.csr_matrix((1, 2 * I))])]).tocsr()
        b = np.concatenate([np.zeros(2 * I), [n]]); c = -np.concatenate([np.zeros(G), w, 0.5 * w])
        m = milp(c, constraints=[LinearConstraint(A, -np.inf, b)], bounds=Bounds(0, 1),
                 integrality=np.concatenate([np.ones(G), np.zeros(2 * I)]), options={"time_limit": 60})
        if m.x is not None: ch = [int(g) for g in np.where(m.x[:G] > 0.5)[0]][:n]
    return ch


def load_pbmc_recovered():
    r = sc.datasets.pbmc68k_reduced()
    R = L.dense(r.raw.X).astype(np.float64)
    E = np.expm1(R)
    m = np.array([row[row > 0].min() for row in E])
    counts = np.round(E / m[:, None]).astype(np.float32)
    a = ad.AnnData(sps.csr_matrix(counts), obs=r.obs[["bulk_labels"]].copy(), var=pd.DataFrame(index=r.raw.var_names))
    a.obs["celltype"] = a.obs.bulk_labels.astype(str)
    vc = a.obs.celltype.value_counts()
    a = a[a.obs.celltype.isin(vc[vc >= 15].index)].copy()
    a.obs["celltype"] = a.obs.celltype.astype("category")
    sc.pp.filter_genes(a, min_cells=3)
    sc.pp.normalize_total(a, target_sum=1e4)
    sc.pp.log1p(a)
    return a


def main():
    ref = json.load(open(os.path.join(L.REPO, "benchmarks", "headtohead", "fresh_sel.json")))
    a = load_pbmc_recovered()
    yall = a.obs.celltype.astype(str).values
    out = [f"W0b: pbmc68k_reduced (counts recovered) {a.shape[0]} cells x {a.shape[1]} genes, "
           f"{a.obs.celltype.nunique()} types; scanpy {sc.__version__}"]
    same = total = 0
    overlaps = []
    for f, (itr, _) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr = a[itr].copy()
        sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
        tr = tr[:, tr.var.highly_variable].copy()
        X = L.dense(tr.X).astype(np.float32)
        y = tr.obs.celltype.astype(str).values
        genes = list(tr.var_names)
        types = sorted(set(y))
        C, w = coverage_matrix(X, y, types)
        cc = CellCover(X, y, genes, delta=0.7)
        for n in (8, 16):
            lib = set(cc.select(n).chosen)
            hand = {genes[i] for i in frozen(C, w, n)}
            total += 1
            same += lib == hand
            ov = len(lib & set(ref[f"pbmc68k|{f}|{n}|frozen"])) / n
            overlaps.append(ov)
            out.append(f"  fold {f}, {n} genes: library vs handoff code {'IDENTICAL' if lib == hand else 'DIFFERENT'}"
                       f"{'' if lib == hand else f' (library only {sorted(lib - hand)}, handoff only {sorted(hand - lib)})'}; "
                       f"overlap with the handoff's saved panel {ov:.2f}")
    out.append(f"W0b {'PASS' if same == total else 'FAIL'}: {same}/{total} panels identical between the library and the "
               f"handoff's code; mean overlap with the handoff's saved panels {np.mean(overlaps):.2f} (information only)")
    with open(os.path.join(HERE, "w0b_equivalence.log"), "w") as fh:
        for s in out:
            print(s)
            fh.write(s + "\n")


if __name__ == "__main__":
    main()
