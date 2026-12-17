"""Check: the package's size switch, ProofPanel.select(n, small="mrmr", exact_up_to=0) (0.3.5), reproduces the panels
the size-switch test scored (mRMR's at 4 and 6 markers, frozen's at 8 and 12) on all three cytometry datasets, with the
same certificate.

For each fold the ProofPanel objective is rebuilt as the panel scripts built it (the same selection subsample, seed,
names and delta). Then, at every budget:
  - the switch's panel must equal the stored panel of the arm it takes (cyto_panels.json, c2_panels.json,
    c3_panels.json);
  - its certificate (value / LP bound, which the switch always reports) must equal the stored ratio of that panel:
    cert_stored.json for Levine and Samusik (computed by the merged LP of ../cytometry2/c2_lib.py), c3_panels.json for
    the ALS set.
The test used exact_up_to=0 for the default arm, as every benchmark's frozen arm did. Old data only; nothing is scored.

  python -I -B check_switch_flag.py        (writes check_switch_flag.log)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(BENCH, "cytometry2"), os.path.join(BENCH, "cytometry")]
sys.dont_write_bytecode = True
import c2_lib as K2  # noqa: E402  (Samusik loader and folds)
import c3_lib as K3  # noqa: E402  (ALS loader and folds, A1)
import cyto_lib as C  # noqa: E402  (Levine loader and folds; the benchmarks' mRMR)

import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402

L = K2.AL
L.low_priority()
CUTOFF = 6


def datasets():
    cert = json.load(open(os.path.join(HERE, "cert_stored.json")))["folds"]
    stored = lambda name: (lambda key, n, arm: cert[name][key][str(n)]["methods"][arm]["ratio"])  # noqa: E731
    c3 = json.load(open(os.path.join(HERE, "c3_panels.json")))
    return [
        dict(name="levine32", panels=os.path.join(BENCH, "cytometry", "cyto_panels.json"), seed=C.SEED, cap=C.CAP_SEL,
             load=lambda say: C.load("levine32", say=say), folds=lambda d: C.folds("levine32", d),
             ratio=stored("levine32")),
        dict(name="samusik_all", panels=os.path.join(BENCH, "cytometry2", "c2_panels.json"), seed=K2.SEED,
             cap=K2.CAP_SEL, load=lambda say: K2.load(None, say), folds=K2.folds, ratio=stored("samusik_all")),
        dict(name="als_spectral", panels=os.path.join(HERE, "c3_panels.json"), seed=K3.SEED, cap=K3.CAP_SEL,
             load=lambda say: K3.load(None, say), folds=K3.folds,
             ratio=lambda key, n, arm: c3[key]["ratios"][str(n)][arm]),
    ]


def main():
    log = open(os.path.join(HERE, "check_switch_flag.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: check_switch_flag (orthojump {orthojump.__version__}): "
        f'select(n, small="mrmr", exact_up_to=0), cut-off {CUTOFF}')
    checked = 0
    for ds in datasets():
        P = json.load(open(ds["panels"]))
        d, _ = ds["load"](say)
        names = list(d["markers"])
        for f, (itr, ite) in enumerate(ds["folds"](d)):
            key = f"{ds['name']}|{f}"
            tr, te, types = C.fold_data(d, itr, ite)
            assert types == P[key]["types"], f"{key}: kept populations differ from the panel run"
            sub = tr[C.draw(d["y"][tr], ds["cap"], ds["seed"])]          # each test's own seed
            assert len(sub) == P[key]["n_sub"], f"{key}: selection subsample differs from the panel run"
            pp = ProofPanel(np.ascontiguousarray(d["X"][sub]), d["y"][sub], names, delta=L.DELTA)
            cells = []
            for n in C.BUDGETS:
                arm = "mrmr" if n <= CUTOFF else "frozen"
                r = pp.select(n, small="mrmr", exact_up_to=0)
                want = P[key]["panels"][str(n)][arm]
                assert r.chosen == want, (key, n, arm, r.chosen, want)
                assert r.method == ("mrmr" if arm == "mrmr" else "greedy"), (key, n, r.method)
                st = ds["ratio"](key, n, arm)
                assert abs(r.ratio - st) <= 1e-6, (key, n, arm, r.ratio, st)
                checked += 1
                cells.append(f"{n}: {arm} {100 * r.ratio:.2f}% (stored {100 * st:.2f}%)")
            say(f"  {key}: panel and certificate reproduced at every budget; " + "; ".join(cells))
    say(f"\nAll {checked} panels match the test's, and every certificate matches the stored ratio (within 1e-6).")


if __name__ == "__main__":
    main()
