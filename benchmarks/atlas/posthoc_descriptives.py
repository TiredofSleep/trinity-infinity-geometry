"""Post hoc (written after the verdicts; describes, decides nothing): who are the held-out donors, and what kind of
genes does each method's panel use?

  1. Per fold: the test donors' development stage and sex, and LR balanced accuracy at 8 genes per method.
  2. Per atlas and panel size (8, 16): each method's genes over the 5 folds (gene symbols, how many folds chose each),
     with the median over chosen genes of
       - detection: share of all atlas cells with a nonzero raw count,
       - brightness: mean raw count (UMIs) per cell,
       - rank: expression rank among all genes (1 = highest mean count).
     Very bright, near-ubiquitous genes matter for imaging-based spatial methods (optical crowding).

  python -I posthoc_descriptives.py      (writes posthoc_descriptives.log)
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
import anndata as ad  # noqa: E402
import numpy as np  # noqa: E402
import scipy.sparse as sps  # noqa: E402

METHODS = ("frozen", "markers", "hybrid", "ck_tree", "spapros")


def main():
    P = json.load(open(os.path.join(HERE, "atlas_panels.json")))
    S = json.load(open(os.path.join(HERE, "atlas_spapros.json")))
    rows = []
    for d in L.ATLASES:
        f = os.path.join(HERE, f"atlas_scores_{d}.json")
        rows += [r for r in json.load(open(f if os.path.exists(f) else os.path.join(HERE, "atlas_scores.json")))
                 if r["data"] == d]
    B = {(r["data"], r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in rows}
    out = []
    say = out.append
    for name, fn in L.ATLASES.items():
        a = ad.read_h5ad(os.path.join(L.DATA_DIR, fn))
        if a.raw is not None:
            R, names = sps.csr_matrix(a.raw.X), list(a.raw.var_names)
            var = a.raw.var if "feature_name" in a.raw.var else a.var
        else:
            R, names, var = sps.csr_matrix(a.X), list(a.var_names), a.var
        sym = dict(zip(var.index.astype(str), var["feature_name"].astype(str)))
        det = np.asarray((R > 0).mean(0)).ravel()
        mean = np.asarray(R.mean(0)).ravel()
        rank = np.empty(len(mean), int)
        rank[np.argsort(-mean)] = np.arange(1, len(mean) + 1)
        col = {g: i for i, g in enumerate(names)}

        say(f"\n== {name}: held-out donors per fold (development stage, sex, cells) and LR balanced accuracy at 8 genes")
        for f in range(5):
            key = f"{name}|{f}"
            parts = []
            for dn in P[key]["test_donors"]:
                o = a.obs[a.obs.donor_id.astype(str) == dn]
                parts.append(f"{dn}: {o.development_stage.astype(str).iloc[0]}, {o.sex.astype(str).iloc[0]}, {len(o)} cells")
            acc = ", ".join(f"{m} {B[(name, f, 8, m, 'lr')]:.3f}" for m in METHODS)
            say(f"  fold {f}: {'; '.join(parts)}")
            say(f"          {acc}")

        say(f"\n== {name}: what the panels are made of (median over chosen genes; all {a.n_obs} cells, raw counts)")
        say(f"   all genes: median detection {np.median(det):.3f}, median UMIs/cell {np.median(mean):.3f}")
        for n in (8, 16):
            for m in METHODS:
                cnt = Counter()
                for f in range(5):
                    g = S[f"{name}|{f}|{n}"]["sel"] if m == "spapros" else P[f"{name}|{f}"]["panels"][str(n)][m]
                    cnt.update(g)
                idx = [col[g] for g in cnt]
                w = np.array([cnt[g] for g in cnt])                       # weight by how many folds chose the gene
                rep = lambda v: float(np.median(np.repeat(v[idx], w)))    # noqa: E731
                top = ", ".join(f"{sym.get(g, g)}×{c}" for g, c in cnt.most_common(8))
                say(f"  {n:2d} genes  {m:8s} detection {rep(det):.2f}, UMIs/cell {rep(mean):6.2f}, rank {rep(rank):6.0f} | {top}")
    with open(os.path.join(HERE, "posthoc_descriptives.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
