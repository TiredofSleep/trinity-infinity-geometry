"""AFTER THE RUN, NOT REGISTERED (written 11 December 2026, after the verdicts of PREREG_2026-12-11_human_spatial.md
were read). A reading aid for the Outcome, not a test: it decides nothing.

CORRECTION (12 December 2026): reading (a) below is wrong. ProofPanel's floor (ok = D >= min(delta, D.max())) lets each
unsplit pair's best gene cut it at full credit, so the objective does see those pairs. This script's numbers stand; the
corrected reading is in the PREREG's "Decision and correction" section and in human_after_gains.py.

Question: on plaque, frozen trailed SepSolve and hybrid at 16 genes. Two readings fit.
  (a) frozen's objective sees no type pair that no gene splits sharply (best knife sharpness D < delta = 0.7), so graded
      states add nothing to it;
  (b) frozen spends genes on second cuts of pairs that are already split.
For each fold, on the same selection subsample the panels were chosen on (rebuilt exactly as in human_panels.py):
  - the type pairs whose best gene over the whole candidate panel has D < 0.7 ("unsplit pairs"), with their best D;
  - for each method's 8- and 16-gene panel: the mean over unsplit pairs of the panel's best D, as a share of the best
    possible (1 = the panel holds every unsplit pair's best gene), and the mean number of the panel's genes with
    D >= 0.7 over the split pairs (cuts per split pair).

  python -I human_after_pairs.py plaque cah        (writes human_after_pairs.log and human_after_pairs.json)
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

METHODS = ("frozen", "hybrid", "markers", "spapros", "sepsolve", "mrmr", "scgenefit")


def main():
    names = sys.argv[1:]
    assert names and all(n in H.DATASETS for n in names)
    P = json.load(open(os.path.join(HERE, "human_panels.json")))
    out, res = [], {}
    say = out.append
    say("AFTER THE RUN, NOT REGISTERED: a reading aid for the Outcome of PREREG_2026-12-11_human_spatial.md")
    for name in names:
        O = json.load(open(os.path.join(HERE, f"human_outside_{name}.json")))
        a, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a, itr, ite)
            assert types == P[key]["types"], f"{key}: types differ from the panel run"
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"], f"{key}: subsample differs from the panel run"
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
            pairs, D = L.pair_sharpness(X, y, types, grid)
            best = D.max(0)
            unsplit = np.flatnonzero(best < L.DELTA)
            split = np.flatnonzero(best >= L.DELTA)
            names_u = sorted((f"{types[pairs[p][0]]} / {types[pairs[p][1]]}", round(float(best[p]), 3)) for p in unsplit)
            say(f"\n{key}: {len(pairs)} type pairs; {len(unsplit)} have no gene with D >= {L.DELTA} "
                f"(best D {best[unsplit].min():.2f} to {best[unsplit].max():.2f})" if len(unsplit) else
                f"\n{key}: {len(pairs)} type pairs; every pair has a gene with D >= {L.DELTA}")
            for nm, b in names_u:
                say(f"    {nm}: best D {b:.3f}")
            r = dict(n_pairs=len(pairs), unsplit=[nm for nm, _ in names_u], unsplit_best=[b for _, b in names_u],
                     panels={})
            for n in ("8", "16"):
                for m in METHODS:
                    sel = P[key]["panels"][n][m] if m in P[key]["panels"][n] else O[f"{key}|{n}|{m}"]["sel"]
                    idx = [genes.index(g) for g in sel]
                    served = float((D[idx][:, unsplit].max(0) / best[unsplit]).mean()) if len(unsplit) else None
                    cuts = float((D[idx][:, split] >= L.DELTA).sum(0).mean())
                    r["panels"][f"{n}|{m}"] = dict(served=served, cuts_per_split_pair=cuts)
                say(f"  {n:>2} genes: " + "; ".join(
                    f"{m} " + ("-" if r['panels'][f'{n}|{m}']['served'] is None else f"{r['panels'][f'{n}|{m}']['served']:.3f}")
                    + f" / {r['panels'][f'{n}|{m}']['cuts_per_split_pair']:.2f}" for m in METHODS)
                    + "   (unsplit pairs served, share of best D / cuts per split pair)")
            res[key] = r
    with open(os.path.join(HERE, "human_after_pairs.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    L.save_json(res, os.path.join(HERE, "human_after_pairs.json"))
    print("\n".join(out))


if __name__ == "__main__":
    main()
