"""Panels of the cytometry test made by published packages (PREREG_2026-12-10_cytometry.md), on the same selection
subsample as cyto_panels.py (<= 500 cells per population of the training donor), at 4, 6, 8 and 12 markers:
  phenotype_cover   PhenotypeCover (pip phenotype-cover; Hasanaj et al. 2022), GreedyPC with its defaults;
  hopkins_cellcover CellCover (pip CellCover; Ji et al., eLife 2025; Gurobi), one covering panel per population,
                    binarization threshold chosen by its own inner split, joined round-robin over populations;
  scmer             SCMER (pip scmer; Liang et al. 2021), UmapL1 tuned to n markers (labels unused).
A package that is not installed is recorded as such, and its arm is absent. Calls follow each package's README; any
change made after installing a package is a dated amendment in the PREREG, made before any accuracy is read
(amendments A2-A4 of 11 December 2026: PhenotypeCover's fit body without scikit-learn's removed helpers, and its panel
size set through the coverage as in the authors' experiments; Hopkins top_num_gene = min(6000, markers), unsolvable
populations recorded, Gurobi on 2 threads; SCMER tuned up to lasso 1 and cut by its own weights).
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
PC_MAX_COVERAGE = 100                            # the coverage scan's ceiling (amendment A2)


def phenotype_cover(X, y, n, names):
    """GreedyPC with its defaults (ordered pairs, multiplier None).
    A2(a): GreedyPC.fit calls scikit-learn helpers removed in 1.6-1.8 (_get_tags, _validate_data(force_all_finite=)),
    so the body of fit runs here, the package's own pairwise_differences on the same inputs, without that input check.
    A2(b): the panel size is set through the coverage, as in the authors' experiments (coverage 1-19, multiplier None):
    the smallest integer coverage whose uncapped greedy picks >= n markers, then select(coverage, max_iters=n)."""
    from phenotype_cover import GreedyPC, pairwise_differences
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y)
    assert np.isfinite(X).all()
    g = GreedyPC(ordered=True, verbose=False)
    g.n_samples_, g.n_features_ = X.shape
    g.classes_ = np.unique(y)
    g.n_classes_ = len(g.classes_)
    g.n_class_pairs_ = g.n_classes_ * (g.n_classes_ - 1)
    g.M_, g.index_to_pair_ = pairwise_differences(X, y, classes=g.classes_, ordered=True, operation=g.operation)
    sizes = {}
    for c in range(1, PC_MAX_COVERAGE + 1):
        sizes[c] = len(g.select(c, max_iters=0))
        if sizes[c] >= n:
            break
    else:                                            # no coverage reaches n: the largest selection, completed later
        c = max(sizes, key=lambda k: (sizes[k], -k))
    p = [int(i) for i in g.select(c, max_iters=n)]
    return p, dict(coverage=int(c), uncapped_size=int(sizes[c]), incomplete_pairs=int(g.n_pairs_with_incomplete_cover_))


def _hopkins_per_population(X, y, names, thr, min_size=3, alpha=0.05):
    """the README pipeline, once per population; each population's markers ordered by weight (most specific first)."""
    import gurobipy
    from CellCover import SensList, binarization, covering, getCoveringVariables, weight
    gurobipy.setParam("Threads", 2)                  # A3(c): gentle compute
    gurobipy.setParam("OutputFlag", 0)
    data = binarization(mat=np.asarray(X, dtype=np.float64), binarization_threshold=thr)
    cts = np.array(sorted(set(y)))
    gene = np.array(names)
    sens = SensList(mat=data, CellTypeLabels=np.asarray(y), CellTypeNames=cts)
    per, unsolved = {}, {}
    for ct in cts:
        Xc, w, g = weight(mat=data, sens=sens, CellTypeLabels=np.asarray(y), CellTypeNames=cts, ct=ct, gene=gene,
                          top_num_gene=min(6000, len(names)))          # A3(a): the default 6000 needs >= 6000 features
        if Xc.shape[1] < min_size:                   # A3(b): no covering can exist
            per[str(ct)], unsolved[str(ct)] = [], f"{Xc.shape[1]} markers pass the weight filter"
            continue
        cov = covering(Z=Xc, minSize=min_size, alpha=alpha, weights=w, output=0)
        if cov.SolCount == 0:                        # A3(b): infeasible (or no solution found)
            per[str(ct)], unsolved[str(ct)] = [], f"no covering (Gurobi status {cov.Status})"
            continue
        chosen = [str(m) for m in np.ravel(getCoveringVariables(cov, ngenes=len(g), geneNames=g, nlevels=1))]
        wt = {str(gg): float(ww) for gg, ww in zip(np.ravel(g), np.ravel(w))}
        per[str(ct)] = sorted(chosen, key=lambda m: (wt.get(m, np.inf), m))
    return per, unsolved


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
        p = _round_robin(_hopkins_per_population(Xa, ya, names, t)[0], n, names)
        if not p:
            continue
        f1 = f1_score(yb, LogisticRegression(max_iter=1200).fit(Xa[:, p], ya).predict(Xb[:, p]), average="macro")
        if f1 > best:
            best, best_t = f1, t
    assert best_t is not None, "no binarization threshold gave any covering marker"
    per, unsolved = _hopkins_per_population(X, y, names, best_t)
    return _round_robin(per, n, names), dict(threshold=best_t, inner_f1=best, unsolved=unsolved,
                                              per_population={k: len(v) for k, v in per.items()})


SCMER_MAX_LASSO = 1.0                            # A4: the default ceiling (0.01) cannot reach small panels on 32 markers


def scmer(X, y, n, names):
    """A4: tune over lasso in [1e-8, 1] (the default range is [1e-8, 1e-2]); more than n nonzero weights after tuning ->
    SCMER's own cut (get_mask(target_n_features=n), its n largest weights); the panel is listed by weight, largest
    first. In-process (n_threads=1) with 4 torch threads: same result, bounded load."""
    import torch
    from scmer import UmapL1
    torch.set_num_threads(4)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        model = UmapL1.tune(target_n_features=n, X=np.asarray(X, dtype=np.float32), max_lasso=SCMER_MAX_LASSO,
                            n_threads=1, verbosity=0)
    w = np.ravel(np.asarray(model.w))
    k = int((w > 0).sum())
    mask = np.ravel(np.asarray(model.get_mask(target_n_features=n) if k > n else model.get_mask())).astype(bool)
    idx = np.where(mask)[0]
    msgs = sorted(set(str(c.message)[:90] for c in caught if "SCMER" in str(c.filename) or "scmer" in str(c.filename)))
    return [int(i) for i in idx[np.argsort(-w[idx], kind="stable")]], dict(n_nonzero=k, lasso=float(model._lasso),
                                                                           warnings=msgs)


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
