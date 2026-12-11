"""Registered protein audit of three HIPC tubes on Hao et al. 2021 CITE-seq antibody counts
(PREREG_2026-12-11_hipc_protein.md; queue item 17, HOME_TODO item 1).

For each tube (Treg, B cell, DC/mono/NK; the T cell and Th1/2/17 tubes are not audited because Hao's panel lacks
CCR7 and CXCR3): leave one donor out (8 folds). On the 7 training donors, ProofPanel (the frozen recipe: CellCover,
delta 0.7, select(7, exact_up_to=0), LP certificate) picks 7 channels from the same list the tube's channels come from
(224 antibodies, isotype controls excluded; for the DC/mono/NK tube also the summed lineage dump). Where Hao has two
clones of a tube marker, the tube gets whichever clone variant scores best by 3-fold CV on the training donors. Both
panels are scored by balanced accuracy on the held-out donor (logistic regression decides; random forest recorded);
markers and random (mean of 5) are recorded as references. Then one product report per tube (orthojump.report) on
cells pooled over all donors, whose expected accuracy is 3-fold CV by cell, as each report says.

  python -I hipc_audit.py      (writes hipc_audit.json, hipc_audit.log, hipc_<tube>.html and hipc_<tube>.json)
  python -I hipc_audit.py --data=FILE.npz --dir=DIR    (the smoke test on synthetic data)
"""
import itertools
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cytometry"))
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402  (atlas_lib: 2 BLAS threads; the repo's orthojump on sys.path)

L = C.AL
L.low_priority()
import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import balanced_accuracy_score  # noqa: E402
from sklearn.model_selection import StratifiedKFold, cross_val_predict  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from orthojump import CellCover  # noqa: E402
from orthojump.report import analyze, render_html  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data", os.path.join(os.path.expanduser("~"), "orthojump_data", "protein", "hao2021_adt.npz"))
OUT_DIR = os.path.abspath(OPTS.get("dir", HERE))
SEED = 20261211
BUDGET = 7
CAP_SEL, CAP_CLF, CAP_REPORT, MIN_CELLS, N_RANDOM = 500, 2000, 2000, 15, 5
ISOTYPES = ("Rat-IgG1-1", "Rat-IgG2b", "Rat-IgG1-2", "Rag-IgG2c")
DROP = ("Doublet", "Platelet", "Eryth")
DUMPS = {"LinDump(CD3-1+CD19+CD20)": ("CD3-1", "CD19", "CD20"), "LinDump(CD3-2+CD19+CD20)": ("CD3-2", "CD19", "CD20")}
TUBES = {   # channels in the tube's order (Finak et al. 2016, Table 1); a tuple = Hao clones of one marker
    "treg": dict(title="Treg tube: CD25, CD4, CCR4, CD127, CD45RO, CD3, HLA-DR",
                 channels=["CD25", ("CD4-1", "CD4-2"), "CD194", "CD127", "CD45RO", ("CD3-1", "CD3-2"), "HLA-DR"]),
    "bcell": dict(title="B cell tube: CD24, CD19, CD27, CD38, CD20, CD3, IgD",
                  channels=["CD24", "CD19", "CD27", ("CD38-1", "CD38-2"), "CD20", ("CD3-1", "CD3-2"), "IgD"]),
    "dcmononk": dict(title="DC/mono/NK tube: CD56, CD123, CD11c, CD16, CD3+CD19+CD20 dump, CD14, HLA-DR",
                     channels=[("CD56-1", "CD56-2"), "CD123", "CD11c", "CD16", tuple(DUMPS), "CD14", "HLA-DR"]),
}
NOT_AUDITED = {"tcell": "T cell tube: CCR7 (CD197) is not among Hao's 228 antibodies",
               "th": "Th1/2/17 tube: CXCR3 (CD183) is not among Hao's 228 antibodies"}


def labels(tube, l1, l2, l3):
    """the tube's job classes; "" = not used for this tube."""
    y = np.full(len(l2), "", dtype=object)
    if tube == "treg":
        y[l3 == "Treg Naive"] = "Treg naive"
        y[l3 == "Treg Memory"] = "Treg memory"
        y[l2 == "CD4 Naive"] = "CD4 naive"
        y[np.isin(l2, ["CD4 TCM", "CD4 TEM", "CD4 CTL"])] = "CD4 memory"
        y[(y == "") & ~np.isin(l2, DROP + ("CD4 Proliferating", "Treg"))] = "other"
    elif tube == "bcell":
        for t in ("B naive", "B intermediate", "B memory", "Plasmablast"):
            y[l2 == t] = t
        y[(y == "") & ~np.isin(l2, DROP)] = "other"
    else:
        for t in ("CD14 Mono", "CD16 Mono", "pDC", "NK"):
            y[l2 == t] = t
        y[np.isin(l2, ["cDC1", "cDC2"])] = "cDC"
        y[l2 == "NK_CD56bright"] = "NK CD56bright"
        y[np.isin(l1, ["CD4 T", "CD8 T", "other T", "B"]) & ~np.isin(l2, DROP)] = "Lineage+ (T/B)"
    return y.astype(str)


def channels(z, tube):
    """log1p counts of the candidate channels: every antibody but the isotype controls (+ the dumps for DC/mono/NK)."""
    ab = [str(a) for a in z["antibodies"]]
    keep = [i for i, a in enumerate(ab) if a not in ISOTYPES]
    X = z["X"]
    cols, names = [X[:, keep].astype(np.float64)], [ab[i] for i in keep]
    if tube == "dcmononk":
        for nm, parts in DUMPS.items():
            cols.append(X[:, [ab.index(p) for p in parts]].sum(1, keepdims=True).astype(np.float64))
            names.append(nm)
    return np.log1p(np.hstack(cols)).astype(np.float32), names


def lr():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))


def tube_variant(V, y, names, tube):
    """the clone variant of the tube with the best 3-fold CV balanced accuracy (by cell) on the cells given."""
    opts = [c if isinstance(c, tuple) else (c,) for c in TUBES[tube]["channels"]]
    scores = []
    for combo in itertools.product(*opts):
        cols = [names.index(c) for c in combo]
        p = cross_val_predict(lr(), V[:, cols], y, cv=StratifiedKFold(3, shuffle=True, random_state=0))
        scores.append((float(balanced_accuracy_score(y, p)), list(combo)))
    best = max(scores, key=lambda s: s[0])          # ties: the first variant in the tube's order
    return best[1], {"+".join(v): s for s, v in scores}


def main():
    t_all = time.time()
    out_json = os.path.join(OUT_DIR, "hipc_audit.json")
    log = open(os.path.join(OUT_DIR, "hipc_audit.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: hipc_audit on {os.path.basename(DATA)}")
    z = np.load(DATA, allow_pickle=False)
    donor, l1, l2, l3 = z["donor"], z["l1"], z["l2"], z["l3"]
    donors = sorted(str(x) for x in set(donor))
    say(f"{len(donor)} cells, {z['X'].shape[1]} antibodies, donors {donors}")
    res = dict(not_audited=NOT_AUDITED, tubes={})
    for tube, spec in TUBES.items():
        y = labels(tube, l1, l2, l3)
        V, names = channels(z, tube)
        types = sorted(str(t) for t in set(y) - {""})
        say(f"\n== {spec['title']}: {len(types)} classes {types}; {len(names)} candidate channels")
        R = res["tubes"][tube] = dict(title=spec["title"], classes=types, n_candidates=len(names),
                                      counts={t: int((y == t).sum()) for t in types}, folds={})
        for d in donors:
            t0 = time.time()
            tr = np.where((donor != d) & (y != ""))[0]
            kept = [t for t in types if (y[tr] == t).sum() >= MIN_CELLS]
            tr = tr[np.isin(y[tr], kept)]
            te = np.where((donor == d) & np.isin(y, kept))[0]
            sel = tr[C.draw(y[tr], CAP_SEL, SEED)]
            clf = tr[C.draw(y[tr], CAP_CLF, SEED)]
            variant, var_scores = tube_variant(V[clf], y[clf], names, tube)
            cc = CellCover(V[sel], y[sel], names=names, delta=L.DELTA)
            r = cc.select(BUDGET, exact_up_to=0, certify=True)
            pp = list(r.chosen)
            mk = [names[i] for i in L.marker_order(V[sel], y[sel], kept)(BUDGET)]
            rng = np.random.default_rng(SEED + donors.index(d))
            rnd = [[names[i] for i in rng.choice(len(names), BUDGET, replace=False)] for _ in range(N_RANDOM)]
            pos = {g: i for i, g in enumerate(names)}

            def bacc(panel, kind="lr"):
                cols = [pos[g] for g in panel]
                m = lr() if kind == "lr" else C.classifier("rf")
                m.fit(V[clf][:, cols], y[clf])
                return float(balanced_accuracy_score(y[te], m.predict(V[te][:, cols])))

            acc = dict(tube=bacc(variant), proofpanel=bacc(pp), markers=bacc(mk),
                       random=float(np.mean([bacc(p) for p in rnd])))
            rf = dict(tube=bacc(variant, "rf"), proofpanel=bacc(pp, "rf"))
            R["folds"][d] = dict(n_train=int(len(tr)), n_sel=int(len(sel)), n_clf=int(len(clf)), n_test=int(len(te)),
                                 test_counts={t: int((y[te] == t).sum()) for t in kept}, kept=kept,
                                 tube_panel=variant, tube_variants=var_scores, proofpanel=pp, markers=mk, random=rnd,
                                 cert=dict(value=r.value, bound=r.bound, ratio=r.ratio, coverage=r.coverage,
                                           method=r.method, notes=list(r.notes)),
                                 lr=acc, rf=rf, sec=time.time() - t0)
            L.save_json(res, out_json)
            say(f"  held out {d}: test {len(te)} cells; ProofPanel {pp} (proven >= {100 * r.ratio:.1f}%); "
                f"tube variant {variant}; {time.time() - t0:.0f} s")
        diffs = np.array([R["folds"][d]["lr"]["proofpanel"] - R["folds"][d]["lr"]["tube"] for d in donors])
        R["summary"] = dict(mean_diff=float(diffs.mean()), se_diff=float(diffs.std(ddof=1) / np.sqrt(len(diffs))),
                            donors_pp_ahead=int((diffs > 0).sum()), diffs={d: float(x) for d, x in zip(donors, diffs)},
                            mean={k: float(np.mean([R["folds"][d]["lr"][k] for d in donors]))
                                  for k in ("tube", "proofpanel", "markers", "random")},
                            mean_rf={k: float(np.mean([R["folds"][d]["rf"][k] for d in donors]))
                                     for k in ("tube", "proofpanel")},
                            min_cert=float(min(R["folds"][d]["cert"]["ratio"] for d in donors)))
        L.save_json(res, out_json)

    # ---------------------------------------------------------------- the registered verdicts
    say("\n== Verdicts (LR, ProofPanel minus tube, mean over the 8 held-out donors)")
    v = {}
    for tube in TUBES:
        s = res["tubes"][tube]["summary"]
        m = s["mean_diff"]
        verdict = "HELD" if m >= 0 else ("KILLED" if m <= -0.02 else "MIXED")
        v[f"A1 {tube}"] = verdict
        say(f"  A1 {tube}: {m:+.4f} (SE {s['se_diff']:.4f}; ProofPanel ahead on {s['donors_pp_ahead']} of 8) -> {verdict}"
            f"   [tube {s['mean']['tube']:.4f}, ProofPanel {s['mean']['proofpanel']:.4f}, markers "
            f"{s['mean']['markers']:.4f}, random {s['mean']['random']:.4f}; RF tube {s['mean_rf']['tube']:.4f}, "
            f"ProofPanel {s['mean_rf']['proofpanel']:.4f}]")
    mc = min(res["tubes"][t]["summary"]["min_cert"] for t in TUBES)
    v["A2 certificate"] = "HELD" if mc >= 0.95 else "MISSED"
    say(f"  A2 certificate: lowest {100 * mc:.1f}% -> {v['A2 certificate']}")
    tr_m = res["tubes"]["treg"]["summary"]["mean_diff"]
    v["R11 (mine) treg >= +0.02"] = "HELD" if tr_m >= 0.02 else "MISSED"
    say(f"  R11 (mine): Treg {tr_m:+.4f} >= +0.02 -> {v['R11 (mine) treg >= +0.02']}")
    bd = [res["tubes"][t]["summary"]["mean_diff"] for t in ("bcell", "dcmononk")]
    v["R12 (mine) |B|,|DC| <= 0.02"] = "HELD" if max(abs(x) for x in bd) <= 0.02 else "MISSED"
    say(f"  R12 (mine): B cell {bd[0]:+.4f}, DC/mono/NK {bd[1]:+.4f}, both within 0.02 -> "
        f"{v['R12 (mine) |B|,|DC| <= 0.02']}")
    res["verdicts"] = v
    L.save_json(res, out_json)

    # ---------------------------------------------------------------- one product report per tube
    say("\n== Reports (orthojump.report on cells pooled over all 8 donors; expected accuracy = 3-fold CV by cell)")
    for tube, spec in TUBES.items():
        t0 = time.time()
        y = labels(tube, l1, l2, l3)
        V, names = channels(z, tube)
        idx = np.where(y != "")[0]
        idx = idx[C.draw(y[idx], CAP_REPORT, SEED)]
        variant, _ = tube_variant(V[idx], y[idx], names, tube)
        r = analyze(V[idx], y[idx], names, n=BUDGET, panel=variant, groups=donor[idx])
        sub = (f"Hao et al. 2021 CITE-seq PBMCs: 8 donors, 228 antibodies (log1p counts per antibody), "
               f"{len(idx):,} cells (at most {CAP_REPORT:,} per class). Expected accuracy is 3-fold cross-validation "
               f"by cell with donors pooled; the held-out-donor test is in PREREG_2026-12-11_hipc_protein.md.")
        open(os.path.join(OUT_DIR, f"hipc_{tube}.html"), "w", encoding="utf-8").write(
            render_html(r, f"ProofPanel audit: HIPC {spec['title']}", sub))
        json.dump(r, open(os.path.join(OUT_DIR, f"hipc_{tube}.json"), "w"), indent=1, default=str)
        res.setdefault("reports", {})[tube] = dict(tube_panel=variant, proofpanel=r["cellcover"]["genes"],
                                                    bacc_cv_tube=r["user"]["bacc_cv"],
                                                    bacc_cv_proofpanel=r["cellcover"]["bacc_cv"],
                                                    ratio=r["cellcover"]["ratio"], n_cells=int(len(idx)))
        L.save_json(res, out_json)
        say(f"  {tube}: report written ({time.time() - t0:.0f} s); CV by cell: tube {r['user']['bacc_cv']:.4f}, "
            f"ProofPanel {r['cellcover']['bacc_cv']:.4f} {r['cellcover']['genes']}")
    say(f"\ndone in {(time.time() - t_all) / 60:.0f} min")


if __name__ == "__main__":
    main()
