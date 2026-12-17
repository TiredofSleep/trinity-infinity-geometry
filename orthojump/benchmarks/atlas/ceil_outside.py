"""SpaPROS 0.1.6 and scGeneFit 1.0.2 panels for the brightness-ceiling test (PREREG_2026-12-05_brightness_ceiling.md).

Each method chooses from the arm's pool (atlas_lib.ceiling_pool) of the shared selection subsample, like every other
method. Each run is a child process with the registered limit; a run that fails or passes it is recorded as missing:
  - spapros: atlas_spapros_job.py, unchanged from 4 December (default ProbesetSelector, n_jobs=2); 3 hours;
  - scgenefit (centers) and scgenefit_pw (pairwise): scgenefit_job.py; 1 hour.
Kidney and mouse lung also get arm U (no ceiling) for the two scGeneFit methods only, recorded: their uncapped SpaPROS
panels are the 4 December ones.

Amended 5 December, after the CPU faults and before any accuracy was read (hardware_faults_2026-12-05.log; the PREREG's
"During the run"):
  - A run that fails (a crash or an error) is run again, up to 3 attempts in all. It is missing only if all 3 fail.
  - A run that passes its time limit is not run again.
  - Each record keeps every attempt's status, plus t_fold and t_end: the window in which its fold's data and its panel
    were made.
  - A failed attempt's full error output is kept in the data folder. The job runs with -X faulthandler, so a crash
    prints where it happened.
  - Files are written atomically, and the home folder is shortened to ~ in recorded errors.

  python -I ceil_outside.py fetal_gut [kidney mouse_lung]    (resumable; writes ceil_outside.json and ceil_outside.log)
  python -I ceil_outside.py --out=OTHER.json fetal_gut       (runs only the keys missing from OTHER.json: a recompute
                                                              check, compared by integrity_check.py)
  python -I ceil_outside.py --hours=10 fetal_gut ...          (stops cleanly before a new run once 10 hours have passed)
Since 6 December the run also stops (exit 3) before a new run if Windows has logged a corrected hardware error since it
began (atlas_lib.Guard).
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
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

OPTS = L.pop_options()
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "ceil_outside.json")))
TMP = os.path.join(L.DATA_DIR, "tmp")
HOME = os.path.expanduser("~")
JOBS = {"spapros": ("atlas_spapros_job.py", (), 3 * 3600),
        "scgenefit": ("scgenefit_job.py", ("centers",), 3600),
        "scgenefit_pw": ("scgenefit_job.py", ("pairwise",), 3600)}
ATTEMPTS = 3


def plan(name):
    """(arm, methods) for an atlas"""
    out = [(arm, tuple(JOBS)) for arm in L.ARMS[name]]
    if "U" not in L.ARMS[name]:
        out.append(("U", ("scgenefit", "scgenefit_pw")))
    return out


def attempts(rec):
    """the statuses of a run's attempts so far (a record made before 5 December holds one)"""
    return [] if rec is None else rec.get("attempts", [rec["status"]])


def needs_run(rec):
    """not run yet, or failed (not timed out) on fewer than ATTEMPTS attempts"""
    if rec is None:
        return True
    return rec["status"] != "ok" and not rec["status"].startswith("timeout") and len(attempts(rec)) < ATTEMPTS


def main():
    names = sys.argv[1:]
    assert names and all(n in L.ARMS for n in names), f"name atlases from {list(L.ARMS)}"
    os.makedirs(TMP, exist_ok=True)
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.splitext(OUT)[0] + ".log", "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    guard = L.Guard(OPTS.get("hours"), say)
    for name in names:
        a, _ = L.load_atlas(name)
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            keyof = lambda w: f"{name}|{w[0]}|{f}|{w[2]}|{w[1]}"  # noqa: E731
            work = [(arm, m, n) for arm, ms in plan(name) for m in ms for n in L.SIZES]
            work = [w for w in work if needs_run(done.get(keyof(w)))]
            if not work:
                continue
            guard.check()
            t_fold = time.time()                     # the fold's data are made from here: the window for the CPU log
            tr, _, _ = L.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            X_all = L.dense(tr.X[sub]).astype(np.float32)
            paths = {}
            for arm in sorted({w[0] for w in work}):
                keep, _ = L.ceiling_pool(X_all, L.CEILINGS[arm])
                s = tr[sub][:, list(tr.var_names[keep])].copy()
                s.obs = s.obs[["celltype"]].copy()
                s.obs["celltype"] = s.obs.celltype.astype("category")
                paths[arm] = os.path.join(TMP, f"ceil_{name}_{arm}_{f}_subsample.h5ad")
                s.write_h5ad(paths[arm])
                say(f"{name}|{arm}|{f}: pool {s.n_vars} genes, subsample {s.n_obs} cells")
            for _ in range(ATTEMPTS):                # a failed run is tried again after the fold's other runs
                todo = [w for w in work if needs_run(done.get(keyof(w)))]
                for arm, m, n in todo:
                    guard.check()
                    key = keyof((arm, m, n))
                    prev = attempts(done.get(key))
                    script, extra, limit = JOBS[m]
                    outp = os.path.join(TMP, f"ceil_{name}_{arm}_{f}_{n}_{m}.json")
                    if os.path.exists(outp):
                        os.remove(outp)
                    t0 = time.time()
                    try:
                        r = subprocess.run([sys.executable, "-I", "-X", "faulthandler", os.path.join(HERE, script),
                                            paths[arm], str(n), *extra, outp],
                                           timeout=limit, capture_output=True, text=True, errors="replace")
                        ok = r.returncode == 0 and os.path.exists(outp)
                        res = json.load(open(outp)) if ok else None
                        if res is not None and not isinstance(res, dict):
                            res = dict(sel=res)
                        if ok:
                            status = "ok"
                        else:
                            err = r.stderr.replace(HOME, "~")
                            with open(os.path.join(TMP, f"ceil_{name}_{arm}_{f}_{n}_{m}_attempt{len(prev) + 1}.stderr.txt"),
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
