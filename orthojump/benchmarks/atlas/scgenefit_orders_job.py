"""scGeneFit 1.0.2 'centers' under six label orders: the recorded order check of the brightness-ceiling test
(PREREG_2026-12-05_brightness_ceiling.md, "scGeneFit's label order", added 6 December before any accuracy was read).

  python -I scgenefit_orders_job.py SUB.h5ad N OUT.json

get_markers(method='centers') constrains only the class centres of labels that are consecutive in the iteration order
of set(labels), closing a cycle: k pairs of the k(k-1)/2. For the integer codes passed here that order is the coding
order, since a set of small integers iterates in increasing order.
  - order 0: the types coded in sorted order of their names, exactly as scgenefit_job.py codes them (the registered
    run). It must reproduce the registered panel; integrity_check.py compares the two.
  - orders 1-5: the sorted names put in the order np.random.default_rng(s).permutation(k), s = 1..5, then coded.
    Each order constrains a different cycle of k pairs.
Every call is the registered one: np.random.seed(20261204) just before get_markers(X, y, n, method='centers',
redundancy=0.25), on the same subsample and pool. (The package also draws from numpy's global generator in label order,
so a new order changes those draws too, as a new hash seed does for string labels.)

Writes {orders: [type names in coding order, orders 0-5], sels: [genes, orders 0-5], lp: [[variables, constraints]],
sec, peak_gb}.
"""
import contextlib
import io
import json
import os
import re
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402
import anndata as ad  # noqa: E402

from scGeneFit.functions import get_markers  # noqa: E402

ORDERS = range(6)

path, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
a = ad.read_h5ad(path)
X = L.dense(a.X).astype(np.float64)
names = a.obs.celltype.astype(str).values
types = sorted(set(names))
t0 = time.time()
orders, sels, lps = [], [], []
for s in ORDERS:
    seq = types if s == 0 else [types[i] for i in np.random.default_rng(s).permutation(len(types))]
    y = np.array([seq.index(t) for t in names])
    np.random.seed(L.SEED)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        m = get_markers(X, y, n, method="centers", redundancy=0.25)
    lp = re.search(r"(\d+) variables and (\d+) constraints", buf.getvalue())
    orders.append(list(seq))
    sels.append([str(a.var_names[i]) for i in m])
    lps.append([int(lp.group(1)), int(lp.group(2))] if lp else None)
json.dump(dict(orders=orders, sels=sels, lp=lps, sec=time.time() - t0, peak_gb=L.peak_memory_gb()), open(out, "w"))
