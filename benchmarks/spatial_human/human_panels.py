"""Panels made in this repository for the human spatial test (PREREG_2026-12-11_human_spatial.md).

For each dataset named and each held-out-donor fold (human_lib.folds):
  - kept types (>= 15 training cells) and the shared <= 500-per-type selection subsample (atlas_lib.subsample);
  - every panel gene is a candidate (no HVG step, no ceiling);
  - panels at 8, 16 and 32 genes: frozen (orthojump.ProofPanel, delta 0.7, exact step off: select(n, exact_up_to=0),
    LP certificate at 8 and 16 genes), hybrid (knife-edge pair cover, then markers), markers, top_mean and 5 random
    draws, made exactly as in ../spatial/spatial_panels.py.
No accuracy is computed here.

  python -I human_panels.py plaque cah                  (resumable; writes human_panels.json and human_panels.log)
  python -I human_panels.py --folds=0 --out=human_panels_f0.json cah   (one fold; each process its own file)
  python -I human_panels.py --data=DIR --out=X.json plaque             (another data folder and output: the smoke test)
Stops (exit 3) before a new fold if Windows has logged a corrected hardware error since the run began (atlas_lib.Guard).
"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

from orthojump import PairCover, ProofPanel  # noqa: E402

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "human_panels.json")))
DATA = OPTS.get("data")
FOLDS = H.pick_folds(OPTS)


def main():
    names = sys.argv[1:]
    assert names and all(n in H.DATASETS for n in names), f"name datasets from {list(H.DATASETS)}"
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: human_panels {' '.join(names)}")
    for name in names:
        t_load = time.time()
        a, info = H.load(name, DATA, say)
        say(f"{name}: {a.n_obs} cells drawn, {a.n_vars} genes, {a.obs.celltype.nunique()} types, "
            f"{a.obs.donor.nunique()} donors, {a.obs.section.nunique()} sections; loaded in {time.time() - t_load:.0f} s, "
            f"peak {L.peak_memory_gb():.1f} GB")
        done.setdefault("_load", {})[name] = info
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            if FOLDS is not None and f not in FOLDS:
                continue
            key = f"{name}|{f}"
            if key in done:
                continue
            guard.check()
            t_fold = time.time()
            tr, te, types = H.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
            pairs, D = L.pair_sharpness(X, y, types, grid)
            sep = D >= np.minimum(L.DELTA, D.max(0))
            mk = L.marker_order(X, y, types)
            top = np.argsort(-X.astype(np.float64).mean(0), kind="stable")
            pp = ProofPanel(X, y, genes, delta=L.DELTA)
            rng = np.random.default_rng(0)
            entry = dict(types=types, n_train=int(tr.n_obs), n_test=int(te.n_obs), n_sub=int(len(sub)),
                         n_items=int(pp.C.shape[1]), cover_density=float(pp.C.mean()),
                         train_donors=sorted(set(tr.obs.donor)), test_donors=sorted(set(te.obs.donor)),
                         pool=len(genes), panels={}, cert={}, sec_size={}, hybrid_edge={})
            for n in L.SIZES:
                t_n = time.time()
                res = pp.select(n, exact_up_to=0, certify=n in H.CERT_SIZES)
                frozen = [genes.index(g) for g in res.chosen]
                edge = [int(g) for g in PairCover(list(range(len(genes))), pairs, sep, k=1).greedy(budget=n).chosen]
                hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
                P = dict(frozen=frozen, markers=mk(n), hybrid=hyb, top_mean=[int(i) for i in top[:n]])
                entry["cert"][n] = dict(method=res.method, value=res.value, bound=res.bound, ratio=res.ratio,
                                        coverage=res.coverage)
                entry["panels"][n] = {m: [genes[i] for i in p] for m, p in P.items()}
                entry["panels"][n]["random"] = [[genes[i] for i in rng.choice(len(genes), n, replace=False)]
                                                for _ in range(5)]
                entry["hybrid_edge"][n] = len(edge)
                entry["sec_size"][n] = time.time() - t_n
                say(f"  {key} {n} genes: frozen {res.method}"
                    + (f", certified >= {100 * res.ratio:.1f}% of the best possible" if res.ratio is not None else "")
                    + f"; {entry['sec_size'][n]:.0f} s, peak {L.peak_memory_gb():.1f} GB")
            entry["sec"] = time.time() - t_fold
            entry["peak_gb"] = L.peak_memory_gb()
            done[key] = entry
            L.save_json(done, OUT)
            c8, c16 = entry["cert"][8], entry["cert"][16]
            say(f"{key}: {len(types)} types; {len(genes)} genes; {entry['n_items']} items (cover density "
                f"{entry['cover_density']:.3f}); train {', '.join(entry['train_donors'])}; test "
                f"{', '.join(entry['test_donors'])} ({te.n_obs} cells); certified >= {100 * c8['ratio']:.1f}% at 8, "
                f"{100 * c16['ratio']:.1f}% at 16; {entry['sec']:.0f} s, peak {entry['peak_gb']:.1f} GB")
        L.save_json(done, OUT)


if __name__ == "__main__":
    main()
