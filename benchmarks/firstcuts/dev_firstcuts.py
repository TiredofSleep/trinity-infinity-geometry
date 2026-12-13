"""Development reruns for "first cuts first" (PREREG_2026-12-12_first_cuts_first.md), run after the candidate's code
was committed (a29da3a). No fresh data is read here. It runs at a29da3a through the tag first-cuts-tested: the option
was removed from the package in 0.3.4 (note added 12 December 2026, after the results).

  NR1 (decisive)  cytometry, Levine_32dim, budgets 4/6/8/12: rejected if candidate - frozen < -0.01 at any budget
  NR2 (decisive)  mouse MERFISH (Zhuang), 8 and 16 genes: rejected if candidate - frozen < -0.01 at 8 or 16 genes
  plaque, SEA-AD  development data only, 8/16/32 genes: recorded (rivals R19-R21, the development kill check)
  D1              near-duplicate pairs (same target, or Pearson r >= 0.8 on the selection subsample): recorded

The registered order is enforced here: cyto, then mouse (refused unless NR1 held), then human (refused unless NR1 and
NR2 held). The author, before any code: "if the cytometry or mouse MERFISH rerun falls more than 0.01 below frozen, stop
there and don't run the fresh skin test."

Every part rebuilds the selection data exactly as the original test did and checks that the default still gives the
committed frozen panels and the committed objective values. It scores the candidate with the original test's scorer,
next to the committed scores.

Certificates (first-cut coverage):
  - the online bound, for every panel;
  - the LP bound (merged items, 60-minute limit), for cytometry, plaque and SEA-AD. It depends only on the size, so
    one solve serves every panel of that size. Mouse gets the online bound only: its items make the LP take hours,
    and the registration records development certificates for plaque and SEA-AD.
  - Also: the candidate's value on the default's own objective, divided by the committed LP bound at that size, which
    does not depend on the panel.

  python -I dev_firstcuts.py cyto | mouse | human | summary
  (each part writes dev_firstcuts_<part>.json and .log here; summary reads them and writes dev_firstcuts_summary.log)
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
TOL = 0.01                                   # NR1 and NR2
KILL = 0.005                                 # G1's margin; on plaque, the development hold
MAST = ("CPA3", "TPSB2", "KIT")
NR_SPEC = dict(cyto=("levine32", (4, 6, 8, 12), 2), mouse=("zhuang", (8, 16), 3))    # data, sizes, folds


def opener(part):
    log = open(os.path.join(HERE, f"dev_firstcuts_{part}.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: dev_firstcuts {part}; orthojump {orthojump.__version__}; development data")
    return say


def mean(rows, data, size, method, clf="lr"):
    v = [r["bacc"] for r in rows if r["data"] == data and r["size"] == size and r["method"] == method and r["clf"] == clf]
    return float(np.mean(v)) if v else None


def nr(part):
    """(verdict, candidate - frozen by size) for NR1 (part "cyto") or NR2 ("mouse"), from that part's output"""
    p = os.path.join(HERE, f"dev_firstcuts_{part}.json")
    if not os.path.exists(p):
        return "NOT RUN", {}
    data, sizes, folds = NR_SPEC[part]
    rows = json.load(open(p))["rows"]
    if len({r["fold"] for r in rows if r["method"] == "first_cuts" and r["size"] == sizes[-1]}) < folds:
        return "INCOMPLETE", {}
    diffs = {n: mean(rows, data, n, "first_cuts") - mean(rows, data, n, "frozen") for n in sizes}
    return ("HELD" if min(diffs.values()) >= -TOL else "REJECTED"), diffs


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


def n_floor(pp):
    return int(sum(D.max() < pp.delta for D in pp.sharp.values()))


def assess(pp, names, n, frozen_committed, cert_committed, lp):
    """the candidate and frozen at size n on one fold: panels, stages, first-cut coverage and certificates, and the
    candidate's value on the default's objective over the committed LP bound"""
    pos = {g: i for i, g in enumerate(names)}
    frz = pp.select(n, exact_up_to=0, certify=False)
    assert frz.chosen == frozen_committed, f"default changed at size {n}"
    fi = [pos[g] for g in frz.chosen]
    assert abs(pp._value(fi) - cert_committed["value"]) <= 1e-6 * max(1.0, cert_committed["value"]), "objective changed"
    ci, st = pp.first_cuts_trace(n)
    cand = [names[i] for i in ci]
    assert pp.select(n, exact_up_to=0, first_cuts=True, certify=False).chosen == cand
    W = float(pp.w.sum())
    t0 = time.time()
    lpb = pp.first_cut_lp_bound(n) if lp else None
    sec = time.time() - t0
    cc, cf = pp.first_cut_certificate(ci, lpb), pp.first_cut_certificate(fi, lpb)
    return dict(candidate=cand, frozen=frz.chosen, stages="".join(st), stage_a=st.count("A"),
                dropped=[g for g in frz.chosen if g not in cand], added=[g for g in cand if g not in frz.chosen],
                first_cut_share=cc["value"] / W, frozen_first_cut_share=cf["value"] / W,
                cert=dict(ratio=cc["ratio"], kind=cc["kind"], lp=lpb, online=cc["online"], sec_lp=sec, lp_tried=lp),
                frozen_cert=dict(ratio=cf["ratio"], kind=cf["kind"], online=cf["online"]),
                # the human test stored no LP bound at 32 genes: no ratio there (fixed 12 December, after the human
                # part stopped at plaque fold 0, 32 genes; no rule or score changes)
                default_objective_ratio=None if cert_committed["bound"] is None else pp._value(ci) / cert_committed["bound"],
                frozen_default_objective_ratio=cert_committed["ratio"])


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def line(n, unit, a, lr, lr_frozen):
    same = "same genes as frozen" if not a["dropped"] else f"dropped {a['dropped']}, added {a['added']}"
    return (f"  {n:2d} {unit}: {same}; stages {a['stages']}\n"
            f"           LR candidate {lr:.3f}, frozen {lr_frozen:.3f} ({lr - lr_frozen:+.3f}); first-cut coverage "
            f"{a['first_cut_share']:.3f} (frozen {a['frozen_first_cut_share']:.3f}); certificate "
            f"{100 * a['cert']['ratio']:.1f}% ({a['cert']['kind']}; frozen's panel {100 * a['frozen_cert']['ratio']:.1f}%)"
            f"; on the default's objective {pct(a['default_objective_ratio'])} "
            f"(frozen {pct(a['frozen_default_objective_ratio'])})")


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
        assert pp.C.shape[1] == P[key]["n_items"]
        ctr = tr[C.draw(d["y"][tr], C.CAP_CLF, C.SEED)]
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        say(f"\n{key}: {len(types)} populations; {pp.C.shape[1]:,} items; {n_floor(pp)} floor ordered pairs of "
            f"{len(types) * (len(types) - 1)}")
        for n in C.BUDGETS:
            a = assess(pp, names, n, P[key]["panels"][str(n)]["frozen"], P[key]["cert"][str(n)], lp=True)
            acc = {c: C.score(Xtr, ytr, Xte, yte, [names.index(g) for g in a["candidate"]], c) for c in CLFS}
            for c in CLFS:
                out["rows"].append(dict(data=name, fold=f, size=n, method="first_cuts", clf=c, bacc=acc[c]))
                for m, by_n in S0[key]["acc"].items():
                    if str(n) in by_n:
                        out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=by_n[str(n)][c]))
            out["panels"][f"{key}|{n}"] = a
            panels = dict(P[key]["panels"][str(n)])
            for m, by_n in O.get(key, {}).get("sel", {}).items():
                if str(n) in by_n:
                    panels[m] = by_n[str(n)]
            panels["first_cuts"] = a["candidate"]
            out["d1"][f"{key}|{n}"] = d1_all(X, names, panels, antibody=True)
            say(line(n, "markers", a, acc["lr"], S0[key]["acc"]["frozen"][str(n)]["lr"]))
            say(f"           LP {a['cert']['sec_lp']:.0f} s")
        L.save_json(out, os.path.join(HERE, "dev_firstcuts_cyto.json"))
    v, diffs = nr("cyto")
    say(f"\nNR1: {v} (" + ", ".join(f"{n}: {x:+.3f}" for n, x in diffs.items()) + ")")


# ---------------------------------------------------------------- NR2: mouse MERFISH
def run_mouse():
    import spatial_lib as S
    say = opener("mouse")
    v1, _ = nr("cyto")
    if v1 != "HELD":
        say(f"NR1 is {v1}: by the registration and the author's rule, work stops at cytometry; nothing is run here")
        return
    SB = os.path.join(B, "spatial")
    P = S.read_all(SB, "spatial_panels", ("types", "panels"))
    O = S.read_all(SB, "spatial_outside", ("sel",))
    out = dict(rows=[], panels={}, d1={})
    name = "zhuang"
    a_, _ = S.load(name, None, lambda s: None)
    for f, (itr, ite) in enumerate(S.folds(name, a_)):
        t0 = time.time()
        key = f"{name}|{f}"
        S0 = json.load(open(os.path.join(SB, f"spatial_scores_{name}_f{f}.json")))
        old = {(r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in S0["rows"]}
        tr, te, types = S.fold_data(a_, itr, ite)
        sub = L.subsample(tr)
        assert len(sub) == P[key]["n_sub"] and P[key]["types"] == types
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        genes = list(tr.var_names)
        pp = ProofPanel(X, y, genes, delta=L.DELTA)
        assert pp.C.shape[1] == P[key]["n_items"]
        trc = tr[S.clf_draw(tr)].copy()
        say(f"\n{key}: {len(types)} types; {pp.C.shape[1]:,} items; {n_floor(pp)} floor ordered pairs of "
            f"{len(types) * (len(types) - 1)}")
        for n in (8, 16):
            a = assess(pp, genes, n, P[key]["panels"][str(n)]["frozen"], P[key]["cert"][str(n)], lp=False)
            acc = {c: L.score(trc, te, a["candidate"], c) for c in CLFS}
            for c in CLFS:
                out["rows"].append(dict(data=name, fold=f, size=n, method="first_cuts", clf=c, bacc=acc[c]))
                for m in ("frozen", "hybrid", "markers", "spapros", "scgenefit", "random"):
                    if (f, n, m, c) in old:
                        out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=old[(f, n, m, c)]))
            out["panels"][f"{key}|{n}"] = a
            panels = dict(P[key]["panels"][str(n)])
            for m in ("spapros", "scgenefit", "scgenefit_pw"):
                o = O.get(f"{name}|{f}|{n}|{m}")
                if o and o.get("sel"):
                    panels[m] = list(o["sel"])[:n]
            panels["first_cuts"] = a["candidate"]
            out["d1"][f"{key}|{n}"] = d1_all(X, genes, panels, antibody=False)
            say(line(n, "genes", a, acc["lr"], old[(f, n, "frozen", "lr")]))
        L.save_json(out, os.path.join(HERE, "dev_firstcuts_mouse.json"))
        say(f"  ({time.time() - t0:.0f} s, peak {L.peak_memory_gb():.1f} GB)")
    v, diffs = nr("mouse")
    say(f"\nNR2: {v} (" + ", ".join(f"{n}: {x:+.3f}" for n, x in diffs.items()) + ")")


# ---------------------------------------------------------------- plaque and SEA-AD (development only)
def mast(panel):
    have = [g for g in MAST if g in panel]
    return dict(genes=have, second="CPA3" in panel and ("TPSB2" in panel or "KIT" in panel))


def run_human():
    say = opener("human")
    (v1, _), (v2, _) = nr("cyto"), nr("mouse")
    if v1 != "HELD" or v2 != "HELD":
        say(f"NR1 is {v1}, NR2 is {v2}: by the registration and the author's rule, work stops there; nothing is run here")
        return
    HS = os.path.join(B, "spatial_human")
    P = json.load(open(os.path.join(HS, "human_panels.json")))
    O = H.read_all(HS, "human_outside", ("sel",))
    out = dict(rows=[], panels={}, d1={}, mast={})
    for name in ("plaque", "cah"):
        S0 = json.load(open(os.path.join(HS, f"human_scores_{name}.json")))
        old = {(r["fold"], r["size"], r["method"], r["clf"]): r["bacc"] for r in S0["rows"]}
        a_, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a_)):
            t0 = time.time()
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a_, itr, ite)
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"] and P[key]["types"] == types
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            pp = ProofPanel(X, y, genes, delta=L.DELTA)
            assert pp.C.shape[1] == P[key]["n_items"]
            trc = tr[H.clf_draw(tr)].copy()
            say(f"\n{key}: {len(types)} types; {pp.C.shape[1]:,} items; {n_floor(pp)} floor ordered pairs of "
                f"{len(types) * (len(types) - 1)}")
            for n in (8, 16, 32):
                a = assess(pp, genes, n, P[key]["panels"][str(n)]["frozen"], P[key]["cert"][str(n)], lp=True)
                acc = {c: L.score(trc, te, a["candidate"], c) for c in CLFS}
                for c in CLFS:
                    out["rows"].append(dict(data=name, fold=f, size=n, method="first_cuts", clf=c, bacc=acc[c]))
                    for m in ("frozen", "hybrid", "sepsolve", "spapros", "markers", "random"):
                        if (f, n, m, c) in old:
                            out["rows"].append(dict(data=name, fold=f, size=n, method=m, clf=c, bacc=old[(f, n, m, c)]))
                out["panels"][f"{key}|{n}"] = a
                panels = dict(P[key]["panels"][str(n)])
                for m in ("mrmr", "sepsolve", "phenotype_cover", "hopkins_cellcover", "spapros", "scgenefit"):
                    o = O.get(f"{name}|{f}|{n}|{m}")
                    if o and o.get("sel"):
                        panels[m] = list(o["sel"])[:n]
                panels["first_cuts"] = a["candidate"]
                out["d1"][f"{key}|{n}"] = d1_all(X, genes, panels, antibody=False)
                if name == "plaque":
                    out["mast"][f"{key}|{n}"] = {m: mast(panels[m]) for m in ("first_cuts", "frozen", "sepsolve")
                                                  if panels.get(m)}
                say(line(n, "genes", a, acc["lr"], old[(f, n, "frozen", "lr")]))
                say(f"           SepSolve {old[(f, n, 'sepsolve', 'lr')]:.3f}, SpaPROS {old[(f, n, 'spapros', 'lr')]:.3f}, "
                    f"hybrid {old[(f, n, 'hybrid', 'lr')]:.3f}; LP {a['cert']['sec_lp']:.0f} s"
                    + (f"; mast-cell genes: candidate {out['mast'][f'{key}|{n}']['first_cuts']['genes']}, frozen "
                       f"{out['mast'][f'{key}|{n}']['frozen']['genes']}" if name == "plaque" else ""))
            L.save_json(out, os.path.join(HERE, "dev_firstcuts_human.json"))
            say(f"  ({time.time() - t0:.0f} s)")


# ---------------------------------------------------------------- the registered rules
def summary():
    say = opener("summary")
    have = {p: json.load(open(os.path.join(HERE, f"dev_firstcuts_{p}.json")))
            for p in ("cyto", "mouse", "human") if os.path.exists(os.path.join(HERE, f"dev_firstcuts_{p}.json"))}
    verdicts = {}
    v1, diffs1 = nr("cyto")
    verdicts["NR1"] = v1
    say("NR1 cytometry (candidate - frozen, LR fold mean; rejected below -0.01 at any budget): "
        + ", ".join(f"{n}: {x:+.3f}" for n, x in diffs1.items()) + f" -> {v1}")
    if "cyto" in have:
        rows = have["cyto"]["rows"]
        for m in ("markers", "sepsolve", "mrmr", "phenotype_cover", "hopkins_cellcover", "scmer"):
            v = [mean(rows, "levine32", n, "first_cuts") - mean(rows, "levine32", n, m) for n in (4, 6, 8, 12)
                 if mean(rows, "levine32", n, m) is not None]
            if v:
                say(f"  candidate - {m}: " + ", ".join(f"{x:+.3f}" for x in v))
        for k, p in sorted(have["cyto"]["panels"].items()):
            say(f"  {k}: stages {p['stages']}; certificate {100 * p['cert']['ratio']:.1f}% ({p['cert']['kind']})")
    v2, diffs2 = nr("mouse")
    verdicts["NR2"] = v2
    say("NR2 mouse MERFISH (candidate - frozen, LR fold mean; rejected below -0.01 at 8 or 16 genes): "
        + ", ".join(f"{n}: {x:+.3f}" for n, x in diffs2.items()) + f" -> {v2}")
    if "mouse" in have:
        rows = have["mouse"]["rows"]
        for c in ("rf", "knn"):
            say(f"  {c}: " + ", ".join(f"{n}: {mean(rows, 'zhuang', n, 'first_cuts', c) - mean(rows, 'zhuang', n, 'frozen', c):+.3f}"
                                     for n in (8, 16)))
        for k, p in sorted(have["mouse"]["panels"].items()):
            say(f"  {k}: stages {p['stages']}; certificate {100 * p['cert']['ratio']:.1f}% ({p['cert']['kind']})")
    if "human" in have:
        rows = have["human"]["rows"]
        say("Plaque and SEA-AD (development only; LR fold means, candidate minus each):")
        for data in ("plaque", "cah"):
            for n in (8, 16, 32):
                g = mean(rows, data, n, "first_cuts")
                say(f"  {data} {n:2d}: candidate {g:.3f} | - frozen {g - mean(rows, data, n, 'frozen'):+.3f}, - hybrid "
                    f"{g - mean(rows, data, n, 'hybrid'):+.3f}, - SepSolve {g - mean(rows, data, n, 'sepsolve'):+.3f}, "
                    f"- SpaPROS {g - mean(rows, data, n, 'spapros'):+.3f}")
        for c in ("rf", "knn"):
            say(f"  plaque 16, {c}: - frozen {mean(rows, 'plaque', 16, 'first_cuts', c) - mean(rows, 'plaque', 16, 'frozen', c):+.3f}, "
                f"- SepSolve {mean(rows, 'plaque', 16, 'first_cuts', c) - mean(rows, 'plaque', 16, 'sepsolve', c):+.3f}")
        no_second = sum(not have["human"]["mast"][f"plaque|{f}|16"]["first_cuts"]["second"] for f in range(3))
        d16 = mean(rows, "plaque", 16, "first_cuts") - mean(rows, "plaque", 16, "frozen")
        gap8 = mean(rows, "plaque", 8, "first_cuts") - mean(rows, "plaque", 8, "sepsolve")
        gap16 = mean(rows, "plaque", 16, "first_cuts") - mean(rows, "plaque", 16, "sepsolve")
        say(f"  R19 (16-gene plaque panels hold no second mast-cell gene on >= 2 of 3 folds): {no_second} of 3 -> "
            f"{'HELD' if no_second >= 2 else 'MISSED'}")
        say(f"  R20 (candidate - frozen >= +0.01 at 16 genes on plaque): {d16:+.3f} -> {'HELD' if d16 >= 0.01 else 'MISSED'}")
        say(f"  R21 (candidate still trails SepSolve by more than 0.005 at 8 genes on plaque): {gap8:+.3f} -> "
            f"{'HELD' if gap8 < -KILL else 'MISSED'}")
        kill_dev = gap8 < -KILL or gap16 < -KILL
        verdicts["plaque_development_hold"] = "YES" if kill_dev else "no"
        say(f"  Plaque development shows the kill condition (trails SepSolve by more than 0.005 at 8 or 16): "
            f"{'YES' if kill_dev else 'no'} ({gap8:+.3f} at 8, {gap16:+.3f} at 16)")
        for k, p in sorted(have["human"]["panels"].items()):
            say(f"  {k}: stages {p['stages']}; certificate {100 * p['cert']['ratio']:.1f}% ({p['cert']['kind']}); "
                f"dropped {p['dropped']}, added {p['added']}")
    say("D1 near-duplicate pairs (mean count per panel; same target or r >= 0.8):")
    for part, d in have.items():
        tab = {}
        for k, by_m in d["d1"].items():
            for m, v in by_m.items():
                tab.setdefault(m, []).append(v["count"])
        say(f"  {part}: " + ", ".join(f"{m} {np.mean(v):.2f}" for m, v in sorted(tab.items())))
    say("Verdicts: " + json.dumps(verdicts))
    if v1 != "HELD" or v2 != "HELD":
        nxt = "stop: NR1 or NR2 did not hold, so the fresh skin test is not run (the registration and the author's rule)"
    elif verdicts.get("plaque_development_hold") == "YES":
        nxt = "the numbers go to the author before the fresh test; the author decides"
    elif "human" in have:
        nxt = "the fresh test may run; its script is committed before it runs"
    else:
        nxt = "plaque and SEA-AD still to run"
    say("Next: " + nxt)


if __name__ == "__main__":
    dict(cyto=run_cyto, mouse=run_mouse, human=run_human, summary=summary)[sys.argv[1]]()
