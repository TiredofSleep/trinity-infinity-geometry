"""Panels of the third cytometry test (PREREG_2026-12-13_size_switch.md and its A1), adapted from
../cytometry2/c2_panels.py, per fold and budget (4, 6, 8, 12 markers), all from one selection subsample (<= 500 cells
per population of the training donors, seed 20261213):
  frozen   ProofPanel 0.3.4's default, delta = 0.7, select(n, exact_up_to=0);
  hybrid   knife-edge pair cover (PairCover, k = 1), then the markers order (recorded only);
  markers  one-vs-rest standardized mean difference, round-robin over populations (atlas_lib.marker_order; reference);
  mrmr     mutual-information relevance minus mean absolute correlation (cyto_lib.mrmr);
  sepsolve SepSolve's own tuning workflow on a HiGHS port of its LP (cyto_lib.sepsolve); a panel of the wrong size is
           completed by the markers order or cut (cyto_lib.fill), and that is recorded;
  random   5 draws (reference).
The switch is not selected on its own: it is mRMR's panel at <= 6 markers and frozen's above (c3_summary.py).
Certificate of every arm: its objective value (ProofPanel._value) over the LP bound at its size (the default's LP with
identical items merged, c2_lib.default_lp_merged, 60-minute limit per LP); for random, the mean over the 5 draws.
Resumable: a fold already in the output file is skipped.

  python -I -B c3_panels.py                        (writes c3_panels.json and c3_panels.log here)
  python -I -B c3_panels.py --data=DIR --dir=DIR   (the smoke test)
"""
import json
import math
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c3_lib as K  # noqa: E402

L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import PairCover, ProofPanel  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
LP_SECONDS = float(OPTS.get("lp_seconds", K.LP_SECONDS))


def floor_pct(r):
    """a proven lower bound, shown rounded down."""
    return "LP did not finish" if r is None else f"{math.floor(1000 * r) / 10:.1f}%"


def main():
    out = os.path.join(DIR, "c3_panels.json")
    done = json.load(open(out)) if os.path.exists(out) else {}
    log = open(os.path.join(DIR, "c3_panels.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: c3_panels (orthojump {orthojump.__version__})")
    d, info = K.load(DATA, say)
    done.setdefault("_load", {})[K.NAME] = info
    names = d["markers"]
    for f, (itr, ite) in enumerate(K.folds(d)):
        key = f"{K.NAME}|{f}"
        if key in done:
            continue
        guard.check()
        t_fold = time.time()
        tr, te, types = K.fold_data(d, itr, ite)
        sub = tr[K.draw(d["y"][tr], K.CAP_SEL, K.SEED)]
        X = np.ascontiguousarray(d["X"][sub])
        y = d["y"][sub]
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        pairs, D = L.pair_sharpness(X, y, types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        mk = L.marker_order(X, y, types)
        pp = ProofPanel(X, y, names, delta=L.DELTA)
        t_m = time.time()
        P0, _ = K.merged_items(pp)
        rng = np.random.default_rng(K.SEED)
        files = lambda ix: sorted({d["files"][i] for i in set(d["file_code"][ix].tolist())})  # noqa: E731
        entry = dict(types=types, train_donors=sorted(set(d["donor"][tr].tolist())),
                     test_donors=sorted(set(d["donor"][te].tolist())), train_files=files(tr), test_files=files(te),
                     n_train=int(len(tr)), n_test=int(len(te)), n_sub=int(len(sub)), n_items=int(pp.C.shape[1]),
                     merged_patterns=int(P0.shape[0]), sec_merge=time.time() - t_m, cover_density=float(pp.C.mean()),
                     pool=len(names), panels={}, cert={}, ratios={}, sec={}, notes={})
        del P0
        for n in K.BUDGETS:
            t_n = time.time()
            res = pp.select(n, exact_up_to=0, certify=False)
            frozen = [names.index(g) for g in res.chosen]
            t_lp = time.time()
            bound = K.default_lp_merged(pp, n, LP_SECONDS)
            sec_lp = time.time() - t_lp
            edge = [int(g) for g in PairCover(list(range(len(names))), pairs, sep, k=1).greedy(budget=n).chosen]
            # A4: the request to the markers order is capped at the pool (21 markers); the order is built one marker
            # at a time, so this changes no panel the uncapped call could build
            hyb = edge + [g for g in mk(min(n + len(edge), len(names))) if g not in edge][: n - len(edge)]
            t_s = time.time()
            ss, c = K.sepsolve(X, y, n)
            sec_sep = time.time() - t_s
            ss_len = len(ss)
            if ss_len != n:
                ss = K.fill(ss, n, mk(min(n + ss_len, len(names))))   # A4: capped as above
            P = dict(frozen=frozen, hybrid=hyb, markers=[int(g) for g in mk(n)], mrmr=K.mrmr(X, y, n), sepsolve=ss)
            rand = [[int(g) for g in rng.choice(len(names), n, replace=False)] for _ in range(K.N_RANDOM)]
            for m, p in list(P.items()) + [(f"random{i}", q) for i, q in enumerate(rand)]:
                assert len(p) == n == len(set(p)), (key, n, m, p)
            ratio = {m: (None if bound is None else (pp._value(p) / bound if bound > 0 else 1.0)) for m, p in P.items()}
            rr = [None if bound is None else (pp._value(q) / bound if bound > 0 else 1.0) for q in rand]
            ratio["random"] = None if bound is None else float(np.mean(rr))
            entry["cert"][n] = dict(method=res.method, value=res.value, bound=bound, ratio=ratio["frozen"],
                                    coverage=res.coverage, lp_finished=bound is not None, sec_lp=sec_lp)
            entry["ratios"][n] = dict(ratio, random_draws=rr)
            entry["panels"][n] = {m: [names[i] for i in p] for m, p in P.items()}
            entry["panels"][n]["random"] = [[names[i] for i in q] for q in rand]
            entry["notes"][n] = dict(sepsolve_c=c, sepsolve_returned=ss_len, hybrid_edge=len(edge),
                                     sec_sepsolve=sec_sep)
            entry["sec"][n] = time.time() - t_n
            say(f"  {key} {n} markers: certificates (proven share of the best, rounded down) "
                + ", ".join(f"{m} {floor_pct(r)}" for m, r in ratio.items())
                + f"; LP {sec_lp:.0f} s; SepSolve {sec_sep:.0f} s (c = {c:.3f}"
                + (f", returned {ss_len}, completed by markers" if ss_len != n else "") + f"); {entry['sec'][n]:.0f} s")
        entry["sec_fold"] = time.time() - t_fold
        entry["peak_gb"] = L.peak_memory_gb()
        done[key] = entry
        L.save_json(done, out)
        say(f"{key}: train donors {entry['train_donors']} ({entry['n_train']} cells), test donors "
            f"{entry['test_donors']} ({entry['n_test']}); {len(types)} populations kept; {entry['n_sub']} selection "
            f"cells; {entry['n_items']} items -> {entry['merged_patterns']} patterns; {entry['sec_fold']:.0f} s")
    L.save_json(done, out)


if __name__ == "__main__":
    main()
