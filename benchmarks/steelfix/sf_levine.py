"""The steel follow-up's non-regression rerun on Levine_32dim (PREREG_2026-12-13_steel_followup.md): the first
cytometry test's protocol, through its own library (../cytometry/cyto_lib.py, unchanged): two folds by donor, its
selection draw (at most 500 cells per population, cyto_lib.SEED), its classifier draw (at most 2,000), 4, 6, 8 and 12
markers, LR decides. Arms: frozen, A and B (sf_lib.py); A's k-means seed is cyto_lib.SEED, the seed of the draw.

Frozen must reproduce the stored test: its panels equal cyto_panels.json's and its LR scores equal cyto_scores.json's
(within 1e-9); the run stops (exit 5) otherwise.

  python -I -B sf_levine.py [--data=DIR] [--dir=DIR]        (writes sf_levine.json and sf_levine.log)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sf_lib as S  # noqa: E402

CYTO = os.path.join(S.BENCH, "cytometry")
sys.path.insert(0, CYTO)
import cyto_lib as C  # noqa: E402

L = S.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
DATA = OPTS.get("data", C.DATA_DIR)
DIR = OPTS.get("dir", HERE)
NAME = "levine32"
ARMS = ("frozen", "A", "B")


def main():
    log = open(os.path.join(DIR, "sf_levine.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: sf_levine")
    P = json.load(open(os.path.join(CYTO, "cyto_panels.json"), encoding="utf-8"))
    Q = json.load(open(os.path.join(CYTO, "cyto_scores.json"), encoding="utf-8"))
    d, info = C.load(NAME, DATA, say)
    res = dict(rows=[], folds={})
    for f, (itr, ite) in enumerate(C.folds(NAME, d)):
        t0 = time.time()
        key = f"{NAME}|{f}"
        tr, te, types = C.fold_data(d, itr, ite)
        assert types == P[key]["types"], "kept populations differ from the stored test"
        sub = tr[C.draw(d["y"][tr], C.CAP_SEL, C.SEED)]
        X, y, names = np.ascontiguousarray(d["X"][sub]), d["y"][sub], d["markers"]
        pan, diag = S.arms_proofpanel(X, y, C.BUDGETS, seed=C.SEED, names=names)
        for n in C.BUDGETS:
            stored = P[key]["panels"][str(n)]["frozen"]
            if [names[i] for i in pan["frozen"][n]] != stored:
                say(f"STOP: fold {f}, {n} markers: frozen {[names[i] for i in pan['frozen'][n]]} != stored {stored}")
                sys.exit(5)
        ctr = tr[C.draw(d["y"][tr], C.CAP_CLF, C.SEED)]
        Xtr, ytr, Xte, yte = d["X"][ctr], d["y"][ctr], d["X"][te], d["y"][te]
        for n in C.BUDGETS:
            for m in ARMS:
                v = C.score(Xtr, ytr, Xte, yte, pan[m][n], "lr")
                res["rows"].append(dict(fold=f, k=n, method=m, clf="lr", bacc=v))
                if m == "frozen" and abs(v - Q[key]["acc"]["frozen"][str(n)]["lr"]) > 1e-9:
                    say(f"STOP: fold {f}, {n} markers: frozen LR {v} != stored {Q[key]['acc']['frozen'][str(n)]['lr']}")
                    sys.exit(5)
        lr = {(r["k"], r["method"]): r["bacc"] for r in res["rows"] if r["fold"] == f}
        for n in C.BUDGETS:
            say(f"  fold {f}, {n} markers, LR: " + ", ".join(f"{m} {lr[(n, m)]:.4f}" for m in ARMS))
        a = diag["A"]
        say(f"  fold {f}: frozen reproduces the stored panels and LR scores; A split "
            f"{[(c, a['tried'][c]['split'], a['tried'][c]['parts']) for c in a['split']]}"
            f"{' (A = frozen)' if a['same_as_frozen'] else ''}; B: size ratio {diag['B']['size_ratio']:.2f}, moved "
            f"{diag['B']['moved_share']:.3f}{' (B = frozen)' if diag['B']['same_as_frozen'] else ''}; "
            f"{time.time() - t0:.0f} s")
        res["folds"][str(f)] = dict(types=types, n_sel=int(len(sub)), n_clf=int(len(ctr)), n_test=int(len(te)),
                                    diag=diag, panels={str(n): {m: [names[i] for i in pan[m][n]] for m in ARMS}
                                                       for n in C.BUDGETS})
        L.save_json(S.jsonable(res), os.path.join(DIR, "sf_levine.json"))
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: done, peak {L.peak_memory_gb():.1f} GB")


if __name__ == "__main__":
    main()
