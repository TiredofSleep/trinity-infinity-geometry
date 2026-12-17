"""Panels for the brightness-ceiling test (PREREG_2026-12-05_brightness_ceiling.md), all but SpaPROS and scGeneFit.

For each atlas named, donor fold and arm (atlas_lib.ARMS; U: no ceiling, P: q99 <= 6, S: q99 <= 4):
  - kept types, 2,000 training HVGs and the shared <= 500-per-type selection subsample (as 4 December);
  - the arm's pool: the HVGs whose 0.99 quantile over the subsample is within the ceiling (atlas_lib.ceiling_pool);
  - panels at 8, 16 and 32 genes chosen from the pool: frozen (orthojump.CellCover, delta 0.7, with its LP
    certificate), markers, hybrid and 5 random draws (all as atlas_panels.py), and top_mean (the n pool genes with
    the highest mean on the subsample, as posthoc_baselines.py).
Records the HVGs each ceiling removes. No accuracy is computed here.

  python -I ceil_panels.py fetal_gut [kidney mouse_lung]     (resumable; writes ceil_panels.json and ceil_panels.log)
  python -I ceil_panels.py --out=OTHER.json fetal_gut        (computes only the keys missing from OTHER.json: a recompute
                                                              check, compared by integrity_check.py)
  python -I ceil_panels.py --hours=10 fetal_gut ...           (stops cleanly before a new key once 10 hours have passed)
Since 5 December (hardware_faults_2026-12-05.log), each entry also records t_fold and t_end, the window in which its
fold's data and its panels were made, and the file is written atomically. Since 6 December the run also stops (exit 3)
before a new key if Windows has logged a corrected hardware error since it began (atlas_lib.Guard).
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

from orthojump import CellCover, PairCover  # noqa: E402

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "ceil_panels.json")))


def main():
    names = sys.argv[1:]
    assert names and all(n in L.ARMS for n in names), f"name atlases from {list(L.ARMS)}"
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)

    for name in names:
        a, source = L.load_atlas(name)
        say(f"{name}: {a.n_obs} cells, {a.n_vars} genes, {a.obs.celltype.nunique()} types, "
            f"{a.obs.donor.nunique()} donors; counts from {source}; arms {', '.join(L.ARMS[name])}")
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            todo = [arm for arm in L.ARMS[name] if f"{name}|{arm}|{f}" not in done]
            if not todo:
                continue
            guard.check()
            t_fold = time.time()                     # the fold's data are made from here: the window for the CPU log
            tr, te, types = L.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            X_all = L.dense(tr.X[sub]).astype(np.float32)
            y = tr.obs.celltype.astype(str).values[sub]
            genes_all = list(tr.var_names)
            for arm in todo:
                guard.check()
                key = f"{name}|{arm}|{f}"
                t0 = time.time()
                keep, q = L.ceiling_pool(X_all, L.CEILINGS[arm])
                kept = set(int(i) for i in keep)
                removed = [genes_all[i] for i in range(len(genes_all)) if i not in kept]
                X = np.ascontiguousarray(X_all[:, keep])
                genes = [genes_all[i] for i in keep]
                grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
                pairs, D = L.pair_sharpness(X, y, types, grid)
                sep = D >= np.minimum(L.DELTA, D.max(0))
                mk = L.marker_order(X, y, types)
                top = np.argsort(-X.astype(np.float64).mean(0), kind="stable")
                cc = CellCover(X, y, genes, delta=L.DELTA)
                rng = np.random.default_rng(0)
                entry = dict(types=types, n_train=int(tr.n_obs), n_test=int(te.n_obs), n_sub=int(len(sub)),
                             test_donors=sorted(set(te.obs.donor)), ceiling=L.CEILINGS[arm], pool=len(genes),
                             removed=removed, removed_symbols=[str(tr.var.loc[g, "symbol"]) for g in removed],
                             panels={}, cert={})
                for n in L.SIZES:
                    res = cc.select(n)
                    frozen = [genes.index(g) for g in res.chosen]
                    edge = [int(g) for g in PairCover(list(range(len(genes))), pairs, sep, k=1).greedy(budget=n).chosen]
                    hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
                    P = dict(frozen=frozen, markers=mk(n), hybrid=hyb, top_mean=[int(i) for i in top[:n]])
                    entry["cert"][n] = dict(method=res.method, value=res.value, bound=res.bound, ratio=res.ratio,
                                            coverage=res.coverage)
                    entry["panels"][n] = {m: [genes[i] for i in p] for m, p in P.items()}
                    entry["panels"][n]["random"] = [[genes[i] for i in rng.choice(len(genes), n, replace=False)]
                                                    for _ in range(5)]
                entry["sec"] = time.time() - t0
                entry["peak_gb"] = L.peak_memory_gb()
                entry["t_fold"], entry["t_end"] = t_fold, time.time()
                done[key] = entry
                L.save_json(done, OUT)
                c8, c16 = entry["cert"][8], entry["cert"][16]
                say(f"{key}: {len(types)} types; pool {len(genes)} of {len(genes_all)} HVGs (ceiling "
                    f"{L.CEILINGS[arm]}; removed {len(removed)}); test {te.n_obs} cells from "
                    f"{len(entry['test_donors'])} donors; frozen at 8 by {c8['method']}, proven >= "
                    f"{100 * c8['ratio']:.1f}% (16: {100 * c16['ratio']:.1f}%); {entry['sec']:.0f} s, "
                    f"peak {entry['peak_gb']:.1f} GB")


if __name__ == "__main__":
    main()
