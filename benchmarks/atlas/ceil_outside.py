"""SpaPROS 0.1.6 and scGeneFit 1.0.2 panels for the brightness-ceiling test (PREREG_2026-12-05_brightness_ceiling.md).

Each method chooses from the arm's pool (atlas_lib.ceiling_pool) of the shared selection subsample, like every other
method. Each run is a child process with the registered limit; a run that fails or passes it is recorded as missing:
  - spapros: atlas_spapros_job.py, unchanged from 4 December (default ProbesetSelector, n_jobs=2); 3 hours;
  - scgenefit (centers) and scgenefit_pw (pairwise): scgenefit_job.py; 1 hour.
Kidney and mouse lung also get arm U (no ceiling) for the two scGeneFit methods only, recorded: their uncapped SpaPROS
panels are the 4 December ones.

  python -I ceil_outside.py fetal_gut [kidney mouse_lung]    (resumable; writes ceil_outside.json and ceil_outside.log)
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

OUT = os.path.join(HERE, "ceil_outside.json")
TMP = os.path.join(L.DATA_DIR, "tmp")
JOBS = {"spapros": ("atlas_spapros_job.py", (), 3 * 3600),
        "scgenefit": ("scgenefit_job.py", ("centers",), 3600),
        "scgenefit_pw": ("scgenefit_job.py", ("pairwise",), 3600)}


def plan(name):
    """(arm, methods) for an atlas"""
    out = [(arm, tuple(JOBS)) for arm in L.ARMS[name]]
    if "U" not in L.ARMS[name]:
        out.append(("U", ("scgenefit", "scgenefit_pw")))
    return out


def main():
    names = sys.argv[1:]
    assert names and all(n in L.ARMS for n in names), f"name atlases from {list(L.ARMS)}"
    os.makedirs(TMP, exist_ok=True)
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.join(HERE, "ceil_outside.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    for name in names:
        a, _ = L.load_atlas(name)
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            work = [(arm, m, n) for arm, ms in plan(name) for m in ms for n in L.SIZES
                    if f"{name}|{arm}|{f}|{n}|{m}" not in done]
            if not work:
                continue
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
            for arm, m, n in work:
                key = f"{name}|{arm}|{f}|{n}|{m}"
                script, extra, limit = JOBS[m]
                outp = os.path.join(TMP, f"ceil_{name}_{arm}_{f}_{n}_{m}.json")
                if os.path.exists(outp):
                    os.remove(outp)
                t0 = time.time()
                try:
                    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, script), paths[arm], str(n), *extra,
                                        outp], timeout=limit, capture_output=True, text=True)
                    ok = r.returncode == 0 and os.path.exists(outp)
                    res = json.load(open(outp)) if ok else None
                    if res is not None and not isinstance(res, dict):
                        res = dict(sel=res)
                    status = "ok" if ok else f"failed (exit {r.returncode}): {r.stderr.strip()[-400:]}"
                except subprocess.TimeoutExpired:
                    res, status = None, f"timeout ({limit // 3600} h)"
                done[key] = dict(sel=res["sel"] if res else None, info={k: v for k, v in (res or {}).items() if k != "sel"},
                                 status=status, sec=time.time() - t0)
                json.dump(done, open(OUT, "w"))
                say(f"{key}: {status.splitlines()[0] if status else status}; {time.time() - t0:.0f} s"
                    + (f"; LP {res['lp']}" if res and res.get("lp") else ""))


if __name__ == "__main__":
    main()
