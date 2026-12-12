"""Development reruns for graded accumulation (PREREG_2026-12-12_graded_accumulation.md), run after the candidate's
code was committed (919628b). No fresh data is read here. It runs at 919628b-101ef35: the graded option was removed
from the package in 0.3.3 (note added 12 December 2026, after its results).

  NR1 (decisive)  cytometry, Levine_32dim, budgets 4/6/8/12: rejected if graded - frozen < -0.01 at any budget
  NR2 (decisive)  mouse MERFISH (Zhuang), 8 and 16 genes: rejected if graded - frozen < -0.01 at 8 or 16 genes
  plaque, SEA-AD  development data only, 8/16/32 genes: recorded, no verdict
  D1              near-duplicate pairs (same target, or Pearson r >= 0.8 on the selection subsample) in every panel
                  scored here, and in the protein audit's committed panels: recorded, no verdict

Every part rebuilds the selection data exactly as the original test did, checks that the default still gives the
committed frozen panels, and scores the graded panels with the original test's scorer next to its committed scores.

  python -I dev_graded.py cyto | human | mouse | protein | summary
  (each part writes dev_graded_<part>.json and .log here; summary reads them and writes dev_graded_summary.log)
"""
import json
import os
import re
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.normpath(os.path.join(HERE, ".."))
for _d in ("audits", "spatial", "cytometry", "spatial_human"):
    sys.path.insert(0, os.path.join(B, _d))
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402

R_DUP = 0.8
CLFS = ("lr", "rf", "knn")


def opener(part):
    log = open(os.path.join(HERE, f"dev_graded_{part}.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: dev_graded {part}; orthojump {orthojump.__version__}; development data")
    return say


def d1(X, names, panel, antibody):
    """pairs of the panel's measurements that target the same protein (antibody panels: names equal once a trailing
    clone number is removed) or correlate at Pearson r >= R_DUP on X (the selection subsample)"""
    pos = {g: i for i, g in enumerate(names)}
    Z = X[:, [pos[g] for g in panel]].astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.nan_to_num(np.atleast_2d(np.corrcoef(Z, rowvar=False)), nan=0.0)
    found, top = [], -1.0
    for i in range(len(panel)):
        for j in range(i + 1, len(panel)):
            same = bool(antibody) and re.sub(r"-\d+$", "", str(panel[i])) == re.sub(r"-\d+$", "", str(panel[j]))
            top = max(top, float(r[i, j]))
            if same or r[i, j] >= R_DUP:
                found.append(dict(a=str(panel[i]), b=str(panel[j]), r=round(float(r[i, j]), 3), same_target=same))
    return dict(count=len(found), pairs=found, max_r=round(top, 3))


def d1_all(X, names, panels, antibody):
    """D1 for every panel in {method: panel or list of random draws}; random = mean count over its draws"""
    out = {}
    for m, p in panels.items():
        if p and isinstance(p[0], list):
            rs = [d1(X, names, q, antibody) for q in p]
            out[m] = dict(count=float(np.mean([q["count"] for q in rs])), pairs=[], max_r=max(q["max_r"] for q in rs))
        elif p:
            out[m] = d1(X, names, p, antibody)
    return out


def floor_share(pp, idx):
    """share of the floor items' weight credited by a panel on the graded objective (None without floor pairs)"""
    fi, E, _ = pp._graded_parts()
    if not len(fi):
        return None
    cf = np.minimum(1.0, E[idx].sum(0))
    return float((pp.w[fi] * cf).sum() / pp.w[fi].sum())


# ---------------------------------------------------------------- NR1: cytometry
def run_cyto():
    import cyto_lib as C
    say = opener("cyto")
    CB = os.path.join(B, "cytometry")
    P = json.load(open(os.path.join(CB, "cyto_panels.json")))
    O = json.load(open(os.path.join(CB, "cyto_outside.json")))
    S0 = json.load(open(os.path.join(CB, "cyto_scores.json")))
    name = "levine32"
    d, _ = C.load(name, None, lambda s: None)
    names = list(d["markers"])
    out = dict(rows=[], panels={}, d1={})
    for f, (itr, ite) in enumerate(C.folds(name, d)):
        key = f"{name}|{f}"
        tr, te, types = C.fold_data(d, itr, ite)
        assert types == P[key]["types"]
        sub = tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]
        assert len(sub) == P[key]["n_sub"]
        X = np.ascontiguousarray(d["X"][sub])
        y = d["y"][sub]
        pp = ProofPanel(X, y, names, delta=L.DELTA)
        ctr = tr[C.draw(d["y"][tr], C.CAP_CLF, C.SEED)]
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        say(f"\n{key}: {len(types)} populations; {len(pp._floor)} floor ordered pairs of {len(types) * (len(types) - 1)}")
        for n in C.BUDGETS:
            frz = pp.select(n, exact_up_to=0, certify=False)
            assert frz.chosen == P[key]["panels"][str(n)]["frozen"], f"default changed at {key} {n}"
            gr = pp.select(n, exact_up_to=0, graded=True, certify=False)
            t0 = time.time()
            bound, kind, both = pp.graded_bound(len(gr.chosen))
            sec_b = time.time() - t0
            acc = {c: C.score(Xtr, ytr, Xte, yte, [names.index(g) for g in gr.chosen], c) for c in CLFS}
            for c in CLFS:
                out["rows"].append(dict(data=name, fold=f, size=n, method="graded", clf=c, bacc=acc[c]))
                for m, by_n in S0[key]["acc"].items():
                    if str(n) in by_n:
                        out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=by_n[str(n)][c]))
            idx = [names.index(g) for g in gr.chosen]
            out["panels"][f"{key}|{n}"] = dict(graded=gr.chosen, frozen=frz.chosen, value=gr.value, bound=bound,
                                               ratio=None if bound is None else gr.value / bound, bound_kind=kind,
                                               bounds=both, sec_bound=sec_b, floor_share=floor_share(pp, idx),
                                               frozen_floor_share=floor_share(pp, [names.index(g) for g in frz.chosen]))
            panels = dict(P[key]["panels"][str(n)])
            for m, by_n in O.get(key, {}).get("sel", {}).items():
                if str(n) in by_n:
                    panels[m] = by_n[str(n)]
            panels["graded"] = gr.chosen
            out["d1"][f"{key}|{n}"] = d1_all(X, names, panels, antibody=True)
            same = "same panel as frozen" if gr.chosen == frz.chosen else \
                f"dropped {[g for g in frz.chosen if g not in gr.chosen]}, added {[g for g in gr.chosen if g not in frz.chosen]}"
            say(f"  {n:2d} markers: {same}; LR graded {acc['lr']:.3f}, frozen {S0[key]['acc']['frozen'][str(n)]['lr']:.3f}; "
                f"certificate {100 * gr.value / bound:.1f}% ({kind}, {sec_b:.0f} s)" if bound else
                f"  {n:2d} markers: {same}; LR graded {acc['lr']:.3f}; no certificate ({kind})")
        L.save_json(out, os.path.join(HERE, "dev_graded_cyto.json"))


# ---------------------------------------------------------------- plaque and SEA-AD (development only)
def run_human():
    say = opener("human")
    HS = os.path.join(B, "spatial_human")
    P = json.load(open(os.path.join(HS, "human_panels.json")))
    O = H.read_all(HS, "human_outside", ("sel",))
    out = dict(rows=[], panels={}, d1={})
    for name in ("plaque", "cah"):
        S0 = json.load(open(os.path.join(HS, f"human_scores_{name}.json")))
        old = {(r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in S0["rows"]}
        a, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            t0 = time.time()
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"] and P[key]["types"] == types
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            pos = {g: i for i, g in enumerate(genes)}
            pp = ProofPanel(X, y, genes, delta=L.DELTA)
            trc = tr[H.clf_draw(tr)].copy()
            say(f"\n{key}: {len(types)} types; {len(pp._floor)} floor ordered pairs of {len(types) * (len(types) - 1)}")
            for n in (8, 16, 32):
                frz = pp.select(n, exact_up_to=0, certify=False)
                assert frz.chosen == P[key]["panels"][str(n)]["frozen"], f"default changed at {key} {n}"
                gr = pp.select(n, exact_up_to=0, graded=True, certify=False)
                acc = {c: L.score(trc, te, gr.chosen, c) for c in CLFS}
                for c in CLFS:
                    out["rows"].append(dict(data=name, fold=f, size=n, method="graded", clf=c, bacc=acc[c]))
                    for m in ("frozen", "hybrid", "sepsolve", "spapros", "markers", "random"):
                        if (f, n, m, c) in old:
                            out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=old[(f, n, m, c)]))
                out["panels"][f"{key}|{n}"] = dict(graded=gr.chosen, frozen=frz.chosen, value=gr.value,
                                                   floor_share=floor_share(pp, [pos[g] for g in gr.chosen]),
                                                   frozen_floor_share=floor_share(pp, [pos[g] for g in frz.chosen]))
                panels = dict(P[key]["panels"][str(n)])
                for m in ("mrmr", "sepsolve", "phenotype_cover", "hopkins_cellcover", "spapros", "scgenefit"):
                    o = O.get(f"{name}|{f}|{n}|{m}")
                    if o and o.get("sel"):
                        panels[m] = list(o["sel"])[:n]
                panels["graded"] = gr.chosen
                out["d1"][f"{key}|{n}"] = d1_all(X, genes, panels, antibody=False)
                same = "same panel as frozen" if gr.chosen == frz.chosen else \
                    f"dropped {[g for g in frz.chosen if g not in gr.chosen]}; added {[g for g in gr.chosen if g not in frz.chosen]}"
                say(f"  {n:2d} genes: {same}")
                say(f"           LR: graded {acc['lr']:.3f}, frozen {old[(f, n, 'frozen', 'lr')]:.3f}, hybrid "
                    f"{old[(f, n, 'hybrid', 'lr')]:.3f}, SepSolve {old[(f, n, 'sepsolve', 'lr')]:.3f}, SpaPROS "
                    f"{old[(f, n, 'spapros', 'lr')]:.3f}; floor credit {out['panels'][f'{key}|{n}']['floor_share']:.3f} "
                    f"(frozen's panel {out['panels'][f'{key}|{n}']['frozen_floor_share']:.3f})")
            L.save_json(out, os.path.join(HERE, "dev_graded_human.json"))
            say(f"  ({time.time() - t0:.0f} s)")


# ---------------------------------------------------------------- NR2: mouse MERFISH
def run_mouse():
    import spatial_lib as S
    say = opener("mouse")
    SB = os.path.join(B, "spatial")
    P = S.read_all(SB, "spatial_panels", ("types", "panels"))
    O = S.read_all(SB, "spatial_outside", ("sel",))
    out = dict(rows=[], panels={}, d1={})
    name = "zhuang"
    a, _ = S.load(name, None, lambda s: None)
    for f, (itr, ite) in enumerate(S.folds(name, a)):
        t0 = time.time()
        key = f"{name}|{f}"
        S0 = json.load(open(os.path.join(SB, f"spatial_scores_{name}_f{f}.json")))
        old = {(r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in S0["rows"]}
        tr, te, types = S.fold_data(a, itr, ite)
        sub = L.subsample(tr)
        assert len(sub) == P[key]["n_sub"] and P[key]["types"] == types
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        genes = list(tr.var_names)
        pos = {g: i for i, g in enumerate(genes)}
        pp = ProofPanel(X, y, genes, delta=L.DELTA)
        trc = tr[S.clf_draw(tr)].copy()
        say(f"\n{key}: {len(types)} types; {pp.C.shape[1]} items; {len(pp._floor)} floor ordered pairs of "
            f"{len(types) * (len(types) - 1)}")
        for n in (8, 16):
            frz = pp.select(n, exact_up_to=0, certify=False)
            assert frz.chosen == P[key]["panels"][str(n)]["frozen"], f"default changed at {key} {n}"
            gr = pp.select(n, exact_up_to=0, graded=True, certify=False)
            acc = {c: L.score(trc, te, gr.chosen, c) for c in CLFS}
            for c in CLFS:
                out["rows"].append(dict(data=name, fold=f, size=n, method="graded", clf=c, bacc=acc[c]))
                for m in ("frozen", "hybrid", "markers", "spapros", "scgenefit", "random"):
                    if (f, n, m, c) in old:
                        out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=old[(f, n, m, c)]))
            out["panels"][f"{key}|{n}"] = dict(graded=gr.chosen, frozen=frz.chosen, value=gr.value,
                                               floor_share=floor_share(pp, [pos[g] for g in gr.chosen]),
                                               frozen_floor_share=floor_share(pp, [pos[g] for g in frz.chosen]))
            panels = dict(P[key]["panels"][str(n)])
            for m in ("spapros", "scgenefit", "scgenefit_pw"):
                o = O.get(f"{name}|{f}|{n}|{m}")
                if o and o.get("sel"):
                    panels[m] = list(o["sel"])[:n]
            panels["graded"] = gr.chosen
            out["d1"][f"{key}|{n}"] = d1_all(X, genes, panels, antibody=False)
            same = "same panel as frozen" if gr.chosen == frz.chosen else \
                f"dropped {[g for g in frz.chosen if g not in gr.chosen]}; added {[g for g in gr.chosen if g not in frz.chosen]}"
            say(f"  {n:2d} genes: {same}; LR graded {acc['lr']:.3f}, frozen {old[(f, n, 'frozen', 'lr')]:.3f}")
        L.save_json(out, os.path.join(HERE, "dev_graded_mouse.json"))
        say(f"  ({time.time() - t0:.0f} s, peak {L.peak_memory_gb():.1f} GB)")


# ---------------------------------------------------------------- D1 on the protein audit's committed panels
def run_protein():
    import hipc_audit as A
    say = opener("protein")
    R = json.load(open(os.path.join(B, "audits", "hipc_audit.json")))
    z = np.load(A.DATA, allow_pickle=False)
    donor, l1, l2, l3 = z["donor"], z["l1"], z["l2"], z["l3"]
    out = dict(d1={})
    for tube in A.TUBES:
        y = A.labels(tube, l1, l2, l3)
        V, names = A.channels(z, tube)
        for d, fold in R["tubes"][tube]["folds"].items():
            tr = np.where((donor != d) & (y != ""))[0]
            tr = tr[np.isin(y[tr], fold["kept"])]
            sel = tr[A.C.draw(y[tr], A.CAP_SEL, A.SEED)]
            assert len(sel) == fold["n_sel"]
            panels = dict(proofpanel=fold["proofpanel"], markers=fold["markers"], tube=fold["tube_panel"],
                          random=fold["random"])
            out["d1"][f"{tube}|{d}"] = d1_all(V[sel], names, panels, antibody=True)
            pp = out["d1"][f"{tube}|{d}"]["proofpanel"]
            say(f"{tube} held out {d}: ProofPanel {pp['count']} pair(s) "
                + ", ".join(f"{q['a']}~{q['b']} (r {q['r']}{', same target' if q['same_target'] else ''})"
                            for q in pp["pairs"]))
    L.save_json(out, os.path.join(HERE, "dev_graded_protein.json"))


# ---------------------------------------------------------------- the registered rules
def summary():
    say = opener("summary")

    def mean(rows, data, size, method, clf="lr"):
        v = [r["bacc"] for r in rows if r["data"] == data and r["size"] == size and r["method"] == method
             and r["clf"] == clf]
        return float(np.mean(v)) if v else None

    have = {p: json.load(open(os.path.join(HERE, f"dev_graded_{p}.json")))
            for p in ("cyto", "human", "mouse", "protein") if os.path.exists(os.path.join(HERE, f"dev_graded_{p}.json"))}
    verdicts = {}
    if "cyto" in have:
        rows = have["cyto"]["rows"]
        diffs = {n: mean(rows, "levine32", n, "graded") - mean(rows, "levine32", n, "frozen") for n in (4, 6, 8, 12)}
        verdicts["NR1"] = "HELD" if min(diffs.values()) >= -0.01 else "REJECTED"
        say("NR1 cytometry (graded - frozen, LR fold mean; rejected below -0.01 at any budget): "
            + ", ".join(f"{n}: {v:+.3f}" for n, v in diffs.items()) + f" -> {verdicts['NR1']}")
        for m in ("markers", "sepsolve", "mrmr", "phenotype_cover", "hopkins_cellcover", "scmer"):
            v = [mean(rows, "levine32", n, "graded") - mean(rows, "levine32", n, m) for n in (4, 6, 8, 12)
                 if mean(rows, "levine32", n, m) is not None]
            if v:
                say(f"  graded - {m}: " + ", ".join(f"{x:+.3f}" for x in v))
        for k, p in sorted(have["cyto"]["panels"].items()):
            say(f"  certificate {k}: {100 * p['ratio']:.1f}% ({p['bound_kind']}; coarse {p['bounds']['coarse']:.3f}, "
                f"per-item {p['bounds']['per_item']}, value {p['value']:.3f})" if p["ratio"] else f"  {k}: none")
    if "mouse" in have:
        rows = have["mouse"]["rows"]
        diffs = {n: mean(rows, "zhuang", n, "graded") - mean(rows, "zhuang", n, "frozen") for n in (8, 16)}
        verdicts["NR2"] = "HELD" if min(diffs.values()) >= -0.01 else "REJECTED"
        say("NR2 mouse MERFISH (graded - frozen, LR fold mean; rejected below -0.01 at 8 or 16 genes): "
            + ", ".join(f"{n}: {v:+.3f}" for n, v in diffs.items()) + f" -> {verdicts['NR2']}")
    if "human" in have:
        rows = have["human"]["rows"]
        say("Plaque and SEA-AD (development only; LR fold means, graded minus each):")
        for data in ("plaque", "cah"):
            for n in (8, 16, 32):
                g = mean(rows, data, n, "graded")
                say(f"  {data} {n:2d}: graded {g:.3f} | - frozen {g - mean(rows, data, n, 'frozen'):+.3f}, - hybrid "
                    f"{g - mean(rows, data, n, 'hybrid'):+.3f}, - SepSolve {g - mean(rows, data, n, 'sepsolve'):+.3f}, "
                    f"- SpaPROS {g - mean(rows, data, n, 'spapros'):+.3f}")
        same8 = sum(set(have["human"]["panels"][f"plaque|{f}|8"]["graded"]) == set(have["human"]["panels"][f"plaque|{f}|8"]["frozen"])
                    for f in range(3))                       # a panel is a set of genes (corrected 12 December: was ordered)
        gap16 = mean(rows, "plaque", 16, "graded") - mean(rows, "plaque", 16, "sepsolve")
        gap8 = mean(rows, "plaque", 8, "graded") - mean(rows, "plaque", 8, "sepsolve")
        say(f"  R17 (8-gene plaque panels equal frozen's on >= 2 of 3 folds): {same8} of 3 -> "
            f"{'HELD' if same8 >= 2 else 'MISSED'}")
        say(f"  R18 (graded still trails SepSolve by more than 0.005 at 16 genes on plaque): {gap16:+.3f} -> "
            f"{'HELD' if gap16 < -0.005 else 'MISSED'}")
        kill_dev = gap8 < -0.005 or gap16 < -0.005
        say(f"  Plaque development shows the kill condition (trails SepSolve by more than 0.005 at 8 or 16): "
            f"{'YES' if kill_dev else 'no'} ({gap8:+.3f} at 8, {gap16:+.3f} at 16) -> "
            + ("the numbers go to the author before the fresh test" if kill_dev else "no hold from development"))
    say("D1 near-duplicate pairs (mean count per panel; same target or r >= 0.8):")
    for part, d in have.items():
        tab = {}
        for k, by_m in d["d1"].items():
            for m, v in by_m.items():
                tab.setdefault(m, []).append(v["count"])
        say(f"  {part}: " + ", ".join(f"{m} {np.mean(v):.2f}" for m, v in sorted(tab.items())))
    say("Verdicts: " + json.dumps(verdicts))


if __name__ == "__main__":
    dict(cyto=run_cyto, human=run_human, mouse=run_mouse, protein=run_protein, summary=summary)[sys.argv[1]]()
