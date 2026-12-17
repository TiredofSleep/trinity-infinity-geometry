"""Reports CellCover's exact step at every frozen panel of the brightness-ceiling run (PREREG_2026-12-05_brightness_ceiling.md,
the note of 7 December, about 10 pm): a reporting addition asked for by the claude.ai session. Not a prediction; the
run is unchanged.

At 8 genes CellCover.select solves an integer program with a 60 s wall-clock limit and keeps the ILP's panel when its
value is at least greedy's (a tie goes to the ILP). So a panel is timing-independent only while the 60 s ILP cannot
reach greedy's value. The run recorded which panel was kept and the LP certificate, not the ILP's status. For every
key this script rebuilds the same CellCover input as ceil_panels.py, runs greedy again (when greedy was kept, it must
reproduce the recorded panel and value) and the 60 s ILP through CellCover's own _lp, with scipy's milp result
captured, and records the solver's status and message, the incumbent's value against greedy's, the dual bound, the
MIP gap, the node count and the solve time. Reads no accuracy. Writes ceil_ilp.json and ceil_ilp.log; like the other
scripts it skips keys already in its file, and stops cleanly at its time budget or on a new hardware error.

  python -I ceil_ilp.py fetal_gut kidney mouse_lung    (an atlas's panels must all be in the run's files)
  python -I ceil_ilp.py --limit=S --out=PATH ...       (another time limit or output file: the smoke test)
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

OPTS = L.pop_options()
L.low_priority()
import numpy as np  # noqa: E402
import scipy.optimize as so  # noqa: E402

warnings.filterwarnings("ignore")
from orthojump import CellCover  # noqa: E402

OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "ceil_ilp.json")))
RUN_FILES = [os.path.join(os.path.dirname(OUT), f) for f in ("ceil_panels.json", "ceil_panels_kidney.json")]
N, LIMIT = 8, float(OPTS.get("limit", 60.0))     # CellCover.select's exact_up_to and time_limit

_captured = {}
_milp = so.milp


def _milp_captured(*args, **kw):
    """scipy's milp, unchanged; keeps its result object and wall time (CellCover._lp imports milp at call time)"""
    t0 = time.time()
    res = _milp(*args, **kw)
    _captured.update(res=res, sec=time.time() - t0, time_limit=kw.get("options", {}).get("time_limit"))
    return res


so.milp = _milp_captured


def num(x):
    return None if x is None else float(x)


def main():
    names = sys.argv[1:]
    assert names and all(n in L.ARMS for n in names), f"name atlases from {list(L.ARMS)}"
    run = {}
    for p in RUN_FILES:
        if os.path.exists(p):
            run.update(json.load(open(p)))
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    for name in names:
        keys = [f"{name}|{arm}|{f}" for f in range(5) for arm in L.ARMS[name]]
        missing = [k for k in keys if k not in run]
        if missing:
            sys.exit(f"{name}: {len(missing)} panel key(s) not in the run's files yet, e.g. {missing[0]}")
        a, source = L.load_atlas(name)
        say(f"{name}: {a.n_obs} cells; ILP at {N} genes, time limit {LIMIT:g} s")
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            todo = [arm for arm in L.ARMS[name] if f"{name}|{arm}|{f}" not in done]
            if not todo:
                continue
            guard.check()
            tr, te, types = L.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            X_all = L.dense(tr.X[sub]).astype(np.float32)
            y = tr.obs.celltype.astype(str).values[sub]
            genes_all = list(tr.var_names)
            for arm in todo:
                guard.check()
                key = f"{name}|{arm}|{f}"
                rec = run[key]
                c8 = rec["cert"]["8"]
                keep, _ = L.ceiling_pool(X_all, L.CEILINGS[arm])
                X = np.ascontiguousarray(X_all[:, keep])
                genes = [genes_all[i] for i in keep]
                t0 = time.time()
                cc = CellCover(X, y, genes, delta=L.DELTA)
                t_build = time.time() - t0
                g = cc.greedy(N)
                gv = cc._value(g)
                _captured.clear()
                _, ex = cc._lp(N, True, LIMIT)
                r = _captured["res"]
                ev = None if ex is None else cc._value(ex)
                dual = getattr(r, "mip_dual_bound", None)
                entry = dict(
                    kept=c8["method"], recorded_value=c8["value"], lp_bound=c8["bound"], certified_ratio=c8["ratio"],
                    pool=len(genes), items=int(cc.C.shape[1]),
                    greedy_value=gv, greedy_panel=[cc.names[i] for i in g],
                    greedy_reproduced=(None if c8["method"] != "greedy" else              # None: the ILP was kept
                                       [cc.names[i] for i in g] == rec["panels"]["8"]["frozen"]
                                       and abs(gv - c8["value"]) < 1e-9),
                    ilp_status=int(r.status), ilp_message=str(r.message), ilp_sec=_captured["sec"],
                    ilp_time_limit=_captured["time_limit"],
                    ilp_has_incumbent=ex is not None, ilp_incumbent_value=ev,
                    ilp_objective=None if r.fun is None else -float(r.fun),
                    ilp_dual_bound=None if dual is None else -float(dual),
                    ilp_gap=num(getattr(r, "mip_gap", None)), ilp_nodes=getattr(r, "mip_node_count", None),
                    ilp_would_be_kept=ev is not None and ev >= gv,
                    build_sec=t_build, t=time.time())
                done[key] = entry
                L.save_json(done, OUT)
                inc = "no incumbent" if ev is None else f"incumbent {ev:.4f} vs greedy {gv:.4f}"
                say(f"{key}: kept {c8['method']}; greedy reproduced: {entry['greedy_reproduced']}; ILP status "
                    f"{entry['ilp_status']} ({entry['ilp_message'][:60]}), {inc}, dual bound "
                    f"{entry['ilp_dual_bound']}, gap {entry['ilp_gap']}, {entry['ilp_sec']:.0f} s; would be kept: "
                    f"{entry['ilp_would_be_kept']}")


if __name__ == "__main__":
    main()
