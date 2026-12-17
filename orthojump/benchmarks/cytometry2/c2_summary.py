"""Verdicts of the second cytometry test (PREREG_2026-12-12_cytometry_second.md and its A1), read from
c2_scores.json and c2_panels.json. LR decides; differences are frozen minus the other method, balanced accuracy, per
fold and their mean over folds.
  KILL (S)  K = the mean over 4, 6, 8, 12 of frozen - SepSolve; K < 0 -> cytometry stops being a lead claim.
  KILL (M)  A1: K_M = the mean over 4, 6, 8, 12 of frozen - mRMR; K_M < 0 -> the claim narrows to "beats the published
            panel-design tools; level with mRMR". Read independently of KILL (S). Frozen - mRMR is reported at every
            budget, fold mean and per fold.
  K1-K6     recorded with the Levine rule: HELD >= 0 at every budget; KILLED the other ahead by >= 0.02 at every
            budget; MIXED anything else (markers, SepSolve, mRMR, PhenotypeCover, Hopkins CellCover, SCMER).
  C4        recorded: every frozen panel proven >= 95% of optimal at every budget on both folds (an LP that did not
            finish leaves C4 incomplete).
  R16       (mine) mRMR ahead of frozen at 4 markers, fold mean.
  R17       (mine) K >= +0.10.
  Recorded  near-duplicate counts per method and budget; RF and kNN; hybrid - frozen.

  python -I c2_summary.py [--dir=DIR]        (writes c2_summary.log and c2_summary.json)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c2_lib as K  # noqa: E402

L = K.AL
OPTS = L.pop_options()
DIR = os.path.abspath(OPTS.get("dir", HERE))
RIVALS = (("K1", "markers"), ("K2", "sepsolve"), ("K3", "mrmr"), ("K4", "phenotype_cover"),
          ("K5", "hopkins_cellcover"), ("K6", "scmer"))
SHOW = ("frozen", "hybrid", "markers", "sepsolve", "mrmr", "phenotype_cover", "hopkins_cellcover", "scmer", "random")


def main():
    S = json.load(open(os.path.join(DIR, "c2_scores.json")))
    P = K.read_all(DIR, "c2_panels")
    keys = sorted(k for k in S if k.startswith(K.NAME + "|"))
    assert keys, "no scored folds"
    log = open(os.path.join(DIR, "c2_summary.log"), "w", encoding="utf-8")
    B = K.BUDGETS

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    def acc(k, m, n, c="lr"):
        return S[k]["acc"].get(m, {}).get(str(n), {}).get(c)

    def diffs(m, n, c="lr", base="frozen"):
        v = [acc(k, base, n, c) - acc(k, m, n, c) for k in keys if acc(k, m, n, c) is not None
             and acc(k, base, n, c) is not None]
        return v if len(v) == len(keys) else None

    def fmean(v):
        return sum(v) / len(v)

    say(f"{K.NAME}: folds {keys} (train mice -> test mice: "
        + "; ".join(f"{P[k]['train_mice']} -> {P[k]['test_mice']}" for k in keys) + ")")
    say("\nLR balanced accuracy, mean over folds (per fold in brackets)")
    say("method".ljust(20) + "".join(f"{n:>22}" for n in B))
    for m in SHOW:
        if all(acc(k, m, B[0]) is None for k in keys):
            continue
        cells = []
        for n in B:
            v = [acc(k, m, n) for k in keys]
            cells.append("-" if None in v else f"{fmean(v):.3f} [" + " ".join(f"{x:.3f}" for x in v) + "]")
        say(m.ljust(20) + "".join(f"{c:>22}" for c in cells))

    out = dict(verdicts={}, diffs={})
    say("\nThe kills (LR, fold means, averaged over the budgets)")
    for tag, m, consequence in (("KILL_S", "sepsolve", "cytometry stops being a lead claim"),
                                ("KILL_M", "mrmr", "the claim narrows to 'beats the published panel-design tools; "
                                                   "level with mRMR'")):
        dd = {n: diffs(m, n) for n in B}
        if any(v is None for v in dd.values()):
            say(f"  {tag} frozen - {m}: arm absent; NOT DETERMINED")
            out["verdicts"][tag] = "NOT DETERMINED"
            continue
        per_budget = {n: fmean(v) for n, v in dd.items()}
        k_val = fmean(list(per_budget.values()))
        fired = k_val < 0
        out["verdicts"][tag] = "FIRED" if fired else "HELD"
        out["diffs"][m] = dict(mean=k_val, per_budget=per_budget, per_fold={n: v for n, v in dd.items()})
        say(f"  {tag} frozen - {m}: {k_val:+.4f} -> {'FIRED: ' + consequence if fired else 'HELD (not fired)'}")
        say("    per budget (fold mean [per fold]): " + "; ".join(
            f"{n}: {per_budget[n]:+.4f} [" + " ".join(f"{x:+.3f}" for x in dd[n]) + "]" for n in B))

    say("\nRecorded with the Levine rule (frozen minus the other method, LR, fold mean)")
    for tag, m in RIVALS:
        dd = {n: diffs(m, n) for n in B}
        if any(v is None for v in dd.values()):
            say(f"  {tag} frozen >= {m}: not in the test (arm absent)")
            continue
        mean = {n: fmean(v) for n, v in dd.items()}
        v = "HELD" if all(x >= 0 for x in mean.values()) else \
            "KILLED" if all(x <= -0.02 for x in mean.values()) else "MIXED"
        out["verdicts"][tag] = v
        out["diffs"].setdefault(m, {}).setdefault("per_budget", mean)
        say(f"  {tag} frozen >= {m}: {v}  (" + ", ".join(f"{n}: {mean[n]:+.3f}" for n in B) + ")")

    cells = [(k, n, P[k]["cert"][str(n)]) for k in keys for n in B]
    unfinished = [(k, n) for k, n, c in cells if c.get("ratio") is None]
    finished = [(k, n, c["ratio"]) for k, n, c in cells if c.get("ratio") is not None]
    low = min(finished, key=lambda t: t[2]) if finished else None
    c4 = "INCOMPLETE" if unfinished else ("HELD" if low and low[2] >= 0.95 else "MISSED")
    out["verdicts"]["C4"] = c4
    say(f"  C4 certificate >= 95% everywhere: {c4}"
        + (f" (lowest {math.floor(10000 * low[2]) / 100:.2f}% at {low[0]}, {low[1]} markers)" if low else "")
        + (f"; LP not finished at {unfinished}" if unfinished else ""))

    r16 = diffs("mrmr", 4)
    if r16 is not None:
        r16m = fmean(r16)
        out["verdicts"]["R16"] = "HELD" if r16m < 0 else "MISSED"
        say(f"  R16 (mine) mRMR ahead of frozen at 4 markers: {out['verdicts']['R16']} (frozen - mRMR {r16m:+.3f})")
    if "sepsolve" in out["diffs"] and "mean" in out["diffs"]["sepsolve"]:
        kv = out["diffs"]["sepsolve"]["mean"]
        out["verdicts"]["R17"] = "HELD" if kv >= 0.10 else "MISSED"
        say(f"  R17 (mine) K >= +0.10: {out['verdicts']['R17']} (K = {kv:+.3f})")

    say("\nRecorded: hybrid - frozen (LR, fold mean [per fold])")
    hd = {n: diffs("frozen", n, base="hybrid") for n in B}
    if all(v is not None for v in hd.values()):
        say("  " + "; ".join(f"{n}: {fmean(v):+.3f} [" + " ".join(f"{x:+.3f}" for x in v) + "]" for n, v in hd.items()))

    say("\nRecorded: near-duplicate count per panel (pairs at r >= 0.8 or with the same target), mean over folds")
    nd = {}
    for m in SHOW:
        row = []
        for n in B:
            v = [S[k].get("near_dup", {}).get(m, {}).get(str(n), {}).get("count") for k in keys]
            row.append(None if None in v else fmean(v))
        if all(x is None for x in row):
            continue
        nd[m] = dict(zip(B, row))
        say(f"  {m.ljust(18)} " + "  ".join(f"{n}: {'-' if x is None else f'{x:.1f}'}" for n, x in zip(B, row)))
        if m != "random":
            for k in keys:
                for n in B:
                    pairs = S[k].get("near_dup", {}).get(m, {}).get(str(n), {}).get("pairs") or []
                    for q in pairs:
                        say(f"      {k} {n}: {q['a']} + {q['b']} (r {q['r']:+.2f}"
                            + (", same target" if q.get("same_target") else "") + ")")
    out["near_dup"] = nd

    O = K.read_all(DIR, "c2_outside")
    say("\nRecorded: published-method panels that came back short (completed by the markers order) or failed")
    shorts = [(k, s, r) for k in keys for s, r in O.get(k, {}).get("short", {}).items()]
    fails = [(k, s, e) for k in keys for s, e in O.get(k, {}).get("errors", {}).items()]
    for k, s, r in shorts:
        m, n = s.split("|")
        say(f"  {k} {m} at {n} markers: returned {r}, completed by the markers order")
    for k, s, e in fails:
        say(f"  {k} {s}: FAILED ({(str(e).strip().splitlines() or [''])[-1][:160]})")
    if not shorts and not fails:
        say("  none")
    out["short"] = [dict(fold=k, arm=s, returned=r) for k, s, r in shorts]
    out["failed"] = [dict(fold=k, arm=s, error=str(e)[-300:]) for k, s, e in fails]

    say("\nRecorded: RF and kNN (frozen minus each method, fold mean)")
    for c in ("rf", "knn"):
        for _, m in RIVALS:
            dd = [diffs(m, n, c) for n in B]
            if any(v is None for v in dd):
                continue
            say(f"  {c} vs {m}: " + ", ".join(f"{n}: {fmean(v):+.3f}" for n, v in zip(B, dd)))
    say(f"\nVerdicts: {json.dumps(out['verdicts'])}")
    L.save_json(out, os.path.join(DIR, "c2_summary.json"))


if __name__ == "__main__":
    main()
