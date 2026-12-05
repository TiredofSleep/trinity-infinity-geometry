"""SpaPROS 0.1.6 panels for the held-out-donor atlas test, on the same selection subsample as every other method.

Each run is a child process (atlas_spapros_job.py) with the registered 3-hour limit; a run that fails or times out is
recorded as missing. The subsample is written to the data folder (outside OneDrive) for the child to read.

  python -I atlas_spapros.py      (resumable; writes atlas_spapros.json and atlas_spapros.log)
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

OUT = os.path.join(HERE, "atlas_spapros.json")
TMP = os.path.join(L.DATA_DIR, "tmp")
LIMIT = 3 * 3600


def main():
    os.makedirs(TMP, exist_ok=True)
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    log = open(os.path.join(HERE, "atlas_spapros.log"), "a")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    for name in L.ATLASES:
        a, _ = L.load_atlas(name)
        for f, (itr, ite) in enumerate(L.donor_folds(a)):
            todo = [n for n in L.SIZES if f"{name}|{f}|{n}" not in done]
            if not todo:
                continue
            tr, _, _ = L.fold_data(a, itr, ite)
            s = tr[L.subsample(tr)].copy()
            s.obs = s.obs[["celltype"]].copy()
            s.obs["celltype"] = s.obs.celltype.astype("category")
            path = os.path.join(TMP, f"{name}_{f}_subsample.h5ad")
            s.write_h5ad(path)
            for n in todo:
                key = f"{name}|{f}|{n}"
                outp = os.path.join(TMP, f"{name}_{f}_{n}_spapros.json")
                t0 = time.time()
                try:
                    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "atlas_spapros_job.py"), path, str(n),
                                        outp], timeout=LIMIT, capture_output=True, text=True)
                    ok = r.returncode == 0 and os.path.exists(outp)
                    sel = json.load(open(outp)) if ok else None
                    status = "ok" if ok else f"failed (exit {r.returncode}): {r.stderr.strip()[-400:]}"
                except subprocess.TimeoutExpired:
                    sel, status = None, "timeout (3 h)"
                done[key] = dict(sel=sel, status=status, sec=time.time() - t0)
                json.dump(done, open(OUT, "w"))
                say(f"{key}: {status.splitlines()[0] if status else status}; {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
