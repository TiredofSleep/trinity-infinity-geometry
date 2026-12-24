"""Direction 1: sizes behind "not shown" on set P (2026-12-24, arithmetic on printed results, decides nothing).
An RMS statistic has E[obs^2] ~ s^2 + m^2 + sd^2, with (m, sd) the null's mean and spread and s the effect's size, in
the statistic's own units (per third, binned; per residual sd, no bins). So s ~ sqrt(obs^2 - m^2 - sd^2); an effect of
size s on another set would give z ~ (sqrt(s^2 + m^2 + sd^2) - m) / sd; a rough one-sided 95% upper bound solves
sqrt(s^2 + m^2 + sd^2) = obs + 1.645 sd. Approximate: under an effect the statistic spreads a little more than the null.
Usage: python d1_posthoc_sizes.py RESULTS_DIR
"""
import os
import re
import sys

import numpy as np

R = sys.argv[1]
pat = re.compile(r"observed\s+([-\d.]+)\s+null\s+([-\d.]+)\s+\+-\s+([\d.]+)")


def get(fname, tag):
    with open(os.path.join(R, fname), encoding="utf-8") as f:
        for line in f:
            if tag in line:
                return tuple(float(v) for v in pat.search(line).groups())
    raise KeyError(tag)


def size(o, m, sd):
    return np.sqrt(max(o * o - m * m - sd * sd, 0.0))


def z_if(s, m, sd):
    return (np.sqrt(s * s + m * m + sd * sd) - m) / sd


def upper(o, m, sd):
    return np.sqrt(max((o + 1.645 * sd) ** 2 - m * m - sd * sd, 0.0))


rows = [("R3 binned (regulator | conductor, leading value)",
         get("d1_registered_test_heldout.txt", "R3  regulator"), get("d1_closeness_P.txt", "R3   regulator")),
        ("R3c no bins (log Reg | s(log N), s(log L*))",
         get("d1_posthoc_R3c.txt", "[C]  "), get("d1_posthoc_R3c.txt", "[P]  ")),
        ("R1 binned (regulator | conductor)",
         get("d1_registered_test_heldout.txt", "R1  regulator"), get("d1_closeness_P.txt", "R1   regulator"))]
for name, c, p in rows:
    sc, sp, up = size(*c), size(*p), upper(*p)
    print(f"{name}\n   C: size {sc:.3f};  P: size {sp:.3f} ({sp / sc:.2f} of C), rough 95% upper bound {up:.3f} "
          f"({up / sc:.2f} of C);  an effect of C's size on P would give z about {z_if(sc, p[1], p[2]):.1f}")
