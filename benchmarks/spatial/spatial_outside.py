"""SpaPROS 0.1.6 and scGeneFit 1.0.2 panels for the spatial test (PREREG_2026-12-08_spatial_heldout.md).

Each method chooses from every panel gene of the shared selection subsample, like every other method. The job scripts
are ../atlas/atlas_spapros_job.py and ../atlas/scgenefit_job.py, unchanged, with the ceiling test's rules
(../atlas/ceil_outside.py):
  - spapros: default ProbesetSelector, n_jobs=2; 3 hours;
  - scgenefit ('centers', labels as integer codes in sorted name order) and scgenefit_pw ('pairwise'): 1 hour;
  - a run that fails (a crash or an error) is run again, up to 3 attempts in all, and is missing only if all 3 fail;
    a run that passes its time limit is not run again;
  - every attempt's status is kept, a failed attempt's error output is saved in the temporary folder with the home
    folder shortened to ~, and files are written atomically.

  python -I spatial_outside.py zhuang [moffitt]          (resumable; writes spatial_outside.json and spatial_outside.log)
  python -I spatial_outside.py --hours=10 zhuang          (stops cleanly before a new run once 10 hours have passed)
  python -I spatial_outside.py --folds=0 --out=spatial_outside_f0.json zhuang  (one fold; each process its own file)
  python -I spatial_outside.py --data=DIR --tmp=DIR --out=X.json zhuang     (the smoke test)
Stops (exit 3) before a new run if Windows has logged a corrected hardware error since the run began (atlas_lib.Guard).
"""
import json
import os
import subprocess
import sys
import time
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spatial_lib as S  # noqa: E402

L = S.AL
L.low_priority()

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "spatial_outside.json")))
DATA = OPTS.get("data")
FOLDS = S.pick_folds(OPTS)
TMP = os.path.abspath(OPTS.get("tmp", os.path.join(L.DATA_DIR, "tmp")))
HOME = os.path.expanduser("~")
JOBS = {"spapros": ("atlas_spapros_job.py", (), 3 * 3600),
        "scgenefit": ("scgenefit_job.py", ("centers",), 3600),
        "scgenefit_pw": ("scgenefit_job.py", ("pairwise",), 3600)}
ATTEMPTS = 3


def attempts(rec):
    return [] if rec is None else rec.get("attempts", [rec["status"]])


def needs_run(rec):
    """not run yet, or failed (not timed out) on fewer than ATTEMPTS attempts"""
    if rec is None:
        return True
    return rec["status"] != "ok" and not rec["status"].startswith("timeout") and len(attempts(rec)) < ATTEMPTS


def main():
    names = sys.argv[1:]
    assert names and all(n in S.DATASETS for n in names), f"name datasets from {list(S.DATASETS)}"
    os.makedirs(TMP, exist_ok=True)
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    for name in names:
        a, _ = S.load(name, DATA, lambda s: None)
        for f, (itr, ite) in enumerate(S.folds(name, a)):
            if FOLDS is not None and f not in FOLDS:
                continue
            keyof = lambda w: f"{name}|{f}|{w[1]}|{w[0]}"  # noqa: E731   (dataset|fold|size|method)
            work = [(m, n) for m in JOBS for n in L.SIZES]
            work = [w for w in work if needs_run(done.get(keyof(w)))]
            if not work:
                continue
            guard.check()
            t_fold = time.time()
            tr, _, _ = S.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            s = tr[sub].copy()
            s.obs = s.obs[["celltype"]].copy()
            s.obs["celltype"] = s.obs.celltype.astype("category")
            # SpaPROS chooses among var["highly_variable"] (its g_key). In the atlas tests every candidate gene carried
            # True there (the subsample was cut to the HVGs); here every panel gene is a candidate, so all carry True.
            s.var["highly_variable"] = True
            path = os.path.join(TMP, f"spatial_{name}_{f}_subsample.h5ad")
            s.write_h5ad(path)
            say(f"{name}|{f}: {s.n_vars} genes, subsample {s.n_obs} cells")
            for _ in range(ATTEMPTS):                # a failed run is tried again after the fold's other runs
                for m, n in [w for w in work if needs_run(done.get(keyof(w)))]:
                    guard.check()
                    key = keyof((m, n))
                    prev = attempts(done.get(key))
                    script, extra, limit = JOBS[m]
                    outp = os.path.join(TMP, f"spatial_{name}_{f}_{n}_{m}.json")
                    if os.path.exists(outp):
                        os.remove(outp)
                    t0 = time.time()
                    try:
                        r = subprocess.run([sys.executable, "-I", "-X", "faulthandler",
                                            os.path.join(S.ATLAS_DIR, script), path, str(n), *extra, outp],
                                           timeout=limit, capture_output=True, text=True, errors="replace")
                        ok = r.returncode == 0 and os.path.exists(outp)
                        res = json.load(open(outp)) if ok else None
                        if res is not None and not isinstance(res, dict):
                            res = dict(sel=res)
                        if ok:
                            status = "ok"
                        else:
                            err = r.stderr.replace(HOME, "~")
                            with open(os.path.join(TMP, f"spatial_{name}_{f}_{n}_{m}_attempt{len(prev) + 1}.stderr.txt"),
                                      "w", encoding="utf-8") as fh:
                                fh.write(err)
                            status = f"failed (exit {r.returncode}): {err.strip()[-400:]}"
                    except subprocess.TimeoutExpired:
                        res, status = None, f"timeout ({limit // 3600} h)"
                    done[key] = dict(sel=res["sel"] if res else None,
                                     info={k: v for k, v in (res or {}).items() if k != "sel"},
                                     status=status, sec=time.time() - t0, t_fold=t_fold, t_end=time.time(),
                                     attempts=prev + [status])
                    L.save_json(done, OUT)
                    say(f"{key}: {status.splitlines()[0] if status else status}; {time.time() - t0:.0f} s"
                        + (f"; attempt {len(prev) + 1}" if prev else "")
                        + (f"; LP {res['lp']}" if res and res.get("lp") else ""))


if __name__ == "__main__":
    main()
