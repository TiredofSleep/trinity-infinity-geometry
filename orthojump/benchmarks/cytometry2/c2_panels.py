"""Panels of the second cytometry test made in this repository (PREREG_2026-12-12_cytometry_second.md), adapted from
../cytometry/cyto_panels.py, per fold and budget (4, 6, 8, 12 markers), all from the same selection subsample (<= 500
cells per population of the training mice, seed 20261212):
  frozen   ProofPanel 0.3.4's default, delta = 0.7, select(n, exact_up_to=0); certificate = the default's LP with
           identical items merged (c2_lib.default_lp_merged, 60-minute limit per LP);
  hybrid   knife-edge pair cover (PairCover, k = 1), then markers (recorded only);
  markers  one-vs-rest standardized mean difference, round-robin over populations (atlas_lib.marker_order);
  mrmr     mutual-information relevance minus mean absolute correlation (cyto_lib.mrmr);
  sepsolve SepSolve's own tuning workflow on a HiGHS port of its LP (cyto_lib.sepsolve);
  random   5 draws.
Resumable: a fold already in the output file is skipped.

  python -I c2_panels.py                        (writes c2_panels.json and c2_panels.log here)
  python -I c2_panels.py --data=DIR --dir=DIR   (the smoke test)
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
import c2_lib as K  # noqa: E402

L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import PairCover, ProofPanel  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))
LP_SECONDS = float(OPTS.get("lp_seconds", K.LP_SECONDS))


def main():
    out = os.path.join(DIR, "c2_panels.json")
    done = json.load(open(out)) if os.path.exists(out) else {}
    log = open(os.path.join(DIR, "c2_panels.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: c2_panels (orthojump {orthojump.__version__})")
    d, info = K.load(DATA, say)
    done.setdefault("_load", {})[K.NAME] = info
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
        mk_names = d["markers"]
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        pairs, D = L.pair_sharpness(X, y, types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        mk = L.marker_order(X, y, types)
        pp = ProofPanel(X, y, mk_names, delta=L.DELTA)
        t_m = time.time()
        P0, _ = K.merged_items(pp)
        rng = np.random.default_rng(K.SEED)
        entry = dict(types=types, train_mice=sorted({str(x) for x in d["donor"][tr]}, key=K.mouse_number),
                     test_mice=sorted({str(x) for x in d["donor"][te]}, key=K.mouse_number),
                     n_train=int(len(tr)), n_test=int(len(te)), n_sub=int(len(sub)), n_items=int(pp.C.shape[1]),
                     merged_patterns=int(P0.shape[0]), sec_merge=time.time() - t_m,
                     cover_density=float(pp.C.mean()), pool=len(mk_names), panels={}, cert={}, sec={}, notes={})
        del P0
        for n in K.BUDGETS:
            t_n = time.time()
            res = pp.select(n, exact_up_to=0, certify=False)
            frozen = [mk_names.index(g) for g in res.chosen]
            t_lp = time.time()
            bound = K.default_lp_merged(pp, n, LP_SECONDS)
            sec_lp = time.time() - t_lp
            edge = [int(g) for g in PairCover(list(range(len(mk_names))), pairs, sep, k=1).greedy(budget=n).chosen]
            hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
            t_s = time.time()
            ss, c = K.sepsolve(X, y, n)
            sec_sep = time.time() - t_s
            P = dict(frozen=frozen, hybrid=hyb, markers=[int(g) for g in mk(n)], mrmr=K.mrmr(X, y, n), sepsolve=ss)
            ratio = None if bound is None else (res.value / bound if bound > 0 else 1.0)
            entry["cert"][n] = dict(method=res.method, value=res.value, bound=bound, ratio=ratio,
                                    coverage=res.coverage, lp_finished=bound is not None, sec_lp=sec_lp)
            entry["panels"][n] = {m: [mk_names[i] for i in p] for m, p in P.items()}
            entry["panels"][n]["random"] = [[mk_names[i] for i in rng.choice(len(mk_names), n, replace=False)]
                                            for _ in range(K.N_RANDOM)]
            entry["notes"][n] = dict(sepsolve_c=c, hybrid_edge=len(edge), sec_sepsolve=sec_sep)
            entry["sec"][n] = time.time() - t_n
            cert = "LP did not finish" if ratio is None else \
                f"proven >= {math.floor(1000 * ratio) / 10:.1f}% of optimal"   # a lower bound: rounded down
            say(f"  {key} {n} markers: frozen {cert} (LP {sec_lp:.0f} s); {entry['sec'][n]:.0f} s "
                f"(SepSolve {sec_sep:.0f} s, c = {c:.3f})")
        entry["sec_fold"] = time.time() - t_fold
        entry["peak_gb"] = L.peak_memory_gb()
        done[key] = entry
        L.save_json(done, out)
        say(f"{key}: train mice {entry['train_mice']} ({entry['n_train']} cells), test mice {entry['test_mice']} "
            f"({entry['n_test']}); {len(types)} populations kept; {entry['n_sub']} selection cells; "
            f"{entry['n_items']} items -> {entry['merged_patterns']} patterns; {entry['sec_fold']:.0f} s")
    L.save_json(done, out)


if __name__ == "__main__":
    main()
