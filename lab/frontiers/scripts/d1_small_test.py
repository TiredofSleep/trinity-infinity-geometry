"""Direction 1, extend 7: a fair repeat on Cremona's conductors 10,000-99,999 (D1_REGISTRATION_SMALL.md).

Set S: Cremona curvedata blocks 1-9 (conductors 10,000-99,999), rank 2, number 1 of each isogeny class. Never
downloaded or opened before the registration. Reference set C: blocks 20-49 (held out for D1_REGISTRATION.md, opened
since). Reference set P: the Stein-Watkins prime-conductor set of D1_REGISTRATION_CLOSENESS.md.

Three deciding tests. Each projects set S's effect curve on C's own effect curve (unit vector u), one-sided:
  S1    y (elongation)   | conductor, regulator
  DISC  log log|disc|    | conductor, regulator, smallest height A
  R3    regulator        | conductor, leading value
Each is done two ways: binned (thirds inside quantile strata, label shuffles inside strata, as in
d1_registered_test.py) and continuous (cubic splines plus products, residual permutations, as in
d1_closeness_test.cont_test; slope per unit of the variable). The way that decides is fixed in DECIDING, chosen
from the power on set C alone, before set S was downloaded.

Size: c0 = (|curve_C|^2 - E|noise_C|^2) / |curve_C| is what an independent set with C's effect is expected to give
along u. It comes from C's own null curves. Expected z on n curves ~ c0 / (sd_C * sqrt(n_C / n)), with sd_C the null
spread of the projection on C. This assumes the per-curve noise is the same at smaller conductors, which is checked
after the run (the null spread on S is printed).

Usage:
  python d1_small_test.py directions C.npz RAW_C 20 50
  python d1_small_test.py run S.npz RAW_S 1 10 C.npz RAW_C 20 50 P.npz
"""
import os
import sys

import numpy as np
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_symmetric_test as Sy  # noqa: E402

SEED_C, SEED_S = 20261251, 20261250
NNULL = 2000
BAR = float(norm.isf(norm.sf(2.0) / 3))          # 2.43: the base bar 2, Bonferroni for three one-sided tests
DECIDING = {"S1": "continuous", "DISC": "binned", "R3": "continuous"}   # the more powerful way on C (expected z)
L = np.log


def prep(D, ld):
    """add the variables of the three tests"""
    D = dict(D)
    D["A"] = np.sqrt(D["reg"]) / D["y"]                              # the smallest height of the reduced lattice
    D["lld"] = L(ld)                                                 # log log|disc|
    return D


def effects(D):
    """name: (variable for thirds, binned strata, continuous variable, continuous controls)"""
    N = (D["N"], 10)
    return {"S1": (D["y"], [N, (D["reg"], 5)], L(D["y"]), [L(D["N"]), L(D["reg"])]),
            "DISC": (D["lld"], [N, (D["reg"], 5), (D["A"], 5)], D["lld"], [L(D["N"]), L(D["reg"]), L(D["A"])]),
            "R3": (D["reg"], [N, (D["lval"], 5)], L(D["reg"]), [L(D["N"]), L(D["lval"])])}


def binned(D, v, fixed, rng):
    lab, strata, order = K.labels(v, fixed)
    cur = K.curve_of(D["M"], lab)
    nc = np.empty((NNULL, 15))
    Lb = np.empty(len(v), np.int64)
    for i in range(NNULL):
        Lb[order] = lab[np.lexsort((rng.random(len(v)), strata))]
        nc[i] = K.curve_of(D["M"], Lb)
    return cur, nc


def continuous(D, t, controls, rng):
    Q = K.orth(K.design(controls))
    tt = t - Q @ (Q.T @ t)
    Mt = D["M"] - Q @ (Q.T @ D["M"])
    ss = tt @ tt
    beta = (tt @ Mt) / ss
    nb = np.empty((NNULL, 15))
    for s in range(0, NNULL, 50):
        nb[s:s + 50] = (rng.permuted(np.tile(tt, (50, 1)), axis=1) @ Mt) / ss
    return beta, nb


def compute(D, rng):
    out = {}
    for name, (v, fixed, t, controls) in effects(D).items():
        out[name] = {"binned": binned(D, v, fixed, rng), "continuous": continuous(D, t, controls, rng)}
    return out


def reference(C, rng):
    """C's directions, sizes and null spreads"""
    ref = {}
    for name, ways in compute(C, rng).items():
        ref[name] = {}
        for way, (cur, nul) in ways.items():
            norm_c = float(np.linalg.norm(cur))
            u = cur / norm_c
            noise2 = float((nul ** 2).sum(1).mean())
            ref[name][way] = dict(u=u, c0=(norm_c ** 2 - noise2) / norm_c, sd=float((nul @ u).std()),
                                  norm=norm_c, noise=np.sqrt(noise2), cur=cur)
    return ref


def fmt(c):
    return " ".join(f"{v:+.4f}" for v in c)


def show_reference(ref, nC):
    print(f"reference set C: {nC} curves; bar {BAR:.4f} (one-sided)")
    for name in ref:
        for way, r in ref[name].items():
            zs = "  ".join(f"n={n // 1000}k: {r['c0'] / (r['sd'] * np.sqrt(nC / n)):.2f}"
                           for n in (20000, 30000, 40000, 60000))
            tag = "DECIDES" if DECIDING[name] == way else "recorded"
            print(f"  {name:4s} {way:10s} [{tag}]  |curve| {r['norm']:.4f}, noise {r['noise']:.4f}, c0 {r['c0']:.4f}, "
                  f"null sd along u {r['sd']:.4f}, z on C {r['c0'] / r['sd']:.1f};  expected z  {zs}")
            print(f"       u = {fmt(r['u'])}")


def decide(est, sd, z, c0):
    if z >= BAR:
        return "REPLICATES" + ("" if est >= c0 / 2 else " (in direction, but smaller than half of C's size)")
    if est + BAR * sd < c0 / 2:
        return "FAILS (an effect of half C's size or more is excluded)"
    return "NOT DECIDED"


def load_C(npz, raw, lo, hi):
    C = T.load(npz)
    labels = [str(s) for s in np.load(npz)["label"]]
    return prep(C, K.logdisc_cremona(raw, lo, hi, labels)), labels


def run(argv):
    S_npz, S_raw, s_lo, s_hi, C_npz, C_raw, c_lo, c_hi, P_npz = argv
    C, _ = load_C(C_npz, C_raw, int(c_lo), int(c_hi))
    ref = reference(C, np.random.default_rng(SEED_C))
    show_reference(ref, len(C["N"]))
    S0 = T.load(S_npz)
    Zs = np.load(S_npz)
    labels = [str(s) for s in Zs["label"]]
    ldS = K.logdisc_cremona(S_raw, int(s_lo), int(s_hi), labels)
    S = prep(S0, ldS)
    eq = np.abs(ldS - L(S["N"])) < 1e-6
    n = len(S["N"])
    print(f"\nset S: {n} curves, conductors {int(S['N'].min())}-{int(S['N'].max())}; |disc| = N on {eq.sum()}")
    got = compute(S, np.random.default_rng(SEED_S))
    print("\nDECIDING TESTS (projection on C's curve; one-sided; bar %.2f)" % BAR)
    verdicts = {}
    for name in ref:
        for way in ("binned", "continuous"):
            cur, nul = got[name][way]
            r = ref[name][way]
            est = float(cur @ r["u"])
            pj = nul @ r["u"]
            z = (est - pj.mean()) / pj.std()
            corr = float(np.corrcoef(cur, r["cur"])[0, 1])
            line = (f"  {name:4s} {way:10s} along C: {est:+.4f} (C-sized: {r['c0']:+.4f}; ratio {est / r['c0']:+.2f}) "
                    f"null {pj.mean():+.4f} +- {pj.std():.4f}  z {z:+6.2f};  curve vs C {corr:+.3f}")
            if DECIDING[name] == way:
                verdicts[name] = decide(est, pj.std(), z, r["c0"])
                line += f"   -> {verdicts[name]}"
            else:
                line += "   (recorded)"
            print(line, flush=True)
    print("\nRECORDED (no decision)")
    rng = np.random.default_rng(SEED_S + 100)
    T.NULLS = NNULL
    Nn = (S["N"], 10)
    T.test(S, rng, "S1  y (elongation) | conductor, regulator  [omnibus, as on C]", S["y"], [Nn, (S["reg"], 5)])
    T.test(S, rng, "S2  x (skew) | conductor, regulator, y", S["x"], [Nn, (S["reg"], 4), (S["y"], 4)])
    T.test(S, rng, "R1  regulator | conductor", S["reg"], [Nn])
    T.test(S, rng, "R2  regulator | conductor, real period, Tamagawa product", S["reg"],
           [Nn, (S["omega"], 4), (S["tam"], 4)])
    T.test(S, rng, "R3  regulator | conductor, leading value  [omnibus]", S["reg"], [Nn, (S["lval"], 5)])
    T.test(S, rng, "R4  leading value | conductor, regulator", S["lval"], [Nn, (S["reg"], 5)])
    K.NPERM = NNULL
    K.cont_test(S["M"], L(S["y"]), [L(S["N"]), L(S["reg"])], rng, "S1c  log y | s(log N), s(log Reg)  [omnibus]")
    K.cont_test(S["M"], S["lld"], [L(S["N"]), L(S["reg"]), L(S["A"])], rng,
                "DISCc log log|disc| | s(log N), s(log Reg), s(log A)  [omnibus]")
    P = Sy.load_P(P_npz)
    mS, mC, mP = S["M"].mean(0), C["M"].mean(0), P["M"].mean(0)
    cc = lambda a, b: float(np.corrcoef(a, b)[0, 1])
    print(f"  mean murmuration of S vs C {cc(mS, mC):+.3f}, vs P {cc(mS, mP):+.3f}  "
          f"(secondary prediction: S is nearer C than P)")
    if eq.sum() >= 100:
        mE, mR = S["M"][eq].mean(0), S["M"][~eq].mean(0)
        print(f"  S with |disc| = N ({eq.sum()}): vs P {cc(mE, mP):+.3f}; the rest ({(~eq).sum()}): vs P {cc(mR, mP):+.3f}"
              f"  (secondary prediction: the first is nearer P)")
    else:
        print(f"  S with |disc| = N: {eq.sum()} curves, fewer than 100: the secondary comparison is not made")
    print(f"  S mean: {fmt(mS)}")
    print("\nDECISIONS (as registered): " + "; ".join(f"{k} {v}" for k, v in verdicts.items()))


if __name__ == "__main__":
    if sys.argv[1] == "directions":
        C, _ = load_C(*sys.argv[2:4], int(sys.argv[4]), int(sys.argv[5]))
        show_reference(reference(C, np.random.default_rng(SEED_C)), len(C["N"]))
    elif sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)
