"""Verdicts of the cytometry test (PREREG_2026-12-10_cytometry.md), read from cyto_scores.json and cyto_panels.json.

LR decides; differences are frozen minus the other method, balanced accuracy, per fold and their mean over folds.
  K1-K6  frozen >= markers, SepSolve, mRMR, PhenotypeCover, Hopkins CellCover, SCMER (each only if its arm ran):
         HELD   >= 0 at every budget (4, 6, 8, 12), fold mean;
         KILLED the other method ahead by >= 0.02 at every budget, fold mean;
         MIXED  anything else.
  C4     every frozen panel proven >= 95% of optimal, every budget and fold.
  KILL   some rival ahead of both frozen and hybrid by >= 0.02 at every budget, fold mean.
  HYBRID replaces frozen as the default only if hybrid - frozen >= +0.01 at 8 markers on both folds and the fold mean
         of hybrid - frozen is >= -0.005 at 4 and at 12 markers (the claude.ai rule, mapped to these budgets).
  R9     frozen - markers >= +0.05 at 4 markers, fold mean.
  R10    |frozen - SepSolve| <= 0.02 at 12 markers, fold mean.

  python -I cyto_summary.py levine32 [--dir=DIR]        (writes cyto_summary.log)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402

L = C.AL
OPTS = L.pop_options()
DIR = os.path.abspath(OPTS.get("dir", HERE))
RIVALS = (("K1", "markers"), ("K2", "sepsolve"), ("K3", "mrmr"), ("K4", "phenotype_cover"),
          ("K5", "hopkins_cellcover"), ("K6", "scmer"))
SHOW = ("frozen", "hybrid", "markers", "sepsolve", "mrmr", "phenotype_cover", "hopkins_cellcover", "scmer", "random")


def main():
    name = sys.argv[1]
    S = json.load(open(os.path.join(DIR, "cyto_scores.json")))
    P = json.load(open(os.path.join(DIR, "cyto_panels.json")))
    keys = sorted(k for k in S if k.startswith(name + "|"))
    log = open(os.path.join(DIR, "cyto_summary.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    def acc(k, m, n, c="lr"):
        return S[k]["acc"].get(m, {}).get(str(n), {}).get(c)

    def diffs(m, n, c="lr", base="frozen"):
        v = [acc(k, base, n, c) - acc(k, m, n, c) for k in keys if acc(k, m, n, c) is not None]
        return v if len(v) == len(keys) else None

    say(f"{name}: folds {keys}")
    say("\nLR balanced accuracy, mean over folds (per fold in brackets)")
    say("method".ljust(20) + "".join(f"{n:>22}" for n in C.BUDGETS))
    for m in SHOW:
        if all(acc(k, m, C.BUDGETS[0]) is None for k in keys):
            continue
        cells = []
        for n in C.BUDGETS:
            v = [acc(k, m, n) for k in keys]
            cells.append("-" if None in v else f"{sum(v) / len(v):.3f} [" + " ".join(f"{x:.3f}" for x in v) + "]")
        say(m.ljust(20) + "".join(f"{c:>22}" for c in cells))

    say("\nVerdicts (frozen minus the other method, LR, fold mean)")
    verdicts = {}
    for tag, m in RIVALS:
        dd = {n: diffs(m, n) for n in C.BUDGETS}
        if any(v is None for v in dd.values()):
            say(f"  {tag} frozen >= {m}: not in the test (arm absent)")
            continue
        mean = {n: sum(v) / len(v) for n, v in dd.items()}
        v = "HELD" if all(x >= 0 for x in mean.values()) else \
            "KILLED" if all(x <= -0.02 for x in mean.values()) else "MIXED"
        verdicts[tag] = v
        say(f"  {tag} frozen >= {m}: {v}  (" + ", ".join(f"{n}: {mean[n]:+.3f}" for n in C.BUDGETS) + ")")

    ratios = [(k, n, P[k]["cert"][str(n)]["ratio"]) for k in keys for n in C.BUDGETS]
    low = min(ratios, key=lambda t: t[2])
    say(f"  C4 certificate >= 95% everywhere: {'HELD' if low[2] >= 0.95 else 'MISSED'} "
        f"(lowest {100 * low[2]:.1f}% at {low[0]}, {low[1]} markers)")

    kill = []
    for _, m in RIVALS:
        dd = [(diffs(m, n), diffs(m, n, base="hybrid")) for n in C.BUDGETS]
        if all(a is not None and b is not None for a, b in dd) and \
                all(sum(a) / len(a) <= -0.02 and sum(b) / len(b) <= -0.02 for a, b in dd):
            kill.append(m)
    say(f"  KILL (a rival ahead of frozen and hybrid by >= 0.02 at every budget): "
        f"{'TRIGGERED by ' + ', '.join(kill) if kill else 'not triggered'}")

    h8 = [acc(k, "hybrid", 8) - acc(k, "frozen", 8) for k in keys]
    h4 = sum(acc(k, "hybrid", 4) - acc(k, "frozen", 4) for k in keys) / len(keys)
    h12 = sum(acc(k, "hybrid", 12) - acc(k, "frozen", 12) for k in keys) / len(keys)
    rep = all(x >= 0.01 for x in h8) and h4 >= -0.005 and h12 >= -0.005
    say(f"  HYBRID replaces frozen: {'YES' if rep else 'no (footnote)'}  (hybrid - frozen at 8 per fold "
        + " ".join(f"{x:+.3f}" for x in h8) + f"; fold mean at 4 {h4:+.3f}, at 12 {h12:+.3f})")

    r9 = diffs("markers", 4)
    r9m = sum(r9) / len(r9)
    say(f"  R9 frozen - markers >= +0.05 at 4 markers: {'HELD' if r9m >= 0.05 else 'MISSED'} ({r9m:+.3f})")
    r10 = diffs("sepsolve", 12)
    r10m = sum(r10) / len(r10)
    say(f"  R10 |frozen - SepSolve| <= 0.02 at 12 markers: {'HELD' if abs(r10m) <= 0.02 else 'MISSED'} ({r10m:+.3f})")

    say("\nRecorded: RF and kNN (frozen minus each method, fold mean)")
    for c in ("rf", "knn"):
        for _, m in RIVALS:
            dd = [diffs(m, n, c) for n in C.BUDGETS]
            if any(v is None for v in dd):
                continue
            say(f"  {c} vs {m}: " + ", ".join(f"{n}: {sum(v) / len(v):+.3f}" for n, v in zip(C.BUDGETS, dd)))


if __name__ == "__main__":
    main()
