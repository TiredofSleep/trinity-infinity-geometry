"""Registered audits of six published blood panels on Hao et al. 2021 CITE-seq antibody counts.

Registration: PREREG_2026-12-15_published_panels.md, with Amendments 1 and 2. The panels: CANDIDATES_2026-12-15.md
(the draw). The mapping tables: panel_maps.py, written out as MAPPING_2026-12-16.md and committed before any count was
read. Everything else follows the HIPC audit (../audits/hipc_audit.py) unless the registration says otherwise.

  python -I panel_audit.py --phase=maps    write MAPPING_2026-12-16.md from panel_maps.py (reads no data)
  python -I panel_audit.py --phase=ref     step 6a, the reference-only pass. Training donors only; no held-out accuracy
                                           is computed. Clone choice, ProofPanel's pick, certified shares, pair
                                           coverages, and the AB1/AB2 predictions -> panel_audit_ref.json and .log
  python -I panel_audit.py --phase=test    step 6c: the held-out runs, the verdicts and the bets -> panel_audit.json
                                           and .log (reads the clone choice and ProofPanel's pick from step 6a)
  --data=FILE.npz --dir=DIR                the smoke test on synthetic data (make_smoke.py)
  --only=key1,key2                         some panels only (for the smoke test; the registered runs use all six)

Choices the registration leaves open, fixed here before any count is read:
- A class dropped by the 200-cell rule is left out of the analysis (its cells are used nowhere), and the drop is
  recorded. Per fold, a class needs at least 15 training cells, as in the HIPC audit.
- AB2's "two named populations with the lowest recall" includes ties at the second-lowest recall. A class missing from
  a held-out donor gets no recall for that donor; its mean is over the donors that have it.
- "Measurements saved" is n minus the smallest size k (2 to n) at which ProofPanel's LR mean over the 8 donors is
  within 0.005 of the published panel's; 0 if no size qualifies.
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
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402  (atlas_lib: 2 BLAS threads; the repo's orthojump on sys.path)

L = C.AL
import numpy as np  # noqa: E402

from panel_maps import DROP, PANELS, render_markdown  # noqa: E402

OPTS = L.pop_options()
PHASE = OPTS.get("phase", "")
DATA = OPTS.get("data", os.path.join(os.path.expanduser("~"), "orthojump_data", "protein", "hao2021_adt.npz"))
OUT_DIR = os.path.abspath(OPTS.get("dir", HERE))
ONLY = [k for k in OPTS.get("only", "").split(",") if k]
SEED = 20261215
CAP_SEL, CAP_CLF, MIN_TOTAL, MIN_TRAIN, N_RANDOM = 500, 2000, 200, 15, 10
AHEAD, SAVED_TOL, CERT_BAR = 0.01, 0.005, 0.95
ISOTYPES = ("Rat-IgG1-1", "Rat-IgG2b", "Rat-IgG1-2", "Rag-IgG2c")


def labels(spec, l1, l2, l3):
    """the panel's job classes (its named populations, mapped in panel_maps.py), "other" for every other label, and ""
    for cells not used (DROP everywhere, plus the labels the panel's map excludes)."""
    lv = {"l1": l1, "l2": l2, "l3": l3}
    y = np.full(len(l2), "", dtype=object)
    for cls, labs in spec["classes"]:
        m = np.zeros(len(l2), bool)
        for level, lab in labs:
            m |= lv[level] == lab
        assert not (m & (y != "")).any(), f"{spec['name']}: class {cls} overlaps another class"
        y[m] = cls
    skip = np.isin(l2, DROP)
    for level, lab, _why in spec.get("excluded", []):
        skip |= lv[level] == lab
    y[(y == "") & ~skip] = "other"
    return y.astype(str)


def drop_small(y):
    """classes with fewer than MIN_TOTAL cells in all are dropped (their cells are used nowhere); recorded."""
    counts = {t: int((y == t).sum()) for t in sorted(set(y) - {""})}
    dropped = {t: c for t, c in counts.items() if c < MIN_TOTAL}
    y = y.copy()
    y[np.isin(y, list(dropped))] = ""
    return y, counts, dropped


def channels(z, spec):
    """log1p counts of the candidate channels: every antibody but the isotype controls, plus the panel's dump or
    stacked channels, each read as the sum of its antibodies' counts (as in the HIPC audit)."""
    ab = [str(a) for a in z["antibodies"]]
    keep = [i for i, a in enumerate(ab) if a not in ISOTYPES]
    X = z["X"]
    cols, names = [X[:, keep].astype(np.float64)], [ab[i] for i in keep]
    for nm, parts in spec.get("dumps", {}).items():
        cols.append(X[:, [ab.index(p) for p in parts]].sum(1, keepdims=True).astype(np.float64))
        names.append(nm)
    return np.log1p(np.hstack(cols)).astype(np.float32), names


def tree():
    """the gating reader (Amendment 2): every split is one threshold on one marker."""
    from sklearn.tree import DecisionTreeClassifier
    return DecisionTreeClassifier(max_depth=6, min_samples_leaf=20, class_weight="balanced", random_state=SEED)


def model(kind):
    return tree() if kind == "tree" else C.classifier(kind)


def best_variant(V, y, names, spec):
    """the clone combination with the best 3-fold CV balanced accuracy (by cell, LR) on the cells given."""
    from sklearn.metrics import balanced_accuracy_score
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    pos = {g: i for i, g in enumerate(names)}
    scores = []
    for combo in itertools.product(*[alts for _, alts in spec["channels"]]):
        p = cross_val_predict(C.classifier("lr"), V[:, [pos[c] for c in combo]], y,
                              cv=StratifiedKFold(3, shuffle=True, random_state=0))
        scores.append((float(balanced_accuracy_score(y, p)), list(combo)))
    best = max(scores, key=lambda s: s[0])          # ties: the first combination in the panel's order
    return best[1], {"+".join(v): s for s, v in scores}


def folds(y, donor, donors):
    """leave one donor out; per fold the classes with >= MIN_TRAIN training cells, the selection sample (<= 500 per
    class) and the classifier sample (<= 2,000 per class), both from the training donors."""
    for d in donors:
        tr = np.where((donor != d) & (y != ""))[0]
        kept = [str(t) for t in sorted(set(y[tr])) if (y[tr] == t).sum() >= MIN_TRAIN]
        tr = tr[np.isin(y[tr], kept)]
        te = np.where((donor == d) & np.isin(y, kept))[0]
        yield d, kept, tr, te, tr[C.draw(y[tr], CAP_SEL, SEED)], tr[C.draw(y[tr], CAP_CLF, SEED)]


def setup(z, spec):
    donor, l1, l2, l3 = (np.asarray(z[k]).astype(str) for k in ("donor", "l1", "l2", "l3"))
    y, counts, dropped = drop_small(labels(spec, l1, l2, l3))
    V, names = channels(z, spec)
    return donor, y, counts, dropped, V, names


def pp_object(V, y, sel, names):
    from orthojump import ProofPanel
    return ProofPanel(V[sel], y[sel], names=names, delta=L.DELTA)


def predictions(R, donors):
    """AB1 and AB2 from the reference data alone (Amendment 2)."""
    named = R["named"]
    shares = [R["folds"][d]["pub_cert"]["ratio"] for d in donors]
    share = float(np.mean(shares))
    cov = {}
    for d in donors:
        for a, b, c in R["folds"][d]["pub_pairs"]:
            cov.setdefault((a, b), []).append(c)
    mean_cov = {(a, b): float(np.mean(v)) for (a, b), v in cov.items()}
    cand = [(c, R["counts"][a], a, b) for (a, b), c in mean_cov.items() if a in named]
    lo = min(c for c, *_ in cand)
    worst = sorted([t for t in cand if t[0] <= lo + 1e-12], key=lambda t: (t[1], t[2], t[3]))[0]  # tie: fewer cells
    return dict(cert_share=share, cert_shares=shares, AB1="fails" if share < CERT_BAR else "works",
                AB2=worst[2], AB2_pair=[worst[2], worst[3]], AB2_coverage=worst[0],
                pair_coverage={f"{a} | {b}": c for (a, b), c in sorted(mean_cov.items(), key=lambda t: t[1])})


def run_ref(z, say, out_json):
    donors = sorted(set(np.asarray(z["donor"]).astype(str)))
    res = dict(phase="ref (step 6a): training donors only, no held-out accuracy", data=os.path.basename(DATA), panels={})
    for key, spec in PANELS.items():
        if ONLY and key not in ONLY:
            continue
        donor, y, counts, dropped, V, names = setup(z, spec)
        n = len(spec["channels"])
        named = sorted(str(t) for t in set(y) - {"", "other"})
        say(f"\n== {spec['name']}: n = {n}; classes {sorted(str(t) for t in set(y) - {''})}; dropped (< {MIN_TOTAL} cells) {dropped}; "
            f"{len(names)} candidate channels")
        R = res["panels"][key] = dict(name=spec["name"], n=n, counts=counts, dropped=dropped, named=named, folds={})
        for d, kept, tr, te, sel, clf in folds(y, donor, donors):
            t0 = time.time()
            variant, var_scores = best_variant(V[clf], y[clf], names, spec)
            pp = pp_object(V, y, sel, names)
            r = pp.select(n, exact_up_to=0, certify=True)
            a_pub = pp.audit(variant, top_swaps=5, worst_pairs=10 ** 9, certify=True)
            a_pp = pp.audit(list(r.chosen), top_swaps=0, worst_pairs=5, certify=True)
            R["folds"][d] = dict(
                kept=kept, n_train=int(len(tr)), n_sel=int(len(sel)), n_clf=int(len(clf)),
                variant=variant, variant_scores=var_scores, proofpanel=list(r.chosen),
                pp_cert=dict(value=r.value, bound=r.bound, ratio=r.ratio, coverage=r.coverage, method=r.method),
                pp_audit_ratio=a_pp["ratio"],
                pub_cert=dict(value=a_pub["value"], bound=a_pub["bound"], ratio=a_pub["ratio"],
                              coverage=a_pub["coverage"]),
                pub_pairs=[[a, b, c] for (a, b), c in a_pub["worst_pairs"]], pub_swaps=a_pub["swaps"],
                pp_worst_pairs=[[a, b, c] for (a, b), c in a_pp["worst_pairs"]], sec=time.time() - t0)
            L.save_json(res, out_json)
            say(f"  fold {d}: published {variant} (certified {100 * a_pub['ratio']:.1f}%); ProofPanel {list(r.chosen)} "
                f"(certified {100 * r.ratio:.1f}%); {time.time() - t0:.0f} s")
        R["predictions"] = predictions(R, donors)
        L.save_json(res, out_json)
    say("\n== Predictions from the reference data alone (Amendment 2), for step 6b")
    for key, R in res["panels"].items():
        p = R["predictions"]
        say(f"  {R['name']}: certified share {100 * p['cert_share']:.1f}% -> AB1 predicts it {p['AB1']}; "
            f"AB2 names {p['AB2']} (worst pair {p['AB2_pair'][0]} vs {p['AB2_pair'][1]}, "
            f"coverage {100 * p['AB2_coverage']:.1f}%)")
    return res


def mean_where(vals):
    v = [x for x in vals if x is not None]
    return float(np.mean(v)) if v else None


def run_test(z, say, out_json):
    from scipy.stats import spearmanr
    from sklearn.metrics import balanced_accuracy_score
    ref = json.load(open(os.path.join(OUT_DIR, "panel_audit_ref.json"), encoding="utf-8"))
    donors = sorted(set(np.asarray(z["donor"]).astype(str)))
    res = dict(phase="test (step 6c): held-out donors", data=os.path.basename(DATA), panels={})
    for key, spec in PANELS.items():
        if ONLY and key not in ONLY:
            continue
        RR = ref["panels"][key]
        donor, y, counts, dropped, V, names = setup(z, spec)
        assert counts == RR["counts"] and dropped == RR["dropped"], "classes differ from step 6a"
        n, named, pos = RR["n"], RR["named"], None
        say(f"\n== {spec['name']}: n = {n}; named classes {named}")
        R = res["panels"][key] = dict(name=spec["name"], n=n, named=named, folds={})
        for d, kept, tr, te, sel, clf in folds(y, donor, donors):
            t0 = time.time()
            fr = RR["folds"][d]
            assert fr["kept"] == kept, "kept classes differ from step 6a"
            variant, ppn = fr["variant"], fr["proofpanel"]
            pp = pp_object(V, y, sel, names)
            sizes = {k: list(pp.select(k, exact_up_to=0, certify=False).chosen) for k in range(2, n + 1)}
            assert sizes[n] == ppn, "ProofPanel's pick differs from step 6a"
            mr = [names[i] for i in C.mrmr(V[sel], y[sel], n)]
            rng = np.random.default_rng(SEED + donors.index(d))
            rnd = [[names[i] for i in rng.choice(len(names), n, replace=False)] for _ in range(N_RANDOM)]
            pos = {g: i for i, g in enumerate(names)}
            Xc, yc, Xt, yt = V[clf], y[clf], V[te], y[te]

            def pred(panel, kind):
                cols = [pos[g] for g in panel]
                return model(kind).fit(Xc[:, cols], yc).predict(Xt[:, cols])

            def score(p):
                return float(balanced_accuracy_score(yt, p))

            def recalls(p):
                return {t: (float((p[yt == t] == t).mean()) if (yt == t).any() else None) for t in kept}

            P = {(arm, kind): pred(panel, kind) for arm, panel in (("published", variant), ("proofpanel", ppn))
                 for kind in ("lr", "rf", "tree")}
            R["folds"][d] = dict(
                n_test=int(len(te)), test_counts={t: int((yt == t).sum()) for t in kept}, mrmr=mr, random=rnd,
                sizes=sizes,
                lr=dict(published=score(P["published", "lr"]), proofpanel=score(P["proofpanel", "lr"]),
                        mrmr=score(pred(mr, "lr")), random=float(np.mean([score(pred(p, "lr")) for p in rnd]))),
                rf={arm: score(P[arm, "rf"]) for arm in ("published", "proofpanel")},
                tree={arm: score(P[arm, "tree"]) for arm in ("published", "proofpanel")},
                size_curve={str(k): score(pred(p, "lr")) for k, p in sizes.items()},
                recall={f"{arm} {kind}": recalls(P[arm, kind]) for arm in ("published", "proofpanel")
                        for kind in ("lr", "tree")},
                sec=time.time() - t0)
            L.save_json(res, out_json)
            f = R["folds"][d]
            say(f"  fold {d}: LR published {f['lr']['published']:.4f}, ProofPanel {f['lr']['proofpanel']:.4f}, "
                f"mRMR {f['lr']['mrmr']:.4f}, random {f['lr']['random']:.4f}; tree published "
                f"{f['tree']['published']:.4f}, ProofPanel {f['tree']['proofpanel']:.4f}; {time.time() - t0:.0f} s")
        F = [R["folds"][d] for d in donors]
        diff = np.array([f["lr"]["proofpanel"] - f["lr"]["published"] for f in F])
        tdiff = np.array([f["tree"]["proofpanel"] - f["tree"]["published"] for f in F])
        mean = {k: float(np.mean([f["lr"][k] for f in F])) for k in ("published", "proofpanel", "mrmr", "random")}
        curve = {k: float(np.mean([f["size_curve"][str(k)] for f in F])) for k in range(2, n + 1)}
        k_match = next((k for k in range(2, n + 1) if curve[k] >= mean["published"] - SAVED_TOL), None)
        rec = {g: {t: mean_where([f["recall"][g].get(t) for f in F]) for t in named}
               for g in ("published lr", "published tree", "proofpanel lr", "proofpanel tree")}
        m = float(diff.mean())
        R["summary"] = dict(
            mean_lr=mean, mean_rf={k: float(np.mean([f["rf"][k] for f in F])) for k in ("published", "proofpanel")},
            mean_tree={k: float(np.mean([f["tree"][k] for f in F])) for k in ("published", "proofpanel")},
            margin_lr=m, se_lr=float(diff.std(ddof=1) / np.sqrt(len(diff))), donors_ahead=int((diff > 0).sum()),
            margin_tree=float(tdiff.mean()), margin_mrmr=float(mean["proofpanel"] - mean["mrmr"]),
            verdict="ahead" if m >= AHEAD else ("behind" if m <= -AHEAD else "level"),
            size_curve=curve, k_match=k_match, saved=(n - k_match) if k_match else 0, recall=rec,
            cert_share=RR["predictions"]["cert_share"],
            pp_cert_share=float(np.mean([RR["folds"][d]["pp_cert"]["ratio"] for d in donors])))
        L.save_json(res, out_json)
        s = R["summary"]
        say(f"  -> ProofPanel minus published (LR) {m:+.4f} (SE {s['se_lr']:.4f}; ahead on {s['donors_ahead']} of 8): "
            f"{s['verdict']}; tree {s['margin_tree']:+.4f}; vs mRMR {s['margin_mrmr']:+.4f}; "
            f"measurements saved {s['saved']}")

    # ---------------------------------------------------------------- the bets
    P = res["panels"]
    keys = list(P)
    say("\n== Verdicts per panel (ProofPanel minus the published panel, LR, mean over the 8 held-out donors)")
    for k in keys:
        s = P[k]["summary"]
        say(f"  {P[k]['name']}: {s['margin_lr']:+.4f} -> {s['verdict']}")
    tally = {v: sum(P[k]["summary"]["verdict"] == v for k in keys) for v in ("ahead", "level", "behind")}
    say(f"  tally: {tally}")
    v = {}
    v["R22 ahead on >= 4"] = "HELD" if tally["ahead"] >= 4 else "MISSED"
    shares = [P[k]["summary"]["cert_share"] for k in keys]
    v["R23 median certified share < 90%"] = "HELD" if float(np.median(shares)) < 0.90 else "MISSED"
    half = (len(keys) + 1) // 2
    v["R24 >= 2 saved on at least half"] = "HELD" if sum(P[k]["summary"]["saved"] >= 2 for k in keys) >= half \
        else "MISSED"
    v["R25 mRMR level or ahead on at least half"] = "HELD" if sum(P[k]["summary"]["margin_mrmr"] < AHEAD
                                                                  for k in keys) >= half else "MISSED"
    rho = float(spearmanr(shares, [P[k]["summary"]["margin_lr"] for k in keys]).correlation)
    v["R26 Spearman(share, margin) < 0"] = "HELD" if rho < 0 else "MISSED"     # nan (constant) -> MISSED
    res["spearman_share_margin"] = rho
    ab = {}
    for reader, mk in (("lr", "margin_lr"), ("tree", "margin_tree")):
        wrong1, right2 = 0, 0
        for k in keys:
            pr = ref["panels"][k]["predictions"]
            actual = "fails" if P[k]["summary"][mk] >= AHEAD else "works"
            wrong1 += pr["AB1"] != actual
            rc = P[k]["summary"]["recall"][f"published {reader}"]
            have = sorted((r, t) for t, r in rc.items() if r is not None)
            low = [t for r, t in have if r <= have[min(1, len(have) - 1)][0]] if have else []
            right2 += pr["AB2"] in low
            P[k].setdefault("ab_scoring", {})[reader] = dict(AB1_actual=actual, AB1_right=pr["AB1"] == actual,
                                                            AB2_lowest_two=low, AB2_right=pr["AB2"] in low)
        ab[reader] = dict(AB1_wrong=int(wrong1), AB1=wrong1 <= 1, AB2_right=int(right2),
                          AB2=right2 >= -(-2 * len(keys) // 3))
    for bet in ("AB1", "AB2"):
        held = [ab[r][bet] for r in ("lr", "tree")]
        v[f"{bet} (author)"] = "HELD" if all(held) else ("MIXED" if any(held) else "MISSED")
    res["ab_readers"] = ab
    res["verdicts"] = v
    say(f"  Spearman(published certified share, ProofPanel's LR margin) = {rho:+.3f}")
    for name, x in v.items():
        say(f"  {name}: {x}")
    say(f"  AB by reader: {ab}")
    L.save_json(res, out_json)
    return res


def main():
    if PHASE == "maps":
        path = os.path.join(OUT_DIR, "MAPPING_2026-12-16.md")
        open(path, "w", encoding="utf-8", newline="\n").write(render_markdown())
        print(f"wrote {os.path.basename(path)}")
        return
    assert PHASE in ("ref", "test"), "use --phase=maps, --phase=ref or --phase=test"
    drafts = [p["name"] for p in PANELS.values() if p.get("status")]
    assert "data" in OPTS or not drafts, f"mapping tables still in draft: {drafts}"
    L.low_priority()
    stem = "panel_audit_ref" if PHASE == "ref" else "panel_audit"
    log = open(os.path.join(OUT_DIR, stem + ".log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    t0 = time.time()
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: panel_audit --phase={PHASE} on {os.path.basename(DATA)}")
    z = np.load(DATA, allow_pickle=False)
    say(f"{z['X'].shape[0]} cells, {z['X'].shape[1]} antibodies")
    (run_ref if PHASE == "ref" else run_test)(z, say, os.path.join(OUT_DIR, stem + ".json"))
    say(f"\ndone in {(time.time() - t0) / 60:.0f} min")


if __name__ == "__main__":
    main()
