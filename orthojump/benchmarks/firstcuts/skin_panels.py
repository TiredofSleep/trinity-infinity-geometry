"""Panels made in this repository for the fresh skin test of "first cuts first" (PREREG_2026-12-12_first_cuts_first.md),
adapted from ../spatial_human/human_panels.py. It runs at 32cc80b through the tag first-cuts-tested: the first_cuts
option was removed from the package in 0.3.4 (note added 12 December 2026, after the results).

For each held-out-donor fold (skin_lib.folds):
  - kept types (>= 15 training cells) and the shared <= 500-per-type selection subsample (atlas_lib.subsample);
  - every gene of the chosen gene set is a candidate (no HVG step, no ceiling);
  - panels at 8, 16 and 32 genes:
      first_cuts  the candidate, select(n, exact_up_to=0, first_cuts=True), with its stages;
      frozen      select(n, exact_up_to=0);
      hybrid      select(n, hybrid=True) (the package's option flag, as registered); how many came from its cover;
      markers     atlas_lib.marker_order;
      random      5 draws.
  - certificates at 8 and 16 genes (C6): first-cut coverage over the smaller of the LP bound (merged items, 60 minutes)
    and the online bound, for the candidate and for frozen. Also the default's own objective over its LP (merged items,
    60 minutes; "where it finishes"). Online bounds at 32 genes too.
No accuracy is computed here.

  python -I skin_panels.py                 (resumable; writes skin_panels.json and skin_panels.log)
  python -I skin_panels.py --folds=0 --out=skin_panels_f0.json   (one fold; each process its own file)
  python -I skin_panels.py --data=DIR --out=X.json               (the smoke test)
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
import skin_lib as K  # noqa: E402

L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

import orthojump  # noqa: E402
from orthojump import ProofPanel  # noqa: E402

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "skin_panels.json")))
DATA = OPTS.get("data")
GENES = OPTS.get("genes", K.GENES_DEFAULT)
FOLDS = K.pick_folds(OPTS)


def main():
    assert GENES in K.GENE_SETS, f"--genes= one of {K.GENE_SETS} (the registered test: {K.GENES_DEFAULT}, amendment A2)"
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: skin_panels --genes={GENES}; orthojump {orthojump.__version__}")
    t_load = time.time()
    a, info = K.load(DATA, GENES, say)
    say(f"skin: {a.n_obs} cells drawn, {a.n_vars} genes, {a.obs.celltype.nunique()} types, {a.obs.donor.nunique()} "
        f"donors, {a.obs.section.nunique()} samples; loaded in {time.time() - t_load:.0f} s, peak {L.peak_memory_gb():.1f} GB")
    done.setdefault("_load", {})["skin"] = info
    for f, (itr, ite) in enumerate(K.folds(a)):
        if FOLDS is not None and f not in FOLDS:
            continue
        key = f"skin|{f}"
        if key in done:
            continue
        guard.check()
        t_fold = time.time()
        tr, te, types = K.fold_data(a, itr, ite)
        sub = L.subsample(tr)
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        genes = list(tr.var_names)
        mk = L.marker_order(X, y, types)
        pp = ProofPanel(X, y, genes, delta=L.DELTA)
        rng = np.random.default_rng(0)
        W = float(pp.w.sum())
        entry = dict(types=types, n_train=int(tr.n_obs), n_test=int(te.n_obs), n_sub=int(len(sub)),
                     n_items=int(pp.C.shape[1]), cover_density=float(pp.C.mean()),
                     floor_pairs=int(sum(D.max() < pp.delta for D in pp.sharp.values())),
                     train_donors=sorted(set(tr.obs.donor)), test_donors=sorted(set(te.obs.donor)),
                     test_panels={str(p): int((te.obs.gene_panel == p).sum()) for p in sorted(set(te.obs.gene_panel))},
                     pool=len(genes), panels={}, stages={}, hybrid_edge={}, cert={}, sec_size={})
        P0, _ = pp._merged_items()
        entry["merged_patterns"] = int(P0.shape[0])
        say(f"{key}: {len(types)} types; {pp.C.shape[1]:,} items -> {P0.shape[0]:,} distinct patterns; "
            f"{entry['floor_pairs']} floor ordered pairs of {len(types) * (len(types) - 1)}")
        for n in L.SIZES:
            t_n = time.time()
            frz = pp.select(n, exact_up_to=0, certify=False)
            ci, st = pp.first_cuts_trace(n)
            cand = pp.select(n, exact_up_to=0, first_cuts=True, certify=False)
            assert cand.chosen == [genes[i] for i in ci]
            hyb = pp.select(n, hybrid=True, certify=False)
            hi, n_edge = pp._hybrid(n)
            assert hyb.chosen == [genes[i] for i in hi]
            fi = [genes.index(g) for g in frz.chosen]
            entry["panels"][n] = dict(first_cuts=cand.chosen, frozen=frz.chosen, hybrid=hyb.chosen,
                                      markers=[genes[i] for i in mk(n)],
                                      random=[[genes[i] for i in rng.choice(len(genes), n, replace=False)]
                                              for _ in range(5)])
            entry["stages"][n] = "".join(st)
            entry["hybrid_edge"][n] = int(n_edge)
            cert = dict(first_cut_share=pp.first_cut_value(ci) / W, frozen_first_cut_share=pp.first_cut_value(fi) / W)
            if n in K.CERT_SIZES:
                t0 = time.time()
                lp = pp.first_cut_lp_bound(n, K.LP_SECONDS)
                cert["sec_first_cut_lp"] = time.time() - t0
                t0 = time.time()
                dlp = K.default_lp_merged(pp, n, K.LP_SECONDS)
                cert["sec_default_lp"] = time.time() - t0
            else:
                lp, dlp = None, None
            c, cf = pp.first_cut_certificate(ci, lp), pp.first_cut_certificate(fi, lp)
            cert.update(first_cut_lp=lp, ratio=c["ratio"], kind=c["kind"], online=c["online"],
                        frozen_ratio=cf["ratio"], frozen_kind=cf["kind"], frozen_online=cf["online"],
                        default_lp=dlp, default_value=pp._value(ci), frozen_default_value=pp._value(fi),
                        default_ratio=None if dlp is None else pp._value(ci) / dlp,
                        frozen_default_ratio=None if dlp is None else pp._value(fi) / dlp)
            entry["cert"][n] = cert
            entry["sec_size"][n] = time.time() - t_n
            same = set(cand.chosen) == set(frz.chosen)
            say(f"  {key} {n} genes: stages {entry['stages'][n]}; {'same genes as frozen' if same else 'differs from frozen'}"
                f"; certificate {100 * c['ratio']:.1f}% ({c['kind']}; frozen's panel {100 * cf['ratio']:.1f}%)"
                + (f"; default's objective {100 * cert['default_ratio']:.1f}% (frozen {100 * cert['frozen_default_ratio']:.1f}%)"
                   if dlp is not None else ("; default's LP did not finish" if n in K.CERT_SIZES else ""))
                + f"; {entry['sec_size'][n]:.0f} s, peak {L.peak_memory_gb():.1f} GB")
        entry["sec"] = time.time() - t_fold
        entry["peak_gb"] = L.peak_memory_gb()
        done[key] = entry
        L.save_json(done, OUT)
        say(f"{key}: train {', '.join(entry['train_donors'])}; test {', '.join(entry['test_donors'])} ({te.n_obs} cells: "
            f"{entry['test_panels']}); {entry['sec']:.0f} s, peak {entry['peak_gb']:.1f} GB")
    L.save_json(done, OUT)


if __name__ == "__main__":
    main()
