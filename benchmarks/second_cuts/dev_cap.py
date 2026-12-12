"""WITHDRAWN 12 December 2026 (PREREG amendment A1): the cap was removed from the package afterwards; this script runs at
commit 8eb33c1.

Development run of the second-cut cap (PREREG_2026-12-12_second_cut_cap.md, "Development"): plaque and SEA-AD,
the six folds of the human spatial test. DEVELOPMENT DATA ONLY: no verdict is read here and nothing is tuned.

For each fold it rebuilds the selection subsample exactly as ../spatial_human/human_panels.py did, then:
  - checks that the default select(n, exact_up_to=0) still gives the committed frozen panels (8, 16, 32 genes);
  - builds the capped panels, select(n, exact_up_to=0, cap=True), and records the small classes, the panel size at
    which each finished, the genes that differ from frozen, and the ratio of the panel's value to frozen's LP bound
    (stored in human_panels.json at 8 and 16 genes);
  - scores them as ../spatial_human/human_score.py does (LR, RF, kNN, balanced accuracy, the same classifier draw and
    held-out cells), next to the committed scores of frozen, hybrid, SepSolve and SpaPROS.

  python -I dev_cap.py plaque cah      (writes dev_cap.json and dev_cap.log here)
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
HS = os.path.join(HERE, "..", "spatial_human")
sys.path.insert(0, HS)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402

SIZES = (8, 16, 32)
SHOWN = ("frozen", "cap", "hybrid", "sepsolve", "spapros")


def main():
    names = sys.argv[1:]
    P = json.load(open(os.path.join(HS, "human_panels.json")))
    log = open(os.path.join(HERE, "dev_cap.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"DEVELOPMENT DATA ONLY (PREREG_2026-12-12_second_cut_cap.md): no verdict is read. orthojump "
        f"{orthojump.__version__}")
    out = dict(rows=[], panels={})
    for name in names:
        S = json.load(open(os.path.join(HS, f"human_scores_{name}.json")))
        old = {(r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in S["rows"]}
        a, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            t0 = time.time()
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"] and P[key]["types"] == types
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            pp = ProofPanel(X, y, genes, delta=L.DELTA)
            trc = tr[H.clf_draw(tr)].copy()
            sizes = {c: int((y == c).sum()) for c in pp.classes}
            say(f"\n{key}: {len(pp.classes)} classes; selection subsample sizes: median {np.median(list(sizes.values())):.0f}, "
                f"small (< half the median): " + ", ".join(f"{c} {n}" for c, n in sizes.items()
                                                           if n < 0.5 * np.median(list(sizes.values()))))
            for n in SIZES:
                frz = pp.select(n, exact_up_to=0, certify=False)
                assert frz.chosen == P[key]["panels"][str(n)]["frozen"], f"default changed at {key} {n}"
                cap = pp.select(n, exact_up_to=0, cap=True, certify=False)
                b = P[key]["cert"].get(str(n), {}).get("bound")
                ratio = None if b is None else cap.value / b
                gone = [g for g in frz.chosen if g not in cap.chosen]
                new = [g for g in cap.chosen if g not in frz.chosen]
                out["panels"][f"{key}|{n}"] = dict(cap=cap.chosen, frozen=frz.chosen, notes=cap.notes, ratio=ratio,
                                                   value=cap.value, frozen_value=frz.value, dropped=gone, added=new)
                for clf in ("lr", "rf", "knn"):
                    v = L.score(trc, te, cap.chosen, clf)
                    out["rows"].append(dict(data=name, fold=f, size=n, method="cap", clf=clf, bacc=v))
                    for m in SHOWN[:1] + SHOWN[2:]:
                        out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=clf, bacc=old[(f, n, m, clf)]))
                lr = {m: (old[(f, n, m, "lr")] if m != "cap" else
                          [r["bacc"] for r in out["rows"] if r["data"] == name and r["fold"] == f and r["size"] == n
                           and r["method"] == "cap" and r["clf"] == "lr"][0]) for m in SHOWN}
                say(f"  {n:2d} genes: {cap.notes[0]}")
                say(f"           {'same panel as frozen' if not gone else 'dropped ' + ', '.join(gone) + '; added ' + ', '.join(new)}"
                    + ("" if ratio is None else f"; value / frozen's LP bound {ratio:.4f}"))
                say("           LR: " + ", ".join(f"{m} {lr[m]:.3f}" for m in SHOWN))
            L.save_json(out, os.path.join(HERE, "dev_cap.json"))
            say(f"  ({time.time() - t0:.0f} s)")

    say("\nFold means, LR (cap minus each), development data only:")
    for name in names:
        for n in SIZES:
            m = {k: np.mean([r["bacc"] for r in out["rows"] if r["data"] == name and r["size"] == n
                             and r["method"] == k and r["clf"] == "lr"]) for k in SHOWN}
            say(f"  {name} {n:2d}: cap {m['cap']:.3f} | - frozen {m['cap'] - m['frozen']:+.3f}, - hybrid "
                f"{m['cap'] - m['hybrid']:+.3f}, - SepSolve {m['cap'] - m['sepsolve']:+.3f}, - SpaPROS "
                f"{m['cap'] - m['spapros']:+.3f}")
    say("RF and kNN rows are in dev_cap.json.")


if __name__ == "__main__":
    main()
