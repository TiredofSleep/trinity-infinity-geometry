"""The steel follow-up's verdicts (PREREG_2026-12-13_steel_followup.md), from the runs' JSON files.

KILL, per candidate (A, B):
  fresh            delta = candidate - frozen, RF balanced accuracy, averaged over budgets and splits within Mice
                   Protein and within RT-IoT2022, then over the two; killed if delta < +0.01
  non-regression   candidate - frozen averaged over budgets and folds (Levine, LR) and over budgets and seeds (TEP,
                   RF); killed if either is below -0.01
Recorded: every number per dataset and budget; SVM; the rivals and recorded arms; steel (development: R21, and
whether H53's numbers reproduce); plaque and skin; the diagnostics. R19-R21 are Claude Code's.

  python -I -B sf_summary.py [--dir=DIR]        (writes sf_summary.json and sf_summary.log in --dir)
"""
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
DIR = OPTS.get("dir", HERE)
KILL_FRESH, KILL_NONREG = 0.01, -0.01
R21_HALF_GAP = 0.052          # the registration: "neither gains 0.052 of the 0.103"


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else float("nan")


def read(name):
    out = []
    for p in sorted(glob.glob(os.path.join(DIR, f"sf_{name}*.json"))):
        if os.path.basename(p) == "sf_summary.json":
            continue
        out.append(json.load(open(p, encoding="utf-8")))
    return out


def rows_of(name):
    rows = []
    for d in read(name):
        rows += d.get("rows", [])
    return rows


def unit(r):
    return r.get("split", r.get("fold"))


def deltas(rows, cand, clf, ref="frozen"):
    """{budget: mean over splits of cand - ref}, and the mean over every (split, budget)"""
    v = {(unit(r), r["k"], r["method"]): r["bacc"] for r in rows if r["clf"] == clf}
    pairs = [(k, v[(u, k, cand)] - v[(u, k, ref)]) for (u, k, m) in v if m == ref and (u, k, cand) in v]
    by = defaultdict(list)
    for k, d in pairs:
        by[k].append(d)
    return {k: mean(by[k]) for k in sorted(by)}, mean(d for _, d in pairs), len(pairs)


def table(rows, clf, say, title):
    v = defaultdict(list)
    for r in rows:
        if r["clf"] == clf:
            v[(r["method"], r["k"])].append(r["bacc"])
    ks = sorted({k for _, k in v})
    ms = sorted({m for m, _ in v}, key=lambda m: -mean(mean(v[(m, k)]) for k in ks if (m, k) in v))
    say(f"  {title} ({clf.upper()}, mean over splits)   " + "  ".join(f"{k:>6}" for k in ks) + "    mean")
    for m in ms:
        vals = [mean(v[(m, k)]) for k in ks]
        say(f"    {m:12}" + "  ".join(f"{x:6.3f}" for x in vals) + f"   {mean(vals):.3f}")
    return {m: {str(k): mean(v[(m, k)]) for k in ks} for m in ms}


def main():
    log = open(os.path.join(DIR, "sf_summary.log"), "w", encoding="utf-8")
    out = {}

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    say("Steel follow-up: verdicts (PREREG_2026-12-13_steel_followup.md)")
    data = {n: rows_of(n) for n in ("mice", "rtiot", "levine", "tep", "steel", "plaque", "skin")}
    missing = [n for n in ("mice", "rtiot", "levine", "tep") if not data[n]]
    if missing:
        say(f"INCOMPLETE: no results yet for {missing}")
    verdict = {}
    for c in ("A", "B"):
        fm = deltas(data["mice"], c, "rf") if data["mice"] else ({}, float("nan"), 0)
        fr = deltas(data["rtiot"], c, "rf") if data["rtiot"] else ({}, float("nan"), 0)
        lv = deltas(data["levine"], c, "lr") if data["levine"] else ({}, float("nan"), 0)
        tp = deltas(data["tep"], c, "rf") if data["tep"] else ({}, float("nan"), 0)
        fresh = mean([fm[1], fr[1]])
        why = []
        if not fresh >= KILL_FRESH:
            why.append(f"fresh delta {fresh:+.4f} < +{KILL_FRESH}")
        if not lv[1] >= KILL_NONREG:
            why.append(f"Levine {lv[1]:+.4f} < {KILL_NONREG}")
        if not tp[1] >= KILL_NONREG:
            why.append(f"TEP {tp[1]:+.4f} < {KILL_NONREG}")
        v = "INCOMPLETE" if missing else ("KILLED (" + "; ".join(why) + ")" if why else "SURVIVES")
        verdict[c] = v
        say(f"\nCandidate {c}: {v}")
        say(f"  fresh: Mice Protein {fm[1]:+.4f} (by budget {_fmt(fm[0])}; {fm[2]} pairs), RT-IoT2022 {fr[1]:+.4f} "
            f"(by budget {_fmt(fr[0])}; {fr[2]} pairs); mean {fresh:+.4f} (needs >= +{KILL_FRESH})")
        say(f"  non-regression: Levine LR {lv[1]:+.4f} (by budget {_fmt(lv[0])}), TEP RF {tp[1]:+.4f} "
            f"(by budget {_fmt(tp[0])}) (each needs >= {KILL_NONREG})")
        out[c] = dict(verdict=v, fresh=dict(mice=fm[1], rtiot=fr[1], mean=fresh, mice_by=fm[0], rtiot_by=fr[0]),
                      levine=dict(mean=lv[1], by=lv[0]), tep=dict(mean=tp[1], by=tp[0]))
        for d in ("mice", "rtiot"):
            if data[d]:
                sv = deltas(data[d], c, "svm")
                out[c].setdefault("svm", {})[d] = sv[1]
                say(f"  recorded, SVM: {d} {sv[1]:+.4f}")
    say(f"\nR19 (A survives, my prior 25%): {'HELD' if verdict['A'] == 'SURVIVES' else 'MISSED'}"
        + (" (incomplete)" if missing else ""))
    say(f"R20 (B survives, my prior 10%): {'HELD' if verdict['B'] == 'SURVIVES' else 'MISSED'}"
        + (" (incomplete)" if missing else ""))
    if data["steel"]:
        gap = deltas(data["steel"], "mrmr", "rf")[1]
        ga, gb = deltas(data["steel"], "A", "rf")[1], deltas(data["steel"], "B", "rf")[1]
        held = ga < R21_HALF_GAP and gb < R21_HALF_GAP
        say(f"R21 (on steel neither candidate gains {R21_HALF_GAP} over frozen, half of H53's 0.103 gap to mRMR): "
            f"{'HELD' if held else 'MISSED'}: A {ga:+.4f}, B {gb:+.4f}; this rerun's gap mRMR - frozen {gap:+.4f}")
        out["R21"] = dict(held=held, A=ga, B=gb, gap=gap)
    out["verdicts"] = verdict

    say("\nRecorded tables")
    for d, clfs in (("mice", ("rf", "svm")), ("rtiot", ("rf", "svm")), ("steel", ("rf", "svm")), ("tep", ("rf",)),
                    ("levine", ("lr",)), ("plaque", ("lr",)), ("skin", ("lr",))):
        if not data[d]:
            say(f"  {d}: no results")
            continue
        for clf in clfs:
            out.setdefault("tables", {}).setdefault(d, {})[clf] = table(data[d], clf, say, d)
        if d in ("mice", "rtiot", "steel"):
            for ref in ("frozen", "mrmr"):
                sw = deltas(data[d], "switch", "rf", ref)
                say(f"    recorded: size switch - {ref} (RF) {sw[1]:+.4f} by budget {_fmt(sw[0])}")
        for c in ("A", "B"):
            clf = clfs[0]
            dl = deltas(data[d], c, clf)
            say(f"    {c} - frozen ({clf.upper()}): {dl[1]:+.4f} by budget {_fmt(dl[0])}")
    say("\nDiagnostics (A's splits; B's moved weight)")
    for d in ("mice", "rtiot", "steel", "tep", "levine", "plaque", "skin"):
        for doc in read(d):
            for u, e in sorted((doc.get("splits") or doc.get("folds") or {}).items()):
                a, b = e["diag"]["A"], e["diag"]["B"]
                say(f"  {d} {u}: A split {[(c, a['tried'][c]['split'], a['tried'][c]['parts']) for c in a['split']]}"
                    f"{' (A = frozen)' if a['same_as_frozen'] else ''}; B size ratio {b['size_ratio']:.2f}, moved "
                    f"{b['moved_share']:.3f}{' (B = frozen)' if b['same_as_frozen'] else ''}")
    h53 = os.path.join(os.path.dirname(HERE), "steel", "results.json")
    if data["steel"] and os.path.exists(h53):
        old = {(r["seed"], r["k"], "frozen" if r["method"] == "proofpanel" else r["method"], r["clf"]): r["bacc"]
               for r in json.load(open(h53, encoding="utf-8")) if "bacc" in r}
        new = {(r["split"], r["k"], r["method"], r["clf"]): r["bacc"] for r in data["steel"]}
        diff = defaultdict(list)
        for key, v in old.items():
            if key in new:
                diff[key[2]].append(abs(new[key] - v))
        say("\nSteel: does H53 reproduce? max |rerun - H53| per arm over splits, budgets and classifiers: "
            + ", ".join(f"{m} {max(v):.4f}" for m, v in sorted(diff.items())))
        out["h53_reproduction"] = {m: max(v) for m, v in diff.items()}
    json.dump(out, open(os.path.join(DIR, "sf_summary.json"), "w", encoding="utf-8"), indent=1)


def _fmt(by):
    return "{" + ", ".join(f"{k}: {v:+.4f}" for k, v in by.items()) + "}"


if __name__ == "__main__":
    main()
