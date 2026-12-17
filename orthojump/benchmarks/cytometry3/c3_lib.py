"""Shared pieces of the third cytometry test (PREREG_2026-12-13_size_switch.md and its A1): the ALS spectral flow set,
experiments 3-5 (24 files, 23 donors), two folds dealt by experiment and diagnosis.

Reused unchanged from ../cytometry/cyto_lib.py (the Levine test): fold_data (kept populations), draw (seeded caps per
population), mrmr, sepsolve (its own c-tuning), fill, classifier and score (LR, RF, kNN; balanced accuracy); through
it ../atlas/atlas_lib.py (gentle priority, 2 BLAS threads, Guard, marker_order, pair_sharpness). From
../cytometry2/c2_lib.py: the certificate LP with identical items merged (default_lp_merged, = ProofPanel._lp),
near_duplicates and read_all. New here:
  - load: als_labelled.npz (written once by label_als.py), arcsinh(x / 150) of the 21 antibodies, labelled cells only;
  - folds: A1's deal (within each experiment, files sorted by diagnosis then donor id and dealt alternately, the deal
    carrying on across experiments; a donor keeps its fold), checked against the lists fixed in A1 (workspaces.log);
  - SEED 20261213;
  - the switch (the candidate): mRMR's panel at <= 6 markers, frozen's above; the hybrid switch likewise.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(BENCH, "cytometry2"), os.path.join(BENCH, "cytometry")]
import c2_lib as K2  # noqa: E402  (the second test's library; imports cyto_lib and atlas_lib)

import numpy as np  # noqa: E402

CL, AL = K2.CL, K2.AL
DATA_DIR = os.path.join(AL.DATA_DIR, "cytometry3")          # ~/orthojump_data/cytometry3
NAME, FILE = "als_spectral", "als_labelled.npz"
BUDGETS = CL.BUDGETS                                        # 4, 6, 8, 12
COFACTOR = 150.0                                            # flow cytometry, as registered
SEED = 20261213
CAP_SEL, CAP_CLF, N_RANDOM = CL.CAP_SEL, CL.CAP_CLF, CL.N_RANDOM   # 500, 2000, 5
LP_SECONDS = K2.LP_SECONDS                                  # 3600 per certificate LP
SWITCH_AT = 6                                               # mRMR at <= 6 markers, frozen above
EXPECT = dict(files=24, donors=23, markers=21, populations=22)   # 30 under A1; 8 dropped by A3
# A1's folds (workspaces.log, committed 01ed5bb before any cell file was fetched): (experiment, donor) per file
A1_FOLDS = {0: [(3, "6936"), (3, "6944"), (3, "3545"), (3, "4660"), (4, "7182"), (4, "7184"), (4, "2008"), (4, "3551"),
                (5, "6936"), (5, "8710"), (5, "3417"), (5, "4595")],
            1: [(3, "6941"), (3, "7195"), (3, "3553"), (3, "6807"), (4, "7183"), (4, "7207"), (4, "2238"), (4, "4191"),
                (5, "7181"), (5, "8830"), (5, "3740"), (5, "6934")]}

fold_data, draw, mrmr, sepsolve, fill, score = CL.fold_data, CL.draw, CL.mrmr, CL.sepsolve, CL.fill, CL.score
merged_items, default_lp_merged = K2.merged_items, K2.default_lp_merged
near_duplicates, read_all = K2.near_duplicates, K2.read_all


def deal(files):
    """A1's rule: files = [(experiment, donor, dx)]; returns the fold (0 or 1) of each, in the order given."""
    fold, slot, out = {}, 0, {}
    for e in sorted({f[0] for f in files}):
        for i in sorted((i for i, f in enumerate(files) if f[0] == e), key=lambda i: (files[i][2] != "ALS",
                                                                                    int(files[i][1]))):
            out[i] = fold.setdefault(files[i][1], slot)
            slot = 1 - slot
    return [out[i] for i in range(len(files))]


def load(data_dir=None, say=print):
    """arcsinh(x / 150) of the 21 antibodies, labelled cells only; donor = the donor id, file = the FCS file."""
    z = np.load(os.path.join(data_dir or DATA_DIR, FILE), allow_pickle=False)
    pops = [str(p) for p in z["populations"]]
    files = [str(f) for f in z["files"]]
    fc = z["file_code"].astype(int)
    X = np.arcsinh(z["X"].astype(np.float64) / COFACTOR).astype(np.float32)
    table = [(int(e), str(dn), str(dx)) for e, dn, dx in zip(z["experiment"], z["donor"], z["dx"])]
    d = dict(X=np.ascontiguousarray(X), y=np.array(pops, dtype=object)[z["population"].astype(int)].astype(str),
             donor=np.array([t[1] for t in table])[fc], file_code=fc, files=files, table=table,
             markers=[str(m) for m in z["markers"]], channels=[str(c) for c in z["channels"]])
    info = dict(file=FILE, labelled=int(len(fc)), markers=len(d["markers"]), populations=len(set(d["y"])),
                files=len(files), donors=len({t[1] for t in table}),
                per_file={f: int((fc == i).sum()) for i, f in enumerate(files)})
    say(f"{NAME}: {info['labelled']} labelled cells in {info['populations']} populations, "
        f"{info['markers']} antibodies, "
        f"{info['files']} files, {info['donors']} donors")
    return d, info


def folds(d):
    """two folds by donors (A1): fold 0 selects and trains on the files dealt to fold 0 and tests on the others; fold 1
    the reverse. The deal must reproduce A1's lists."""
    f = deal(d["table"])
    got = {k: [(d["table"][i][0], d["table"][i][1]) for i in range(len(f)) if f[i] == k] for k in (0, 1)}
    assert {k: sorted(v) for k, v in got.items()} == {k: sorted(v) for k, v in A1_FOLDS.items()}, got
    side = np.array(f)[d["file_code"]]
    a, b = np.where(side == 0)[0], np.where(side == 1)[0]
    assert not set(d["donor"][a]) & set(d["donor"][b]), "a donor on both sides"
    return [(a, b), (b, a)]


def switch_arm(n, low="mrmr"):
    """the arm whose panel the switch takes at n markers: `low` at <= SWITCH_AT markers (mRMR; hybrid for the hybrid
    switch), frozen above."""
    return low if int(n) <= SWITCH_AT else "frozen"
