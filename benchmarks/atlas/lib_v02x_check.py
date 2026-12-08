"""Checks that the library imported on 8 December (orthojump cf43dac, from the 2026-12-07 claude.ai handoff) keeps
CellCover's defaults: on one recorded key of the brightness-ceiling run it rebuilds the same CellCover input as
ceil_panels.py and compares, with the new library,
  - greedy at 8, 16 and 32 genes with the recorded frozen panels and values;
  - the full default select(8) (greedy, then the 60 s ILP; a tie goes to the ILP) with the recorded panel at 8;
  - the LP bound at 8 genes with the recorded certificate.
Reads no accuracy. Writes lib_v02x_check.log.

  python -I lib_v02x_check.py [KEY]        (default kidney|P|0)
"""
import json
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

warnings.filterwarnings("ignore")
import orthojump  # noqa: E402
from orthojump import CellCover  # noqa: E402


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else "kidney|P|0"
    name, arm, f = key.split("|"); f = int(f)
    run = {}
    for p in ("ceil_panels.json", "ceil_panels_kidney.json"):
        if os.path.exists(os.path.join(HERE, p)):
            run.update(json.load(open(os.path.join(HERE, p))))
    rec = run[key]
    log = open(os.path.join(HERE, "lib_v02x_check.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: {key}; library {os.path.relpath(orthojump.__file__, os.path.dirname(HERE))}"
        f" (version string {orthojump.__version__}); greedy(fixed=) present: "
        f"{'fixed' in CellCover.greedy.__code__.co_varnames}")
    a, _ = L.load_atlas(name)
    itr, ite = list(L.donor_folds(a))[f]
    tr, te, types = L.fold_data(a, itr, ite)
    sub = L.subsample(tr)
    X_all = L.dense(tr.X[sub]).astype(np.float32)
    y = tr.obs.celltype.astype(str).values[sub]
    genes_all = list(tr.var_names)
    keep, _ = L.ceiling_pool(X_all, L.CEILINGS[arm])
    X = np.ascontiguousarray(X_all[:, keep])
    genes = [genes_all[i] for i in keep]
    cc = CellCover(X, y, genes, delta=L.DELTA)
    say(f"  pool {len(genes)} (recorded {rec['pool']}); items {cc.C.shape[1]}")
    same_all = len(genes) == rec["pool"]
    for n in (8, 16, 32):
        g = cc.greedy(n)
        names, val = [cc.names[i] for i in g], cc._value(g)
        same = names == rec["panels"][str(n)]["frozen"] and abs(val - rec["cert"][str(n)]["value"]) < 1e-9
        same_all &= same
        say(f"  greedy({n}): panel and value as recorded: {same} (value {val:.6f}, recorded "
            f"{rec['cert'][str(n)]['value']:.6f})")
    t0 = time.time()
    r = cc.select(8, certify=True)
    same = list(r.chosen) == rec["panels"]["8"]["frozen"] and r.method == rec["cert"]["8"]["method"] \
        and abs(r.bound - rec["cert"]["8"]["bound"]) < 1e-6
    same_all &= same
    say(f"  select(8), defaults: method {r.method}, panel, method and LP bound as recorded: {same} (bound "
        f"{r.bound:.6f}, recorded {rec['cert']['8']['bound']:.6f}; {time.time() - t0:.0f} s)")
    say(f"  ALL AS RECORDED: {same_all}")
    sys.exit(0 if same_all else 1)


if __name__ == "__main__":
    main()
