"""Score the registered predictions of PREREG_2026-12-08_spatial_heldout.md.

Reads every spatial_scores_*.json, spatial_panels*.json and spatial_outside*.json in --dir (default: this folder).
A dataset is in the test when the panel run loaded it (Z always; M only if the author downloaded it). Works on partial
results: a prediction whose runs are missing prints NOT SCORED. Differences are paired by fold (frozen minus the other
method, LR unless stated), averaged over the folds both methods have, as in ../atlas/ceil_summary.py.

  python -I spatial_summary.py                (writes spatial_summary.log)
  python -I spatial_summary.py --dir=DIR      (the smoke test)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

DATASETS = ("zhuang", "moffitt")
METHODS = ("frozen", "hybrid", "markers", "spapros", "top_mean", "scgenefit", "scgenefit_pw", "random")
W = max(13, max(map(len, METHODS)))
CLFS = ("lr", "rf", "knn")


def opts():
    o = {}
    for a in list(sys.argv[1:]):
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            o[k] = v
    return o


def main():
    folder = os.path.abspath(opts().get("dir", HERE))
    import spatial_lib as S                                  # after the folder is known (imports atlas_lib, numpy)
    P = S.read_all(folder, "spatial_panels", ("types", "panels"))
    O = S.read_all(folder, "spatial_outside", ("sel",))
    B, desc, cells = {}, [], {}
    for p in sorted(glob.glob(os.path.join(folder, "spatial_scores_*.json"))):
        s = json.load(open(p))
        for r in s["rows"]:
            k = (r["data"], r["fold"], r["size"], r["method"], r["clf"])
            assert k not in B or B[k] == r["bacc"], f"{k} scored twice with different values"
            B[k] = r["bacc"]
        desc += s["desc"]
        for f, c in (s.get("cells") or {}).items():
            cells[(s["data"], int(f))] = c
    in_test = [d for d in DATASETS if d in P.get("_load", {})]
    out = []
    say = out.append
    say(f"datasets in the test: {', '.join(in_test) or 'none'}")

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
        say(f"\n== balanced accuracy on held-out animals, {clf.upper()} (mean over folds; folds in brackets)")
        say("dataset   size  " + "  ".join(f"{m:>{W}s}" for m in METHODS))
        for d in in_test:
            for size in (8, 16, 32):
                cells_ = []
                for m in METHODS:
                    v = per_fold(d, size, m, clf)
                    cells_.append(f"{np.mean(list(v.values())):.3f} [{len(v)}]".rjust(W) if v else "-".rjust(W))
                say(f"{d:9s} {size:4d}  " + "  ".join(cells_))

    say("\n== paired differences, LR: frozen minus each method (mean ± s.e., folds, per-fold min..max)")
    for d in in_test:
        for size in (8, 16, 32):
            for m2 in METHODS[1:]:
                x, se, k, rng = diff(d, size, "frozen", m2)
                if x is not None:
                    say(f"  {d:9s} {size:3d}  frozen - {m2:{W}s} {x:+.3f} ± {se:.3f} ({k})  [{rng[0]:+.3f}..{rng[1]:+.3f}]")

    say("\n== verdicts (as registered; LR, frozen minus the other method, on each dataset in the test)")

    def verdict(m2, label):
        ds = {(d, s): md(d, s, "frozen", m2) for d in in_test for s in (8, 16)}
        detail = ", ".join(f"{d} {s}: " + ("-" if x is None else f"{x:+.3f}") for (d, s), x in ds.items())
        if not in_test or any(v is None for v in ds.values()):
            return f"{label}: NOT SCORED (missing runs) ({detail})"
        held = all(v >= 0 for v in ds.values())
        killed = all(ds[(d, 8)] <= -0.02 and ds[(d, 16)] <= -0.02 for d in in_test)
        v = "HELD" if held else ("KILLED" if killed else "MIXED")
        if v == "MIXED":
            per = "; ".join(f"{d}: " + ("held" if ds[(d, 8)] >= 0 and ds[(d, 16)] >= 0 else
                                        "killed" if ds[(d, 8)] <= -0.02 and ds[(d, 16)] <= -0.02 else "mixed")
                            for d in in_test)
            return f"{label}: MIXED ({detail}; dataset by dataset: {per})"
        return f"{label}: {v} ({detail})"

    say(verdict("markers", "Q1 frozen >= markers"))
    say(verdict("spapros", "Q2 frozen >= SpaPROS"))
    say(verdict("scgenefit", "Q3 frozen >= scGeneFit"))
    say(verdict("top_mean", "Q4 frozen >= top_mean"))
    say(verdict("hybrid", "    frozen >= hybrid (recorded)"))
    say(verdict("scgenefit_pw", "    frozen >= scGeneFit pairwise (recorded)"))
    say(verdict("random", "    frozen >= random (recorded)"))

    keys = [k for k in P if k != "_load" and k.split("|")[0] in in_test]
    ratios = [(k, n, P[k]["cert"][n]["ratio"]) for k in keys for n in ("8", "16")]
    if ratios and all(r[2] is not None for r in ratios):
        worst = min(ratios, key=lambda r: r[2])
        c3_missed = worst[2] < 0.95
        say(f"C3 certificate >= 95% at 8 and 16 on every fold: {'MISSED' if c3_missed else 'HELD'} (lowest "
            f"{100 * worst[2]:.1f}% at {worst[0]}, {worst[1]} genes; {len(keys)} folds)")
    else:
        c3_missed = None
        say("C3: NOT SCORED (no panels)")
    pk = {d: [md(d, s, "spapros", m) for s in (8, 16, 32) for m in ("frozen", "hybrid")] for d in in_test}
    if not in_test or any(v is None for vs in pk.values() for v in vs) or c3_missed is None:
        say("Product kill: NOT SCORED (missing runs)")
    else:
        hit = [d for d, vs in pk.items() if all(v >= 0.02 for v in vs)]
        say(f"Product kill (SpaPROS beats frozen and hybrid by >= 0.02 at 8, 16 and 32 on every dataset, AND C3 missed): "
            f"{'TRIGGERED' if len(hit) == len(in_test) and c3_missed else 'not triggered'} (datasets where SpaPROS beat "
            f"both at every size: {hit or 'none'})")
    r6 = {d: md(d, 8, "frozen", "spapros") for d in in_test}
    if not in_test or any(v is None for v in r6.values()):
        say("R6: NOT SCORED (missing runs)")
    else:
        say(f"R6 (rival) frozen - SpaPROS at 8 genes < +0.05 on every dataset: "
            f"{'HELD' if all(v < 0.05 for v in r6.values()) else 'MISSED'} ("
            + ", ".join(f"{d}: {v:+.3f}" for d, v in r6.items()) + "; dissociated atlases, no ceiling or SpaPROS's own: "
            "+0.13 to +0.15)")
    r7 = {d: {clf: md(d, 8, "frozen", "spapros", clf) for clf in CLFS} for d in in_test}
    if not in_test or any(v is None for vs in r7.values() for v in vs.values()):
        say("R7: NOT SCORED (missing runs)")
    else:
        flip = [d for d, vs in r7.items() if min(vs.values()) < 0 < max(vs.values())]   # an exact zero flips nothing
        same = not flip
        say(f"R7 (rival) same sign of frozen - SpaPROS at 8 genes under LR, RF, kNN on each dataset: "
            f"{'HELD' if same else 'MISSED'} (" + "; ".join(
                f"{d}: " + ", ".join(f"{c} {v:+.3f}" for c, v in vs.items()) for d, vs in r7.items()) + ")")

    say("\n== recorded: per fold, LR at 8 and 16 genes (which held-out animals are hardest)")
    for d in in_test:
        for k in sorted((k for k in keys if k.startswith(d + "|")), key=lambda k: int(k.split("|")[1])):
            f = int(k.split("|")[1])
            parts = []
            for size in (8, 16):
                vals = {m: per_fold(d, size, m).get(f) for m in METHODS}
                parts.append(f"{size}: " + ", ".join(f"{m} {v:.3f}" for m, v in vals.items() if v is not None))
            c = cells.get((d, f), {})
            say(f"  {k} test {', '.join(P[k]['test_donors'][:4])}{' ...' if len(P[k]['test_donors']) > 4 else ''} "
                f"({c.get('test', P[k]['n_test'])} cells; classifiers trained on {c.get('clf_train', '?')}): "
                + " | ".join(parts))

    say("\n== recorded: panel brightness (median q99 of its genes; on Z raw counts per cell from its genes) and "
        "separators (weakest pair; share of pairs with none), mean over folds")
    for d in in_test:
        for size in (8, 16):
            parts = []
            for m in METHODS:
                xs = [r for r in desc if r["data"] == d and r["size"] == size and r["method"] == m]
                if xs:
                    cpc = [r["counts_per_cell"] for r in xs if r["counts_per_cell"] is not None]
                    parts.append(f"{m} {np.mean([r['q99_median'] for r in xs]):.2f}/"
                                 + (f"{np.mean(cpc):.0f}" if cpc else "-")
                                 + f"/{np.mean([r['sep_min'] for r in xs]):.1f}/{np.mean([r['sep_none'] for r in xs]):.2f}")
            if parts:
                say(f"  {d:9s} {size:2d}: " + "; ".join(parts))

    say("\n== recorded: data loaded (the one-time draw)")
    for d in in_test:
        say(f"  {d}: {json.dumps(P['_load'][d])}")
    say("\n== recorded: certificate per fold (ratios at 8 and 16), items, cover density, run time, peak memory")
    for k in keys:
        c = P[k]["cert"]
        say(f"  {k}: 8: {100 * c['8']['ratio']:.1f}%, 16: {100 * c['16']['ratio']:.1f}% (32: {c['32']['method']}, "
            f"no certificate); {P[k]['n_items']} items, density {P[k]['cover_density']:.3f}; "
            + ", ".join(f"{n} genes {P[k]['sec_size'][n]:.0f} s" for n in ("8", "16", "32"))
            + f"; {P[k]['sec']:.0f} s, {P[k]['peak_gb']:.1f} GB")
    say("\n== recorded: SpaPROS and scGeneFit runs (status count; mean seconds)")
    for m in ("spapros", "scgenefit", "scgenefit_pw"):
        xs = {k: v for k, v in O.items() if k != "_load" and k.endswith("|" + m) and k.split("|")[0] in in_test}
        if xs:
            bad = [k for k, v in xs.items() if v["status"] != "ok"]
            say(f"  {m}: {len(xs) - len(bad)}/{len(xs)} ok, mean {np.mean([v['sec'] for v in xs.values()]):.0f} s"
                + (f"; missing: {', '.join(bad)}" if bad else ""))
    with open(os.path.join(folder, "spatial_summary.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
