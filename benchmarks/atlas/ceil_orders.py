"""The recorded label-order check of scGeneFit 'centers' for the brightness-ceiling test
(PREREG_2026-12-05_brightness_ceiling.md, "scGeneFit's label order", added 6 December before any accuracy was read).

Wherever the registered run makes a scGeneFit panel (every arm, plus U on kidney and mouse lung, as ceil_outside.plan),
one child process per fold, arm and size (scgenefit_orders_job.py) makes the 'centers' panel under the registered label
order (order 0) and under five seeded orders (1-5). The subsample and the arm's pool are made exactly as ceil_outside.py
makes them, and order 0 must reproduce the registered panel (integrity_check.py compares them).

Recorded, not a prediction: ceil_score.py scores the five seeded orders as one method, scgenefit_orders (the mean of
the five, as for random), and each order alone (scgenefit_o1 .. scgenefit_o5). P3 and S3 stay as registered.

The rules of ceil_outside.py apply: a 1-hour limit per run; a run that fails is tried again, up to 3 attempts in all;
a run that passes its limit is not; t_fold and t_end are recorded; files are written atomically; --hours budget and the
hardware-error stop (exit 3). It runs after the registered runs, so that at most two processes of this test run at once.
Its subsample files have their own names, so it never touches a file of ceil_outside.py.

  python -I ceil_orders.py fetal_gut [kidney mouse_lung]     (resumable; writes ceil_orders.json and ceil_orders.log)
  python -I ceil_orders.py --out=OTHER.json --hours=H ...    (as ceil_outside.py)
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
OUT = os.path.abspath(OPTS.get("out", os.path.join(HERE, "ceil_orders.json")))
TMP = os.path.join(L.DATA_DIR, "tmp")
HOME = os.path.expanduser("~")
JOB, LIMIT, ATTEMPTS, METHOD = "scgenefit_orders_job.py", 3600, 3, "scgenefit_orders"


def arms_of(name):
    """the arms where the registered run makes scGeneFit panels (ceil_outside.plan; ceil_score.py's arms)"""
    return list(L.ARMS[name]) + ([] if "U" in L.ARMS[name] else ["U"])


def attempts(rec):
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
            keyof = lambda arm, n: f"{name}|{arm}|{f}|{n}|{METHOD}"  # noqa: E731
            work = [(arm, n) for arm in arms_of(name) for n in L.SIZES if needs_run(done.get(keyof(arm, n)))]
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
                paths[arm] = os.path.join(TMP, f"ceil_orders_{name}_{arm}_{f}_subsample.h5ad")
                s.write_h5ad(paths[arm])
                say(f"{name}|{arm}|{f}: pool {s.n_vars} genes, subsample {s.n_obs} cells")
            for _ in range(ATTEMPTS):                # a failed run is tried again after the fold's other runs
                for arm, n in [w for w in work if needs_run(done.get(keyof(*w)))]:
                    guard.check()
                    key = keyof(arm, n)
                    prev = attempts(done.get(key))
                    outp = os.path.join(TMP, f"ceil_orders_{name}_{arm}_{f}_{n}.json")
                    if os.path.exists(outp):
                        os.remove(outp)
                    t0 = time.time()
                    try:
                        r = subprocess.run([sys.executable, "-I", "-X", "faulthandler", os.path.join(HERE, JOB),
                                            paths[arm], str(n), outp],
                                           timeout=LIMIT, capture_output=True, text=True, errors="replace")
                        ok = r.returncode == 0 and os.path.exists(outp)
                        res = json.load(open(outp)) if ok else None
                        if ok:
                            status = "ok"
                        else:
                            err = r.stderr.replace(HOME, "~")
                            with open(os.path.join(TMP, f"ceil_orders_{name}_{arm}_{f}_{n}_attempt{len(prev) + 1}"
                                                        ".stderr.txt"), "w", encoding="utf-8") as fh:
                                fh.write(err)
                            status = f"failed (exit {r.returncode}): {err.strip()[-400:]}"
                    except subprocess.TimeoutExpired:
                        res, status = None, f"timeout ({LIMIT // 3600} h)"
                    done[key] = dict(sel=res["sels"][1:] if res else None,       # orders 1-5: the recorded method
                                     sel0=res["sels"][0] if res else None,       # order 0: must equal the registered
                                     orders=res["orders"] if res else None,
                                     info={k: v for k, v in (res or {}).items() if k not in ("sels", "orders")},
                                     status=status, sec=time.time() - t0, t_fold=t_fold, t_end=time.time(),
                                     attempts=prev + [status])
                    L.save_json(done, OUT)
                    say(f"{key}: {status.splitlines()[0]}; {time.time() - t0:.0f} s"
                        + (f"; attempt {len(prev) + 1}" if prev else ""))


if __name__ == "__main__":
    main()
