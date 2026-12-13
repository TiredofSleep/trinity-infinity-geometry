"""Score every panel of the second cytometry test on the held-out mice (PREREG_2026-12-12_cytometry_second.md), adapted
from ../cytometry/cyto_score.py: LR (decides), RF and kNN, balanced accuracy (cyto_lib.score, unchanged); random = the
mean over its 5 draws. The classifiers train on at most 2,000 cells per population of the training mice (seed 20261212)
and are tested on every gated cell of the held-out mice in a kept population. Also recorded per panel:
  - the near-duplicate count (the author's addition): marker pairs at Pearson r >= 0.8 on the selection subsample, or
    measuring the same target (c2_lib.near_duplicates);
  - for frozen and hybrid, the knife-edge pair coverage (share of population pairs with a sharp cut), as in Levine.

  python -I c2_score.py                        (writes c2_scores.json and c2_score.log here)
  python -I c2_score.py --data=DIR --dir=DIR   (the smoke test)
"""
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c2_lib as K  # noqa: E402

L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
CLFS = ("lr", "rf", "knn")


def main():
    P, O = K.read_all(DIR, "c2_panels"), K.read_all(DIR, "c2_outside")
    log = open(os.path.join(DIR, "c2_score.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: c2_score")
    d, info = K.load(DATA, say)
    res = {"_load": {K.NAME: info}}
    for f, (itr, ite) in enumerate(K.folds(d)):
        key = f"{K.NAME}|{f}"
        if key not in P:
            say(f"{key}: no panels; skipped")
            continue
        t0 = time.time()
        tr, te, types = K.fold_data(d, itr, ite)
        assert types == P[key]["types"], f"{key}: kept populations differ from the panel run"
        ctr = tr[K.draw(d["y"][tr], K.CAP_CLF, K.SEED)]
        sub = tr[K.draw(d["y"][tr], K.CAP_SEL, K.SEED)]
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        Xsub = d["X"][sub]
        names = d["markers"]
        panels = {n: dict(P[key]["panels"][str(n)]) for n in K.BUDGETS}
        for m, by_n in O.get(key, {}).get("sel", {}).items():
            for n, p in by_n.items():
                panels[int(n)][m] = p
        out = dict(n_clf_train=int(len(ctr)), n_test=int(len(te)), acc={}, pair_cover={}, near_dup={})
        grid = np.quantile(Xsub, np.linspace(0.02, 0.98, 32), axis=0)
        pairs, D = L.pair_sharpness(Xsub, d["y"][sub], types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        for n in K.BUDGETS:
            for m, p in panels[n].items():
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
            say(f"  {key} {n} markers, LR: " + ", ".join(f"{m} {out['acc'][m][str(n)]['lr']:.3f}"
                                                        for m in sorted(panels[n])))
        out["sec"] = time.time() - t0
        out["peak_gb"] = L.peak_memory_gb()
        res[key] = out
        L.save_json(res, os.path.join(DIR, "c2_scores.json"))
        say(f"{key}: {out['n_clf_train']} training cells, {out['n_test']} test cells; {out['sec']:.0f} s; "
            f"peak {out['peak_gb']:.1f} GB")
    L.save_json(res, os.path.join(DIR, "c2_scores.json"))


if __name__ == "__main__":
    main()
