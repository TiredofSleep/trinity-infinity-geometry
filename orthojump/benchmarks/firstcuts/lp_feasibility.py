"""Feasibility check, not registered, no verdict (12 December 2026): does the first-cut LP bound finish within its
registered 60 minutes at the mouse MERFISH scale (Zhuang fold 0, about 530,000 items)? The fresh skin data has about
990,000 items before merging, and the online bound alone gave 89-93% on mouse, below C6's 95%. So whether C6 can pass
on the fresh data depends on the LP. No accuracy is computed. It runs at a29da3a through the tag first-cuts-tested:
the option was removed from the package in 0.3.4 (note added 12 December 2026, after the results).

  python -I lp_feasibility.py        (writes lp_feasibility.log here)
"""
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.normpath(os.path.join(HERE, ".."))
for _d in ("spatial", "spatial_human"):
    sys.path.insert(0, os.path.join(B, _d))
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402
import spatial_lib as S  # noqa: E402

log = open(os.path.join(HERE, "lp_feasibility.log"), "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    log.write(s + "\n")
    log.flush()


say(f"{time.strftime('%Y-%m-%d %H:%M')}: lp_feasibility; orthojump {orthojump.__version__}; development data, no accuracy")
P = S.read_all(os.path.join(B, "spatial"), "spatial_panels", ("types", "panels"))
a, _ = S.load("zhuang", None, lambda s: None)
itr, ite = S.folds("zhuang", a)[0]
tr, te, types = S.fold_data(a, itr, ite)
sub = L.subsample(tr)
assert len(sub) == P["zhuang|0"]["n_sub"] and P["zhuang|0"]["types"] == types
X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
y = tr.obs.celltype.astype(str).values[sub]
genes = list(tr.var_names)
pp = ProofPanel(X, y, genes, delta=L.DELTA)
assert pp.C.shape[1] == P["zhuang|0"]["n_items"]
t0 = time.time()
M, wu = pp._merged_items()
say(f"zhuang|0: {pp.C.shape[0]} genes; {pp.C.shape[1]:,} items; {int(pp.C.any(0).sum()):,} cut by some gene; "
    f"{M.shape[0]:,} distinct patterns ({time.time() - t0:.0f} s); {M.nnz:,} nonzeros")
for n in (8, 16):
    ci = pp.greedy_first_cuts(n)
    t0 = time.time()
    lp = pp.first_cut_lp_bound(n)
    sec = time.time() - t0
    c = pp.first_cut_certificate(ci, lp)
    say(f"  {n:2d} genes: LP {'finished' if lp is not None else 'did NOT finish'} in {sec:.0f} s "
        f"(limit {orthojump.proofpanel.FIRST_CUTS_LP_SECONDS} s); certificate {100 * c['ratio']:.1f}% ({c['kind']}); "
        f"online bound alone {100 * c['value'] / c['online']:.1f}%; peak {L.peak_memory_gb():.1f} GB")
