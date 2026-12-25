"""Direction 1: per-set errors for the mechanism test's Tamagawa line (exploratory, on opened data, decides nothing).
d1_posthoc_mechanism2.py prints only pooled errors. Its line "+ log Tamagawa" puts s(log prod c_p) among the smooth
controls; here the same fits, set by set, with their sds from the formula sqrt(sum m^2 / (n - 1)) / sqrt(sum tt^2) / c
(which matched 2,000 permutations to about 2%, results/d1w_power_calib.txt), and the same fits with log prod c_p as a
linear control instead. On G1: log y0 with delta held, and delta with log y0 held.
Usage: as d1_posthoc_mechanism.py.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_posthoc_mechanism as PL  # noqa: E402
import d1_szpiro_lib as Z  # noqa: E402

L = np.log


def fit(S, t, smooth, lin, u, c):
    Q = K.orth(np.column_stack([K.design(smooth)] + [o[:, None] for o in lin]))
    tt = t - Q @ (Q.T @ t)
    m = (S["M"] - Q @ (Q.T @ S["M"])) @ u / c
    ss = tt @ tt
    return float(tt @ m / ss), float(np.sqrt(m @ m / (len(m) - 1)) / np.sqrt(ss))


def main():
    a = sys.argv[1:]
    sets = {"S": Z.read(*a[0:4]), "F": Z.read(*a[4:8]), "C": Z.read(*a[8:12])}
    for (k, D), lp in zip(sets.items(), a[12:15]):
        PL.attach(D, lp.split(","))
    U = Z.directions(sets)
    for title, how in (("s(log Tamagawa) among the smooth controls (as in d1_posthoc_mechanism2.txt)", "smooth"),
                       ("log Tamagawa as a linear control", "linear"),
                       ("no Tamagawa control (the registered controls)", "none")):
        print(title)
        for k, D in sets.items():
            u, c = U[k]
            S = Z.sub(D, D["pd"] & ~D["g0k"])
            sm = [L(S["N"]), L(S["reg"])] + ([L(S["tam"])] if how == "smooth" else [])
            ex = [L(S["tam"])] if how == "linear" else []
            r0, s0 = fit(S, L(S["y0"]), sm, [S["delta"]] + ex, u, c)
            r1, s1 = fit(S, S["delta"], sm, [L(S["y0"])] + ex, u, c)
            print(f"  {k}: log y0 (delta held) {r0:+.2f} +- {s0:.2f} (z {r0 / s0:+.1f});  delta (log y0 held) "
                  f"{r1:+.2f} +- {s1:.2f} (z {r1 / s1:+.1f})", flush=True)


if __name__ == "__main__":
    main()
