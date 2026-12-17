"""Check (12 December 2026, not a test of accuracy): orthojump 0.3.1's select(n, hybrid=True) must reproduce every hybrid
panel of the human spatial test (human_panels.json: 2 datasets x 3 folds x 8/16/32 genes), on the same selection
subsamples, rebuilt exactly as in human_panels.py.

  python -I check_hybrid_flag.py plaque cah      (writes check_hybrid_flag.log; exit 1 on any difference)
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402


def main():
    names = sys.argv[1:]
    P = json.load(open(os.path.join(HERE, "human_panels.json")))
    out, bad = [f"orthojump {orthojump.__version__}: select(n, hybrid=True) against the committed hybrid panels"], 0
    for name in names:
        a, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"]
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            pp = ProofPanel(X, y, list(tr.var_names), delta=L.DELTA)
            for n in (8, 16, 32):
                r = pp.select(n, hybrid=True, certify=False)
                want = P[key]["panels"][str(n)]["hybrid"]
                same = r.chosen == want
                bad += not same
                out.append(f"  {key} {n:2d} genes: {'identical' if same else 'DIFFERENT'}; {r.notes[0]}"
                           + ("" if same else f"\n    flag: {r.chosen}\n    committed: {want}"))
    out.append(f"{'ALL IDENTICAL' if not bad else f'{bad} DIFFERENT'}")
    with open(os.path.join(HERE, "check_hybrid_flag.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
