"""The in-process rivals of the human spatial test (PREREG_2026-12-11_human_spatial.md), as run in the cytometry test
(../cytometry/cyto_lib.py and cyto_outside.py, with its amendments A2-A3 of 11 December 2026), on the log-normalized
values every method sees:
  mrmr               mutual-information relevance minus mean absolute correlation (cyto_lib.mrmr);
  sepsolve           SepSolve's own tuning workflow on a HiGHS port of its LP (../prior_methods/competitors.py);
  phenotype_cover    PhenotypeCover GreedyPC: fit body without scikit-learn's removed helpers; panel size through the
                     coverage, as in the authors' experiments (A2);
  hopkins_cellcover  Johns Hopkins CellCover: one covering per population (Gurobi), binarization threshold chosen by the
                     same inner split SepSolve gets (70/30, macro-F1 of LR), joined round-robin over populations (A3).
Differences from the cytometry runs, fixed at registration:
  - the Hopkins thresholds are in log1p units, (0, 0.5, 1.0, 1.5, 2.0, 2.5); 0 is the package's default;
  - Gurobi stops each population's covering after 120 s and keeps its best solution (recorded), so one hard population
    cannot stall a fold; a population with no solution by then is unsolved, as in A3(b).
SCMER is not run here: on cytometry it took 5 to 10 minutes per panel with 32 markers, and its cost grows with the
number of cells and genes.
"""
import numpy as np

HOPKINS_THRESHOLDS = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5)
HOPKINS_TIME_LIMIT = 120
PC_MAX_COVERAGE = 100


def mrmr(X, y, n):
    from sklearn.feature_selection import mutual_info_classif
    rel = mutual_info_classif(X, y, random_state=0)
    rel = rel / (rel.max() + 1e-12)
    R = np.abs(np.nan_to_num(np.corrcoef(X.T)))
    ch = [int(rel.argmax())]
    while len(ch) < n:
        s = rel - R[:, ch].mean(1)
        s[ch] = -np.inf
        ch.append(int(s.argmax()))
    return ch, {}


def sepsolve(X, y, n):
    from competitors import sepsolve_tuned          # ../prior_methods on sys.path (set by the caller)
    panel, c = sepsolve_tuned(np.asarray(X, dtype=np.float64), np.asarray(y), n)
    return [int(i) for i in panel], dict(c=float(c))


def phenotype_cover(X, y, n):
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
    else:
        c = max(sizes, key=lambda k: (sizes[k], -k))
    p = [int(i) for i in g.select(c, max_iters=n)]
    return p, dict(coverage=int(c), uncapped_size=int(sizes[c]), incomplete_pairs=int(g.n_pairs_with_incomplete_cover_))


def _hopkins_per_population(X, y, names, thr, min_size=3, alpha=0.05):
    import gurobipy
    from CellCover import SensList, binarization, covering, getCoveringVariables, weight
    gurobipy.setParam("Threads", 2)
    gurobipy.setParam("OutputFlag", 0)
    data = binarization(mat=np.asarray(X, dtype=np.float64), binarization_threshold=thr)
    cts = np.array(sorted(set(y)))
    gene = np.array(names)
    sens = SensList(mat=data, CellTypeLabels=np.asarray(y), CellTypeNames=cts)
    per, unsolved, limited = {}, {}, []
    for ct in cts:
        Xc, w, g = weight(mat=data, sens=sens, CellTypeLabels=np.asarray(y), CellTypeNames=cts, ct=ct, gene=gene,
                          top_num_gene=min(6000, len(names)))
        if Xc.shape[1] < min_size:
            per[str(ct)], unsolved[str(ct)] = [], f"{Xc.shape[1]} genes pass the weight filter"
            continue
        cov = covering(Z=Xc, minSize=min_size, alpha=alpha, weights=w, output=0, timeLimit=HOPKINS_TIME_LIMIT)
        if cov.Status == gurobipy.GRB.TIME_LIMIT:
            limited.append(str(ct))
        if cov.SolCount == 0:
            per[str(ct)], unsolved[str(ct)] = [], f"no covering (Gurobi status {cov.Status})"
            continue
        chosen = [str(m) for m in np.ravel(getCoveringVariables(cov, ngenes=len(g), geneNames=g, nlevels=1))]
        wt = {str(gg): float(ww) for gg, ww in zip(np.ravel(g), np.ravel(w))}
        per[str(ct)] = sorted(chosen, key=lambda m: (wt.get(m, np.inf), m))
    return per, unsolved, limited


def _round_robin(per, n, names):
    pos = {g: i for i, g in enumerate(names)}
    out, ptr = [], {k: 0 for k in per}
    while len(out) < n and any(ptr[k] < len(per[k]) for k in per):
        for k in sorted(per):
            while ptr[k] < len(per[k]) and pos[per[k][ptr[k]]] in out:
                ptr[k] += 1
            if ptr[k] < len(per[k]):
                out.append(pos[per[k][ptr[k]]])
                ptr[k] += 1
            if len(out) == n:
                break
    return out


def hopkins_cellcover(X, y, n, names, cache=None):
    """cache (a dict kept for one fold's selection subsample) holds each threshold's per-population coverings, which do
    not depend on n, so the three panel sizes share them"""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    from sklearn.model_selection import train_test_split
    cache = {} if cache is None else cache
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
    best, best_t = -1.0, None
    for t in HOPKINS_THRESHOLDS:
        if ("inner", t) not in cache:
            cache[("inner", t)] = _hopkins_per_population(Xa, ya, names, t)
        p = _round_robin(cache[("inner", t)][0], n, names)
        if not p:
            continue
        f1 = f1_score(yb, LogisticRegression(max_iter=1200).fit(Xa[:, p], ya).predict(Xb[:, p]), average="macro")
        if f1 > best:
            best, best_t = f1, t
    assert best_t is not None, "no binarization threshold gave any covering gene"
    if ("all", best_t) not in cache:
        cache[("all", best_t)] = _hopkins_per_population(X, y, names, best_t)
    per, unsolved, limited = cache[("all", best_t)]
    return _round_robin(per, n, names), dict(threshold=best_t, inner_f1=best, unsolved=unsolved,
                                              time_limited=limited, per_population={k: len(v) for k, v in per.items()})


RIVALS = {"mrmr": lambda X, y, n, names: mrmr(X, y, n),
          "sepsolve": lambda X, y, n, names: sepsolve(X, y, n),
          "phenotype_cover": lambda X, y, n, names: phenotype_cover(X, y, n),
          "hopkins_cellcover": hopkins_cellcover}      # called with cache= by human_outside.py
