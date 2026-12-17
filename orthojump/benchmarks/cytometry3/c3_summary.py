"""Verdicts of the third cytometry test (PREREG_2026-12-13_size_switch.md and its A1), read from c3_scores.json and
c3_panels.json. LR balanced accuracy decides, as fold means.
  KILL      The switch (mRMR's panel at <= 6 markers, frozen's above) must beat both frozen and mRMR on average over 4,
            6, 8 and 12 markers. D_F = the mean over the budgets of (switch - frozen); D_M = the same for (switch -
            mRMR). Killed if D_F <= 0 or D_M <= 0 (no margin).
  R18       (mine) the switch survives the kill.
  Recorded  switch - SepSolve with the Levine rule (HELD: >= 0 at every budget; KILLED: SepSolve ahead by >= 0.02 at
            every budget; MIXED otherwise); per-fold numbers; RF and kNN; the certificate of every arm at every budget,
            the switch's chosen panel marked; hybrid, hybrid - frozen and the hybrid switch; near-duplicate counts.

  python -I -B c3_summary.py [--dir=DIR]        (writes c3_summary.log and c3_summary.json)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c3_lib as K  # noqa: E402

L = K.AL
OPTS = L.pop_options()
DIR = os.path.abspath(OPTS.get("dir", HERE))
ARMS = ("frozen", "mrmr", "sepsolve", "hybrid", "markers", "random")
EARLIER = {"Levine_32dim": (-0.063, -0.009, +0.043, +0.066), "Samusik_all": (-0.035, -0.040, +0.010, +0.030)}


def fmean(v):
    return sum(v) / len(v)


def main():
    S = json.load(open(os.path.join(DIR, "c3_scores.json")))
    P = K.read_all(DIR, "c3_panels")
    keys = sorted(k for k in S if k.startswith(K.NAME + "|"))
    assert keys and all(all(str(n) in S[k]["sec"] for n in K.BUDGETS) for k in keys), "folds not fully scored"
    B = K.BUDGETS
    log = open(os.path.join(DIR, "c3_summary.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    def acc(k, m, n, c="lr"):
        if m == "switch":
            m = K.switch_arm(n)
        elif m == "hybrid_switch":
            m = K.switch_arm(n, "hybrid")
        return S[k]["acc"][m][str(n)][c]

    def diff(a, b, n, c="lr"):
        """per fold, a - b."""
        return [acc(k, a, n, c) - acc(k, b, n, c) for k in keys]

    def row(v):
        return f"{fmean(v):+.4f} [" + " ".join(f"{x:+.3f}" for x in v) + "]"

    say(f"{K.NAME}: folds " + "; ".join(f"{k}: train {P[k]['train_donors']} -> test {P[k]['test_donors']}"
                                        for k in keys))
    say(f"cells: " + "; ".join(f"{k} {S[k]['n_clf_train']} training, {S[k]['n_test']} test" for k in keys))
    say("\nLR balanced accuracy, mean over folds [per fold]; the switch takes mRMR's panel at <= 6 markers, frozen's "
        "above")
    say("arm".ljust(15) + "".join(f"{n:>24}" for n in B))
    for m in ("switch",) + ARMS + ("hybrid_switch",):
        cells = []
        for n in B:
            v = [acc(k, m, n) for k in keys]
            cells.append(f"{fmean(v):.3f} [" + " ".join(f"{x:.3f}" for x in v) + "]")
        say(m.ljust(15) + "".join(f"{c:>24}" for c in cells))

    out = dict(verdicts={}, numbers={})
    say("\nThe crossover: frozen - mRMR (LR), fold mean [per fold], beside the two earlier datasets")
    fm = {n: diff("frozen", "mrmr", n) for n in B}
    say("  ALS (this test): " + "; ".join(f"{n}: {row(fm[n])}" for n in B))
    for name, v in EARLIER.items():
        say(f"  {name}: " + "; ".join(f"{n}: {x:+.3f}" for n, x in zip(B, v)))
    out["numbers"]["frozen_minus_mrmr"] = {n: fm[n] for n in B}

    say("\nKILL: the switch must beat both frozen and mRMR on average over 4, 6, 8 and 12 markers (LR, fold means)")
    dF = {n: diff("switch", "frozen", n) for n in B}
    dM = {n: diff("switch", "mrmr", n) for n in B}
    DF, DM = fmean([fmean(v) for v in dF.values()]), fmean([fmean(v) for v in dM.values()])
    killed = DF <= 0 or DM <= 0
    out["verdicts"]["KILL"] = "KILLED" if killed else "SURVIVES"
    out["numbers"].update(D_F=DF, D_M=DM, switch_minus_frozen=dF, switch_minus_mrmr=dM)
    say(f"  D_F = mean(switch - frozen) = {DF:+.4f}   per budget: " + "; ".join(f"{n}: {row(dF[n])}" for n in B))
    say(f"  D_M = mean(switch - mRMR)   = {DM:+.4f}   per budget: " + "; ".join(f"{n}: {row(dM[n])}" for n in B))
    say(f"  -> {'KILLED' if killed else 'SURVIVES (not killed)'}"
        + (f" ({'D_F' if DF <= 0 else ''}{' and ' if DF <= 0 and DM <= 0 else ''}{'D_M' if DM <= 0 else ''} <= 0)"
           if killed else ""))
    out["verdicts"]["R18"] = "MISSED" if killed else "HELD"
    say(f"  R18 (mine) the switch survives: {out['verdicts']['R18']}")

    say("\nRecorded: switch - SepSolve with the Levine rule (LR, fold mean [per fold])")
    ds = {n: diff("switch", "sepsolve", n) for n in B}
    mean = {n: fmean(v) for n, v in ds.items()}
    v = "HELD" if all(x >= 0 for x in mean.values()) else \
        "KILLED" if all(x <= -0.02 for x in mean.values()) else "MIXED"
    out["verdicts"]["switch_vs_sepsolve"] = v
    out["numbers"]["switch_minus_sepsolve"] = ds
    say(f"  {v}; mean {fmean(list(mean.values())):+.4f}; " + "; ".join(f"{n}: {row(ds[n])}" for n in B))

    say("\nRecorded: RF and kNN (fold means)")
    for c in ("rf", "knn"):
        dfc = fmean([fmean(diff("switch", "frozen", n, c)) for n in B])
        dmc = fmean([fmean(diff("switch", "mrmr", n, c)) for n in B])
        dsc = [fmean(diff("switch", "sepsolve", n, c)) for n in B]
        fmc = [fmean(diff("frozen", "mrmr", n, c)) for n in B]
        out["numbers"][c] = dict(D_F=dfc, D_M=dmc, switch_minus_sepsolve=dsc, frozen_minus_mrmr=fmc)
        say(f"  {c}: D_F {dfc:+.4f}, D_M {dmc:+.4f}; frozen - mRMR "
            + ", ".join(f"{n}: {x:+.3f}" for n, x in zip(B, fmc))
            + "; switch - SepSolve " + ", ".join(f"{n}: {x:+.3f}" for n, x in zip(B, dsc)))

    say("\nRecorded: certificate of every arm (proven share of the best possible coverage at that size, rounded down),"
        " mean over folds [per fold]; * = the switch's chosen panel")
    say("arm".ljust(15) + "".join(f"{n:>22}" for n in B))
    cert = {}
    for m in ARMS:
        cells = []
        for n in B:
            r = [P[k]["ratios"][str(n)][m] for k in keys]
            if None in r:
                cells.append("LP not finished")
                continue
            star = "*" if m == K.switch_arm(n) else " "
            cells.append(f"{star}{math.floor(1000 * fmean(r)) / 10:.1f}% [" + " ".join(
                f"{math.floor(1000 * x) / 10:.1f}" for x in r) + "]")
            cert.setdefault(m, {})[n] = r
        say(m.ljust(15) + "".join(f"{c:>22}" for c in cells))
    chosen = {n: [P[k]["ratios"][str(n)][K.switch_arm(n)] for k in keys] for n in B}
    out["numbers"]["certificates"] = cert
    out["numbers"]["switch_certificate"] = chosen
    if all(None not in v for v in chosen.values()):
        say("  the switch's chosen panel: " + "; ".join(f"{n}: {math.floor(1000 * fmean(v)) / 10:.1f}%"
                                                        for n, v in chosen.items()))

    say("\nRecorded: hybrid and the hybrid switch (hybrid at <= 6 markers, frozen above), LR, fold mean [per fold]")
    hf = {n: diff("hybrid", "frozen", n) for n in B}
    say("  hybrid - frozen: " + "; ".join(f"{n}: {row(hf[n])}" for n in B))
    hsf = fmean([fmean(diff("hybrid_switch", "frozen", n)) for n in B])
    hsm = fmean([fmean(diff("hybrid_switch", "mrmr", n)) for n in B])
    out["numbers"]["hybrid_minus_frozen"] = hf
    out["numbers"]["hybrid_switch"] = dict(D_F=hsf, D_M=hsm)
    say(f"  hybrid switch: mean - frozen {hsf:+.4f}, mean - mRMR {hsm:+.4f}")

    say("\nRecorded: near-duplicate count per panel (pairs at r >= 0.8 or with the same target), mean over folds")
    nd = {}
    for m in ARMS:
        r = [fmean([S[k]["near_dup"][m][str(n)]["count"] for k in keys]) for n in B]
        nd[m] = dict(zip(B, r))
        say(f"  {m.ljust(10)} " + "  ".join(f"{n}: {x:.1f}" for n, x in zip(B, r)))
        if m != "random":
            for k in keys:
                for n in B:
                    for q in S[k]["near_dup"][m][str(n)]["pairs"]:
                        say(f"      {k} {n}: {q['a']} + {q['b']} (r {q['r']:+.2f}"
                            + (", same target" if q.get("same_target") else "") + ")")
    out["near_dup"] = nd
    short = [(k, n, P[k]["notes"][str(n)]["sepsolve_returned"]) for k in keys for n in B
             if P[k]["notes"][str(n)]["sepsolve_returned"] != n]
    say("\nRecorded: SepSolve panels of the wrong size (completed by the markers order or cut): "
        + ("; ".join(f"{k} at {n}: returned {r}" for k, n, r in short) if short else "none"))
    out["sepsolve_wrong_size"] = [dict(fold=k, n=n, returned=r) for k, n, r in short]
    say(f"\nVerdicts: {json.dumps(out['verdicts'])}")
    L.save_json(out, os.path.join(DIR, "c3_summary.json"))


if __name__ == "__main__":
    main()
