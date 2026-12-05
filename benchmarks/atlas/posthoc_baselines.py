"""Post hoc (written after the verdicts; decides nothing): do trivial gene rankings match the frozen recipe?

The frozen panels turned out to be made of bright, widely expressed genes (posthoc_descriptives.log). If simply
ranking genes by brightness or variability gave panels as good, the cell-cover recipe would add little beyond that.
Three rankings over each fold's 2,000 training HVGs:
  top_mean:  highest mean log-normalized expression on the selection subsample (<= 500 cells/type, as every method)
  top_var:   highest variance of log-normalized expression on the same subsample
  top_disp:  scanpy's HVG ranking (normalized dispersion on all training cells, as fold_data computes it)
Scored exactly like the registered methods: held-out donors, balanced accuracy, LR / RF / kNN.

  python -I posthoc_baselines.py      (writes posthoc_baselines.json and posthoc_baselines.log)
"""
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

BASE = ("top_mean", "top_var", "top_disp")


def main():
    P = json.load(open(os.path.join(HERE, "atlas_panels.json")))
    reg = []
    for d in L.ATLASES:
        f = os.path.join(HERE, f"atlas_scores_{d}.json")
        reg += [r for r in json.load(open(f if os.path.exists(f) else os.path.join(HERE, "atlas_scores.json")))
                if r["data"] == d]
    rows = []
    for name in L.ATLASES:
        a, _ = L.load_atlas(name)
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            tr, te, types = L.fold_data(a, itr, ite)
            assert types == P[f"{name}|{f}"]["types"]
            sub = L.subsample(tr)
            X = L.dense(tr.X[sub]).astype(np.float64)
            genes = np.array(tr.var_names)
            order = {"top_mean": np.argsort(-X.mean(0), kind="stable"),
                     "top_var": np.argsort(-X.var(0), kind="stable"),
                     "top_disp": np.argsort(-tr.var["dispersions_norm"].to_numpy(), kind="stable")}
            for n in L.SIZES:
                for m in BASE:
                    g = list(genes[order[m][:n]])
                    for clf in ("lr", "rf", "knn"):
                        rows.append(dict(data=name, fold=f, size=n, method=m, clf=clf,
                                         bacc=float(L.score(tr, te, g, clf)), genes=g))
            print(f"{name} fold {f} done", flush=True)
    json.dump(rows, open(os.path.join(HERE, "posthoc_baselines.json"), "w"), indent=0)

    B = {(r["data"], r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in reg + rows}
    out = ["post hoc: trivial rankings vs the registered methods (mean over 5 held-out-donor folds)"]
    for clf in ("lr", "rf", "knn"):
        out.append(f"\n{clf.upper()}  atlas       size   frozen  hybrid spapros markers | top_mean top_var top_disp | "
                   f"frozen - best trivial (mean ± s.e., folds won)")
        for name in L.ATLASES:
            for n in L.SIZES:
                mu = lambda m: np.mean([B[(name, f, n, m, clf)] for f in range(5)])  # noqa: E731
                best = max(BASE, key=mu)
                d = np.array([B[(name, f, n, "frozen", clf)] - B[(name, f, n, best, clf)] for f in range(5)])
                out.append(f"     {name:11s} {n:3d}   {mu('frozen'):.3f}   {mu('hybrid'):.3f}   {mu('spapros'):.3f}   "
                           f"{mu('markers'):.3f} |    {mu('top_mean'):.3f}   {mu('top_var'):.3f}    {mu('top_disp'):.3f} | "
                           f"{d.mean():+.3f} ± {d.std(ddof=1) / np.sqrt(5):.3f} vs {best}, {int((d > 0).sum())}/5")
    with open(os.path.join(HERE, "posthoc_baselines.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
