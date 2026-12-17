"""Check (not a prediction): did the standby of 5 December 2026 change fold kidney|1?

The PC began entering Modern Standby at 01:16:36 (Windows System log, Kernel-Power event 506) and stayed there
until 09:00. Fold kidney|1 of atlas_panels.py finished at 01:21, after standby began. Its 8-gene frozen panel tries
an exact ILP with a 60 s wall-clock limit, so a slowed or paused process could have changed it. (Fold kidney|2,
which was running at 09:00, was recomputed from scratch; folds finished before 01:16 are unaffected.)

This recomputes fold kidney|1's frozen panels at 8, 16 and 32 genes in a fresh process, exactly as atlas_panels.py
does, and compares them with atlas_panels.json. Pass = identical gene sets at every size.

  python -I standby_check.py      (writes standby_check.log)
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

from orthojump import CellCover  # noqa: E402

KEY, NAME, FOLD = "kidney|1", "kidney", 1


def main():
    entry = json.load(open(os.path.join(HERE, "atlas_panels.json")))[KEY]
    a, _ = L.load_atlas(NAME)
    itr, ite = list(L.donor_folds(a))[FOLD]
    tr, te, types = L.fold_data(a, itr, ite)
    assert types == entry["types"], "fold types differ from the panel run"
    sub = L.subsample(tr)
    X = L.dense(tr.X[sub]).astype(np.float32)
    y = tr.obs.celltype.astype(str).values[sub]
    genes = list(tr.var_names)
    cc = CellCover(X, y, genes, delta=L.DELTA)
    out = [f"standby check: fold {KEY} recomputed in a fresh process ({len(types)} types, subsample {len(sub)})"]
    same = 0
    for n in L.SIZES:
        t0 = time.time()
        res = cc.select(n)
        saved = entry["panels"][str(n)]["frozen"]
        ok = set(res.chosen) == set(saved)
        same += ok
        c = entry["cert"][str(n)]
        out.append(f"  {n} genes: {'IDENTICAL' if ok else 'DIFFERENT'} to the saved panel; now {res.method}, proven >= "
                   f"{100 * res.ratio:.2f}% (saved: {c['method']}, {100 * c['ratio']:.2f}%); {time.time() - t0:.0f} s"
                   + ("" if ok else f"; now only {sorted(set(res.chosen) - set(saved))}, "
                                    f"saved only {sorted(set(saved) - set(res.chosen))}"))
    out.append(f"standby check {'PASS' if same == len(L.SIZES) else 'FAIL'}: {same}/{len(L.SIZES)} sizes identical")
    with open(os.path.join(HERE, "standby_check.log"), "w") as fh:
        for s in out:
            print(s)
            fh.write(s + "\n")


if __name__ == "__main__":
    main()
