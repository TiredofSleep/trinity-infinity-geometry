"""Score every panel of the cytometry test on the held-out donor (PREREG_2026-12-10_cytometry.md): LR (decides), RF and
kNN, balanced accuracy; random = mean over its 5 draws. The classifiers train on at most 2,000 cells per population of
the training donor (seed 20261210) and are tested on every gated cell of the other donor in a kept population.
Also records, per frozen and hybrid panel, the knife-edge pair coverage (share of population pairs with a sharp cut).

  python -I cyto_score.py levine32                       (writes cyto_scores.json and cyto_score.log)
  python -I cyto_score.py --data=DIR --dir=DIR levine32  (the smoke test)
"""
import glob
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402

L = C.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
CLFS = ("lr", "rf", "knn")


def read(prefix):
    out = {}
    for p in sorted(glob.glob(os.path.join(DIR, prefix + "*.json"))):
        for k, v in json.load(open(p)).items():
            if k != "_load":
                assert k not in out, f"{k} in two {prefix} files"
                out[k] = v
    return out


def main():
    name = sys.argv[1]
    assert name in C.DATASETS, f"name a dataset from {list(C.DATASETS)}"
    P, O = read("cyto_panels"), read("cyto_outside")
    log = open(os.path.join(DIR, "cyto_score.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: cyto_score {name}")
    d, info = C.load(name, DATA, say)
    res = {"_load": {name: info}}
    for f, (itr, ite) in enumerate(C.folds(name, d)):
        key = f"{name}|{f}"
        if key not in P:
            say(f"{key}: no panels; skipped")
            continue
        t0 = time.time()
        tr, te, types = C.fold_data(d, itr, ite)
        assert types == P[key]["types"], f"{key}: kept populations differ from the panel run"
        ctr = tr[C.draw(d["y"][tr], C.CAP_CLF, C.SEED)]
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        names = d["markers"]
        panels = {n: dict(P[key]["panels"][str(n)]) for n in C.BUDGETS}
        for m, by_n in O.get(key, {}).get("sel", {}).items():
            for n, p in by_n.items():
                panels[int(n)][m] = p
        out = dict(n_clf_train=int(len(ctr)), n_test=int(len(te)), acc={}, pair_cover={})
        grid = np.quantile(d["X"][tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]], np.linspace(0.02, 0.98, 32), axis=0)
        sub = tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]
        pairs, D = L.pair_sharpness(d["X"][sub], d["y"][sub], types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        for n in C.BUDGETS:
            for m, p in panels[n].items():
                draws = p if m == "random" else [p]
                acc = {c: float(np.mean([C.score(Xtr, ytr, Xte, yte, [names.index(g) for g in q], c) for q in draws]))
                       for c in CLFS}
                out["acc"].setdefault(m, {})[str(n)] = acc
                if m in ("frozen", "hybrid"):
                    out["pair_cover"].setdefault(m, {})[str(n)] = float(sep[[names.index(g) for g in p]].any(0).mean())
            say(f"  {key} {n} markers, LR: " + ", ".join(f"{m} {out['acc'][m][str(n)]['lr']:.3f}"
                                                        for m in sorted(panels[n])))
        out["sec"] = time.time() - t0
        res[key] = out
        L.save_json(res, os.path.join(DIR, "cyto_scores.json"))
        say(f"{key}: {out['n_clf_train']} training cells, {out['n_test']} test cells; {out['sec']:.0f} s")
    L.save_json(res, os.path.join(DIR, "cyto_scores.json"))


if __name__ == "__main__":
    main()
