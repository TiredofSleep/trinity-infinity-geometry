"""Score the registered predictions of PREREG_2026-12-11_human_spatial.md.

Reads every human_scores_*.json, human_panels*.json and human_outside*.json in --dir (default: this folder). Verdicts
are read on the plaque data alone (the open-licence dataset); the same numbers for the SEA-AD caudate data are printed
as a comparison, with no verdict. Differences are paired by fold (frozen minus the other method, LR unless stated) and
averaged over the folds both methods have. Works on partial results: a prediction whose runs are missing prints
NOT SCORED.

  python -I human_summary.py                (writes human_summary.log)
  python -I human_summary.py --dir=DIR      (the smoke test)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

DATASETS = ("plaque", "cah")
DECIDES = "plaque"
METHODS = ("frozen", "hybrid", "markers", "top_mean", "spapros", "scgenefit", "mrmr", "sepsolve", "phenotype_cover",
           "hopkins_cellcover", "scgenefit_pw", "random")
RIVALS = (("HS1", "markers"), ("HS2", "top_mean"), ("HS3", "spapros"), ("HS4", "scgenefit"), ("HS5", "mrmr"),
          ("HS6", "sepsolve"), ("HS7", "phenotype_cover"), ("HS8", "hopkins_cellcover"))
KILL_RIVALS = [m for _, m in RIVALS]
W = max(13, max(map(len, METHODS)))
CLFS = ("lr", "rf", "knn")
SIZES = (8, 16, 32)


def opts():
    o = {}
    for a in list(sys.argv[1:]):
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            o[k] = v
    return o


def main():
    folder = os.path.abspath(opts().get("dir", HERE))
    import human_lib as H                                   # after the folder is known (imports atlas_lib, numpy)
    P = H.read_all(folder, "human_panels", ("types", "panels"))
    O = H.read_all(folder, "human_outside", ("sel",))
    B, desc, cells, completed = {}, [], {}, []
    for p in sorted(glob.glob(os.path.join(folder, "human_scores_*.json"))):
        s = json.load(open(p))
        for r in s["rows"]:
            k = (r["data"], r["fold"], r["size"], r["method"], r["clf"])
            assert k not in B or B[k] == r["bacc"], f"{k} scored twice with different values"
            B[k] = r["bacc"]
        desc += s["desc"]
        completed += [dict(c, data=s["data"]) for c in s.get("completed", [])]
        for f, c in (s.get("cells") or {}).items():
            cells[(s["data"], int(f))] = c
    in_test = [d for d in DATASETS if d in P.get("_load", {})]
    out = []
    say = out.append
    say(f"datasets loaded: {', '.join(in_test) or 'none'}; verdicts on {DECIDES} only, cah is a comparison")

    def per_fold(d, size, m, clf="lr"):
        return {k[1]: v for k, v in B.items() if k[0] == d and k[2] == size and k[3] == m and k[4] == clf}

    def diff(d, size, m1, m2, clf="lr"):
        a, b = per_fold(d, size, m1, clf), per_fold(d, size, m2, clf)
        common = sorted(set(a) & set(b))
        x = np.array([a[f] - b[f] for f in common])
        if len(x) == 0:
            return None, None, 0, None
        se = x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")
        return float(x.mean()), float(se), len(x), (float(x.min()), float(x.max()))

    def md(d, size, m1, m2, clf="lr"):
        return diff(d, size, m1, m2, clf)[0]

    for clf in CLFS:
        say(f"\n== balanced accuracy on held-out donors, {clf.upper()} (mean over folds; folds in brackets)")
        say("dataset  size  " + "  ".join(f"{m:>{W}s}" for m in METHODS))
        for d in in_test:
            for size in SIZES:
                row = []
                for m in METHODS:
                    v = per_fold(d, size, m, clf)
                    row.append(f"{np.mean(list(v.values())):.3f} [{len(v)}]".rjust(W) if v else "-".rjust(W))
                say(f"{d:8s} {size:4d}  " + "  ".join(row))

    say("\n== paired differences, LR: frozen minus each method (mean ± s.e., folds, per-fold min..max)")
    for d in in_test:
        for size in SIZES:
            for m2 in METHODS[1:]:
                x, se, k, rng = diff(d, size, "frozen", m2)
                if x is not None:
                    say(f"  {d:8s} {size:3d}  frozen - {m2:{W}s} {x:+.3f} ± {se:.3f} ({k})  [{rng[0]:+.3f}..{rng[1]:+.3f}]")

    def verdict(d, m2, label):
        ds = {s: md(d, s, "frozen", m2) for s in (8, 16)}
        detail = ", ".join(f"{s}: " + ("-" if x is None else f"{x:+.3f}") for s, x in ds.items())
        if d not in in_test or any(v is None for v in ds.values()):
            return f"{label}: NOT SCORED (missing runs) ({detail})"
        v = "HELD" if all(x >= 0 for x in ds.values()) else (
            "KILLED" if all(x <= -0.02 for x in ds.values()) else "MIXED")
        return f"{label}: {v} ({detail})"

    for d in in_test:
        head = "verdicts (as registered)" if d == DECIDES else "comparison, no verdict (research only)"
        say(f"\n== {d}: {head}; LR, frozen minus the other method, fold mean, at 8 and 16 genes")
        for code, m in RIVALS:
            say(verdict(d, m, f"{code if d == DECIDES else '   '} frozen >= {m}"))
        say(verdict(d, "hybrid", "    frozen >= hybrid (recorded)"))
        say(verdict(d, "scgenefit_pw", "    frozen >= scGeneFit pairwise (recorded)"))
        say(verdict(d, "random", "    frozen >= random (recorded)"))
        keys = [k for k in P if k != "_load" and k.split("|")[0] == d]
        ratios = [(k, n, P[k]["cert"][n]["ratio"]) for k in keys for n in ("8", "16")]
        if ratios and all(r[2] is not None for r in ratios):
            worst = min(ratios, key=lambda r: r[2])
            say(f"{'C5' if d == DECIDES else '  '} certificate >= 95% at 8 and 16 on every fold: "
                f"{'MISSED' if worst[2] < 0.95 else 'HELD'} (lowest {100 * worst[2]:.1f}% at {worst[0]}, {worst[1]} genes)")
        else:
            say("C5: NOT SCORED (no panels)")
        k_ = {m: [(md(d, s, m, "frozen"), md(d, s, m, "hybrid")) for s in SIZES] for m in KILL_RIVALS}
        if any(x is None for v in k_.values() for pair in v for x in pair):
            say("Kill: NOT SCORED (missing runs)")
        else:
            hit = [m for m, v in k_.items() if all(a >= 0.02 and b >= 0.02 for a, b in v)]
            say(f"{'Kill' if d == DECIDES else '    '} (a rival ahead of frozen and hybrid by >= 0.02 at 8, 16 and 32): "
                f"{'TRIGGERED by ' + ', '.join(hit) if hit else 'not triggered'}")
        h16 = {f: v for f, v in ((f, per_fold(d, 16, "hybrid").get(f, None)) for f in per_fold(d, 16, "frozen"))}
        f16 = per_fold(d, 16, "frozen")
        if len(f16) < 3 or any(v is None for v in h16.values()) or md(d, 8, "hybrid", "frozen") is None \
                or md(d, 32, "hybrid", "frozen") is None:
            say("Hybrid rule: NOT SCORED (missing runs)")
        else:
            wins = {f: h16[f] - f16[f] for f in f16}
            n_win = sum(v >= 0.01 for v in wins.values())
            m8, m32 = md(d, 8, "hybrid", "frozen"), md(d, 32, "hybrid", "frozen")
            replaces = n_win >= 2 and m8 >= -0.005 and m32 >= -0.005
            say(f"{'Hybrid' if d == DECIDES else '      '} replaces frozen: {'YES' if replaces else 'no (footnote)'} "
                f"(hybrid - frozen at 16 per fold " + " ".join(f"{v:+.3f}" for _, v in sorted(wins.items()))
                + f", >= +0.01 on {n_win} of {len(wins)}; fold mean at 8 {m8:+.3f}, at 32 {m32:+.3f})")
        r13, r14 = md(d, 16, "frozen", "mrmr"), md(d, 8, "frozen", "spapros")
        tag = "" if d == DECIDES else " (comparison)"
        say(f"R13{tag} frozen - mRMR >= +0.02 at 16 genes: " + ("NOT SCORED" if r13 is None else
            f"{'HELD' if r13 >= 0.02 else 'MISSED'} ({r13:+.3f})"))
        say(f"R14{tag} frozen - SpaPROS >= +0.05 at 8 genes: " + ("NOT SCORED" if r14 is None else
            f"{'HELD' if r14 >= 0.05 else 'MISSED'} ({r14:+.3f})"))

    say("\n== recorded: per fold, LR at 8 and 16 genes")
    for d in in_test:
        for k in sorted((k for k in P if k != "_load" and k.startswith(d + "|")), key=lambda k: int(k.split("|")[1])):
            f = int(k.split("|")[1])
            parts = []
            for size in (8, 16):
                vals = {m: per_fold(d, size, m).get(f) for m in METHODS}
                parts.append(f"{size}: " + ", ".join(f"{m} {v:.3f}" for m, v in vals.items() if v is not None))
            c = cells.get((d, f), {})
            say(f"  {k} test {', '.join(P[k]['test_donors'])} ({c.get('test', P[k]['n_test'])} cells; classifiers "
                f"trained on {c.get('clf_train', '?')}): " + " | ".join(parts))

    say("\n== recorded: RF and kNN, frozen minus each rival (fold mean) at 8 / 16 / 32")
    for d in in_test:
        for clf in ("rf", "knn"):
            for _, m in RIVALS:
                xs = [md(d, s, "frozen", m, clf) for s in SIZES]
                say(f"  {d:8s} {clf:3s} vs {m:{W}s} " + "  ".join("-" if x is None else f"{x:+.3f}" for x in xs))

    say("\n== recorded: brightness (median q99 / raw counts per cell from its genes) and separators (weakest pair / "
        "share of pairs with none), mean over folds")
    for d in in_test:
        for size in (8, 16):
            parts = []
            for m in METHODS:
                xs = [r for r in desc if r["data"] == d and r["size"] == size and r["method"] == m]
                if xs:
                    cpc = [r["counts_per_cell"] for r in xs if r["counts_per_cell"] is not None]
                    parts.append(f"{m} {np.mean([r['q99_median'] for r in xs]):.2f}/"
                                 + (f"{np.mean(cpc):.1f}" if cpc else "-")
                                 + f"/{np.mean([r['sep_min'] for r in xs]):.1f}/{np.mean([r['sep_none'] for r in xs]):.2f}")
            if parts:
                say(f"  {d:8s} {size:2d}: " + "; ".join(parts))

    say("\n== recorded: data loaded (the one-time draw), certificates, run times")
    for d in in_test:
        say(f"  {d}: {json.dumps(P['_load'][d])}")
    for k in [k for k in P if k != "_load"]:
        c = P[k]["cert"]
        say(f"  {k}: 8: {100 * c['8']['ratio']:.1f}%, 16: {100 * c['16']['ratio']:.1f}%; {P[k]['n_items']} items, "
            f"density {P[k]['cover_density']:.3f}; hybrid knife-edge genes {P[k].get('hybrid_edge')}; "
            + ", ".join(f"{n} genes {P[k]['sec_size'][n]:.0f} s" for n in ("8", "16", "32"))
            + f"; {P[k]['sec']:.0f} s, {P[k]['peak_gb']:.1f} GB")
    say("\n== recorded: rival runs (status; mean seconds; notes)")
    for m in KILL_RIVALS[2:] + ["scgenefit_pw"]:
        xs = {k: v for k, v in O.items() if k != "_load" and k.endswith("|" + m)}
        if xs:
            bad = [k for k, v in xs.items() if v["status"] != "ok"]
            say(f"  {m}: {len(xs) - len(bad)}/{len(xs)} ok, mean {np.mean([v['sec'] for v in xs.values()]):.0f} s"
                + (f"; failed: {', '.join(bad)}" if bad else ""))
            for k, v in sorted(xs.items()):
                info = {kk: vv for kk, vv in (v.get("info") or {}).items() if kk in
                        ("c", "coverage", "uncapped_size", "incomplete_pairs", "threshold", "inner_f1", "time_limited")}
                uns = (v.get("info") or {}).get("unsolved")
                if info or uns:
                    say(f"    {k}: {json.dumps(info)}" + (f"; unsolved {len(uns)}" if uns else ""))
    if completed:
        say("\n== recorded: rival panels completed from the markers order")
        for c in completed:
            say(f"  {c['data']}|{c['fold']}|{c['size']}|{c['method']}: returned {c['returned']}, added {c['added']}")
    with open(os.path.join(folder, "human_summary.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
