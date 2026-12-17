"""Panels of the second cytometry test made by published packages (PREREG_2026-12-12_cytometry_second.md), on the same
selection subsample as c2_panels.py (<= 500 cells per population of the training mice, seed 20261212), at 4, 6, 8 and 12
markers. The methods are the Levine test's functions, imported unchanged from ../cytometry/cyto_outside.py, with its
amendments A2-A4 as their definitions:
  phenotype_cover   PhenotypeCover, the body of fit() run here (A2a); coverage = the smallest c reaching n (A2b);
  hopkins_cellcover CellCover (Johns Hopkins), one covering per population, threshold by the inner 70/30 workflow;
                    top_num_gene = min(6000, markers) (A3a), unsolved populations recorded (A3b), Gurobi on
                    2 threads (A3c);
  scmer             SCMER, UmapL1 tuned over lasso [1e-8, 1], cut by its own weights (A4).
A package that is not installed is recorded as such, and its arm is absent. A failure is recorded and kept, even
after a successful rerun. A short panel is completed by the markers order and a long one cut to its first n (the Levine
code, cyto_lib.fill); either is recorded. Resumable per fold, method and budget.

  python -I c2_outside.py                        (writes c2_outside.json and c2_outside.log here)
  python -I c2_outside.py --data=DIR --dir=DIR   (the smoke test)
  python -I c2_outside.py --only=scmer           (one method; for a rerun after a failure)
"""
import importlib.util
import json
import os
import sys
import time
import traceback
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c2_lib as K  # noqa: E402

L = K.AL
L.low_priority()
OPTS = L.pop_options()          # before importing cyto_outside, whose own pop_options would otherwise take them
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
ONLY = OPTS.get("only")
import numpy as np  # noqa: E402

import cyto_outside as CO  # noqa: E402  (the Levine test's methods, unchanged)


def main():
    out = os.path.join(DIR, "c2_outside.json")
    done = json.load(open(out)) if os.path.exists(out) else {}
    log = open(os.path.join(DIR, "c2_outside.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    have = {m: importlib.util.find_spec(p) is not None for m, p in CO.PACKAGES.items()}
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: c2_outside; installed: {have}" + (f"; only {ONLY}" if ONLY else ""))
    d, info = K.load(DATA, say)
    done.setdefault("_load", {})[K.NAME] = info
    for f, (itr, ite) in enumerate(K.folds(d)):
        key = f"{K.NAME}|{f}"
        entry = done.setdefault(key, dict(sel={}, notes={}, sec={}, errors={}, short={}))
        tr, te, types = K.fold_data(d, itr, ite)
        sub = tr[K.draw(d["y"][tr], K.CAP_SEL, K.SEED)]
        X = np.ascontiguousarray(d["X"][sub])
        y = d["y"][sub]
        names = d["markers"]
        mk = L.marker_order(X, y, types)
        for m, fn in CO.METHODS.items():
            if ONLY and m != ONLY:
                continue
            if not have[m]:
                entry["errors"].setdefault(m, "not installed")
                continue
            for n in K.BUDGETS:
                if str(n) in entry["sel"].get(m, {}):
                    continue
                guard.check()
                t0 = time.time()
                try:
                    p, note = fn(X, y, n, names)
                except Exception:                                   # recorded, never hidden
                    entry["errors"][f"{m}|{n}"] = traceback.format_exc(limit=3)[-1500:]
                    say(f"  {key} {m} {n}: FAILED ({entry['errors'][f'{m}|{n}'].splitlines()[-1]})")
                    L.save_json(done, out)
                    continue
                if len(p) != n:                                     # short or long: completed or cut by markers
                    entry["short"][f"{m}|{n}"] = len(p)
                    p = K.fill(p, n, mk(n + len(p)))
                entry["sel"].setdefault(m, {})[str(n)] = [names[i] for i in p]
                entry["notes"].setdefault(m, {})[str(n)] = note
                entry["sec"].setdefault(m, {})[str(n)] = time.time() - t0
                L.save_json(done, out)
                say(f"  {key} {m} {n} markers: {time.time() - t0:.0f} s"
                    + (f" (returned {entry['short'][f'{m}|{n}']}, completed by markers)"
                       if f"{m}|{n}" in entry["short"] else ""))
        L.save_json(done, out)


if __name__ == "__main__":
    main()
