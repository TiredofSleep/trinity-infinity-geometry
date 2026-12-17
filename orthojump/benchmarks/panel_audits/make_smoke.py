"""Synthetic data shaped like hao2021_adt.npz, for the smoke test of panel_audit.py.

Antibody names come from the real file's "antibodies" array (nothing else in it is read). Label names are Hao's,
with the level 3 -> level 2 -> level 1 hierarchy written out from the names. Counts are random, with a weak signal per
level-2 label. The numbers mean nothing; the smoke test only shows that every stage runs.

  python -I make_smoke.py REAL.npz OUT.npz
"""
import re
import sys

import numpy as np

L3 = ["ASDC_mDC", "ASDC_pDC", "B intermediate kappa", "B intermediate lambda", "B memory kappa", "B memory lambda",
      "B naive kappa", "B naive lambda", "CD14 Mono", "CD16 Mono", "CD4 CTL", "CD4 Naive", "CD4 Proliferating",
      "CD4 TCM_1", "CD4 TCM_2", "CD4 TCM_3", "CD4 TEM_1", "CD4 TEM_2", "CD4 TEM_3", "CD4 TEM_4", "CD8 Naive",
      "CD8 Naive_2", "CD8 Proliferating", "CD8 TCM_1", "CD8 TCM_2", "CD8 TCM_3", "CD8 TEM_1", "CD8 TEM_2", "CD8 TEM_3",
      "CD8 TEM_4", "CD8 TEM_5", "CD8 TEM_6", "Doublet", "Eryth", "HSPC", "ILC", "MAIT", "NK Proliferating", "NK_1",
      "NK_2", "NK_3", "NK_4", "NK_CD56bright", "Plasma", "Plasmablast", "Platelet", "Treg Memory", "Treg Naive",
      "cDC1", "cDC2_1", "cDC2_2", "dnT_1", "dnT_2", "gdT_1", "gdT_2", "gdT_3", "gdT_4", "pDC"]
L1 = {"B": ["B naive", "B intermediate", "B memory", "Plasmablast"],
      "CD4 T": ["CD4 Naive", "CD4 TCM", "CD4 TEM", "CD4 CTL", "CD4 Proliferating", "Treg"],
      "CD8 T": ["CD8 Naive", "CD8 TCM", "CD8 TEM", "CD8 Proliferating"],
      "DC": ["ASDC", "cDC1", "cDC2", "pDC"], "Mono": ["CD14 Mono", "CD16 Mono"],
      "NK": ["NK", "NK_CD56bright", "NK Proliferating"], "other T": ["MAIT", "gdT", "dnT"],
      "other": ["HSPC", "ILC", "Doublet", "Eryth", "Platelet"]}


def l2_of(l3):
    special = {"Treg Naive": "Treg", "Treg Memory": "Treg", "Plasma": "Plasmablast", "ASDC_mDC": "ASDC",
               "ASDC_pDC": "ASDC", "NK_CD56bright": "NK_CD56bright", "CD8 Naive_2": "CD8 Naive"}
    return special.get(l3, re.sub(r"_\d$", "", re.sub(r" (kappa|lambda)$", "", l3)))


def main():
    real, out = sys.argv[1], sys.argv[2]
    ab = np.asarray(np.load(real, allow_pickle=False)["antibodies"]).astype(str)
    l1_of = {l2: l1 for l1, l2s in L1.items() for l2 in l2s}
    assert len(l1_of) == 31 and all(l2_of(t) in l1_of for t in L3)
    rng = np.random.default_rng(0)
    per = 40                                                   # cells per level-3 label per donor
    l3 = np.repeat(L3, 8 * per)
    donor = np.tile(np.repeat([f"P{i}" for i in range(1, 9)], per), len(L3))
    l2 = np.array([l2_of(t) for t in l3])
    l1 = np.array([l1_of[t] for t in l2])
    lam = np.full((len(set(l2)), len(ab)), 5.0)
    idx = {t: i for i, t in enumerate(sorted(set(l2)))}
    for i in range(len(idx)):
        lam[i, rng.choice(len(ab), 6, replace=False)] *= 5.0     # a weak signal per level-2 label
    X = rng.poisson(lam[[idx[t] for t in l2]]).astype(np.int32)
    np.savez_compressed(out, X=X, antibodies=ab, donor=donor, l1=l1, l2=l2, l3=l3)
    print(f"synthetic: {X.shape[0]} cells x {X.shape[1]} antibodies -> {out}")


if __name__ == "__main__":
    main()
