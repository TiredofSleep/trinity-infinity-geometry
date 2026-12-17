"""Panels of the cytometry test made in this repository (PREREG_2026-12-10_cytometry.md), per fold and budget
(4, 6, 8, 12 markers), all from the same selection subsample (<= 500 cells per population of the training donor):
  frozen   CellCover, delta = 0.7, select(n, exact_up_to=0), LP certificate at every budget (the default arm);
  hybrid   knife-edge pair cover (PairCover, k = 1), then markers (the second named arm);
  markers  one-vs-rest standardized mean difference, round-robin over populations (atlas_lib.marker_order);
  mrmr     mutual-information relevance minus mean absolute correlation;
  sepsolve SepSolve's own tuning workflow on a HiGHS port of its LP (../prior_methods/competitors.py);
  random   5 draws.
Resumable: a fold already in the output file is skipped.

  python -I cyto_panels.py levine32                       (writes cyto_panels.json and cyto_panels.log)
  python -I cyto_panels.py --data=DIR --dir=DIR levine32  (the smoke test)
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402

L = C.AL
L.low_priority()
import numpy as np  # noqa: E402

from orthojump import CellCover, PairCover  # noqa: E402

OPTS = L.pop_options()
DATA = OPTS.get("data")
DIR = os.path.abspath(OPTS.get("dir", HERE))


def main():
    name = sys.argv[1]
    assert name in C.DATASETS, f"name a dataset from {list(C.DATASETS)}"
    out = os.path.join(DIR, "cyto_panels.json")
    done = json.load(open(out)) if os.path.exists(out) else {}
    log = open(os.path.join(DIR, "cyto_panels.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: cyto_panels {name}")
    d, info = C.load(name, DATA, say)
    done.setdefault("_load", {})[name] = info
    for f, (itr, ite) in enumerate(C.folds(name, d)):
        key = f"{name}|{f}"
        if key in done:
            continue
        guard.check()
        t_fold = time.time()
        tr, te, types = C.fold_data(d, itr, ite)
        sub = tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]
        X = np.ascontiguousarray(d["X"][sub])
        y = d["y"][sub]
        mk_names = d["markers"]
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        pairs, D = L.pair_sharpness(X, y, types, grid)
        sep = D >= np.minimum(L.DELTA, D.max(0))
        mk = L.marker_order(X, y, types)
        cc = CellCover(X, y, mk_names, delta=L.DELTA)
        rng = np.random.default_rng(C.SEED)
        entry = dict(types=types, train_donor=sorted(str(x) for x in set(d["donor"][tr])),
                     test_donor=sorted(str(x) for x in set(d["donor"][te])),
                     n_train=int(len(tr)), n_test=int(len(te)), n_sub=int(len(sub)), n_items=int(cc.C.shape[1]),
                     cover_density=float(cc.C.mean()), pool=len(mk_names), panels={}, cert={}, sec={}, notes={})
        for n in C.BUDGETS:
            t_n = time.time()
            res = cc.select(n, exact_up_to=0, certify=True)
            frozen = [mk_names.index(g) for g in res.chosen]
            edge = [int(g) for g in PairCover(list(range(len(mk_names))), pairs, sep, k=1).greedy(budget=n).chosen]
            hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
            t_s = time.time()
            ss, c = C.sepsolve(X, y, n)
            sec_sep = time.time() - t_s
            P = dict(frozen=frozen, hybrid=hyb, markers=[int(g) for g in mk(n)], mrmr=C.mrmr(X, y, n), sepsolve=ss)
            entry["cert"][n] = dict(method=res.method, value=res.value, bound=res.bound, ratio=res.ratio,
                                    coverage=res.coverage)
            entry["panels"][n] = {m: [mk_names[i] for i in p] for m, p in P.items()}
            entry["panels"][n]["random"] = [[mk_names[i] for i in rng.choice(len(mk_names), n, replace=False)]
                                            for _ in range(C.N_RANDOM)]
            entry["notes"][n] = dict(sepsolve_c=c, hybrid_edge=len(edge), sec_sepsolve=sec_sep)
            entry["sec"][n] = time.time() - t_n
            say(f"  {key} {n} markers: frozen proven >= {100 * res.ratio:.1f}% of optimal; "
                f"{entry['sec'][n]:.0f} s (SepSolve {sec_sep:.0f} s, c = {c:.3f})")
        entry["sec_fold"] = time.time() - t_fold
        entry["peak_gb"] = L.peak_memory_gb()
        done[key] = entry
        L.save_json(done, out)
        say(f"{key}: train {entry['train_donor']} ({entry['n_train']} cells), test {entry['test_donor']} "
            f"({entry['n_test']}); {len(types)} populations kept; {entry['n_sub']} selection cells; "
            f"{entry['n_items']} items; {entry['sec_fold']:.0f} s")
    L.save_json(done, out)


if __name__ == "__main__":
    main()
