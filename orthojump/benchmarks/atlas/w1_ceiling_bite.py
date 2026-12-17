"""Check before registering the ceiling test (not a prediction; no accuracy is computed): how much does the brightness
ceiling remove on the two atlases already used?

The ceiling is fixed before this check, from SpaPROS's own technical constraint (spapros 0.1.6,
selection/selection.py, run_selection): expression thresholds lower 2 and upper 6 on log1p of counts normalized to
10,000 per cell, applied to each gene's 0.99 quantile across cells. Our data use exactly that normalization, so the
upper threshold applies as it stands. A gene is eligible if its 0.99 quantile over the fold's selection subsample
(<= 500 cells per type, the cells every method sees) is at most 6.

Per fold this reports how many of the 2,000 training HVGs the ceiling removes, and how many genes of the panels
already chosen (atlas_panels.json, atlas_spapros.json, posthoc_baselines.json) lie above it. Stricter thresholds
(5 and 4) are listed for information only.

  python -I w1_ceiling_bite.py      (writes w1_ceiling_bite.log)
"""
import json
import os
import sys
import warnings
from collections import Counter

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

CEIL = 6.0
INFO = (5.0, 4.0)


def main():
    P = json.load(open(os.path.join(HERE, "atlas_panels.json")))
    S = json.load(open(os.path.join(HERE, "atlas_spapros.json")))
    B = json.load(open(os.path.join(HERE, "posthoc_baselines.json")))
    top = {(r["data"], r["fold"], r["size"]): r["genes"] for r in B if r["method"] == "top_mean" and r["clf"] == "lr"}
    out = []
    say = out.append
    for name in L.ATLASES:
        a, _ = L.load_atlas(name)
        say(f"\n== {name}: ceiling = 0.99 quantile of log1p(counts per 10,000) <= {CEIL:g} "
            f"(= {np.expm1(CEIL):.0f} per 10,000 in the brightest 1% of subsample cells)")
        removed = Counter()
        sym = {}
        above_by = {}
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            tr, te, types = L.fold_data(a, itr, ite)
            assert types == P[f"{name}|{f}"]["types"]
            sub = L.subsample(tr)
            X = L.dense(tr.X[sub]).astype(np.float64)
            q = np.quantile(X, 0.99, axis=0)
            genes = list(tr.var_names)
            sym.update(dict(zip(genes, tr.var["symbol"].astype(str))))
            qd = dict(zip(genes, q))
            bad = {g for g in genes if qd[g] > CEIL}
            removed.update(bad)
            for g in bad:
                above_by[g] = max(above_by.get(g, 0.0), qd[g])
            say(f"  fold {f}: {len(genes)} HVGs, median q99 {np.median(q):.2f}; above {CEIL:g}: {len(bad)}"
                + "".join(f"; above {t:g}: {int((q > t).sum())}" for t in INFO))
            for n in L.SIZES:
                panels = dict(P[f"{name}|{f}"]["panels"][str(n)])
                panels.pop("random", None)
                panels.pop("ck_tree", None)
                panels["spapros"] = S[f"{name}|{f}|{n}"]["sel"]
                panels["top_mean"] = top[(name, f, n)]
                parts = []
                for m, g in panels.items():
                    k = sum(qd[x] > CEIL for x in g)
                    k5 = sum(qd[x] > 5.0 for x in g)
                    parts.append(f"{m} {k}/{n} (>5: {k5})")
                say(f"     {n:2d} genes above the ceiling: " + ", ".join(parts))
        say(f"  genes above the ceiling in any fold ({len(removed)}), by folds, with their highest q99:")
        say("   " + ", ".join(f"{sym.get(g, g)}×{c} ({above_by[g]:.1f})" for g, c in removed.most_common(60)))
    with open(os.path.join(HERE, "w1_ceiling_bite.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
