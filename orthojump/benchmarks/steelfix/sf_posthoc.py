"""Post hoc, written after the verdicts (PREREG_2026-12-13_steel_followup.md, Outcome); decides nothing.

1. Does candidate A split Mice Protein's classes by mouse? For each fold, A's split is redone exactly as in the run (the
same selection data: every training row, since no class reaches the cap of 300; the same seed), and each split class's
parts are compared with its mice:
  mouse purity   the share of the class's rows that sit in their own mouse's most common part (1 = every mouse
                 falls wholly inside one part)
  chance         the same share with the part labels shuffled within the class (mean of 200 shuffles, seed 0)
2. Were Amendment 1's guards exercised? RT-IoT2022's selection data, redrawn exactly as in the run: the measurements
   constant there, and whether H53's own mRMR (run_hsi.mrmr) would have picked one in its first 8.

  python -I -B sf_posthoc.py [--data=DIR]        (writes sf_posthoc.log here)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sf_lib as S  # noqa: E402

S.AL.low_priority()
import numpy as np  # noqa: E402

OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
DATA = OPTS.get("data", S.DATA_DIR)


def purity(parts, mice):
    tot = 0
    for m in np.unique(mice):
        _, c = np.unique(parts[mice == m], return_counts=True)
        tot += c.max()
    return tot / len(parts)


def main():
    log = open(os.path.join(HERE, "sf_posthoc.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")

    say("Post hoc (after the verdicts; decides nothing): does A split Mice Protein's classes by mouse?")
    X, y, groups, meas, info = S.load_mice(DATA, lambda s: None)
    rng = np.random.default_rng(0)
    allp, allc = [], []
    for s, (tr, te) in enumerate(S.splits_groups(groups)):
        ytr = y[tr]
        keep = np.concatenate([np.where(ytr == c)[0] for c in np.unique(ytr)])
        assert all((ytr == c).sum() <= S.CAP for c in np.unique(ytr)), "a class reached the cap: sample() would draw"
        Xs, ys, gs = X[tr][keep], ytr[keep], groups[tr][keep]
        parts, parent, diag = S.split_classes(Xs, ys, s)
        for c in sorted(diag):
            if "split" not in diag[c]:
                continue
            ix = np.where(ys == c)[0]
            p, g = parts[ix], gs[ix]
            pur = purity(p, g)
            ch = np.mean([purity(rng.permutation(p), g) for _ in range(200)])
            allp.append(pur)
            allc.append(ch)
            say(f"  fold {s}, {c}: {len(np.unique(g))} mice, {len(ix)} rows -> {diag[c]['split']} parts "
                f"{diag[c]['parts']}; mouse purity {pur:.3f} (chance {ch:.3f})")
    say(f"mean over the {len(allp)} split classes: mouse purity {np.mean(allp):.3f}, chance {np.mean(allc):.3f}")
    import warnings
    import run_hsi
    from sklearn.feature_selection import mutual_info_classif
    say("\nWere Amendment 1's guards exercised? RT-IoT2022's selection data, redrawn as in the run")
    X, y, _, meas, _ = S.load_rtiot(DATA, lambda s: None)
    for s, (tr, te) in enumerate(S.splits_random(y)):
        Xs, ys = S.sample(X[tr], y[tr], S.CAP, np.random.default_rng(s))
        const = [i for i in range(Xs.shape[1]) if np.ptp(Xs[:, i]) == 0]
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            mi = mutual_info_classif(Xs, ys, random_state=0)
            old = [int(i) for i in run_hsi.mrmr(Xs, ys, 8, mi)]
        say(f"  split {s}: {len(const)} of {Xs.shape[1]} measurements constant ({[meas[i] for i in const]}); "
            f"H53's mRMR would pick {[meas[i] for i in old if i in const]} of them in its first 8")


if __name__ == "__main__":
    main()
