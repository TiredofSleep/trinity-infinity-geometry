"""Panels for the held-out-donor atlas test (PREREG_2026-12-04_held_out_donors.md), all but SpaPROS.

For each atlas and donor fold: kept types, training HVGs, the shared <= 500-per-type selection subsample, then panels at
8, 16 and 32 genes from frozen (orthojump.CellCover, with its LP certificate), markers, hybrid, ck-tree and 5 random
draws, plus separator statistics. No accuracy is computed here.

  python -I atlas_panels.py       (resumable; writes atlas_panels.json and atlas_panels.log)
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

OUT = os.path.join(HERE, "atlas_panels.json")


def main():
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.join(HERE, "atlas_panels.log"), "a")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    for name in L.ATLASES:
        a, source = L.load_atlas(name)
        say(f"{name}: {a.n_obs} cells, {a.n_vars} genes, {a.obs.celltype.nunique()} types, "
            f"{a.obs.donor.nunique()} donors; counts from {source}")
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            key = f"{name}|{f}"
            if key in done:
                continue
            t0 = time.time()
            tr, te, types = L.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            X = L.dense(tr.X[sub]).astype(np.float32)
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
            pairs, D = L.pair_sharpness(X, y, types, grid)
            sep = D >= np.minimum(L.DELTA, D.max(0))
            mk = L.marker_order(X, y, types)
            ck, nslots = L.ck_tree(X, y, types, grid)
            cc = CellCover(X, y, genes, delta=L.DELTA)
            rng = np.random.default_rng(0)
            entry = dict(types=types, n_train=int(tr.n_obs), n_test=int(te.n_obs), n_sub=int(len(sub)),
                         test_donors=sorted(set(te.obs.donor)), ck_slots=nslots, panels={}, cert={}, sepstats={})
            for n in L.SIZES:
                res = cc.select(n)
                frozen = [genes.index(g) for g in res.chosen]
                edge = [int(g) for g in PairCover(list(range(len(genes))), pairs, sep, k=1).greedy(budget=n).chosen]
                hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
                P = dict(frozen=frozen, markers=mk(n), hybrid=hyb, ck_tree=ck(n))
                entry["cert"][n] = dict(method=res.method, value=res.value, bound=res.bound, ratio=res.ratio,
                                        coverage=res.coverage)
                entry["panels"][n] = {m: [genes[i] for i in p] for m, p in P.items()}
                entry["panels"][n]["random"] = [[genes[i] for i in rng.choice(len(genes), n, replace=False)]
                                                for _ in range(5)]
                entry["sepstats"][n] = {m: L.separator_stats(p, sep) for m, p in P.items()}
            entry["sec"] = time.time() - t0
            entry["peak_gb"] = L.peak_memory_gb()
            done[key] = entry
            json.dump(done, open(OUT, "w"))
            c8 = entry["cert"][8]
            say(f"{key}: {len(types)} types; train {tr.n_obs} cells (selection subsample {len(sub)}), test {te.n_obs} "
                f"from {len(entry['test_donors'])} donors; frozen at 8 genes by {c8['method']}, proven >= "
                f"{100 * c8['ratio']:.1f}%; {entry['sec']:.0f} s, peak {entry['peak_gb']:.1f} GB")


if __name__ == "__main__":
    main()
