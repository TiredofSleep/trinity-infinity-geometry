"""The steel follow-up's development runs on carotid plaque (Xenium) and human skin (MERFISH)
(PREREG_2026-12-13_steel_followup.md; reported only). Each uses its own test's protocol through that test's library,
unchanged:
  plaque  ../spatial_human/human_lib.py (PREREG_2026-12-11_human_spatial.md)
  skin    ../firstcuts/skin_lib.py (PREREG_2026-12-12_first_cuts_first.md; the genes on both panels, amendment A2)
Three held-out-donor folds, the shared selection subsample (at most 500 cells per type, atlas_lib.subsample), 8, 16 and
32 genes, classifiers trained on at most 2,000 cells per type (the test's clf_draw) and tested on every held-out cell;
LR decides there, and only LR is run here. Arms: frozen, A and B (sf_lib.py); A's k-means seed is atlas_lib.SEED, the
seed of the selection subsample.

Frozen must reproduce the stored test: its panels equal the stored panels and its LR scores the stored scores (within
1e-9); the run stops (exit 5) otherwise.

  python -I -B sf_spatial.py <plaque|skin> [--folds=0,1] [--dir=DIR]     (writes sf_<name>.json and sf_<name>.log)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sf_lib as S  # noqa: E402

L = S.AL
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
NAME = ARGS[0]
assert NAME in ("plaque", "skin"), NAME
if NAME == "plaque":
    SRC = os.path.join(S.BENCH, "spatial_human")
    sys.path.insert(0, SRC)
    import human_lib as T  # noqa: E402
else:
    SRC = os.path.join(S.BENCH, "firstcuts")
    sys.path.insert(0, SRC)
    import skin_lib as T  # noqa: E402
L.low_priority()
import numpy as np  # noqa: E402

DIR = OPTS.get("dir", HERE)
FOLDS = None if "folds" not in OPTS else {int(x) for x in OPTS["folds"].split(",")}
ARMS = ("frozen", "A", "B")


def stored():
    if NAME == "plaque":
        P = json.load(open(os.path.join(SRC, "human_panels.json"), encoding="utf-8"))
        rows = json.load(open(os.path.join(SRC, "human_scores_plaque.json"), encoding="utf-8"))["rows"]
    else:
        P = json.load(open(os.path.join(SRC, "skin_panels.json"), encoding="utf-8"))
        rows = [r for f in range(3) for r in
                json.load(open(os.path.join(SRC, f"skin_scores_f{f}.json"), encoding="utf-8"))["rows"]]
    lr = {(r["fold"], r["size"]): r["bacc"] for r in rows if r["method"] == "frozen" and r["clf"] == "lr"}
    return P, lr


def main():
    tag = "" if FOLDS is None else "_f" + "".join(map(str, sorted(FOLDS)))
    out_json = os.path.join(DIR, f"sf_{NAME}{tag}.json")
    log = open(os.path.join(DIR, f"sf_{NAME}{tag}.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: sf_spatial {NAME}")
    P, LR = stored()
    if NAME == "plaque":
        a, _ = T.load("plaque", None, say)
        folds = T.folds("plaque", a)
    else:
        a, _ = T.load(None, say=say)
        folds = T.folds(a)
    guard = L.Guard(OPTS.get("hours"), say)
    res = dict(rows=[], folds={})
    for f, (itr, ite) in enumerate(folds):
        if FOLDS is not None and f not in FOLDS:
            continue
        guard.check()
        t0 = time.time()
        key = f"{NAME}|{f}"
        tr, te, types = T.fold_data(a, itr, ite)
        assert types == P[key]["types"], "kept types differ from the stored test"
        sub = L.subsample(tr)
        X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
        y = tr.obs.celltype.astype(str).values[sub]
        genes = list(tr.var_names)
        pan, diag = S.arms_proofpanel(X, y, L.SIZES, seed=L.SEED, names=genes)
        t_sel = time.time() - t0
        for n in L.SIZES:
            mine, theirs = [genes[i] for i in pan["frozen"][n]], P[key]["panels"][str(n)]["frozen"]
            if mine != theirs:
                say(f"STOP: fold {f}, {n} genes: frozen {mine} != stored {theirs}")
                sys.exit(5)
        trc = tr[T.clf_draw(tr)].copy()
        for n in L.SIZES:
            for m in ARMS:
                v = L.score(trc, te, [genes[i] for i in pan[m][n]], "lr")
                res["rows"].append(dict(fold=f, k=n, method=m, clf="lr", bacc=v))
                if m == "frozen" and abs(v - LR[(f, n)]) > 1e-9:
                    say(f"STOP: fold {f}, {n} genes: frozen LR {v} != stored {LR[(f, n)]}")
                    sys.exit(5)
        lr = {(r["k"], r["method"]): r["bacc"] for r in res["rows"] if r["fold"] == f}
        for n in L.SIZES:
            say(f"  fold {f}, {n} genes, LR: " + ", ".join(f"{m} {lr[(n, m)]:.4f}" for m in ARMS))
        ad = diag["A"]
        say(f"  fold {f}: frozen reproduces the stored panels and LR scores; A split {len(ad['split'])} of "
            f"{len(types)} types {[(c, ad['tried'][c]['split']) for c in ad['split']]}"
            f"{' (A = frozen)' if ad['same_as_frozen'] else ''}; B: size ratio {diag['B']['size_ratio']:.2f}, moved "
            f"{diag['B']['moved_share']:.3f}{' (B = frozen)' if diag['B']['same_as_frozen'] else ''}; selection "
            f"{t_sel:.0f} s, all {time.time() - t0:.0f} s, peak {L.peak_memory_gb():.1f} GB")
        res["folds"][str(f)] = dict(types=types, n_sel=int(len(sub)), n_clf=int(trc.n_obs), n_test=int(te.n_obs),
                                    diag=diag, panels={str(n): {m: [genes[i] for i in pan[m][n]] for m in ARMS}
                                                       for n in L.SIZES})
        L.save_json(S.jsonable(res), out_json)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: done, peak {L.peak_memory_gb():.1f} GB")


if __name__ == "__main__":
    main()
