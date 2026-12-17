"""The registered verdicts of the fresh skin test (PREREG_2026-12-12_first_cuts_first.md), from skin_panels*.json and
skin_scores*.json in --dir (default: this folder):

  G1 (the kill)   HELD if candidate - SepSolve >= -0.005 at both 8 and 16 genes (LR fold mean); else KILLED
  G2              HELD if candidate - frozen >= -0.01 at 8 and 16 genes; else MISSED
  C6              HELD if the first-cut certificate is >= 95% at 8 and 16 genes on every fold; else MISSED
  uninformative   if the candidate's panels equal frozen's as gene sets at 8 and 16 genes on every fold, nothing is read
  R15 (a rival)   frozen trails SepSolve by >= 0.02 at 16 genes
Frozen stays the default unless G1, G2, C6, NR1 and NR2 all hold (NR1 and NR2 held on 12 December: dev_firstcuts);
then the author decides.

  python -I skin_summary.py                  (writes skin_summary.log and skin_summary.json)
  python -I skin_summary.py --dir=DIR        (the smoke test)
"""
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skin_lib as K  # noqa: E402

L = K.AL
import numpy as np  # noqa: E402

OPTS = L.pop_options()
DIR = os.path.abspath(OPTS.get("dir", HERE))
METHODS = ("first_cuts", "frozen", "hybrid", "sepsolve", "spapros", "mrmr", "scgenefit", "markers", "random")


def main():
    log = open(os.path.join(DIR, "skin_summary.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    P = K.read_all(DIR, "skin_panels", ("types", "panels"))
    rows, desc, completed, gene_set = [], [], [], set()
    for p in sorted(glob.glob(os.path.join(DIR, "skin_scores*.json"))):
        d = json.load(open(p))
        rows += d["rows"]
        desc += d["desc"]
        completed += d["completed"]
        gene_set.add(d["genes"])
    folds = sorted({r["fold"] for r in rows})
    assert len(gene_set) == 1 and folds == list(range(K.N_FOLDS)), f"incomplete: folds {folds}, gene sets {gene_set}"
    assert len({(r["fold"], r["size"], r["method"], r["clf"]) for r in rows}) == len(rows), "a panel was scored twice"

    def mean(m, n, clf="lr"):
        v = [r["bacc"] for r in rows if r["method"] == m and r["size"] == n and r["clf"] == clf]
        return float(np.mean(v)) if len(v) == K.N_FOLDS else None

    def per_fold(m, n, clf="lr"):
        return {r["fold"]: r["bacc"] for r in rows if r["method"] == m and r["size"] == n and r["clf"] == clf}

    gs = gene_set.pop()
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: skin_summary; gene set {gs}"
        + ("" if gs == K.GENES_DEFAULT else f" -- NOT the registered test (A2 fixes {K.GENES_DEFAULT}); verdicts not decisive"))
    load = P.get("_load", {}).get("skin", {})
    say(f"data: {load}")
    for f in folds:
        e = P[f"skin|{f}"]
        say(f"fold {f}: {len(e['types'])} types; {e['n_items']:,} items -> {e['merged_patterns']:,} patterns; "
            f"{e['floor_pairs']} floor ordered pairs; test donors {', '.join(e['test_donors'])} ({e['n_test']} cells: "
            f"{e['test_panels']})")
    say("\nBalanced accuracy, LR fold means (RF, kNN):")
    for n in L.SIZES:
        say(f"  {n:2d} genes: " + "; ".join(
            f"{m} {mean(m, n):.3f} ({mean(m, n, 'rf'):.3f}, {mean(m, n, 'knn'):.3f})" for m in METHODS
            if mean(m, n) is not None))
    out = dict(verdicts={}, diffs={})
    d_ss = {n: mean("first_cuts", n) - mean("sepsolve", n) for n in L.SIZES}
    d_fr = {n: mean("first_cuts", n) - mean("frozen", n) for n in L.SIZES}
    d_frs = {n: mean("frozen", n) - mean("sepsolve", n) for n in L.SIZES}
    out["diffs"] = dict(candidate_minus_sepsolve=d_ss, candidate_minus_frozen=d_fr, frozen_minus_sepsolve=d_frs)
    say("\ncandidate - SepSolve: " + ", ".join(f"{n}: {v:+.3f}" for n, v in d_ss.items())
        + " | by fold at 8: " + ", ".join(f"{per_fold('first_cuts', 8)[f] - per_fold('sepsolve', 8)[f]:+.3f}" for f in folds)
        + "; at 16: " + ", ".join(f"{per_fold('first_cuts', 16)[f] - per_fold('sepsolve', 16)[f]:+.3f}" for f in folds))
    say("candidate - frozen:   " + ", ".join(f"{n}: {v:+.3f}" for n, v in d_fr.items())
        + " | by fold at 8: " + ", ".join(f"{per_fold('first_cuts', 8)[f] - per_fold('frozen', 8)[f]:+.3f}" for f in folds)
        + "; at 16: " + ", ".join(f"{per_fold('first_cuts', 16)[f] - per_fold('frozen', 16)[f]:+.3f}" for f in folds))
    for m in ("hybrid", "spapros", "mrmr", "scgenefit", "markers", "random"):
        if all(mean(m, n) is not None for n in L.SIZES):
            say(f"candidate - {m}: " + ", ".join(f"{n}: {mean('first_cuts', n) - mean(m, n):+.3f}" for n in L.SIZES))
    g1 = "HELD" if min(d_ss[8], d_ss[16]) >= -0.005 else "KILLED"
    g2 = "HELD" if min(d_fr[8], d_fr[16]) >= -0.01 else "MISSED"
    certs = {(f, n): P[f"skin|{f}"]["cert"][str(n)] for f in folds for n in K.CERT_SIZES}
    c6 = "HELD" if all(c["ratio"] >= 0.95 for c in certs.values()) else "MISSED"
    same = all(set(P[f"skin|{f}"]["panels"][str(n)]["first_cuts"]) == set(P[f"skin|{f}"]["panels"][str(n)]["frozen"])
               for f in folds for n in (8, 16))
    r15 = "HELD" if d_frs[16] <= -0.02 else "MISSED"
    out["verdicts"] = dict(G1=g1, G2=g2, C6=c6, uninformative=same, R15=r15)
    say(f"\nG1 (candidate - SepSolve >= -0.005 at 8 and 16): {d_ss[8]:+.3f}, {d_ss[16]:+.3f} -> {g1}")
    say(f"G2 (candidate - frozen >= -0.01 at 8 and 16): {d_fr[8]:+.3f}, {d_fr[16]:+.3f} -> {g2}")
    say("C6 (certificate >= 95% at 8 and 16 on every fold): "
        + ", ".join(f"fold {f} {n}: {100 * c['ratio']:.1f}% ({c['kind']})" for (f, n), c in sorted(certs.items()))
        + f" -> {c6}")
    say(f"Uninformative clause (panels equal frozen's as sets at 8 and 16 on every fold): {'YES' if same else 'no'}")
    say(f"R15 (frozen trails SepSolve by >= 0.02 at 16 genes): {d_frs[16]:+.3f} -> {r15}")
    say("\nPanels and certificates:")
    for f in folds:
        e = P[f"skin|{f}"]
        for n in L.SIZES:
            c = e["cert"][str(n)]
            fc, fz = e["panels"][str(n)]["first_cuts"], e["panels"][str(n)]["frozen"]
            say(f"  fold {f} {n:2d}: stages {e['stages'][str(n)]}; dropped {[g for g in fz if g not in fc]}, added "
                f"{[g for g in fc if g not in fz]}; first-cut coverage {c['first_cut_share']:.3f} (frozen "
                f"{c['frozen_first_cut_share']:.3f}); certificate {100 * c['ratio']:.1f}% ({c['kind']}; frozen's panel "
                f"{100 * c['frozen_ratio']:.1f}%)"
                + (f"; default's objective {100 * c['default_ratio']:.1f}% (frozen {100 * c['frozen_default_ratio']:.1f}%)"
                   if c.get("default_ratio") is not None else ""))
    say("\nD1 (pairs at r >= 0.8 per panel, mean): " + ", ".join(
        f"{m} {np.mean([x['d1'] for x in desc if x['method'] == m]):.2f}" for m in METHODS
        if any(x["method"] == m for x in desc)))
    if completed:
        say(f"Completed from the markers order: {completed}")
    say(f"\nVerdicts: {json.dumps(out['verdicts'])}")
    if same:
        nxt = "uninformative: nothing is read; frozen stays the default"
    elif g1 == "HELD" and g2 == "HELD" and c6 == "HELD":
        nxt = "G1, G2, C6 held (and NR1, NR2 on development data): the author decides whether the candidate becomes the default"
    else:
        nxt = "frozen stays the default (" + ", ".join(k for k, v in (("G1", g1), ("G2", g2), ("C6", c6)) if v != "HELD") \
              + " did not hold)"
    say("Next: " + nxt)
    L.save_json(out, os.path.join(DIR, "skin_summary.json"))


if __name__ == "__main__":
    main()
