"""W0 (check, not a prediction): does the library's frozen recipe reproduce the handoff's pbmc68k frozen panels?

Rebuilds ../headtohead/fresh.py's pbmc68k data and stratified 5-fold split, runs orthojump.CellCover.select at 8 and 16
genes, and compares with ../headtohead/fresh_sel.json. Where panels differ, both are scored on this run's objective, so a
tie between two optimal panels can be told apart from a real difference.

  python -I w0_reproduce.py      (writes w0_reproduce.log)
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

import anndata as ad  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scanpy as sc  # noqa: E402
import scipy  # noqa: E402
import scipy.sparse as sps  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

from orthojump import CellCover  # noqa: E402


def load_pbmc():
    """as ../headtohead/fresh.py load_fresh('pbmc68k')"""
    r = sc.datasets.pbmc68k_reduced()
    a = ad.AnnData(sps.csr_matrix(r.layers["counts"].astype(np.float32)), obs=r.obs[["bulk_labels"]].copy(),
                   var=pd.DataFrame(index=r.var_names))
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
    a = load_pbmc()
    yall = a.obs.celltype.astype(str).values
    out = [f"W0: pbmc68k_reduced {a.shape[0]} cells x {a.shape[1]} genes, {a.obs.celltype.nunique()} types; "
           f"scanpy {sc.__version__}, scipy {scipy.__version__}, numpy {np.__version__}"]
    same = tie = total = 0
    for f, (itr, _) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(np.zeros(len(yall)), yall)):
        tr = a[itr].copy()
        sc.pp.highly_variable_genes(tr, n_top_genes=min(2000, tr.n_vars - 1))
        tr = tr[:, tr.var.highly_variable].copy()
        X = L.dense(tr.X).astype(np.float32)
        y = tr.obs.celltype.astype(str).values
        genes = list(tr.var_names)
        cc = CellCover(X, y, genes, delta=0.7)
        for n in (8, 16):
            res = cc.select(n)
            want = ref[f"pbmc68k|{f}|{n}|frozen"]
            total += 1
            if set(res.chosen) == set(want):
                same += 1
                verdict = "identical"
            else:
                mine = cc._value([genes.index(g) for g in res.chosen])
                theirs = cc._value([genes.index(g) for g in want if g in genes])
                missing = [g for g in want if g not in genes]
                if abs(mine - theirs) < 1e-9 and not missing:
                    tie += 1
                    verdict = f"different genes, same objective value {mine:.4f} (a tie)"
                else:
                    verdict = (f"DIFFERENT: value mine {mine:.4f} vs handoff {theirs:.4f}; handoff genes absent here: "
                               f"{missing}; mine {sorted(res.chosen)} vs handoff {sorted(want)}")
            out.append(f"  fold {f}, {n} genes: {res.method}, proven >= {100 * res.ratio:.1f}% of optimal; {verdict}")
    out.append(f"W0 {'PASS' if same + tie == total else 'NOT PASSED'}: {same} identical, {tie} ties, "
               f"{total - same - tie} different, of {total}")
    with open(os.path.join(HERE, "w0_reproduce.log"), "w") as fh:
        for s in out:
            print(s)
            fh.write(s + "\n")


if __name__ == "__main__":
    main()
