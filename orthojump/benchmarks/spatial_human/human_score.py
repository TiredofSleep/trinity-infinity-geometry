"""Score every panel of the human spatial test on the held-out donors' cells (PREREG_2026-12-11_human_spatial.md):
LR (decides), RF and kNN, balanced accuracy (atlas_lib.score); random = mean over its 5 draws. The classifiers train on
at most 2,000 cells per type from the training donors (human_lib.clf_draw) and are tested on every drawn cell of the
held-out donors whose type is kept.

A rival panel with fewer genes than asked for is completed from the fold's markers order (the 32-gene markers panel),
and this is recorded. Also recorded per panel: weakest-pair separators and the share of type pairs with none, and
brightness (the median 0.99 quantile of its genes on the selection subsample, and its mean raw counts per cell).

Reads every human_panels*.json and human_outside*.json in --dir (default: this folder).
  python -I human_score.py plaque                       (writes human_scores_plaque.json and human_score_plaque.log)
  python -I human_score.py --folds=0 cah                (one fold: human_scores_cah_f0.json; for separate processes)
  python -I human_score.py --data=DIR --dir=DIR plaque  (the smoke test)
"""
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
FOLDS = H.pick_folds(OPTS)
OUTSIDE = ("mrmr", "sepsolve", "phenotype_cover", "hopkins_cellcover", "spapros", "scgenefit", "scgenefit_pw")
MULTI = ("random",)


def main():
    name = sys.argv[1]
    assert name in H.DATASETS, f"name a dataset from {list(H.DATASETS)}"
    P = H.read_all(DIR, "human_panels", ("types", "panels"))
    O = H.read_all(DIR, "human_outside", ("sel",))
    tag = "" if FOLDS is None else "_f" + "".join(map(str, sorted(FOLDS)))
    out_json = os.path.join(DIR, f"human_scores_{name}{tag}.json")
    log = open(os.path.join(DIR, f"human_score_{name}{tag}.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    rows, desc, n_clf, completed = [], [], {}, []
    a, _ = H.load(name, DATA, lambda s: None)
    for f, (itr, ite) in enumerate(H.folds(name, a)):
        if FOLDS is not None and f not in FOLDS:
            continue
        guard.check()
        t0 = time.time()
        tr, te, types = H.fold_data(a, itr, ite)
        sub = L.subsample(tr)
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        totals = tr.obs.total_counts.values[sub]
        genes = list(tr.var_names)
        pos = {g: i for i, g in enumerate(genes)}
        trc = tr[H.clf_draw(tr)].copy()
        entry = P.get(f"{name}|{f}")
        if entry is None:
            continue
        assert entry["types"] == types, "fold types differ from the panel run"
        assert (entry["n_train"], entry["n_test"], entry["n_sub"]) == (tr.n_obs, te.n_obs, len(sub)), \
            "fold cells differ from the panel run"
        order = entry["panels"][str(max(L.SIZES))]["markers"]
        panels = {}
        for n in map(str, L.SIZES):
            for m, g in entry["panels"][n].items():
                panels[(int(n), m)] = g
        for m in OUTSIDE:
            for n in L.SIZES:
                o = O.get(f"{name}|{f}|{n}|{m}")
                if o and o.get("sel"):
                    g = list(o["sel"])[:n]
                    if len(g) < n:
                        filled = g + [x for x in order if x not in g][: n - len(g)]
                        completed.append(dict(fold=f, size=n, method=m, returned=len(g), added=filled[len(g):]))
                        g = filled
                    panels[(n, m)] = g
        _, q = L.ceiling_pool(X, None)
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        _, D = L.pair_sharpness(X, y, types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        for (n, m), g in sorted(panels.items()):
            draws = g if m in MULTI else [g]
            assert all(x in pos for gg in draws for x in gg), f"{m} chose a gene outside the candidates"
            for clf in ("lr", "rf", "knn"):
                vs = [L.score(trc, te, gg, clf) for gg in draws]
                rows.append(dict(data=name, fold=f, size=n, method=m, clf=clf, bacc=float(np.mean(vs))))
            st = [L.separator_stats([pos[x] for x in gg], sep) for gg in draws]
            br = [L.panel_brightness([pos[x] for x in gg], q, X, totals) for gg in draws]
            desc.append(dict(data=name, fold=f, size=n, method=m, test_donors=sorted(set(te.obs.donor)),
                             sep_min=float(np.mean([s[0] for s in st])), sep_none=float(np.mean([s[1] for s in st])),
                             q99_median=float(np.mean([b[0] for b in br])),
                             counts_per_cell=None if br[0][1] is None else float(np.mean([b[1] for b in br]))))
        n_clf[str(f)] = dict(train=int(tr.n_obs), clf_train=int(trc.n_obs), test=int(te.n_obs))
        L.save_json(dict(data=name, rows=rows, desc=desc, cells=n_clf, completed=completed), out_json)
        lr8 = {r["method"]: r["bacc"] for r in rows if r["fold"] == f and r["size"] == 8 and r["clf"] == "lr"}
        say(f"{name} fold {f} scored: {len(panels)} panels; classifiers trained on {trc.n_obs} of {tr.n_obs} training "
            f"cells, tested on {te.n_obs}; {time.time() - t0:.0f} s, peak {L.peak_memory_gb():.1f} GB")
        say("  8 genes, LR: " + ", ".join(f"{m} {v:.3f}" for m, v in sorted(lr8.items())))


if __name__ == "__main__":
    main()
