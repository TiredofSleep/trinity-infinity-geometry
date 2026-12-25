"""Set W's power calculation, part 2 (before any trace of W exists): W's gates and groups, the spread of the shape
inside each group, and the sd each registered statistic will have, with the power that follows.

sd of a group's ratio = sqrt(sum_i tt_i^2 sigma_m(N_i)^2) / sum_i tt_i^2, with tt the residual of log y after the
controls inside the group (W's own points) and sigma_m(N)^2 = -55.9 + 29.68 log N, the profile noise fitted on opened
data (results/d1w_power_calib.txt, where this formula matched 2,000 permutations to within about 2% in every group).
Differences of disjoint groups add variances. Power uses the normal approximation, one-sided.
Usage: python d1w_power.py W_DIR
"""
import os
import sys
from math import erf, sqrt

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1w_test as WT  # noqa: E402

L = np.log
SIG_A, SIG_B = -55.9, 29.68


def Phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def sd_of(D, mask):
    N, reg, y = D["N"][mask], D["reg"][mask], D["y"][mask]
    Q = K.orth(K.design([L(N), L(reg)]))
    t = L(y)
    tt = t - Q @ (Q.T @ t)
    ss = tt @ tt
    s2 = SIG_A + SIG_B * L(N)
    return float(np.sqrt((tt ** 2 * s2).sum()) / ss), float(np.sqrt(ss / mask.sum()))


def main():
    WT.low_priority()
    wdir = sys.argv[1]
    D, cnt, why = WT.load_W(wdir, with_traces=False)
    base = cnt["rows"] - cnt["not_ok"] - cnt["rank_not_proved"]
    print(f"SET W (stage 2 only; no trace exists): {cnt['rows']} curves")
    print(f"  stage 2 incomplete: {cnt['not_ok']} {why}")
    print(f"  rank not proved 2 (ellrank's upper bound above 2): {cnt['rank_not_proved']}")
    print(f"  analytic Sha not within 1e-3 of a square: {cnt['bsd_fail']} of {base} "
          f"({100 * cnt['bsd_fail'] / base:.3f}%; the gate stops everything above 2%)")
    print(f"  kept: {cnt['kept']}")
    g0, t1 = D["g0"], D["tam1"]
    cuts = WT.tercile_cuts(D)
    print(f"  rho thirds in G1 cut at {cuts[0]:.15f} and {cuts[1]:.15f}  (RHO_CUTS for d1w_test.py)")
    lo, hi = cuts
    g1 = ~g0
    groups = {"G0": g0, "G1": g1, "T1": t1, "T2": ~t1, "T2 and G0": g0 & ~t1, "|Delta|/N = 1": D["m1"],
              "T1 with |Delta|/N > 1": t1 & ~D["m1"], "|Delta|/N = 4": D["m4"], "|Delta|/N = 4, T1": D["m4"] & t1,
              "|Delta|/N = 4, T2": D["m4"] & ~t1, "G1, rho third 1": g1 & (D["rho"] < lo),
              "G1, rho third 2": g1 & (D["rho"] >= lo) & (D["rho"] < hi), "G1, rho third 3": g1 & (D["rho"] >= hi)}
    sd = {}
    print("\nGROUPS: size, spread of the shape after the controls (sd_t), and the predicted sd of the ratio")
    for name, m in groups.items():
        n = int(m.sum())
        sd[name], sdt = sd_of(D, m)
        print(f"  {name:28s} n {n:7d}  ({100 * n / len(g0):6.3f}%)  sd_t {sdt:.4f}  sd {sd[name]:.3f}")
    print(f"  checks: G0 holds every T1 curve: {bool((g0 | ~t1).all())}; every |Delta| = N curve is T1: "
          f"{bool((t1 | ~D['m1']).all())}; median rho in G1 {np.median(D['rho'][g1]):.3f}")

    def table(title, sdx, rule, cases):
        print(f"\n{title}  (sd {sdx:.3f})")
        for label, v in cases:
            print(f"  true value {v:+.2f}  {label:46s} " + "  ".join(f"P({k}) {f(v, sdx):.3f}" for k, f in rule))

    sdP = sqrt(sd["G0"] ** 2 + sd["G1"] ** 2)
    rP = [("PASSES", lambda v, s: 1 - Phi((WT.GMIN + WT.BAR_P * s - v) / s)),
          ("FAILS", lambda v, s: Phi((WT.GMIN - WT.BAR_P * s - v) / s))]
    table("PRIMARY: D = R(G1) - R(G0); passes if (D - 0.5)/sd >= 2, fails if D + 2 sd < 0.5", sdP, rP,
          [("no gap", 0.0), ("the minimum gap", 0.5), ("G0 without any effect (G1 at the opened +1.21)", 1.21),
           ("", 2.0), ("the opened pattern (+1.21 against -2.28)", 3.49)])
    z80 = WT.BAR_P + 0.8416
    print(f"  80% power to pass needs a true gap of {WT.GMIN + z80 * sdP:.2f} or more; 80% power to fail needs a true "
          f"gap of {WT.GMIN - z80 * sdP:+.2f} or less")
    sdT = sqrt(sd["T1"] ** 2 + sd["T2"] ** 2)
    print(f"  beside it, R(T2) - R(T1): sd {sdT:.3f}")
    sdR = sqrt(sd["G1, rho third 1"] ** 2 + sd["G1, rho third 3"] ** 2)
    rR = [("GROWS", lambda v, s: 1 - Phi(WT.BAR_S - v / s)), ("FALLS", lambda v, s: Phi(-WT.BAR_S - v / s))]
    table("SECONDARY 1: Dr = R(rho third 3) - R(rho third 1), inside G1; grows if z >= 2.24, falls if z <= -2.24",
          sdR, rR, [("the opened direction (2.31 down to 0.45)", -1.86), ("", -0.5), ("flat", 0.0), ("", 0.5),
                    ("", 1.0)])
    print(f"  80% power either way needs |Dr| of {(WT.BAR_S + 0.8416) * sdR:.2f} or more")
    s4 = sd["|Delta|/N = 4"]
    r4 = [("REPEATS", lambda v, s: Phi(-WT.BAR_S - v / s))]
    table("SECONDARY 2: the step at |Delta|/N = 4; repeats if z <= -2.24", s4, r4,
          [("the opened value", -5.49), ("half of it", -2.75), ("the opened G0 level", -2.28), ("zero", 0.0),
           ("the opened G1 level", 1.21)])
    print(f"  80% power to repeat needs a true value of {-(WT.BAR_S + 0.8416) * s4:.2f} or below")
    sA = sqrt(sd["G1"] ** 2 + sd["T2 and G0"] ** 2)
    sB = sqrt(sd["T2 and G0"] ** 2 + sd["T1"] ** 2)
    print(f"\nSPLIT: A = R(G1) - R(T2 and G0), sd {sA:.3f}; B = R(T2 and G0) - R(T1), sd {sB:.3f}")
    print(f"  80% power at 2.24 needs A of {(WT.BAR_S + 0.8416) * sA:.2f} or B of {(WT.BAR_S + 0.8416) * sB:.2f}")
    print(f"  the opened values (T2 and G0 at +1.75 +- 1.96, T1 at -2.66, G1 at +1.21) would give A -0.54, B +4.41: "
          f"P(split for Tamagawa) {1 - Phi(WT.BAR_S - 4.41 / sB):.3f}, P(A >= 2.24 sd) {1 - Phi(WT.BAR_S + 0.54 / sA):.3f}")
    print(f"  a pure position effect (T2 and G0 at T1's -2.66) would give A +3.87, B 0: P(split for position) "
          f"{(1 - Phi(WT.BAR_S - 3.87 / sA)) * Phi(WT.BAR_S):.3f}")


if __name__ == "__main__":
    main()
