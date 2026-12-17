"""Shared pieces of the steel follow-up (PREREG_2026-12-13_steel_followup.md, registered ab10afe; pick b02c74c).

The arms (benchmark arms only; the package does not change):
  frozen  ProofPanel(X, y, delta 0.7).greedy(n), which is select(n, exact_up_to=0), as in H51 and H53
  A       split catch-all classes (split_classes): standardize on the selection data; for each class with >= 30
          samples, k-means k = 2, 3, 4 (n_init 10, random_state = the split's seed), silhouette on <= 2,000 of the
          class's samples; take the best k whose silhouette is >= 0.25 and whose parts all hold >= 15 samples, else the
          class stays whole; ProofPanel on the parts, every item between two parts of one class at weight 0
  B       equal weight per unordered class pair: every item of the pair {A, B}, in either direction, weighs
          1 / (n_A + n_B)
Both reuse the package's items. ProofPanel lays its items out in blocks, one per ordered class pair (a, b), a != b,
classes in sorted order, each block holding class a's samples at weight 1 / n_a (blocks() rebuilds this layout and
checks that it reproduces the package's weights exactly). B changes only those weights; A changes the labels, then
zeroes the blocks between parts of one class. Everything else (cuts, floor, the 1% switch, the greedy) is the
package's, so with no class split A is frozen, and with every class the same size B is frozen.

"The split's seed" is the seed that draws the split's selection data: H53's and H51's split seeds (steel,
RT-IoT2022, TEP), the fold number (Mice Protein), the earlier tests' own seeds (Levine: cyto_lib.SEED; plaque and
skin: atlas_lib.SEED, which draws their selection subsamples).

Rivals and scoring are H53's (../hsi/run_hsi.py: score; ../fields/data.py: sample), with two guards for measurements
that are constant on the selection data (found by sf_smoke.py; steel and TEP have none, RT-IoT2022's flow flags may):
  mrmr_h53  run_hsi.mrmr with a constant measurement's correlations counted as 0 (np.nan_to_num, as the package's and
            cyto_lib's mRMR do); run_hsi.mrmr picks a constant measurement whenever one is present, because a NaN
            score wins argmax
  sfs_h53   run_hsi.sfs_lda, but a candidate whose LDA cannot be fit in any of the 3 folds (a constant measurement
            alone: no within-class spread) scores NaN and is skipped, as scikit-learn already scores a candidate that
            fails in some folds; run_hsi.sfs_lda stops with an error instead
Where nothing is constant each equals H53's function (checked in sf_smoke.py, and on steel against H53's results).

The readers apply the registered read check: measurement columns missing in more than 10% of rows are dropped, then
rows with any missing value; classes under 30 samples are dropped with their samples; the dataset fails unless at
least 20 measurements and 6 classes of 30 remain.
"""
import os
import re
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
for sub in ("fields", "hsi", "atlas"):
    sys.path.insert(0, os.path.join(BENCH, sub))
import atlas_lib as AL  # noqa: E402  (the repo's orthojump on sys.path; 2 BLAS threads; low_priority, Guard)

import numpy as np  # noqa: E402

from orthojump import ProofPanel  # noqa: E402

DATA_DIR = os.path.join(AL.DATA_DIR, "steelfix")
DELTA = 0.7
CAP = 300
K_RANGE, SIL_MIN, PART_MIN, CLASS_MIN, SIL_SAMPLE = (2, 3, 4), 0.25, 15, 30, 2000
MISS_COL, MIN_MEAS, MIN_CLASSES = 0.10, 20, 6
ALL_ARMS = ("frozen", "A", "B", "mrmr", "sfs_lda", "anova_f", "mutual_info", "random", "switch")
N_RANDOM = 10


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.generic):
        return x.item()
    return x


# ---------------------------------------------------------------- the candidates

def blocks(pp):
    """the package's item layout: [(a, b, start, stop)] per ordered class pair, and the class sizes; checks that the
    layout reproduces the package's weights exactly"""
    sizes = [int((pp._y == c).sum()) for c in pp.classes]
    out, pos = [], 0
    for a in range(len(pp.classes)):
        for b in range(len(pp.classes)):
            if a != b:
                out.append((a, b, pos, pos + sizes[a]))
                pos += sizes[a]
    assert pos == pp.C.shape[1] == len(pp.w), "item layout differs from the package's"
    w = np.concatenate([np.full(s1 - s0, 1.0 / sizes[a]) for a, b, s0, s1 in out])
    assert np.array_equal(w, pp.w), "item weights differ from the package's"
    return out, sizes


def weights_b(pp):
    bl, sizes = blocks(pp)
    return np.concatenate([np.full(s1 - s0, 1.0 / (sizes[a] + sizes[b])) for a, b, s0, s1 in bl])


def moved_share(w0, w1):
    """the share of the objective's weight that moves: half the summed absolute difference of the normalized weights"""
    return float(0.5 * np.abs(w0 / w0.sum() - w1 / w1.sum()).sum())


def standardize(X):
    X = np.asarray(X, dtype=np.float64)
    mu, sd = X.mean(0), X.std(0)
    return np.where(sd > 0, (X - mu) / np.where(sd > 0, sd, 1.0), 0.0)


def split_classes(X, y, seed):
    """candidate A's labels: (parts, parent, diag). parts[i] is sample i's part label (its class's label when the class
    stays whole); parent maps every part label to its class; diag records each tried class's silhouettes and the
    split taken."""
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    Z = standardize(X)
    y = np.asarray(y).astype(str)
    parts = y.astype(object).copy()
    parent = {c: c for c in set(y)}
    diag = {}
    for c in sorted(set(y)):
        ix = np.where(y == c)[0]
        if len(ix) < CLASS_MIN:
            continue
        tried = []
        for k in K_RANGE:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                lab = KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(Z[ix])
            if len(set(lab)) < 2:
                tried.append((-1.0, k, lab))
                continue
            sil = silhouette_score(Z[ix], lab, sample_size=SIL_SAMPLE if len(ix) > SIL_SAMPLE else None,
                                   random_state=seed)
            tried.append((float(sil), k, lab))
        take = None
        for sil, k, lab in sorted(tried, key=lambda t: (-t[0], t[1])):
            if sil >= SIL_MIN and np.bincount(lab).min() >= PART_MIN:
                take = (sil, k, lab)
                break
        diag[c] = dict(n=int(len(ix)), silhouettes={str(k): round(s, 4) for s, k, _ in tried})
        if take is not None:
            sil, k, lab = take
            for j in range(k):
                name = f"{c}~{j}"
                assert name not in parent, f"part label {name} collides with a class"
                parent[name] = c
            parts[ix] = [f"{c}~{j}" for j in lab]
            diag[c].update(split=k, silhouette=round(sil, 4), parts=[int(v) for v in np.bincount(lab)])
    return parts.astype(str), parent, diag


def candidate_a(X, y, budgets, seed, names=None, delta=DELTA):
    """{n: panel} for candidate A, and its diagnostics (None for the panels when no class split: A is frozen then)"""
    parts, parent, diag = split_classes(X, y, seed)
    split = sorted(str(c) for c, d in diag.items() if "split" in d)
    if not split:
        return None, dict(split=[], tried=diag)
    pp = ProofPanel(X, parts, names, delta=delta)
    bl, _ = blocks(pp)
    w = pp.w.copy()
    zero = 0
    for a, b, s0, s1 in bl:
        if parent[pp.classes[a]] == parent[pp.classes[b]]:
            w[s0:s1] = 0.0
            zero += s1 - s0
    pp.w = w
    return ({n: [int(g) for g in pp.greedy(n)] for n in budgets},
            dict(split=split, tried=diag, parts=len(pp.classes), items=int(pp.C.shape[1]), zero_items=int(zero)))


def arms_proofpanel(X, y, budgets, seed, names=None, delta=DELTA, switch=False):
    """frozen, A and B (and the package's size switch when asked) on one split's selection data:
    ({arm: {n: panel}}, diagnostics)"""
    pp = ProofPanel(X, y, names, delta=delta)
    w0 = pp.w.copy()
    out = {"frozen": {n: [int(g) for g in pp.greedy(n)] for n in budgets}}
    diag = dict(items=int(pp.C.shape[1]), classes=len(pp.classes))
    if switch:
        out["switch"], diag["switch_ratio"], diag["switch_method"] = {}, {}, {}
        for n in budgets:
            res = pp.select(n, small="mrmr")
            out["switch"][n] = [int(names.index(g)) if names is not None else int(g) for g in res.chosen]
            diag["switch_ratio"][n] = res.ratio
            diag["switch_method"][n] = res.method
    wb = weights_b(pp)
    pp.w = wb
    out["B"] = {n: [int(g) for g in pp.greedy(n)] for n in budgets}
    pp.w = w0
    _, sizes = blocks(pp)
    diag["B"] = dict(size_ratio=float(max(sizes) / min(sizes)), moved_share=moved_share(w0, wb),
                     same_as_frozen=all(out["B"][n] == out["frozen"][n] for n in budgets))
    a_panels, diag["A"] = candidate_a(X, y, budgets, seed, names, delta)
    out["A"] = a_panels if a_panels is not None else {n: list(out["frozen"][n]) for n in budgets}
    diag["A"]["same_as_frozen"] = all(out["A"][n] == out["frozen"][n] for n in budgets)
    return out, diag


# ---------------------------------------------------------------- rivals (H53's)

def mrmr_h53(X, y, k, mi):
    """run_hsi.mrmr, with a constant measurement's correlations counted as 0 (see the module note)"""
    with np.errstate(all="ignore"):
        C = np.abs(np.nan_to_num(np.corrcoef(np.asarray(X, dtype=np.float64).T)))
    sel = [int(np.argmax(mi))]
    while len(sel) < k:
        s = mi - C[:, sel].mean(1)
        s[sel] = -np.inf
        sel.append(int(np.argmax(s)))
    return sel


def sfs_h53(X, y, k):
    """run_hsi.sfs_lda (forward search with LDA, 3-fold CV, balanced accuracy), with a candidate whose LDA cannot be
    fit in any fold scored NaN and skipped (see the module note)"""
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    sel, rest = [], list(range(X.shape[1]))
    cv = StratifiedKFold(3, shuffle=True, random_state=0)
    for _ in range(k):
        best, bs = None, -1
        for j in rest:
            try:
                s = cross_val_score(LinearDiscriminantAnalysis(), X[:, sel + [j]], y, cv=cv,
                                    scoring='balanced_accuracy').mean()
            except ValueError:
                s = float("nan")
            if s > bs:
                best, bs = j, s
        assert best is not None, "no candidate could be fit"
        sel.append(best)
        rest.remove(best)
    return sel


def rival_orders(Xs, ys, kmax, arms):
    """H53's orders, computed as there: ANOVA F, mutual information, mRMR, SFS-LDA"""
    from sklearn.feature_selection import f_classif, mutual_info_classif
    out = {}
    if {"anova_f", "mutual_info", "mrmr"} & set(arms):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            F, _ = f_classif(Xs, ys)
        F = np.nan_to_num(F)
        mi = mutual_info_classif(Xs, ys, random_state=0)
        out["anova_f"] = [int(i) for i in np.argsort(-F)[:kmax]]
        out["mutual_info"] = [int(i) for i in np.argsort(-mi)[:kmax]]
        out["mrmr"] = mrmr_h53(Xs, ys, kmax, mi)
    if "sfs_lda" in arms:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out["sfs_lda"] = [int(i) for i in sfs_h53(Xs, ys, kmax)]
    return {m: o for m, o in out.items() if m in arms}


def score(Xtr, ytr, Xte, yte, panel, clf):
    import run_hsi
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(run_hsi.score(Xtr, ytr, Xte, yte, list(panel), clf))


def sample(X, y, cap, rng):
    import data as FD          # ../fields/data.py, as H51 and H53 imported it
    return FD.sample(X, y, cap, rng)


# ---------------------------------------------------------------- data (the read check)

def drop_small(X, y, groups=None, say=print):
    keep_cls = [c for c in sorted(set(y)) if (y == c).sum() >= CLASS_MIN]
    gone = {str(c): int((y == c).sum()) for c in sorted(set(y)) if c not in keep_cls}
    if gone:
        say(f"  classes under {CLASS_MIN} samples dropped with their samples: {gone}")
    m = np.isin(y, keep_cls)
    return X[m], y[m], (None if groups is None else groups[m])


def read_check(name, X, y, names, say=print):
    cls = {str(c): int((y == c).sum()) for c in sorted(set(y))}
    ok = X.shape[1] >= MIN_MEAS and sum(v >= CLASS_MIN for v in cls.values()) >= MIN_CLASSES
    say(f"  read check {name}: {X.shape[0]} samples, {X.shape[1]} measurements, {len(cls)} classes {cls}: "
        f"{'PASSES' if ok else 'FAILS'} (>= {MIN_MEAS} measurements and >= {MIN_CLASSES} classes of {CLASS_MIN})")
    return ok, dict(samples=int(X.shape[0]), measurements=int(X.shape[1]), classes=cls, names=list(names), passes=ok)


def missing_rule(df, meas, say=print):
    frac = df[meas].isna().mean()
    drop_cols = [c for c in meas if frac[c] > MISS_COL]
    kept = [c for c in meas if c not in drop_cols]
    rows = df[kept].isna().any(axis=1)
    say(f"  missing values: {int(df[meas].isna().values.sum())} cells; measurement columns missing in more than "
        f"{MISS_COL:.0%} of rows dropped: {drop_cols} ({len(drop_cols)}); then rows with any missing value dropped: "
        f"{int(rows.sum())} of {len(df)}")
    return df.loc[~rows].reset_index(drop=True), kept, dict(dropped_columns=drop_cols, dropped_rows=int(rows.sum()))


def load_steel(data_dir, say=print):
    """UCI Faults.NNA: 27 measurements, then 7 one-hot fault columns; y as H53 built it (the first six columns'
    argmax, 6 = Other_Faults)"""
    raw = np.loadtxt(os.path.join(data_dir, "steel", "Faults.NNA"))
    assert raw.shape[1] == 34, raw.shape
    var = os.path.join(data_dir, "steel", "Faults27x7_var")
    names = open(var, encoding="utf-8", errors="replace").read().split()
    names = names[:27] if len(names) >= 27 else [f"V{i}" for i in range(1, 28)]
    X = raw[:, :27].astype(float)
    oh = raw[:, 27:33]
    y = np.where(oh.sum(1) > 0, oh.argmax(1), 6)
    assert (raw[:, 27:34].sum(1) == 1).all(), "every plate has exactly one fault"
    ok, info = read_check("steel", X, y, names, say)
    return X, y, None, names, info


def load_mice(data_dir, say=print):
    import pandas as pd
    df = pd.read_csv(os.path.join(data_dir, "mice", "data.csv"))
    label, idc, design = "class", "MouseID", ("Genotype", "Treatment", "Behavior")
    assert label in df and idc in df, list(df.columns)[:5]
    meas = [c for c in df.columns if c not in (label, idc) + design]
    nonnum = [c for c in meas if not pd.api.types.is_numeric_dtype(df[c])]
    assert not nonnum, f"non-numeric measurement columns: {nonnum}"
    say(f"mice: {len(df)} rows, {len(meas)} measurement columns (not counted: {idc}, {', '.join(design)}, {label})")
    df, meas, miss = missing_rule(df, meas, say)
    ids = df[idc].astype(str).values
    m = [re.fullmatch(r"(.+)_(\d+)", s) for s in ids]
    if all(m):
        groups = np.array([x.group(1) for x in m])
        say(f"  MouseID identifies rows (mouse_measurement, e.g. {ids[0]}): the mouse is the part before the last '_'")
    else:
        groups = ids
    y = df[label].astype(str).values
    per = {g: set(y[groups == g]) for g in set(groups)}
    assert all(len(v) == 1 for v in per.values()), "a mouse with two classes"
    cnt = np.bincount(np.unique(groups, return_inverse=True)[1])
    say(f"  {len(per)} mice; rows per mouse {int(cnt.min())} to {int(cnt.max())}")
    X = df[meas].to_numpy(dtype=float)
    X, y, groups = drop_small(X, y, groups, say)
    ok, info = read_check("mice", X, y, meas, say)
    info.update(missing=miss, mice=len(set(groups)))
    return X, y, groups, meas, info


def load_rtiot(data_dir, say=print):
    import pandas as pd
    d = os.path.join(data_dir, "rtiot")
    files = [f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))]
    assert len(files) == 1, files
    df = pd.read_csv(os.path.join(d, files[0]))
    label = "Attack_type"
    assert label in df, list(df.columns)[:5]
    ident = [c for c in df.columns if c in ("id", "id.orig_p", "id.resp_p") or c.startswith("Unnamed")]
    cats = [c for c in df.columns if c != label and c not in ident and not pd.api.types.is_numeric_dtype(df[c])]
    meas = [c for c in df.columns if c not in ident + cats + [label]]
    say(f"rtiot: {len(df)} rows; not counted: identifiers {ident}, categories {cats}, the label; "
        f"{len(meas)} numeric measurement columns")
    df, meas, miss = missing_rule(df, meas, say)
    X = df[meas].to_numpy(dtype=float)
    y = df[label].astype(str).values
    X, y, _ = drop_small(X, y, None, say)
    ok, info = read_check("rtiot", X, y, meas, say)
    info.update(missing=miss, identifiers=ident, categories=cats)
    return X, y, None, meas, info


def load_tep(data_dir, say=print):
    """as ../tep/tepdata.py tep(include_all=False), from this machine's copy: 19 classes (faults 3, 9, 15 excluded);
    training runs dXX.dat (d00 stored transposed), test runs dXX_te.dat from sample 161 (normal: all 960)"""
    d = os.path.join(data_dir, "tep")

    def load(f):
        X = np.loadtxt(os.path.join(d, f))
        return X.T if X.shape[0] == 52 else X
    Xs, ys, Xt, yt = [], [], [], []
    for c in [c for c in range(22) if c not in (3, 9, 15)]:
        a, b = load(f"d{c:02d}.dat"), load(f"d{c:02d}_te.dat")
        b = b if c == 0 else b[160:]
        Xs.append(a)
        ys.append(np.full(len(a), c))
        Xt.append(b)
        yt.append(np.full(len(b), c))
    X0, y0, Xt0, yt0 = np.vstack(Xs), np.concatenate(ys), np.vstack(Xt), np.concatenate(yt)
    say(f"tep: training {X0.shape}, test {Xt0.shape}, classes {sorted(set(y0.tolist()))}")
    return X0, y0, Xt0, yt0


# ---------------------------------------------------------------- splits

def splits_random(y, n=5):
    """H53's: StratifiedShuffleSplit(5, test_size 0.5, random_state 0); split s has seed s"""
    from sklearn.model_selection import StratifiedShuffleSplit
    return list(StratifiedShuffleSplit(n, test_size=0.5, random_state=0).split(np.zeros(len(y)), y))


def splits_groups(groups, n=3):
    """groups sorted by id, then dealt in turn to folds 0, 1, 2; fold f tests on its groups, the rest train"""
    order = sorted(set(groups.tolist()))
    fold_of = {g: i % n for i, g in enumerate(order)}
    f = np.array([fold_of[g] for g in groups])
    return [(np.where(f != k)[0], np.where(f == k)[0]) for k in range(n)]


def budgets_for(n_meas, wanted=(4, 6, 8)):
    return tuple(b for b in wanted if b <= n_meas / 3)
