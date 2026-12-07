"""Score every panel of the brightness-ceiling test on the held-out donors' cells (PREREG_2026-12-05_brightness_ceiling.md):
LR (decides), RF and kNN, balanced accuracy, exactly as atlas_score.py; random = mean over its 5 draws.

Recorded, added 6 December before any accuracy was read (the PREREG's "scGeneFit's label order"): when ceil_orders.json
exists, scgenefit_orders = scGeneFit 'centers' under five seeded label orders, scored like random (the mean of the five),
and each order alone as scgenefit_o1 .. scgenefit_o5. No registered score changes.

Also records, per panel: weakest-pair separators and the share of type pairs with none (on the arm's pool, as
atlas_panels.py computes them), and brightness: the median 0.99 quantile of its genes and its mean raw counts per cell
on the selection subsample (atlas_lib.panel_brightness).

  python -I ceil_score.py fetal_gut        (one atlas; writes ceil_scores_fetal_gut.json and ceil_score_fetal_gut.log)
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

OUTSIDE = ("spapros", "scgenefit", "scgenefit_pw")
MULTI = ("random", "scgenefit_orders")          # several panels per key, scored as the mean over them


def main():
    name = sys.argv[1]
    assert name in L.ARMS, f"name an atlas from {list(L.ARMS)}"
    P = json.load(open(os.path.join(HERE, "ceil_panels.json")))
    O = json.load(open(os.path.join(HERE, "ceil_outside.json")))
    p_orders = os.path.join(HERE, "ceil_orders.json")
    R = json.load(open(p_orders)) if os.path.exists(p_orders) else {}     # recorded: scGeneFit under 5 label orders
    arms = list(L.ARMS[name]) + ([] if "U" in L.ARMS[name] else ["U"])     # U on kidney/lung: scGeneFit only
    rows, desc = [], []
    log = open(os.path.join(HERE, f"ceil_score_{name}.log"), "w", encoding="utf-8")
    a, _ = L.load_atlas(name)
    for f, (itr, ite) in enumerate(L.donor_folds(a)):
        t0 = time.time()
        tr, te, types = L.fold_data(a, itr, ite)
        sub = L.subsample(tr)
        X_all = L.dense(tr.X[sub]).astype(np.float32)
        y = tr.obs.celltype.astype(str).values[sub]
        totals = tr.obs.total_counts.values[sub]
        genes_all = list(tr.var_names)
        pos_all = {g: i for i, g in enumerate(genes_all)}
        for arm in arms:
            keep, q = L.ceiling_pool(X_all, L.CEILINGS[arm])
            entry = P.get(f"{name}|{arm}|{f}")
            panels = {}
            if entry is not None:
                assert entry["types"] == types, "fold types differ from the panel run"
                kept = set(int(i) for i in keep)
                assert entry["removed"] == [genes_all[i] for i in range(len(genes_all)) if i not in kept], "pool differs"
                for n in map(str, L.SIZES):
                    for m, g in entry["panels"][n].items():
                        panels[(int(n), m)] = g
            for m in OUTSIDE:
                for n in L.SIZES:
                    o = O.get(f"{name}|{arm}|{f}|{n}|{m}")
                    if o and o.get("sel"):
                        panels[(n, m)] = o["sel"]
            for n in L.SIZES:
                o = R.get(f"{name}|{arm}|{f}|{n}|scgenefit_orders")
                if o and o.get("sel"):
                    panels[(n, "scgenefit_orders")] = o["sel"]
            if not panels:
                continue
            X = np.ascontiguousarray(X_all[:, keep])
            pos = {genes_all[i]: j for j, i in enumerate(keep)}
            grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
            _, D = L.pair_sharpness(X, y, types, grid)
            sep = D >= np.minimum(L.DELTA, D.max(0))
            for (n, m), g in sorted(panels.items()):
                draws = g if m in MULTI else [g]
                assert all(x in pos for gg in draws for x in gg), f"{m} chose a gene outside the pool"
                for clf in ("lr", "rf", "knn"):
                    vs = [L.score(tr, te, gg, clf) for gg in draws]
                    rows.append(dict(data=name, arm=arm, fold=f, size=n, method=m, clf=clf, bacc=float(np.mean(vs))))
                    if m == "scgenefit_orders":                       # each order alone too (recorded)
                        rows += [dict(data=name, arm=arm, fold=f, size=n, method=f"scgenefit_o{s}", clf=clf,
                                      bacc=float(v)) for s, v in enumerate(vs, 1)]
                st = [L.separator_stats([pos[x] for x in gg], sep) for gg in draws]
                br = [L.panel_brightness([pos_all[x] for x in gg], q, X_all, totals) for gg in draws]
                desc.append(dict(data=name, arm=arm, fold=f, size=n, method=m,
                                 sep_min=float(np.mean([s[0] for s in st])), sep_none=float(np.mean([s[1] for s in st])),
                                 q99_median=float(np.mean([b[0] for b in br])),
                                 counts_per_cell=float(np.mean([b[1] for b in br]))))
        json.dump(dict(rows=rows, desc=desc), open(os.path.join(HERE, f"ceil_scores_{name}.json"), "w"), indent=0)
        msg = f"{name} fold {f} scored ({time.time() - t0:.0f} s)"
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()


if __name__ == "__main__":
    main()
