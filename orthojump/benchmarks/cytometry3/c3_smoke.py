"""Smoke test of the third cytometry test's scripts (no cell file), in two parts:
  1. checks of the new pieces:
     - the A1 label rule (als_labels) on the real label tree of experiment 3's workspace (gates only): 30 populations,
       and a toy event per case: precedence MAIT > gd T > Tregs, doublets dropped, two leaves dropped, no leaf dropped;
     - A3 on the same tree: 22 populations kept; the checked gates are exactly those on a kept or doublet leaf's path;
       a toy event per case of the exclusion (a cell labelled with a dropped population gets no label, never another);
     - A1's fold deal (c3_lib.deal) on the 24 files read from the workspaces reproduces the lists fixed in A1;
     - the merged LP equals ProofPanel._lp on toys; the switch takes mRMR at <= 6 markers and frozen above;
  2. the whole chain on synthetic data shaped like the labelled ALS set: the 24 real files (experiment, donor,
     diagnosis), A3's 22 populations with on/off patterns over the 21 antibodies, raw values on the flow scale
     (arcsinh(x / 150) recovers the pattern), small donor shifts and uneven population sizes. Writes
     DIR/als_labelled.npz, then runs c3_panels, c3_score and c3_summary on it.

  python -I -B c3_smoke.py DIR WORKSPACE_DIR
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import als_labels as A  # noqa: E402
import c3_lib as K  # noqa: E402
import workspaces as W  # noqa: E402

import numpy as np  # noqa: E402

from orthojump import ProofPanel  # noqa: E402

WANT = ["Ab Secreting", "CD4, CD8 T", "CD4+,CCR6+ / CCR4+,CXCR3+", "CD4+,CCR6+ / CCR4-, CXCR3-", "CD4+,CCR6+ / Th1*",
        "CD4+,CCR6+ / Th17", "CD4+,CCR6- / CCR4+,CXCR3+", "CD4+,CCR6- / CCR4-, CXCR3-", "CD4+,CCR6- / Th1",
        "CD4+,CCR6- / Th2", "CD4-,CD8- T", "CD8 TEMRA", "CD8 Tcm", "CD8 Tem", "CD8 Tn", "Classical Monocyte",
        "Interm. Monocyte", "MAIT", "Monocyte Negative", "NK CD56 hi", "NK CD56 int", "NKT CD3 high",
        "NKT CD3 intermediate", "Non-classical Monocyte", "Other B", "TEMRA", "Tcm", "Tn", "Tregs", "gd T"]


def file_table(wdir):
    """(experiment, donor, dx) of the 24 files of experiments 3-5, from the workspaces' sample names."""
    out = []
    for e in (3, 4, 5):
        for name, _, _ in W.samples(os.path.join(wdir, f"n{e}_Spectral.wsp")):
            _, donor, dx = name[:-4].split()
            out.append((e, donor, dx))
    return out


def check_rule(wdir):
    t = W.samples(os.path.join(wdir, "n3_Spectral.wsp"))[0][1]
    tree, leaves = A.label_tree(list(t))
    assert len(tree) == 61 and len(leaves) == 39, (len(tree), len(leaves))
    assert A.populations(leaves) == sorted(WANT), A.populations(leaves)
    pick = {lab: [q for q in leaves if W.label_of(q) == lab] for lab in WANT}
    dbl = [q for q in leaves if W.label_of(q) is None]
    gd = pick["gd T"]
    assert len(dbl) == 4 and len(gd) == 6
    cases = [  # (leaves the event is in, expected label)
        ([pick["MAIT"][0], pick["CD8 Tem"][0]], "MAIT"),
        ([pick["MAIT"][0], gd[0]], "MAIT"),
        ([gd[0], gd[3], pick["CD4-,CD8- T"][0]], "gd T"),
        ([pick["Tregs"][0], pick["CD4+,CCR6+ / Th17"][0]], "Tregs"),
        ([pick["Tregs"][0], gd[1]], "gd T"),
        ([dbl[0], pick["MAIT"][0]], ""),
        ([pick["Tn"][0]], "Tn"),
        ([pick["NK CD56 int"][0], pick["Classical Monocyte"][0]], ""),
        ([], ""),
        ([pick["CD4+,CCR6- / Th1"][0]], "CD4+,CCR6- / Th1"),
    ]
    members = {q: np.zeros(len(cases), bool) for q in leaves}
    for i, (qs, _) in enumerate(cases):
        for q in qs:
            members[q][i] = True
    lab, dropped = A.assign(members, within=np.ones(len(cases), bool))
    assert list(lab) == [c[1] for c in cases], list(lab)
    assert dropped == dict(doublet=1, none=1, two=1, none_within=1), dropped
    print("rule: 61 gates, 39 leaves -> the 30 populations of A1; precedence, doublets, two leaves, no leaf as "
          "designed")


def check_a3(wdir):
    tree, leaves = A.label_tree(list(W.samples(os.path.join(wdir, "n3_Spectral.wsp"))[0][1]))
    keep = A.kept(A.populations(leaves))
    assert len(keep) == 22 and set(A.A3_DROPPED) < set(WANT) and not set(keep) & set(A.A3_DROPPED), keep
    chk = set(A.checked(tree, leaves))
    un = [q for q in tree if q not in chk]
    for q in un:   # an unchecked gate leads only to dropped populations
        below = [x for x in leaves if x[:len(q)] == q]
        assert below and all(W.label_of(x) in A.A3_DROPPED for x in below), q
    for x in leaves:   # a kept or doublet leaf has its whole path checked
        if W.label_of(x) not in A.A3_DROPPED:
            assert all(x[:i] in chk for i in range(1, len(x) + 1)), x
    pick = {lab: [q for q in leaves if W.label_of(q) == lab] for lab in WANT}
    cases = [  # (leaves the event is in, expected label after A1's rule and A3's exclusion)
        ([pick["MAIT"][0], pick["CD8 Tem"][0]], ""),             # MAIT by precedence, then excluded: not CD8 Tem
        ([pick["Tregs"][0], pick["gd T"][0]], "gd T"),           # gd T outranks Tregs, so the cell stays
        ([pick["Tregs"][0]], ""),
        ([pick["Other B"][0]], ""),
        ([pick["CD4+,CCR6+ / Th17"][0]], ""),
        ([pick["Tn"][0]], "Tn"),
        ([pick["Ab Secreting"][0], pick["NK CD56 int"][0]], ""),  # in two populations: dropped by A1 already
    ]
    members = {q: np.zeros(len(cases), bool) for q in leaves}
    for i, (qs, _) in enumerate(cases):
        for q in qs:
            members[q][i] = True
    lab, _ = A.assign(members)
    lab, ex = A.exclude(lab, members)
    assert list(lab) == [c[1] for c in cases], list(lab)
    assert ex == dict(excluded=4, excluded_in_kept_leaf=1), ex
    print(f"A3: 22 populations kept; {len(chk)} of {len(tree)} gates checked; not checked: "
          + "; ".join(q[-1].strip() for q in un) + "; exclusion as designed")


def check_pieces(wdir):
    check_rule(wdir)
    check_a3(wdir)
    files = file_table(wdir)
    f = K.deal(files)
    got = {k: sorted((files[i][0], files[i][1]) for i in range(len(f)) if f[i] == k) for k in (0, 1)}
    assert got == {k: sorted(v) for k, v in K.A1_FOLDS.items()}, got
    print(f"folds: the deal of {len(files)} files reproduces A1's lists (12 + 12 files, 11 + 12 donors)")
    rng = np.random.default_rng(1)
    for seed in (1, 2):
        y = np.repeat([f"t{i}" for i in range(5)], 60)
        X = rng.normal(0, 1, (300, 14)).astype(np.float32)
        for i in range(5):
            X[y == f"t{i}", i] += 3.0
        pp = ProofPanel(X, y)
        for n in (1, 3, 6):
            a, b = K.default_lp_merged(pp, n, 60), pp._lp(n, False, 60)[0]
            assert a is not None and abs(a - b) < 1e-6 * max(1.0, abs(b)), (seed, n, a, b)
    assert [K.switch_arm(n) for n in K.BUDGETS] == ["mrmr", "mrmr", "frozen", "frozen"]
    assert [K.switch_arm(n, "hybrid") for n in K.BUDGETS] == ["hybrid", "hybrid", "frozen", "frozen"]
    print("pieces: merged LP = ProofPanel._lp on toys; the switch is mRMR at 4 and 6, frozen at 8 and 12")
    return files


def make(path, files, seed=13):
    rng = np.random.default_rng(seed)
    pops = A.kept(WANT)
    k, m = len(pops), len(W.PANEL)
    on = rng.random((k, m)) < 0.25
    for j in range(k):
        on[j, j % m] = True
        on[j, (j * 7 + 3) % m] = j % 2 == 0
    sizes = np.r_[rng.integers(5, 15, 3), rng.integers(20, 70, k - 3)]
    X, pop, fc = [], [], []
    for i, (e, donor, dx) in enumerate(files):
        shift = 0.04 * ((int(donor) % 7) - 3) + 0.05 * (e - 4)
        for j, s in enumerate(sizes):
            s = int(max(1, s * rng.uniform(0.7, 1.3)))
            mu = np.where(on[j], 3.0 + 0.4 * rng.standard_normal(m), 0.3) + shift
            a = mu + 0.6 * rng.standard_normal((s, m))
            X.append(np.sinh(a) * K.COFACTOR)
            pop += [j] * s
            fc += [i] * s
    X = np.vstack(X).astype(np.float32)
    np.savez(path, X=X, population=np.array(pop, dtype=np.int8), file_code=np.array(fc, dtype=np.int8),
             populations=np.array(pops), files=np.array([f"A{i} {f[1]} {f[2]}.fcs" for i, f in enumerate(files)]),
             experiment=np.array([f[0] for f in files], dtype=np.int8), donor=np.array([f[1] for f in files]),
             dx=np.array([f[2] for f in files]), channels=np.array(list(W.PANEL)),
             markers=np.array(list(W.PANEL.values())))
    return X.shape


def main():
    d, wdir = (os.path.abspath(a) for a in sys.argv[1:3])
    os.makedirs(d, exist_ok=True)
    files = check_pieces(wdir)
    shape = make(os.path.join(d, K.FILE), files)
    print(f"synthetic {K.FILE}: {shape}", flush=True)
    py = sys.executable
    for s in ("c3_panels.py", "c3_score.py", "c3_summary.py"):
        r = subprocess.run([py, "-I", "-B", os.path.join(HERE, s), f"--data={d}", f"--dir={d}"])
        print(f"{s}: exit {r.returncode}", flush=True)
        if r.returncode:
            sys.exit(r.returncode)
    v = json.load(open(os.path.join(d, "c3_summary.json")))["verdicts"]
    assert set(v) >= {"KILL", "R18", "switch_vs_sepsolve"}, v
    print(f"chain: verdicts computed on synthetic data ({v}); these mean nothing")


if __name__ == "__main__":
    main()
