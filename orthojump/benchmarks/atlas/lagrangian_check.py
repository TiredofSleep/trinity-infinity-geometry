"""Queue item 13: does the Lagrangian bound (lagrangian_bound.py) come within 0.5% of CellCover's exact LP bound in at
most 60 s? (PREREG_2026-12-10_lagrangian_bound.md)

For each key of the brightness-ceiling run named, this rebuilds the same CellCover input as ceil_panels.py (as
lib_v02x_check.py does), checks the greedy panels at 8, 16 and 32 genes against the recorded frozen panels, and runs
the Lagrangian bound from each greedy panel. Its clock starts before the sparse copy of the cover matrix is made, so
the copy counts against the 60 s at every size. The bound is compared with the LP bound recorded in the ceiling run
(scipy HiGHS on the same LP). Reads no accuracy.

  python -I lagrangian_check.py --out=lagrangian_check kidney|P|0 kidney|P|1 ...   (writes OUT.json and OUT.log)
  options: --sec=60 (budget per size)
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
from orthojump import CellCover  # noqa: E402

import lagrangian_bound as LB  # noqa: E402

OPTS = L.pop_options()
OUT = OPTS.get("out", "lagrangian_check")
SEC = float(OPTS.get("sec", 60))
SIZES = (8, 16, 32)
DECISIVE = (8, 16)
MARKS = (0.01, 0.005, 0.001)


def recorded():
    run = {}
    for p in ("ceil_panels.json", "ceil_panels_kidney.json"):
        if os.path.exists(os.path.join(HERE, p)):
            run.update(json.load(open(os.path.join(HERE, p))))
    return run


def main():
    keys = sys.argv[1:]
    assert keys, "name keys such as kidney|P|0"
    run = recorded()
    path_json, path_log = os.path.join(HERE, OUT + ".json"), os.path.join(HERE, OUT + ".log")
    done = json.load(open(path_json)) if os.path.exists(path_json) else {}
    log = open(path_log, "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: {len(keys)} keys; budget {SEC:.0f} s per size, sparse copy included")
    atlases = {}
    for key in keys:
        if key in done:
            continue
        name, arm, f = key.split("|")
        f = int(f)
        rec = run[key]
        if name not in atlases:
            atlases = {name: L.load_atlas(name)[0]}          # one atlas in memory at a time
        a = atlases[name]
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
        entry = dict(pool=len(genes), pool_recorded=rec["pool"], items=int(cc.C.shape[1]), sizes={})
        for n in SIZES:
            panel = cc.greedy(n)
            names, val = [cc.names[i] for i in panel], cc._value(panel)
            same = names == rec["panels"][str(n)]["frozen"] and abs(val - rec["cert"][str(n)]["value"]) < 1e-9
            lp = rec["cert"][str(n)]["bound"]
            t0 = time.perf_counter()
            Cs = LB.sparse_cover(cc.C)                        # counted against the budget at every size
            t_copy = time.perf_counter() - t0
            r = LB.lagrangian_bound(Cs, cc.w, n, panel, val, time_limit=SEC, t_start=t0)
            gap = (r["bound"] - lp) / lp
            within = {str(m): LB.first_within(r["trace"], lp, m) for m in MARKS}
            entry["nnz"] = int(Cs.nnz)
            entry["sizes"][str(n)] = dict(panel_as_recorded=same, value=val, lp_bound=lp, start=r["start"],
                                          bound=r["bound"], gap=gap, valid=r["bound"] >= lp * (1 - 1e-6),
                                          sec=r["sec"], sec_copy=t_copy, iters=r["iters"], lam_end=r["lam_end"],
                                          within=within, start_gap=(r["start"] - lp) / lp)
            del Cs
            say(f"  {key} {n} genes: greedy {val:.4f} (as recorded: {same}); LP {lp:.4f}; warm start "
                f"{100 * (r['start'] - lp) / lp:+.2f}%; Lagrangian {r['bound']:.4f} = LP {100 * gap:+.3f}% after "
                f"{r['sec']:.0f} s ({r['iters']} steps; copy {t_copy:.1f} s); within 1% / 0.5% / 0.1% at "
                + " / ".join("-" if within[str(m)] is None else f"{within[str(m)]:.1f} s" for m in MARKS))
        entry["t_end"] = time.time()
        done[key] = entry
        L.save_json(done, path_json)
        say(f"{key}: pool {len(genes)} (recorded {rec['pool']}); {entry['items']} items; {entry['nnz']} nonzeros "
            f"(density {entry['nnz'] / (len(genes) * entry['items']):.4f})")
    res = [(k, n, done[k]["sizes"][str(n)]) for k in keys if k in done for n in DECISIVE]
    passed = [k for k, n, s in res if s["within"]["0.005"] is not None and s["within"]["0.005"] <= SEC]
    invalid = [(k, n) for k in keys if k in done for n, s in done[k]["sizes"].items() if not s["valid"]]
    say(f"SUMMARY at 8 and 16 genes: within 0.5% of the LP in <= {SEC:.0f} s at {len(passed)} of {len(res)}; "
        f"largest gap {100 * max(s['gap'] for _, _, s in res):+.3f}%; below the LP at any size (invalid): {invalid or 'none'}")


if __name__ == "__main__":
    main()
