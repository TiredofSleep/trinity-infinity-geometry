"""Score the registered predictions of PREREG_2026-12-04_held_out_donors.md from atlas_scores.json and
atlas_panels.json.

  python -I atlas_summary.py      (writes atlas_summary.log)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

ATL = ("kidney", "mouse_lung")


def main():
    rows = []                           # per atlas: atlas_scores_<atlas>.json if present, else atlas_scores.json
    for data in ATL:
        pa = os.path.join(HERE, f"atlas_scores_{data}.json")
        src = pa if os.path.exists(pa) else os.path.join(HERE, "atlas_scores.json")
        rows += [r for r in json.load(open(src)) if r["data"] == data]
    P = json.load(open(os.path.join(HERE, "atlas_panels.json")))
    out = []
    say = out.append

    def per_fold(data, size, method, clf):
        return {r["fold"]: r["bacc"] for r in rows
                if r["data"] == data and r["size"] == size and r["method"] == method and r["clf"] == clf}

    def diff(data, size, m1, m2, clf="lr"):
        a, b = per_fold(data, size, m1, clf), per_fold(data, size, m2, clf)
        common = sorted(set(a) & set(b))
        d = np.array([a[f] - b[f] for f in common])
        if len(d) == 0:
            return None, None, 0
        se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float("nan")
        return float(d.mean()), float(se), len(d)

    methods = ("frozen", "markers", "hybrid", "ck_tree", "spapros", "random")
    for clf in ("lr", "rf", "knn"):
        say(f"\n== balanced accuracy on held-out donors, {clf.upper()} (mean over folds; folds in brackets)")
        say("atlas       size  " + "  ".join(f"{m:>15s}" for m in methods))
        for data in ATL:
            for size in (8, 16, 32):
                cells = []
                for m in methods:
                    v = per_fold(data, size, m, clf)
                    cells.append(f"{np.mean(list(v.values())):.3f} [{len(v)}]".rjust(15) if v else "-".rjust(15))
                say(f"{data:11s} {size:4d}  " + "  ".join(cells))

    say("\n== paired differences, LR (mean ± s.e. over folds, folds)")
    for data in ATL:
        for size in (8, 16, 32):
            for m2 in ("markers", "hybrid", "spapros"):
                d, se, k = diff(data, size, "frozen", m2)
                if d is not None:
                    say(f"  {data:11s} {size:3d}  frozen - {m2:8s} {d:+.3f} ± {se:.3f} ({k})")
            d, se, k = diff(data, size, "ck_tree", "hybrid")
            if d is not None:
                say(f"  {data:11s} {size:3d}  ck_tree - hybrid   {d:+.3f} ± {se:.3f} ({k})")

    say("\n== wins of frozen per (fold, size, classifier)")
    for m2 in ("markers", "hybrid", "spapros"):
        w = t = 0
        for data in ATL:
            for size in (8, 16, 32):
                for clf in ("lr", "rf", "knn"):
                    a, b = per_fold(data, size, "frozen", clf), per_fold(data, size, m2, clf)
                    for f in set(a) & set(b):
                        t += 1
                        w += a[f] > b[f]
        say(f"  vs {m2}: {w}/{t}")

    say("\n== verdicts (as registered)")

    def mean_diff(data, size, m1, m2, clf="lr"):
        return diff(data, size, m1, m2, clf)[0]

    def verdict_ge(m2, name):
        ds = {(data, s): mean_diff(data, s, "frozen", m2) for data in ATL for s in (8, 16)}
        if any(v is None for v in ds.values()):
            return f"{name}: NOT SCORED (missing runs)"
        held = all(v >= 0 for v in ds.values())
        killed = all(v <= -0.02 for v in ds.values())
        detail = ", ".join(f"{data} {s}: {v:+.3f}" for (data, s), v in ds.items())
        return f"{name}: {'HELD' if held else ('KILLED' if killed else 'MISSED, kill not triggered')} ({detail})"

    say(verdict_ge("markers", "D1 frozen >= markers at 8 and 16, both atlases"))
    say(verdict_ge("spapros", "D2 frozen >= SpaPROS at 8 and 16, both atlases"))
    ck = {(data, s): mean_diff(data, s, "ck_tree", "hybrid") for data in ATL for s in (8, 16)}
    if all(v is not None for v in ck.values()):
        held = all(v > 0 for v in ck.values())
        killed = all(v < 0 for v in ck.values())
        say(f"D3 ck-tree beats hybrid: {'HELD' if held else ('KILLED (ck-tree dropped)' if killed else 'UNDECIDED (mixed)')} ("
            + ", ".join(f"{data} {s}: {v:+.3f}" for (data, s), v in ck.items()) + ")")
    ratios = [(k, n, P[k]["cert"][str(n)]["ratio"]) for k in P for n in (8, 16)]
    worst = min(ratios, key=lambda r: r[2])
    say(f"C1 certificate >= 95% at 8 and 16 on every fold: {'HELD' if worst[2] >= 0.95 else 'MISSED'} "
        f"(lowest {100 * worst[2]:.1f}% at {worst[0]}, {worst[1]} genes; ILP status at 8 genes: "
        + ", ".join(sorted({P[k]['cert']['8']['method'] for k in P})) + ")")
    sp_all = []
    for data in ATL:
        for s in (8, 16, 32):
            for m in ("frozen", "hybrid", "ck_tree"):
                v = mean_diff(data, s, "spapros", m)
                sp_all.append(v is not None and v >= 0.02)
    say(f"Product kill (SpaPROS beats every variant by >= 0.02 at all sizes AND C1 missed): "
        f"{'TRIGGERED' if all(sp_all) and worst[2] < 0.95 else 'not triggered'}")
    r1 = {data: mean_diff(data, 8, "frozen", "markers") for data in ATL}
    say(f"R1 (rival) frozen - markers at 8 genes < +0.04 on both atlases: "
        f"{'HELD' if all(v is not None and v < 0.04 for v in r1.values()) else 'MISSED'} ("
        + ", ".join(f"{d}: {v:+.3f}" for d, v in r1.items()) + ")")
    signs = {data: {clf: np.sign(mean_diff(data, 8, "frozen", "markers", clf)) for clf in ("lr", "rf", "knn")} for data in ATL}
    same = all(len(set(s.values())) == 1 for s in signs.values())
    say(f"R2 (rival) same sign of frozen - markers at 8 genes under LR, RF, kNN: {'HELD' if same else 'MISSED'} ({signs})")

    say("\n== recorded: separators (weakest pair; share of type pairs with none), mean over folds")
    for data in ATL:
        for n in ("8", "16"):
            parts = []
            for m in ("frozen", "markers", "hybrid", "ck_tree"):
                st = [P[k]["sepstats"][n][m] for k in P if k.startswith(data + "|")]
                parts.append(f"{m} {np.mean([s[0] for s in st]):.1f} / {np.mean([s[1] for s in st]):.2f}")
            say(f"  {data:11s} {n:>2s}: " + "; ".join(parts))
    say("  runtime and peak memory per fold: " + ", ".join(f"{k} {P[k]['sec']:.0f} s {P[k]['peak_gb']:.1f} GB" for k in P))
    with open(os.path.join(HERE, "atlas_summary.log"), "w") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
