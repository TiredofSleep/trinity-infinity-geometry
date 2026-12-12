"""Rival panels for the fresh skin test of "first cuts first" (PREREG_2026-12-12_first_cuts_first.md), at 8, 16 and 32
genes, each chosen from every candidate gene of the same selection subsample as skin_panels.py. Adapted from
../spatial_human/human_outside.py, with the rivals the registration names:
  in this process (../spatial_human/human_rivals.py): mrmr, sepsolve (its own tuning). A failure is recorded and not
    run again (both are deterministic);
  in separate processes, by ../atlas/atlas_spapros_job.py and ../atlas/scgenefit_job.py, unchanged: spapros (default
    ProbesetSelector, n_jobs=2; 3 hours) and scgenefit ('centers'; 1 hour). A run that fails is tried again, up to 3
    attempts in all; a run that passes its time limit is not run again. Failed attempts' error output is saved in the
    temporary folder, home folder shortened.
Not run (registered): PhenotypeCover, the Johns Hopkins CellCover, scGeneFit 'pairwise'.

  python -I skin_outside.py                (resumable; writes skin_outside.json and skin_outside.log)
  python -I skin_outside.py --folds=0 --out=skin_outside_f0.json   (one fold; each process its own file)
  python -I skin_outside.py --data=DIR --tmp=DIR --out=X.json      (the smoke test)
Stops (exit 3) before a new run if Windows has logged a corrected hardware error since the run began (atlas_lib.Guard).
"""
import json
import os
import subprocess
import sys
import time
import traceback
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skin_lib as K  # noqa: E402

B = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(B, "prior_methods"))     # competitors.py (SepSolve's port)
sys.path.insert(0, os.path.join(B, "spatial_human"))
L = K.AL
L.low_priority()
import numpy as np  # noqa: E402

import human_rivals as R  # noqa: E402

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "skin_outside.json")))
DATA = OPTS.get("data")
GENES = OPTS.get("genes", K.GENES_DEFAULT)
FOLDS = K.pick_folds(OPTS)
TMP = os.path.abspath(OPTS.get("tmp", os.path.join(L.DATA_DIR, "tmp")))
HOME = os.path.expanduser("~")
INPROC = ("mrmr", "sepsolve")
JOBS = {"scgenefit": ("scgenefit_job.py", ("centers",), 3600),
        "spapros": ("atlas_spapros_job.py", (), 3 * 3600)}
ATTEMPTS = 3


def attempts(rec):
    return [] if rec is None else rec.get("attempts", [rec["status"]])


def needs_run(rec, method):
    """not run yet; or a separate-process run that failed (not timed out) on fewer than ATTEMPTS attempts"""
    if rec is None:
        return True
    if method in INPROC:
        return False
    return rec["status"] != "ok" and not rec["status"].startswith("timeout") and len(attempts(rec)) < ATTEMPTS


def main():
    assert GENES in K.GENE_SETS, f"--genes= one of {K.GENE_SETS} (the registered test: {K.GENES_DEFAULT}, amendment A2)"
    os.makedirs(TMP, exist_ok=True)
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: skin_outside --genes={GENES}")
    a, _ = K.load(DATA, GENES, lambda s: None)
    for f, (itr, ite) in enumerate(K.folds(a)):
        if FOLDS is not None and f not in FOLDS:
            continue
        keyof = lambda m, n: f"skin|{f}|{n}|{m}"  # noqa: E731   (dataset|fold|size|method)
        methods = list(INPROC) + list(JOBS)
        if not any(needs_run(done.get(keyof(m, n)), m) for m in methods for n in L.SIZES):
            continue
        guard.check()
        t_fold = time.time()
        tr, _, types = K.fold_data(a, itr, ite)
        sub = L.subsample(tr)
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        genes = list(tr.var_names)
        say(f"skin|{f}: {len(genes)} genes, subsample {len(sub)} cells, {len(types)} types")
        for m in INPROC:
            for n in L.SIZES:
                key = keyof(m, n)
                if not needs_run(done.get(key), m):
                    continue
                guard.check()
                t0 = time.time()
                try:
                    p, info = R.RIVALS[m](X, y, n, genes)
                    sel, status = [genes[i] for i in p], "ok"
                except Exception:
                    sel, info = None, {}
                    status = "failed: " + traceback.format_exc().replace(HOME, "~")[-600:]
                done[key] = dict(sel=sel, info=info, status=status, sec=time.time() - t0, attempts=[status])
                L.save_json(done, OUT)
                short = "" if sel is None or len(sel) == n else f" (returned {len(sel)})"
                say(f"{key}: {status.splitlines()[0]}{short}; {time.time() - t0:.0f} s")
        s = tr[sub].copy()
        s.obs = s.obs[["celltype"]].copy()
        s.obs["celltype"] = s.obs.celltype.astype("category")
        s.var["highly_variable"] = True          # every candidate gene (SpaPROS's g_key)
        path = os.path.join(TMP, f"skin_{GENES}_{f}_subsample.h5ad")
        s.write_h5ad(path)
        for _ in range(ATTEMPTS):                # a failed run is tried again after the fold's other runs
            for m, n in [(m, n) for m in JOBS for n in L.SIZES if needs_run(done.get(keyof(m, n)), m)]:
                guard.check()
                key = keyof(m, n)
                prev = attempts(done.get(key))
                script, extra, limit = JOBS[m]
                outp = os.path.join(TMP, f"skin_{GENES}_{f}_{n}_{m}.json")
                if os.path.exists(outp):
                    os.remove(outp)
                t0 = time.time()
                try:
                    r = subprocess.run([sys.executable, "-I", "-X", "faulthandler",
                                        os.path.join(K.ATLAS_DIR, script), path, str(n), *extra, outp],
                                       timeout=limit, capture_output=True, text=True, errors="replace")
                    ok = r.returncode == 0 and os.path.exists(outp)
                    res = json.load(open(outp)) if ok else None
                    if res is not None and not isinstance(res, dict):
                        res = dict(sel=res)
                    if ok:
                        status = "ok"
                    else:
                        err = r.stderr.replace(HOME, "~")
                        with open(os.path.join(TMP, f"skin_{GENES}_{f}_{n}_{m}_attempt{len(prev) + 1}.stderr.txt"),
                                  "w", encoding="utf-8") as fh:
                            fh.write(err)
                        status = f"failed (exit {r.returncode}): {err.strip()[-400:]}"
                except subprocess.TimeoutExpired:
                    res, status = None, f"timeout ({limit // 3600} h)"
                done[key] = dict(sel=res["sel"] if res else None,
                                 info={k: v for k, v in (res or {}).items() if k != "sel"},
                                 status=status, sec=time.time() - t0, attempts=prev + [status])
                L.save_json(done, OUT)
                say(f"{key}: {status.splitlines()[0] if status else status}; {time.time() - t0:.0f} s"
                    + (f"; attempt {len(prev) + 1}" if prev else ""))
        say(f"skin|{f}: rivals done in {time.time() - t_fold:.0f} s")


if __name__ == "__main__":
    main()
