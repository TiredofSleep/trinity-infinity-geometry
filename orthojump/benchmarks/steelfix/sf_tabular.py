"""The steel follow-up's tabular runs (PREREG_2026-12-13_steel_followup.md; arms and helpers in sf_lib.py).

  steel   development (reported only): H53's protocol: 5 seeded stratified 50/50 splits, at most 300 plates per class
          for selection and training, the other half tested whole, budgets 3, 4, 6 and 8; every H53 arm (ANOVA F,
          mutual information, mRMR, SFS-LDA, random, frozen) plus A, B and the size switch
  mice    fresh: 3 folds by mouse (mice sorted by id, dealt in turn); budgets 4, 6 and 8; every arm
  rtiot   fresh: 5 seeded stratified 50/50 splits as on steel; budgets 4, 6 and 8; every arm
  tep     non-regression: H51's protocol: 19 classes, seeds 0-2, 300 training and 500 test samples per class drawn
          with one seeded generator, budgets 4, 6, 8 and 12; frozen, A and B
RF (200 trees) decides; the SVM (RBF, C = 100, standardized) is recorded. Balanced accuracy. The random arm is the
mean of 10 draws per classifier and budget, from the split's generator after the selection draw, as in H53.

  python -I -B sf_tabular.py <steel|mice|rtiot|tep> [--data=DIR] [--dir=DIR]
      (resumable by split; writes sf_<name>.json and sf_<name>.log in --dir, default here)
  python -I -B sf_tabular.py <steel|mice|rtiot> --check=1     (the read check only, logged; exit 4 if it fails)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sf_lib as S  # noqa: E402

L = S.AL
L.low_priority()
import numpy as np  # noqa: E402

OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DATA = OPTS.get("data", S.DATA_DIR)
DIR = OPTS.get("dir", HERE)
CLFS = ("rf", "svm")


def one_split(s, Xs, ys, Xt, yt, rng, budgets, arms, say):
    t0 = time.time()
    G = Xs.shape[1]
    orders = S.rival_orders(Xs, ys, max(budgets), arms)
    pp, diag = S.arms_proofpanel(Xs, ys, budgets, seed=s, switch="switch" in arms)
    t_sel = time.time() - t0
    rows, panels = [], {}
    for n in budgets:
        p = {m: o[:n] for m, o in orders.items()}
        p.update({m: pp[m][n] for m in ("frozen", "A", "B", "switch") if m in pp and m in arms})
        for m in sorted(p):
            for clf in CLFS:
                rows.append(dict(split=s, k=n, method=m, clf=clf, bacc=S.score(Xs, ys, Xt, yt, p[m], clf)))
        if "random" in arms:
            for clf in CLFS:
                v = [S.score(Xs, ys, Xt, yt, list(rng.choice(G, n, replace=False)), clf) for _ in range(S.N_RANDOM)]
                rows.append(dict(split=s, k=n, method="random", clf=clf, bacc=float(np.mean(v))))
        panels[n] = p
    rf = {(r["k"], r["method"]): r["bacc"] for r in rows if r["clf"] == "rf"}
    for n in budgets:
        say(f"  split {s}, {n}: RF " + ", ".join(f"{m} {rf[(n, m)]:.3f}" for m in arms if (n, m) in rf))
    a = diag["A"]
    say(f"  split {s}: A split {[(c, a['tried'][c]['split'], a['tried'][c]['parts']) for c in a['split']]}"
        f"{' (A = frozen)' if a['same_as_frozen'] else ''}; B: size ratio {diag['B']['size_ratio']:.2f}, moved "
        f"{diag['B']['moved_share']:.3f}{' (B = frozen)' if diag['B']['same_as_frozen'] else ''}; "
        f"selection {t_sel:.0f} s, all {time.time() - t0:.0f} s")
    return rows, dict(n_sel=int(len(ys)), n_test=int(len(yt)),
                      sel_classes={str(c): int((ys == c).sum()) for c in sorted(set(ys))},
                      diag=diag, panels=panels, sec=time.time() - t0)


def main():
    name = ARGS[0]
    assert name in ("steel", "mice", "rtiot", "tep"), name
    out_json = os.path.join(DIR, f"sf_{name}.json")
    done = json.load(open(out_json, encoding="utf-8")) if os.path.exists(out_json) else {}
    log = open(os.path.join(DIR, f"sf_{name}.log"), "a", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: sf_tabular {name}" + (" (resuming)" if done else ""))
    res = dict(name=name, rows=done.get("rows", []), splits=done.get("splits", {}))
    if name == "tep":
        X0, y0, Xt0, yt0 = S.load_tep(DATA, say)
        budgets, arms = (4, 6, 8, 12), ("frozen", "A", "B")

        def jobs():
            for seed in range(3):
                rng = np.random.default_rng(seed)
                Xs, ys = S.sample(X0, y0, S.CAP, rng)
                Xt, yt = S.sample(Xt0, yt0, 500, rng)
                yield seed, Xs, ys, Xt, yt, rng
    else:
        X, y, groups, names, info = dict(steel=S.load_steel, mice=S.load_mice, rtiot=S.load_rtiot)[name](DATA, say)
        res["read"] = info
        if OPTS.get("check"):
            say(f"read check only: {'passes' if info['passes'] else 'FAILS'}")
            sys.exit(0 if info["passes"] else 4)
        if not info["passes"]:
            say("read check FAILED: this dataset stops here (the registration: the next in the pick order replaces "
                "it; none is left, so the author decides)")
            L.save_json(S.jsonable(res), out_json)
            sys.exit(4)
        arms = S.ALL_ARMS
        if name == "steel":
            budgets, splits = (3, 4, 6, 8), S.splits_random(y)
        elif name == "rtiot":
            budgets, splits = S.budgets_for(X.shape[1]), S.splits_random(y)
        else:
            budgets, splits = S.budgets_for(X.shape[1]), S.splits_groups(groups)
            for f, (tr, te) in enumerate(splits):
                say(f"  fold {f}: {len(set(groups[tr]))} training mice ({len(tr)} rows), {len(set(groups[te]))} test "
                    f"mice ({len(te)} rows); test classes {sorted(set(y[te]))}")

        def jobs():
            for s, (tr, te) in enumerate(splits):
                rng = np.random.default_rng(s)
                Xs, ys = S.sample(X[tr], y[tr], S.CAP, rng)
                yield s, Xs, ys, X[te], y[te], rng
    res.update(budgets=list(budgets), arms=list(arms))
    say(f"budgets {budgets}; arms {arms}")
    guard = L.Guard(OPTS.get("hours"), say)
    for s, Xs, ys, Xt, yt, rng in jobs():
        if str(s) in res["splits"]:
            continue
        guard.check()
        rows, entry = one_split(s, Xs, ys, Xt, yt, rng, budgets, arms, say)
        res["rows"] += rows
        res["splits"][str(s)] = entry
        L.save_json(S.jsonable(res), out_json)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: done, peak {L.peak_memory_gb():.1f} GB")


if __name__ == "__main__":
    main()
