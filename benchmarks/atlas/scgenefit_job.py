"""One scGeneFit 1.0.2 run (PREREG_2026-12-05_brightness_ceiling.md):

  python -I scgenefit_job.py SUB.h5ad N METHOD OUT.json        METHOD: centers | pairwise

centers:  get_markers(X, y, n, method='centers', redundancy=0.25)                  (README's first flat example)
pairwise: get_markers(X, y, n, method='pairwise', sampling_rate=0.1, n_neighbors=3, epsilon=1, max_constraints=1000)
Other arguments stay at their defaults. np.random.seed(20261204) runs just before the call.

X is the subsample on the arm's pool, log1p of counts per 10,000, dense float64. Labels are passed as integer codes in
sorted order of type names: the package builds its constraints in the iteration order of set(labels), which for
strings changes with Python's hash seed from run to run, and for small integers does not.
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

path, n, method, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
assert method in ("centers", "pairwise")
a = ad.read_h5ad(path)
X = L.dense(a.X).astype(np.float64)
names = a.obs.celltype.astype(str).values
types = sorted(set(names))
y = np.array([types.index(t) for t in names])
t0 = time.time()
np.random.seed(L.SEED)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    if method == "centers":
        m = get_markers(X, y, n, method="centers", redundancy=0.25)
    else:
        m = get_markers(X, y, n, method="pairwise", sampling_rate=0.1, n_neighbors=3, epsilon=1, max_constraints=1000)
lp = re.search(r"(\d+) variables and (\d+) constraints", buf.getvalue())
json.dump(dict(sel=[str(a.var_names[i]) for i in m], lp=[int(lp.group(1)), int(lp.group(2))] if lp else None,
               sec=time.time() - t0, peak_gb=L.peak_memory_gb()), open(out, "w"))
