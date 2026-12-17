"""Score the registered predictions of PREREG_2026-12-05_brightness_ceiling.md.

Reads ceil_scores_<atlas>.json, ceil_panels.json and ceil_outside.json. Kidney and mouse lung without a ceiling (arm U)
come from 4 December: atlas_scores_<atlas>.json for frozen, markers, hybrid, spapros and random, posthoc_baselines.json
for top_mean; their uncapped scGeneFit panels are new and recorded only. Works on partial results: a prediction whose
runs are missing prints NOT SCORED.

Recorded, added 6 December before any accuracy was read (the PREREG's "scGeneFit's label order"): scgenefit_orders,
scGeneFit 'centers' under five seeded label orders (ceil_orders.json; scored by ceil_score.py as the mean of the five,
and each order alone as scgenefit_o1 .. o5). The summary applies the P3/S3 arithmetic to the mean and to each order,
marked as recorded. P3 and S3 themselves are computed exactly as registered.

  python -I ceil_summary.py      (writes ceil_summary.log)
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

ATL = ("kidney", "mouse_lung", "fetal_gut")
ARMS = ("U", "P", "S")
METHODS = ("frozen", "hybrid", "markers", "spapros", "top_mean", "scgenefit", "scgenefit_orders", "scgenefit_pw",
           "random")
W = max(13, max(map(len, METHODS)))
ORDERS = range(1, 6)


def load(name):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    B, desc = {}, []
    for d in ATL:
        s = load(f"ceil_scores_{d}.json")
        if s:
            for r in s["rows"]:
                B[(r["data"], r["arm"], r["fold"], r["size"], r["method"], r["clf"])] = r["bacc"]
            desc += s["desc"]
    for d in ("kidney", "mouse_lung"):                                    # 4 December, no ceiling
        for r in load(f"atlas_scores_{d}.json") or []:
            if r["method"] in METHODS:
                B[(d, "U", r["fold"], r["size"], r["method"], r["clf"])] = r["bacc"]
    for r in load("posthoc_baselines.json") or []:
        if r["method"] == "top_mean":
            B[(r["data"], "U", r["fold"], r["size"], "top_mean", r["clf"])] = r["bacc"]
    P = load("ceil_panels.json") or {}
    O = load("ceil_outside.json") or {}
    R = load("ceil_orders.json") or {}
    out = []
    say = out.append

    def per_fold(d, arm, size, m, clf="lr"):
        return {k[2]: v for k, v in B.items() if k[0] == d and k[1] == arm and k[3] == size and k[4] == m and k[5] == clf}

    def diff(d, arm, size, m1, m2, clf="lr"):
        a, b = per_fold(d, arm, size, m1, clf), per_fold(d, arm, size, m2, clf)
        common = sorted(set(a) & set(b))
        x = np.array([a[f] - b[f] for f in common])
        if len(x) == 0:
            return None, None, 0, None
        se = x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")
        return float(x.mean()), float(se), len(x), (float(x.min()), float(x.max()))

    def md(d, arm, size, m1, m2, clf="lr"):
        return diff(d, arm, size, m1, m2, clf)[0]

    for arm in ARMS:
        for clf in ("lr", "rf", "knn"):
            say(f"\n== arm {arm}, balanced accuracy on held-out donors, {clf.upper()} (mean over folds; folds in brackets)")
            say("atlas       size  " + "  ".join(f"{m:>{W}s}" for m in METHODS))
            for d in ATL:
                for size in (8, 16, 32):
                    cells = []
                    for m in METHODS:
                        v = per_fold(d, arm, size, m, clf)
                        cells.append(f"{np.mean(list(v.values())):.3f} [{len(v)}]".rjust(W) if v else "-".rjust(W))
                    if any(c.strip() != "-" for c in cells):
                        say(f"{d:11s} {size:4d}  " + "  ".join(cells))

    for arm in ARMS:
        say(f"\n== arm {arm}, paired differences, LR: frozen minus each method (mean ± s.e., folds, per-fold min..max)")
        for d in ATL:
            for size in (8, 16, 32):
                for m2 in METHODS[1:]:
                    x, se, k, rng = diff(d, arm, size, "frozen", m2)
                    if x is not None:
                        say(f"  {d:11s} {size:3d}  frozen - {m2:{W}s} {x:+.3f} ± {se:.3f} ({k})  [{rng[0]:+.3f}..{rng[1]:+.3f}]")

    say("\n== verdicts (as registered; LR, frozen minus the other method)")

    def verdict3(m2, arm):
        """the registered three-atlas arithmetic: (HELD | KILLED | MIXED, or None if a run is missing; the differences)"""
        ds = {(d, s): md(d, arm, s, "frozen", m2) for d in ATL for s in (8, 16)}
        if any(v is None for v in ds.values()):
            return None, ds
        held = all(v >= 0 for v in ds.values())
        killed = [d for d in ATL if ds[(d, 8)] <= -0.02 and ds[(d, 16)] <= -0.02]
        return ("HELD" if held else ("KILLED" if len(killed) >= 2 else "MIXED")), ds

    def v_three(m2, arm, label, recorded=False):
        v, ds = verdict3(m2, arm)
        detail = ", ".join(f"{d} {s}: " + ("-" if x is None else f"{x:+.3f}") for (d, s), x in ds.items())
        if v is None:
            return f"{label}: NOT SCORED (missing runs) ({detail})"
        return f"{label}: {v}{' (recorded, not a prediction)' if recorded else ''} ({detail})"

    def v_one(m2, arm, d, label):
        d8, d16 = md(d, arm, 8, "frozen", m2), md(d, arm, 16, "frozen", m2)
        if d8 is None or d16 is None:
            return f"{label}: NOT SCORED (missing runs)"
        v = "HELD" if d8 >= 0 and d16 >= 0 else ("KILLED" if d8 <= -0.02 and d16 <= -0.02 else "MIXED")
        return f"{label}: {v} (8: {d8:+.3f}, 16: {d16:+.3f})"

    say(v_one("markers", "U", "fetal_gut", "A1 (= D1) atlas C, no ceiling: frozen >= markers at 8 and 16"))
    say(v_one("spapros", "U", "fetal_gut", "A2 (= D2) atlas C, no ceiling: frozen >= SpaPROS at 8 and 16"))
    say(v_three("spapros", "P", "P1 ceiling P: frozen >= SpaPROS"))
    say(v_three("top_mean", "P", "P2 ceiling P: frozen >= top_mean"))
    say(v_three("scgenefit", "P", "P3 ceiling P: frozen >= scGeneFit"))
    say(v_three("spapros", "S", "S1 ceiling S: frozen >= SpaPROS"))
    say(v_three("top_mean", "S", "S2 ceiling S: frozen >= top_mean"))
    say(v_three("scgenefit", "S", "S3 ceiling S: frozen >= scGeneFit"))
    say(v_three("scgenefit_pw", "P", "    ceiling P: frozen >= scGeneFit pairwise", recorded=True))
    say(v_three("scgenefit_pw", "S", "    ceiling S: frozen >= scGeneFit pairwise", recorded=True))
    say(v_three("scgenefit_orders", "P", "    ceiling P: frozen >= scGeneFit, mean of 5 label orders", recorded=True))
    say(v_three("scgenefit_orders", "S", "    ceiling S: frozen >= scGeneFit, mean of 5 label orders", recorded=True))

    ratios = [(k, n, P[k]["cert"][n]["ratio"]) for k in P for n in ("8", "16")]
    if ratios:
        worst = min(ratios, key=lambda r: r[2])
        c2_missed = worst[2] < 0.95
        say(f"C2 certificate >= 95% at 8 and 16 on every fold of every arm: {'MISSED' if c2_missed else 'HELD'} "
            f"(lowest {100 * worst[2]:.1f}% at {worst[0]}, {worst[1]} genes; {len(P)} fold-arms; ILP status at 8 genes: "
            + ", ".join(f"{s} {sum(P[k]['cert']['8']['method'] == s for k in P)}"
                        for s in sorted({P[k]['cert']['8']['method'] for k in P})) + ")")
    else:
        c2_missed = None
        say("C2: NOT SCORED (no panels)")
    pk = {d: [md(d, "P", s, "spapros", m) for s in (8, 16, 32) for m in ("frozen", "hybrid")] for d in ATL}
    if any(v is None for vs in pk.values() for v in vs) or c2_missed is None:
        say("Product kill (ceiling P): NOT SCORED (missing runs)")
    else:
        hit = [d for d, vs in pk.items() if all(v >= 0.02 for v in vs)]
        say(f"Product kill (ceiling P; SpaPROS beats frozen and hybrid by >= 0.02 at 8, 16, 32 on >= 2 atlases, AND C2 "
            f"missed): {'TRIGGERED' if len(hit) >= 2 and c2_missed else 'not triggered'} (atlases where SpaPROS "
            f"beat both at every size: {hit or 'none'})")
    r3 = {d: md(d, "S", 8, "frozen", "spapros") for d in ATL}
    if any(v is None for v in r3.values()):
        say("R3: NOT SCORED (missing runs)")
    else:
        below = sum(v < 0.05 for v in r3.values())
        say(f"R3 (rival) ceiling S, frozen - SpaPROS at 8 genes < +0.05 on >= 2 atlases: {'HELD' if below >= 2 else 'MISSED'} ("
            + ", ".join(f"{d}: {v:+.3f}" for d, v in r3.items()) + "; no ceiling: "
            + ", ".join(f"{d} {md(d, 'U', 8, 'frozen', 'spapros'):+.3f}" for d in ("kidney", "mouse_lung")
                        if md(d, 'U', 8, 'frozen', 'spapros') is not None) + ")")
    r4 = {d: (md(d, "S", 8, "frozen", "top_mean"), md(d, "U", 8, "frozen", "top_mean")) for d in ("kidney", "mouse_lung")}
    if any(v is None for vs in r4.values() for v in vs):
        say("R4: NOT SCORED (missing runs)")
    else:
        held = all(s > u for s, u in r4.values())
        say(f"R4 (rival) ceiling S, frozen - top_mean at 8 genes larger than without a ceiling on kidney and mouse lung: "
            f"{'HELD' if held else 'MISSED'} (" + ", ".join(f"{d}: {s:+.3f} vs {u:+.3f}" for d, (s, u) in r4.items()) + ")")
    r5 = {d: {clf: md(d, "P", 8, "frozen", "spapros", clf) for clf in ("lr", "rf", "knn")} for d in ATL}
    if any(v is None for vs in r5.values() for v in vs.values()):
        say("R5: NOT SCORED (missing runs)")
    else:
        same = all(len({np.sign(v) for v in vs.values()}) == 1 for vs in r5.values())
        say(f"R5 (rival) ceiling P, same sign of frozen - SpaPROS at 8 genes under LR, RF, kNN on each atlas: "
            f"{'HELD' if same else 'MISSED'} (" + "; ".join(
                f"{d}: " + ", ".join(f"{c} {v:+.3f}" for c, v in vs.items()) for d, vs in r5.items()) + ")")

    say("\n== recorded: no ceiling on kidney and mouse lung (4 December panels; scGeneFit and top_mean added), LR")
    for d in ("kidney", "mouse_lung"):
        for s in (8, 16, 32):
            parts = []
            for m2 in ("top_mean", "scgenefit", "scgenefit_orders", "scgenefit_pw"):
                x, se, k, _ = diff(d, "U", s, "frozen", m2)
                parts.append(f"frozen - {m2} " + ("-" if x is None else f"{x:+.3f} ± {se:.3f} ({k})"))
            say(f"  {d:11s} {s:3d}: " + "; ".join(parts))

    say("\n== recorded: scGeneFit 'centers' under five seeded label orders, LR (the registered run codes the types in "
        "sorted order of their names; the PREREG's \"scGeneFit's label order\")")
    for arm, tag in (("P", "P3"), ("S", "S3")):
        say(f"  {tag} arithmetic with each order alone: " + ", ".join(
            f"order {o} {verdict3(f'scgenefit_o{o}', arm)[0] or 'NOT SCORED'}" for o in ORDERS))
    for arm in ARMS:
        for d in ATL:
            for s in (8, 16, 32):
                mean = md(d, arm, s, "frozen", "scgenefit_orders")
                if mean is None:
                    continue
                reg = md(d, arm, s, "frozen", "scgenefit")
                each = [x for x in (md(d, arm, s, "frozen", f"scgenefit_o{o}") for o in ORDERS) if x is not None]
                say(f"  {arm} {d:11s} {s:2d}: frozen - scGeneFit, registered order "
                    + ("-" if reg is None else f"{reg:+.3f}") + f"; mean of 5 orders {mean:+.3f}; each order "
                    f"{min(each):+.3f}..{max(each):+.3f} ({len(each)} orders)")

    say("\n== recorded: HVGs removed by each ceiling, per fold (most frequent symbols)")
    for d in ATL:
        for arm in ("P", "S"):
            ks = sorted(k for k in P if k.startswith(f"{d}|{arm}|"))
            if ks:
                c = Counter(s for k in ks for s in P[k]["removed_symbols"])
                say(f"  {d:11s} {arm}: " + ", ".join(str(len(P[k]["removed"])) for k in ks) + " of "
                    + ", ".join(str(len(P[k]["removed"]) + P[k]["pool"]) for k in ks[:1]) + " HVGs; "
                    + ", ".join(f"{g}×{n}" for g, n in c.most_common(12)))

    say("\n== recorded: panel brightness (median q99 of its genes; raw counts per cell from its genes) and separators "
        "(weakest pair; share of pairs with none), mean over folds")
    for arm in ARMS:
        for d in ATL:
            for size in (8, 16):
                parts = []
                for m in METHODS:
                    xs = [r for r in desc if r["data"] == d and r["arm"] == arm and r["size"] == size and r["method"] == m]
                    if xs:
                        parts.append(f"{m} {np.mean([r['q99_median'] for r in xs]):.2f}/"
                                     f"{np.mean([r['counts_per_cell'] for r in xs]):.0f}/"
                                     f"{np.mean([r['sep_min'] for r in xs]):.1f}/{np.mean([r['sep_none'] for r in xs]):.2f}")
                if parts:
                    say(f"  {arm} {d:11s} {size:2d}: " + "; ".join(parts))

    say("\n== recorded: certificate per fold-arm (8 genes: ILP status, ratio; 16 genes: ratio), run time, peak memory")
    for k in P:
        c = P[k]["cert"]
        say(f"  {k}: {c['8']['method']} {100 * c['8']['ratio']:.1f}%, "
            + ", ".join(f"{n}: {100 * c[n]['ratio']:.1f}%" for n in sorted(c, key=int) if n != "8")
            + f"; {P[k]['sec']:.0f} s, {P[k]['peak_gb']:.1f} GB")
    say("\n== recorded: SpaPROS and scGeneFit runs (status count; mean seconds)")
    for m in ("spapros", "scgenefit", "scgenefit_pw"):
        xs = [v for k, v in O.items() if k.endswith("|" + m)]
        if xs:
            bad = [k for k, v in O.items() if k.endswith("|" + m) and v["status"] != "ok"]
            say(f"  {m}: {len(xs) - len(bad)}/{len(xs)} ok, mean {np.mean([v['sec'] for v in xs]):.0f} s"
                + (f"; missing: {', '.join(bad)}" if bad else ""))
    if R:
        reg_key = lambda k: k[:-len("scgenefit_orders")] + "scgenefit"  # noqa: E731
        bad = [k for k, v in R.items() if v["status"] != "ok"]
        both = [k for k, v in R.items() if v["status"] == "ok" and O.get(reg_key(k), {}).get("status") == "ok"]
        same = sum(R[k]["sel0"] == O[reg_key(k)]["sel"] for k in both)
        say(f"  scgenefit_orders (recorded): {len(R) - len(bad)}/{len(R)} ok, "
            f"mean {np.mean([v['sec'] for v in R.values()]):.0f} s" + (f"; missing: {', '.join(bad)}" if bad else "")
            + f"; order 0 reproduces the registered panel at {same} of {len(both)} keys")
    with open(os.path.join(HERE, "ceil_summary.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
