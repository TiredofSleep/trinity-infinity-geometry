"""One SpaPROS 0.1.6 run at default settings (as ../headtohead/run_spapros.py): python -I atlas_spapros_job.py SUB.h5ad N OUT.json"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

np.in1d = np.isin                                  # the handoff's numpy-2 shim for SpaPROS 0.1.6
import anndata as ad  # noqa: E402
import spapros as sp  # noqa: E402

path, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
a = ad.read_h5ad(path)
s = sp.se.ProbesetSelector(a, n=n, celltype_key="celltype", verbosity=0, save_dir=None, n_jobs=2)
s.select_probeset()
json.dump(list(s.probeset.index[s.probeset.selection]), open(out, "w"))
