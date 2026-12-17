"""Score every panel on the held-out donors' cells: LR (the decision classifier), RF and kNN, balanced accuracy.

  python -I atlas_score.py                 (all atlases; writes atlas_scores.json and atlas_score.log)
  python -I atlas_score.py kidney          (one atlas; writes atlas_scores_kidney.json and atlas_score_kidney.log,
                                            so the two atlases can be scored by two processes at once)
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


def main():
    only = sys.argv[1:]
    assert all(n in L.ATLASES for n in only), f"unknown atlas in {only}"
    tag = "" if not only else "_" + "_".join(only)
    P = json.load(open(os.path.join(HERE, "atlas_panels.json")))
    sp_path = os.path.join(HERE, "atlas_spapros.json")
    S = json.load(open(sp_path)) if os.path.exists(sp_path) else {}
    rows = []
    log = open(os.path.join(HERE, f"atlas_score{tag}.log"), "w")
    for name in L.ATLASES:
        if only and name not in only:
            continue
        a, _ = L.load_atlas(name)
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            entry = P.get(f"{name}|{f}")
            if entry is None:
                continue
            t0 = time.time()
            tr, te, types = L.fold_data(a, itr, ite)
            assert types == entry["types"], "fold types differ from the panel run"
            for n in map(str, L.SIZES):
                panels = dict(entry["panels"][n])
                s = S.get(f"{name}|{f}|{n}")
                if s and s.get("sel"):
                    panels["spapros"] = s["sel"]
                for m, g in panels.items():
                    for clf in ("lr", "rf", "knn"):
                        v = np.mean([L.score(tr, te, gg, clf) for gg in g]) if m == "random" else L.score(tr, te, g, clf)
                        rows.append(dict(data=name, fold=f, size=int(n), method=m, clf=clf, bacc=float(v)))
            json.dump(rows, open(os.path.join(HERE, f"atlas_scores{tag}.json"), "w"), indent=0)
            msg = f"{name} fold {f} scored ({time.time() - t0:.0f} s)"
            print(msg, flush=True)
            log.write(msg + "\n")


if __name__ == "__main__":
    main()
