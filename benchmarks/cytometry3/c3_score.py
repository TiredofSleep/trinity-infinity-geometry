"""Score every panel of the third cytometry test on the held-out donors (PREREG_2026-12-13_size_switch.md and its A1),
adapted from ../cytometry2/c2_score.py: LR (decides), RF and kNN, balanced accuracy (cyto_lib.score, unchanged); random
= the mean over its 5 draws. The classifiers train on at most 2,000 cells per population of the training donors (seed
20261213) and are tested on every labelled cell of the held-out donors in a kept population. Also recorded per panel:
  - the near-duplicate count: marker pairs at Pearson r >= 0.8 on the selection subsample, or with the same target
    (c2_lib.near_duplicates);
  - for frozen and hybrid, the knife-edge pair coverage (share of population pairs with a sharp cut).
The switch needs no scoring of its own: its panels are mRMR's and frozen's (c3_summary.py).
Resumable per fold and budget (the held-out sets are large: about 2.5 million cells per fold).

  python -I -B c3_score.py [--hours=H]               (writes c3_scores.json and c3_score.log here)
  python -I -B c3_score.py --data=DIR --dir=DIR      (the smoke test)
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c3_lib as K  # noqa: E402

L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
CLFS = ("lr", "rf", "knn")


def main():
    P = K.read_all(DIR, "c3_panels")
    path = os.path.join(DIR, "c3_scores.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    log = open(os.path.join(DIR, "c3_score.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: c3_score")
    d, info = K.load(DATA, say)
    res["_load"] = {K.NAME: info}
    names = d["markers"]
    for f, (itr, ite) in enumerate(K.folds(d)):
        key = f"{K.NAME}|{f}"
        if key not in P:
            say(f"{key}: no panels; skipped")
            continue
        out = res.setdefault(key, dict(acc={}, pair_cover={}, near_dup={}, sec={}))
        if all(str(n) in out["sec"] for n in K.BUDGETS):
            continue
        tr, te, types = K.fold_data(d, itr, ite)
        assert types == P[key]["types"], f"{key}: kept populations differ from the panel run"
        ctr = tr[K.draw(d["y"][tr], K.CAP_CLF, K.SEED)]
        sub = tr[K.draw(d["y"][tr], K.CAP_SEL, K.SEED)]
        assert len(sub) == P[key]["n_sub"], f"{key}: selection subsample differs from the panel run"
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        Xsub = d["X"][sub]
        out.update(n_clf_train=int(len(ctr)), n_test=int(len(te)))
        grid = np.quantile(Xsub, np.linspace(0.02, 0.98, 32), axis=0)
        pairs, D = L.pair_sharpness(Xsub, d["y"][sub], types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        for n in K.BUDGETS:
            if str(n) in out["sec"]:
                continue
            guard.check()
            t0 = time.time()
            for m, p in P[key]["panels"][str(n)].items():
                draws = p if m == "random" else [p]
                acc = {c: float(np.mean([K.score(Xtr, ytr, Xte, yte, [names.index(g) for g in q], c) for q in draws]))
                       for c in CLFS}
                out["acc"].setdefault(m, {})[str(n)] = acc
                nd = [K.near_duplicates(Xsub, names, q) for q in draws]
                out["near_dup"].setdefault(m, {})[str(n)] = dict(count=float(np.mean([x["count"] for x in nd])),
                                                                 pairs=[x["pairs"] for x in nd] if m == "random"
                                                                 else nd[0]["pairs"])
                if m in ("frozen", "hybrid"):
                    out["pair_cover"].setdefault(m, {})[str(n)] = float(sep[[names.index(g) for g in p]].any(0).mean())
            out["sec"][str(n)] = time.time() - t0
            out["peak_gb"] = L.peak_memory_gb()
            L.save_json(res, path)
            say(f"  {key} {n} markers, LR: " + ", ".join(f"{m} {out['acc'][m][str(n)]['lr']:.3f}"
                                                        for m in sorted(P[key]["panels"][str(n)]))
                + f"; {out['sec'][str(n)]:.0f} s; peak {out['peak_gb']:.1f} GB")
        say(f"{key}: {out['n_clf_train']} training cells, {out['n_test']} test cells; "
            f"{sum(out['sec'].values()):.0f} s")
    L.save_json(res, path)


if __name__ == "__main__":
    main()
