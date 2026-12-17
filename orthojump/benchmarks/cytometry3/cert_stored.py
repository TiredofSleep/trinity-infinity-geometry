"""Certificate ratios of the stored cytometry panels (Levine_32dim and Samusik_all), every method at every budget.
The author's request of 13 December 2026 (../cytometry2/PREREG_2026-12-12_cytometry_second.md, The author's decision).
Recorded; it decides nothing. Old data only: no panel is selected again.

For each fold the ProofPanel objective is rebuilt as the panel scripts built it (the same selection subsample, seed,
names and delta). As a check, the stored frozen value and LP bound must be reproduced first. Then every stored panel is
scored:
  ratio = the panel's objective value / the LP bound at its size.
The bound is on the best panel of that size, so the ratio is a proven floor on how close the panel comes to the best
possible coverage; it is the number the package's audit() reports for any panel. Alongside: each panel's stored LR
balanced accuracy; per budget the Spearman correlation across the methods between ratio and accuracy;
and, among the three best-certified arms, whether the higher ratio goes with the higher accuracy.

  python -I cert_stored.py        (writes cert_stored.json and cert_stored.log)
"""
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(BENCH, "cytometry2"), os.path.join(BENCH, "cytometry")]
sys.dont_write_bytecode = True
import c2_lib as K2  # noqa: E402  (the second test's library: Samusik loader, folds, merged LP)
import cyto_lib as C  # noqa: E402  (the Levine test's library, unchanged)

import numpy as np  # noqa: E402

from orthojump import ProofPanel  # noqa: E402

L = K2.AL
L.low_priority()
METHODS = ("frozen", "hybrid", "mrmr", "sepsolve", "phenotype_cover", "hopkins_cellcover", "scmer", "markers", "random")
TOP = ("frozen", "mrmr", "hybrid")


def spearman(a, b):
    ra, rb = (np.argsort(np.argsort(v)).astype(float) for v in (np.asarray(a), np.asarray(b)))
    return float(np.corrcoef(ra, rb)[0, 1])


def datasets():
    lev = dict(name="levine32", folder="cytometry", panels="cyto_panels", outside="cyto_outside", scores="cyto_scores",
               load=lambda say: C.load("levine32", say=say), folds=lambda d: C.folds("levine32", d),
               fold_data=C.fold_data, draw=C.draw, cap=C.CAP_SEL, seed=C.SEED)
    sam = dict(name="samusik_all", folder="cytometry2", panels="c2_panels", outside="c2_outside", scores="c2_scores",
               load=lambda say: K2.load(None, say), folds=K2.folds,
               fold_data=K2.fold_data, draw=K2.draw, cap=K2.CAP_SEL, seed=K2.SEED)
    return lev, sam


def main():
    log = open(os.path.join(HERE, "cert_stored.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: cert_stored")
    out = {}
    for ds in datasets():
        folder = os.path.join(BENCH, ds["folder"])
        P = json.load(open(os.path.join(folder, ds["panels"] + ".json")))
        O = json.load(open(os.path.join(folder, ds["outside"] + ".json")))
        S = json.load(open(os.path.join(folder, ds["scores"] + ".json")))
        d, _ = ds["load"](say)
        names = list(d["markers"])
        pos = {nm: i for i, nm in enumerate(names)}
        res = out.setdefault(ds["name"], {})
        for f, (itr, ite) in enumerate(ds["folds"](d)):
            key = f"{ds['name']}|{f}"
            t0 = time.time()
            tr, te, types = ds["fold_data"](d, itr, ite)
            assert types == P[key]["types"], f"{key}: kept populations differ from the panel run"
            sub = tr[ds["draw"](d["y"][tr], ds["cap"], ds["seed"])]
            assert len(sub) == P[key]["n_sub"], f"{key}: selection subsample differs from the panel run"
            pp = ProofPanel(np.ascontiguousarray(d["X"][sub]), d["y"][sub], names, delta=L.DELTA)
            fold = res.setdefault(key, {})
            for n in C.BUDGETS:
                st = P[key]["cert"][str(n)]
                bound = K2.default_lp_merged(pp, n, 3600)
                panels = dict(P[key]["panels"][str(n)])
                for m, by_n in O[key]["sel"].items():
                    panels[m] = by_n[str(n)]
                fv = pp._value([pos[g] for g in panels["frozen"]])
                assert abs(fv - st["value"]) <= 1e-6 * max(1.0, abs(st["value"])), (key, n, fv, st["value"])
                assert abs(bound - st["bound"]) <= 1e-6 * max(1.0, abs(st["bound"])), (key, n, bound, st["bound"])
                cell = {}
                for m in METHODS:
                    if m not in panels:
                        continue
                    group = panels[m] if m == "random" else [panels[m]]
                    rs = []
                    for q in group:
                        idx = [pos[g] for g in q]
                        assert len(idx) == n == len(set(idx)), (key, n, m, q)
                        rs.append(pp._value(idx) / bound)
                    acc = S[key]["acc"][m][str(n)]["lr"]
                    cell[m] = dict(ratio=float(np.mean(rs)), ratios=[float(r) for r in rs], lr=float(acc))
                fold[str(n)] = dict(bound=bound, methods=cell)
            say(f"  {key}: rebuilt ({len(sub)} selection cells, {pp.C.shape[1]} items); stored frozen value and bound "
                f"reproduced at every budget; {time.time() - t0:.0f} s")

    say("\nCertificate ratio (proven share of the best possible coverage at that size), mean over folds [per fold];"
        "\nLR balanced accuracy beside it (stored). random = mean over its 5 draws.")
    summary = {}
    for name, res in out.items():
        keys = sorted(res)
        say(f"\n{name}")
        say("method".ljust(19) + "".join(f"{n:>30}" for n in C.BUDGETS))
        summary[name] = {}
        for m in METHODS:
            if m not in res[keys[0]]["4"]["methods"]:
                continue
            cells, row = [], {}
            for n in C.BUDGETS:
                r = [res[k][str(n)]["methods"][m]["ratio"] for k in keys]
                a = [res[k][str(n)]["methods"][m]["lr"] for k in keys]
                row[n] = dict(ratio=float(np.mean(r)), per_fold=r, lr=float(np.mean(a)))
                cells.append(f"{100 * np.mean(r):5.1f}% [" + " ".join(f"{100 * x:.1f}" for x in r)
                             + f"] acc {np.mean(a):.3f}")
            summary[name][m] = row
            say(m.ljust(19) + "".join(f"{c:>30}" for c in cells))
        rhos = {}
        for n in C.BUDGETS:
            ms = [m for m in METHODS if m in summary[name]]
            rhos[n] = spearman([summary[name][m][n]["ratio"] for m in ms], [summary[name][m][n]["lr"] for m in ms])
        summary[name]["_spearman_ratio_vs_lr"] = rhos
        say("Spearman (ratio vs LR accuracy, across the methods): "
            + ", ".join(f"{n}: {v:+.2f}" for n, v in rhos.items()))

    say("\nAmong the three best-certified arms (frozen, mRMR, hybrid): does the higher ratio go with the higher "
        "accuracy?\n(fold means; every pair at every budget)")
    conc = {}
    for name in summary:
        for n in C.BUDGETS:
            for a, b in itertools.combinations(TOP, 2):
                ra, rb = summary[name][a][n]["ratio"], summary[name][b][n]["ratio"]
                la, lb = summary[name][a][n]["lr"], summary[name][b][n]["lr"]
                ok = bool((ra - rb) * (la - lb) > 0)
                conc.setdefault(name, []).append(dict(budget=n, pair=f"{a}-{b}", d_ratio=ra - rb, d_lr=la - lb,
                                                      agree=ok))
                say(f"  {name} {n:>2} {a} - {b}: ratio {100 * (ra - rb):+.1f} points, accuracy {la - lb:+.3f}: "
                    + ("agree" if ok else "DISAGREE"))
    every = [c for v in conc.values() for c in v]
    small = [c for c in every if c["budget"] <= 6]
    large = [c for c in every if c["budget"] > 6]
    say(f"  agree in {sum(c['agree'] for c in every)} of {len(every)} pairs: "
        f"{sum(c['agree'] for c in small)} of {len(small)} at 4 and 6 markers, "
        f"{sum(c['agree'] for c in large)} of {len(large)} at 8 and 12")
    L.save_json(dict(folds=out, summary=summary, top_concordance=conc), os.path.join(HERE, "cert_stored.json"))


if __name__ == "__main__":
    main()
