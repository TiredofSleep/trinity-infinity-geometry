"""Panels of the cytometry test made by published packages (PREREG_2026-12-10_cytometry.md), on the same selection
subsample as cyto_panels.py (<= 500 cells per population of the training donor), at 4, 6, 8 and 12 markers:
  phenotype_cover   PhenotypeCover (pip phenotype-cover; Hasanaj et al. 2022), GreedyPC with its defaults;
  hopkins_cellcover CellCover (pip CellCover; Ji et al., eLife 2025; Gurobi), one covering panel per population,
                    binarization threshold chosen by its own inner split, joined round-robin over populations;
  scmer             SCMER (pip scmer; Liang et al. 2021), UmapL1 tuned to n markers (labels unused).
A package that is not installed is recorded as such, and its arm is absent. Calls follow each package's README; any
change made after installing a package is a dated amendment in the PREREG, made before any accuracy is read.
Resumable per fold and method.

  python -I cyto_outside.py levine32                       (writes cyto_outside.json and cyto_outside.log)
  python -I cyto_outside.py --data=DIR --dir=DIR levine32  (the smoke test)
"""
import importlib.util
import json
import os
import sys
import time
import traceback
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
PACKAGES = {"phenotype_cover": "phenotype_cover", "hopkins_cellcover": "CellCover", "scmer": "scmer"}
THRESHOLDS = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)     # arcsinh units, for the Hopkins binarization
PC_COVERAGE = 10 ** 6                            # large, so GreedyPC runs for max_iters = n steps


def phenotype_cover(X, y, n, names):
    from phenotype_cover import GreedyPC
    gpc = GreedyPC(ordered=True, verbose=False)
    gpc.fit(np.asarray(X, dtype=np.float64), np.asarray(y))
    return [int(i) for i in gpc.select(PC_COVERAGE, max_iters=n)], {}


def _hopkins_per_population(X, y, names, thr, min_size=3, alpha=0.05):
    """the README pipeline, once per population; each population's markers ordered by weight (most specific first)."""
    from CellCover import SensList, binarization, covering, getCoveringVariables, weight
    data = binarization(mat=np.asarray(X, dtype=np.float64), binarization_threshold=thr)
    cts = np.array(sorted(set(y)))
    gene = np.array(names)
    sens = SensList(mat=data, CellTypeLabels=np.asarray(y), CellTypeNames=cts)
    per = {}
    for ct in cts:
        Xc, w, g = weight(mat=data, sens=sens, CellTypeLabels=np.asarray(y), CellTypeNames=cts, ct=ct, gene=gene)
        cov = covering(Z=Xc, minSize=min_size, alpha=alpha, weights=w)
        chosen = [str(m) for m in np.ravel(getCoveringVariables(cov, ngenes=len(g), geneNames=g, nlevels=1))]
        wt = {str(gg): float(ww) for gg, ww in zip(np.ravel(g), np.ravel(w))}
        per[str(ct)] = sorted(chosen, key=lambda m: (wt.get(m, np.inf), m))
    return per


def _round_robin(per, n, names):
    out, ptr = [], {k: 0 for k in per}
    while len(out) < n and any(ptr[k] < len(per[k]) for k in per):
        for k in sorted(per):
            while ptr[k] < len(per[k]) and names.index(per[k][ptr[k]]) in out:
                ptr[k] += 1
            if ptr[k] < len(per[k]):
                out.append(names.index(per[k][ptr[k]]))
                ptr[k] += 1
            if len(out) == n:
                break
    return out


def hopkins_cellcover(X, y, n, names):
    """threshold chosen by the same inner workflow SepSolve gets (70/30 split, macro-F1 of LR), then all cells."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    from sklearn.model_selection import train_test_split
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
    best, best_t = -1.0, None
    for t in THRESHOLDS:
        p = _round_robin(_hopkins_per_population(Xa, ya, names, t), n, names)
        if not p:
            continue
        f1 = f1_score(yb, LogisticRegression(max_iter=1200).fit(Xa[:, p], ya).predict(Xb[:, p]), average="macro")
        if f1 > best:
            best, best_t = f1, t
    per = _hopkins_per_population(X, y, names, best_t)
    return _round_robin(per, n, names), dict(threshold=best_t, inner_f1=best,
                                              per_population={k: len(v) for k, v in per.items()})


def scmer(X, y, n, names):
    from scmer import UmapL1
    model = UmapL1.tune(target_n_features=n, X=np.asarray(X, dtype=np.float32))
    mask = np.asarray(model.get_mask()).astype(bool)
    return [int(i) for i in np.where(mask)[0]], dict(n_mask=int(mask.sum()))


METHODS = {"phenotype_cover": phenotype_cover, "hopkins_cellcover": hopkins_cellcover, "scmer": scmer}


def main():
    name = sys.argv[1]
    assert name in C.DATASETS, f"name a dataset from {list(C.DATASETS)}"
    out = os.path.join(DIR, "cyto_outside.json")
    done = json.load(open(out)) if os.path.exists(out) else {}
    log = open(os.path.join(DIR, "cyto_outside.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    have = {m: importlib.util.find_spec(p) is not None for m, p in PACKAGES.items()}
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: cyto_outside {name}; installed: {have}")
    d, info = C.load(name, DATA, say)
    done.setdefault("_load", {})[name] = info
    for f, (itr, ite) in enumerate(C.folds(name, d)):
        key = f"{name}|{f}"
        entry = done.setdefault(key, dict(sel={}, notes={}, sec={}, errors={}, short={}))
        tr, te, types = C.fold_data(d, itr, ite)
        sub = tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]
        X = np.ascontiguousarray(d["X"][sub])
        y = d["y"][sub]
        names = d["markers"]
        mk = L.marker_order(X, y, types)
        for m, fn in METHODS.items():
            if not have[m]:
                entry["errors"].setdefault(m, "not installed")
                continue
            for n in C.BUDGETS:
                if str(n) in entry["sel"].get(m, {}):
                    continue
                guard.check()
                t0 = time.time()
                try:
                    p, note = fn(X, y, n, names)
                except Exception:                                   # recorded, never hidden
                    entry["errors"][f"{m}|{n}"] = traceback.format_exc(limit=3)[-1500:]
                    say(f"  {key} {m} {n}: FAILED ({entry['errors'][f'{m}|{n}'].splitlines()[-1]})")
                    continue
                if len(p) != n:                                     # short or long: completed by markers order
                    entry["short"][f"{m}|{n}"] = len(p)
                    p = C.fill(p, n, mk(n + len(p)))
                entry["sel"].setdefault(m, {})[str(n)] = [names[i] for i in p]
                entry["notes"].setdefault(m, {})[str(n)] = note
                entry["sec"].setdefault(m, {})[str(n)] = time.time() - t0
                L.save_json(done, out)
                say(f"  {key} {m} {n} markers: {time.time() - t0:.0f} s"
                    + (f" (returned {entry['short'][f'{m}|{n}']}, completed by markers)" if f"{m}|{n}" in entry["short"] else ""))
        L.save_json(done, out)


if __name__ == "__main__":
    main()
