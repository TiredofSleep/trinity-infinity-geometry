"""Direction 1, Extend 6 (D1_REGISTRATION_SYMMETRIC.md): Brayden's second prediction, 2026-12-24.
  "The shape effect also concentrates near the symmetric shapes (square and hexagonal) and is weakest in the interior
   of the shape map."   (Origin, in his words: suggested by Claude in chat, adopted by Brayden.)

Shape tau = x + i y of the Gauss-reduced Mordell-Weil lattice (d1_registered_test.load): 0 <= x <= 1/2, |tau| >= 1.
  delta = hyperbolic distance to the nearer of the square point i and the hexagonal point rho = 1/2 + i sqrt(3)/2;
  b     = hyperbolic distance to the nearest side of the shape map (x = 0, x = 1/2, |tau| = 1).
  NEAR = delta <= 0.15;  INTERIOR = b >= 0.10 and not NEAR;  the rest = neither.
Q1 (decides, set P): NEAR | s(log N), s(log Reg), s(log y), by the continuous method of d1_closeness_test.cont_test.
   Sensitivities (recorded): radius 0.10 and 0.25; kernel exp(-delta/0.15); 11 knots in place of 7.
Q2 (recorded): slope of the S1-projected score on log y inside NEAR, INTERIOR and the rest; ratio NEAR / INTERIOR.
Bars raised for two predictions on one set (Bonferroni, one-sided tails halved): 2 -> 2.28, 3 -> 3.21, 5 -> 5.12.

Usage:  python d1_symmetric_test.py selftest C.npz        planted effects on C's shapes, profiles shuffled
        python d1_symmetric_test.py C C.npz               the secondary run on set C (decides nothing)
        python d1_symmetric_test.py P P.npz C.npz         the deciding run on set P (gates as in run_P)
"""
import ast
import json
import os
import sys

import numpy as np
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402

SEED_P, SEED_C, SEED_SELF = 20261240, 20261241, 20261247
BAR = {t: float(norm.isf(norm.sf(t) / 2)) for t in (2, 3, 5)}       # 2.28, 3.21, 5.12
R_NEAR, R_INT, R_KERNEL = 0.15, 0.10, 0.15
RHO = complex(0.5, np.sqrt(3) / 2)


def hdist(x, y, s):
    return np.arccosh(1 + ((x - s.real) ** 2 + (y - s.imag) ** 2) / (2 * y * s.imag))


def geometry(D):
    x, y = D["x"], D["y"]
    assert (x >= -1e-9).all() and (x <= 0.5 + 1e-9).all() and (x * x + y * y >= 1 - 1e-6).all(), "shape not reduced"
    delta = np.minimum(hdist(x, y, 1j), hdist(x, y, RHO))
    b = np.minimum.reduce([np.arcsinh(np.clip(x, 0, None) / y), np.arcsinh(np.clip(0.5 - x, 0, None) / y),
                           np.arcsinh(np.clip(x * x + y * y - 1, 0, None) / (2 * y))])
    return delta, b


def corr(a, c):
    return float(np.corrcoef(a, c)[0, 1])


def cont_curve(M, t, controls):
    """The coefficient curve of d1_closeness_test.cont_test (per sd of the residual t), without the permutations."""
    Q = K.orth(K.design(controls))
    tt = t - Q @ (Q.T @ t)
    return ((tt @ (M - Q @ (Q.T @ M))) / (tt @ tt)) * tt.std()


def s1_size(Dc, u):
    """c0: C's S1 effect by the continuous method (S1c: log y | s(log N), s(log Reg)), per residual sd of log y,
    projected on u. Half of it is the smallest corner effect that counts as concentration."""
    return float(cont_curve(Dc["M"], np.log(Dc["y"]), [np.log(Dc["N"]), np.log(Dc["reg"])]) @ u)


def cont_proj(M, t, controls, u, rng, name):
    """As d1_closeness_test.cont_test (same controls, same residual permutations), plus the projection of the
    coefficient on u. proj = (difference per unit of t) . u; for an indicator t it is the group difference along u."""
    Q = K.orth(K.design(controls))
    tt = t - Q @ (Q.T @ t)
    Mt = M - Q @ (Q.T @ M)
    ss, sd = tt @ tt, tt.std()
    beta = (tt @ Mt) / ss
    proj, rms = float(beta @ u), float(np.sqrt(((beta * sd) ** 2).mean()))
    nullp, nullr = np.empty(K.NPERM), np.empty(K.NPERM)
    for s in range(0, K.NPERM, 50):
        B = (rng.permuted(np.tile(tt, (50, 1)), axis=1) @ Mt) / ss
        nullp[s:s + 50], nullr[s:s + 50] = B @ u, np.sqrt(((B * sd) ** 2).mean(1))
    zp, zr = (proj - nullp.mean()) / nullp.std(), (rms - nullr.mean()) / nullr.std()
    r = corr(beta, u)
    print(f"  {name:62s} along S1: {proj:+.4f} +- {nullp.std():.4f}  z {zp:+6.1f}   |  all directions: z {zr:5.1f}, "
          f"curve vs S1 {r:+.3f}", flush=True)
    return zp, proj, float(nullp.std()), zr, r


def decide(zp, proj, sdp, c0):
    half = 0.5 * c0
    if zp <= -BAR[3] and -proj >= half:
        return "HOLDS"
    if zp >= BAR[3]:
        return "FAILS (the corners look MORE elongated than their elongation: the opposite)"
    if proj - BAR[2] * sdp > -half:
        return "FAILS (a corner effect of half S1's size or more is excluded)"
    if zp <= -BAR[3]:
        return "NOT DECIDED (a corner effect in the predicted direction, but smaller than half S1's size)"
    return "NOT DECIDED" + (" (not shown at this power)" if BAR[2] * sdp > half else "")


def q1(D, rng, u, c0, tag):
    delta, b = geometry(D)
    lN, lR, ly = np.log(D["N"]), np.log(D["reg"]), np.log(D["y"])
    near = (delta <= R_NEAR).astype(float)
    print(f"  Q1 [{tag}]. The words predict: along S1 negative (NEAR looks less elongated than its elongation). "
          f"Concentration size: half of c0 = {0.5 * c0:.4f}")
    zp, proj, sdp, zr, r = cont_proj(D["M"], near, [lN, lR, ly], u, rng,
                                     f"Q1   NEAR (delta <= {R_NEAR}) | s(log N), s(log Reg), s(log y)")
    dec = decide(zp, proj, sdp, c0)
    print(f"    Q1 [{tag}] as registered (bars {BAR[3]:.2f} and {BAR[2]:.2f}): {dec}")
    print("  Q1 sensitivities (recorded, decide nothing):")
    for rad in (0.10, 0.25):
        cont_proj(D["M"], (delta <= rad).astype(float), [lN, lR, ly], u, rng,
                  f"Q1s  NEAR (delta <= {rad}) | the same controls")
    cont_proj(D["M"], np.exp(-delta / R_KERNEL), [lN, lR, ly], u, rng, f"Q1k  exp(-delta/{R_KERNEL}) | the same controls")
    base = K.spline
    K.spline = lambda x, k_int=11, deg=3: base(x, k_int, deg)
    try:
        cont_proj(D["M"], near, [lN, lR, ly], u, rng, "Q1n  NEAR | the same controls, 11 interior knots")
    finally:
        K.spline = base
    return zp, proj, dec


def q2(D, rng, u, tag):
    delta, b = geometry(D)
    n = len(D["N"])
    lN, lR, ly = np.log(D["N"]), np.log(D["reg"]), np.log(D["y"])
    near = delta <= R_NEAR
    inter = (b >= R_INT) & ~near
    rest = ~near & ~inter
    Q = K.orth(K.design([lN, lR]))
    s = (D["M"] - Q @ (Q.T @ D["M"])) @ u                       # S1-projected score, net of conductor and regulator

    def slope(sel, idx=None):
        i = np.flatnonzero(sel) if idx is None else idx
        X = np.column_stack([np.ones(len(i)), ly[i]])
        return float(np.linalg.lstsq(X, s[i], rcond=None)[0][1])

    print(f"  Q2 [{tag}] (recorded, decides nothing): slope of the S1-projected score on log y, by region")
    out = {}
    for name, sel in (("NEAR", near), ("INTERIOR", inter), ("rest", rest), ("all", np.ones(n, bool))):
        i = np.flatnonzero(sel)
        boots = [slope(None, rng.choice(i, len(i))) for _ in range(500)]
        out[name] = (slope(sel), np.std(boots), i)
        print(f"    {name:9s} {len(i):7d} curves  mean delta {delta[i].mean():.3f}  mean b {b[i].mean():.3f}  "
              f"y {np.median(D['y'][i]):.3f} (median), sd log y {ly[i].std():.3f}   slope {out[name][0]:+.4f} "
              f"+- {out[name][1]:.4f}")
    iN, iI = out["NEAR"][2], out["INTERIOR"][2]
    ratios = []
    for _ in range(500):
        sN, sI = slope(None, rng.choice(iN, len(iN))), slope(None, rng.choice(iI, len(iI)))
        ratios.append(sN / sI if sI != 0 else np.nan)
    lo, hi = np.nanpercentile(ratios, [2.5, 97.5])
    print(f"    ratio NEAR / INTERIOR {out['NEAR'][0] / out['INTERIOR'][0]:+.2f}  (95% bootstrap {lo:+.2f} to {hi:+.2f}; "
          f"the words predict above 1)")
    Qy = K.orth(K.design([ly]))
    sr = s - Qy @ (Qy.T @ s)                                    # the score net of a smooth trend in log y as well
    for name, sel in (("NEAR", near), ("INTERIOR", inter), ("rest", rest)):
        print(f"    mean score net of s(log y): {name:9s} {sr[sel].mean():+.4f} +- {sr[sel].std() / np.sqrt(sel.sum()):.4f}")
    cusp = (D["y"] >= 2) & ~near & ~inter
    sides = ~near & ~inter & ~cusp
    print(f"  Q3 [{tag}] (recorded, decides nothing): the raw shape effect by region = mean S1-projected score minus "
          f"its overall mean (net of conductor and regulator only, NOT of y). The words, read raw, put NEAR's size first "
          f"and INTERIOR's last; a pure linear effect of log y puts CUSP's first.")
    for name, sel in (("NEAR", near), ("INTERIOR", inter), ("CUSP (y >= 2)", cusp), ("SIDES (the rest)", sides)):
        print(f"    {name:17s} {sel.sum():7d} curves  median y {np.median(D['y'][sel]) if sel.any() else np.nan:.3f}  "
              f"deviation {s[sel].mean() - s.mean():+.4f} +- {s[sel].std() / np.sqrt(max(sel.sum(), 1)):.4f}")


def load_P(path):
    """The gates of d1_closeness_test.run_P, unchanged: Sha within 1e-3 of a square, |disc| = N; > 2% failing stops."""
    Zp = np.load(path)
    n_ok = len(Zp["N"])
    drop = [json.loads(str(s)) for s in Zp["dropped"]]
    sha = Zp["sha"]
    sq = np.round(np.sqrt(np.clip(sha, 0, None))) ** 2
    sha_bad = (np.abs(sha - sq) > 1e-3 * np.maximum(sq, 1)) | (sq == 0)
    fails = len(drop) + int((sha_bad | ~Zp["disc_ok"]).sum())
    if fails > 0.02 * (n_ok + len(drop)):
        sys.exit(f"GATE FAILED: {fails} of {n_ok + len(drop)} curves fail a gate (> 2%). Nothing is run.")
    keep = ~sha_bad & Zp["disc_ok"]
    D = T.load(path)
    return {k: v[keep] for k, v in D.items()}


def selftest(cpath):
    """Real shapes, conductors and regulators of set C; profiles shuffled across curves, so no real effect is left;
    then planted effects along C's S1 direction u. The corner effect is planted as k * 0.05 * sqrt(15) * exp(-delta/0.1)
    * u, so k = 1 shifts a curve exactly at a corner by 0.05 per bin (RMS), the size of S1's effect per sd of log y.
    Power on set P is gauged on random subsamples of C of P's size (16,973)."""
    D = T.load(cpath)
    rng = np.random.default_rng(SEED_SELF)
    u = K.s1_curve(D)
    u = u / np.linalg.norm(u)
    delta, b = geometry(D)
    y, ly = D["y"], np.log(D["y"])
    M0 = D["M"][rng.permutation(len(y))]
    amp = 0.05 * np.sqrt(15)
    kern = np.exp(-delta / 0.10)
    near = delta <= R_NEAR
    c0 = s1_size(D, u)
    print(f"self-test on C's {len(y)} shapes, profiles shuffled; NEAR {near.sum()}, "
          f"INTERIOR {((b >= R_INT) & ~near).sum()}; seed {SEED_SELF}")
    print(f"  per-curve noise of one profile bin (sd over curves, mean of the 15 bins): {M0.std(0).mean():.2f}")
    print(f"  c0 (C's real S1c curve per residual sd of log y, along u) = {c0:.4f}; concentration size = {0.5 * c0:.4f}")
    worlds = [("none", M0),
              ("linear in log y, S1-sized", M0 + amp * np.outer((ly - ly.mean()) / ly.std(), u)),
              ("steep in y alone at the bottom of the map, 2x", M0 + 2 * amp * np.outer(np.exp(-(y - RHO.imag) / 0.08), u))]
    worlds += [(f"corners, k = {k}", M0 - k * amp * np.outer(kern, u)) for k in (1, 2, 3, 10)]
    ctl = [np.log(D["N"]), np.log(D["reg"]), ly]
    for name, M in worlds:
        planted = float(((M - M0)[near].mean(0) - (M - M0)[~near].mean(0)) @ u)
        zp, proj, sdp, zr, r = cont_proj(M, near.astype(float), ctl, u, rng, f"world: {name}")
        print(f"      planted NEAR-minus-rest along S1 {planted:+.4f};  decision: {decide(zp, proj, sdp, c0)}")
        if name.startswith("steep"):
            base = K.spline
            K.spline = lambda x, k_int=11, deg=3: base(x, k_int, deg)
            try:
                cont_proj(M, near.astype(float), ctl, u, rng, "   the same, 11 knots")
            finally:
                K.spline = base
    print("  power on a set of P's size (random subsamples of 16,973 of C's curves; the same planted worlds):")
    for k in (0, 2, 3, 10):
        for rep in range(2):
            i = rng.choice(len(y), 16973, replace=False)
            M = M0[i] - k * amp * np.outer(kern[i], u)
            planted = float(((M - M0[i])[near[i]].mean(0) - (M - M0[i])[~near[i]].mean(0)) @ u)
            zp, proj, sdp, zr, r = cont_proj(M, near[i].astype(float), [c[i] for c in ctl], u, rng,
                                             f"P-sized subsample, corners k = {k} (draw {rep + 1})")
            print(f"      planted along S1 {planted:+.4f};  decision: {decide(zp, proj, sdp, c0)}")
    print("  the recorded parts (Q2, Q3) on the shuffled profiles with no planted effect, to exercise the code:")
    q2(dict(D, M=M0), rng, u, "self-test, no effect")


def run(which, paths):
    if which == "C":
        D = T.load(paths[0])
        rng = np.random.default_rng(SEED_C)
        Dc = D
        tag = "set C, secondary: decides nothing"
    else:
        D = load_P(paths[0])
        Dc = T.load(paths[1])
        rng = np.random.default_rng(SEED_P)
        tag = "set P, deciding"
    u = K.s1_curve(Dc)
    u = u / np.linalg.norm(u)
    c0 = s1_size(Dc, u)
    delta, b = geometry(D)
    near = delta <= R_NEAR
    inter = (b >= R_INT) & ~near
    print(f"{tag}: {len(D['N'])} curves, conductors {int(D['N'].min())}-{int(D['N'].max())}; NEAR {near.sum()} "
          f"({near.mean():.1%}), INTERIOR {inter.sum()} ({inter.mean():.1%}), rest {(~near & ~inter).sum()}; "
          f"bars {BAR[2]:.2f} / {BAR[3]:.2f} / {BAR[5]:.2f}; c0 = {c0:.4f} (from set C)")
    q1(D, rng, u, c0, tag)
    q2(D, rng, u, tag)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "selftest":
        selftest(a[1])
    else:
        run(a[0], a[1:])
