"""Shared pieces of the cytometry test (PREREG_2026-12-10_cytometry.md): the loader, folds, draws, the in-house rivals
and the classifiers. Reuses ../atlas/atlas_lib.py (gentle priority, 2 BLAS threads, Guard, marker_order, pair_sharpness)
and ../prior_methods/competitors.py (SepSolve's own tuning workflow on a HiGHS port of its LP).

Data come as one .npz per dataset, written once by fetch_levine.py from the downloaded file and checked there:
  X (cells x channels, raw values), channels, markers, marker_class ("type" / "state" / "none"), population
  ("unassigned" for ungated cells), donor.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "atlas"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "prior_methods"))
import atlas_lib as AL  # noqa: E402  (puts the repo's orthojump on sys.path; 2 BLAS threads)

import numpy as np  # noqa: E402

DATA_DIR = os.path.join(AL.DATA_DIR, "cytometry")
DATASETS = {"levine32": "levine32.npz"}
BUDGETS = (4, 6, 8, 12)
COFACTOR = 5.0
SEED = 20261210
CAP_SEL = AL.CAP          # 500 cells per population for every selection method, as in the atlas and spatial tests
CAP_CLF = 2000            # classifier training cells per population, as in the spatial test
MIN_CELLS = AL.MIN_CELLS  # a population is kept in a fold if it has >= 15 training cells
N_RANDOM = 5
UNASSIGNED = "unassigned"
# the published shape of Levine_32dim (Levine et al. 2015; HDCytoData), checked when the file is converted
EXPECT = {"levine32": dict(cells=265627, labelled=104184, populations=14, type_markers=32, donors=("H1", "H2"))}


def load(name, data_dir=None, say=print):
    """arcsinh(x / 5) of the type markers, for the gated cells only."""
    path = os.path.join(data_dir or DATA_DIR, DATASETS[name])
    z = np.load(path, allow_pickle=False)
    cls = z["marker_class"].astype(str)
    keep_cols = np.where(cls == "type")[0]
    pop = z["population"].astype(str)
    lab = pop != UNASSIGNED
    X = np.arcsinh(z["X"][lab][:, keep_cols].astype(np.float64) / COFACTOR).astype(np.float32)
    d = dict(X=np.ascontiguousarray(X), y=pop[lab], donor=z["donor"].astype(str)[lab],
             markers=[str(m) for m in z["markers"].astype(str)[keep_cols]])
    donors = sorted(str(x) for x in set(d["donor"]))
    info = dict(file=DATASETS[name], cells=int(len(pop)), labelled=int(lab.sum()), markers=len(keep_cols),
                populations=int(len(set(d["y"]))), donors=donors,
                per_donor={dn: int((d["donor"] == dn).sum()) for dn in donors})
    say(f"{name}: {info['cells']} cells, {info['labelled']} gated in {info['populations']} populations, "
        f"{info['markers']} type markers, donors {info['per_donor']}")
    return d, info


def folds(name, d):
    """Levine_32dim: select and train on one donor, test on the other; fold 0 = H1 -> H2 (the direction named in the
    queue), fold 1 = H2 -> H1."""
    dn = sorted(set(d["donor"]))
    assert len(dn) == 2, dn
    return [(np.where(d["donor"] == a)[0], np.where(d["donor"] == b)[0]) for a, b in ((dn[0], dn[1]), (dn[1], dn[0]))]


def fold_data(d, itr, ite):
    """kept populations: >= MIN_CELLS training cells; test cells limited to them."""
    ytr_all = d["y"][itr]
    types = sorted(str(t) for t in set(ytr_all) if (ytr_all == t).sum() >= MIN_CELLS)
    tr = itr[np.isin(ytr_all, types)]
    te = ite[np.isin(d["y"][ite], types)]
    return tr, te, types


def draw(y, cap, seed):
    """positions of at most `cap` cells per population (sorted names, one seeded generator), sorted."""
    rng = np.random.default_rng(seed)
    out = []
    for t in sorted(set(y)):
        ix = np.where(y == t)[0]
        out.extend(ix if len(ix) <= cap else np.sort(rng.choice(ix, cap, replace=False)))
    return np.sort(np.asarray(out, dtype=int))


def mrmr(X, y, n):
    """mRMR as in ../keel/bench_keel.py: relevance = mutual information with the label (scaled to max 1), redundancy =
    mean absolute correlation with the markers already chosen."""
    from sklearn.feature_selection import mutual_info_classif
    rel = mutual_info_classif(X, y, random_state=0)
    rel = rel / (rel.max() + 1e-12)
    R = np.abs(np.nan_to_num(np.corrcoef(X.T)))
    ch = [int(rel.argmax())]
    while len(ch) < n:
        s = rel - R[:, ch].mean(1)
        s[ch] = -np.inf
        ch.append(int(s.argmax()))
    return ch


def sepsolve(X, y, n):
    """SepSolve's own optimize_c workflow (../prior_methods/competitors.py, used in the H-series)."""
    from competitors import sepsolve_tuned
    panel, c = sepsolve_tuned(np.asarray(X, dtype=np.float64), np.asarray(y), n)
    return [int(i) for i in panel], c


def fill(panel, n, order):
    """complete a short panel from an ordering (recorded whenever used)."""
    out = [int(g) for g in panel][:n]
    for g in order:
        if len(out) >= n:
            break
        if int(g) not in out:
            out.append(int(g))
    return out


def classifier(clf):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    if clf == "lr":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
    if clf == "rf":
        return RandomForestClassifier(300, random_state=0, n_jobs=2)
    return make_pipeline(StandardScaler(), KNeighborsClassifier(15))


def score(Xtr, ytr, Xte, yte, cols, clf):
    """balanced accuracy of one classifier on the panel's columns (the classifiers of atlas_lib.score)."""
    from sklearn.metrics import balanced_accuracy_score
    m = classifier(clf)
    m.fit(Xtr[:, cols], ytr)
    return float(balanced_accuracy_score(yte, m.predict(Xte[:, cols])))
