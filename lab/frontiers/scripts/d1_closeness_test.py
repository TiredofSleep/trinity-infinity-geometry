"""Direction 1, extend 5: the registered closeness tests of D1_REGISTRATION_CLOSENESS.md, run as registered.

  python d1_closeness_test.py C  C.npz RAW_DIR LO HI                 C1, C2, C1b, C2b, rho, S1c on Cremona's set C
  python d1_closeness_test.py P  P.npz C.npz                         gates, then P1, P1t, P2, P3 on the prime set P

C.npz is D1's held-out npz (d1_traces_heldout.py), RAW_DIR the curvedata blocks LO..HI-1 it was built from (for the
exact minimal discriminants). P.npz comes from d1_traces_prime.py. Seed 20261233.
Binned tests: d1_registered_test.test, unchanged (terciles inside strata, 2,000 shuffles inside strata).
Continuous tests: per bin, least squares of the profile on smooth controls plus the tested variable (in logs, linear);
controls = cubic B-splines with 7 interior knots at quantiles, plus products of the controls' linear and quadratic
terms; statistic = RMS over bins of coefficient x sd(residual tested variable); null = 2,000 permutations of that
residual. An HC0 Wald chi-square (15 df) is printed beside it for reference.
"""
import ast
import os
import sys

import numpy as np
from scipy.interpolate import BSpline
from scipy.stats import chi2, norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T  # noqa: E402

SEED, NPERM = 20261233, 2000


def disc(a):
    a1, a2, a3, a4, a6 = a
    b2, b4, b6 = a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    return -b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 * b6 + 9 * b2 * b4 * b6     # exact integers


def logdisc_cremona(raw, lo, hi, labels):
    lab, ld = [], []
    for k in range(lo, hi):
        with open(os.path.join(raw, f"cd{k}"), encoding="utf-8") as f:
            for line in f:
                c = line.split()
                if len(c) > 45 and c[28] == "2" and c[2] == "1":
                    dd = disc(ast.literal_eval(c[10]))
                    assert dd != 0
                    lab.append(c[0])
                    ld.append(np.log(abs(float(dd))))
    assert lab == labels, "curve order differs from the npz"
    return np.array(ld)


def spline(x, k_int=7, deg=3):
    qs = np.quantile(x, np.linspace(0, 1, k_int + 2))
    lo, hi, inner = qs[0], qs[-1], np.unique(qs[1:-1])
    t = np.r_[[lo] * (deg + 1), inner, [hi] * (deg + 1)]
    return BSpline.design_matrix(np.clip(x, lo, hi), t, deg).toarray()[:, 1:]   # the basis sums to 1


def design(controls):
    cols = [np.ones((len(controls[0]), 1))] + [spline(c) for c in controls]
    zs = [(c - c.mean()) / c.std() for c in controls]
    for i in range(len(zs)):
        for j in range(i + 1, len(zs)):
            cols.append(np.column_stack([zs[i] * zs[j], zs[i] ** 2 * zs[j], zs[i] * zs[j] ** 2]))
    return np.hstack(cols)


def orth(X):
    U, s, _ = np.linalg.svd(X, full_matrices=False)
    return U[:, s > s.max() * 1e-10]


def cont_test(M, t, controls, rng, name):
    Q = orth(design(controls))
    tt = t - Q @ (Q.T @ t)
    Mt = M - Q @ (Q.T @ M)
    ss, sd = tt @ tt, tt.std()
    beta = (tt @ Mt) / ss
    curve = beta * sd
    obs = float(np.sqrt((curve ** 2).mean()))
    null = np.empty(NPERM)
    for s in range(0, NPERM, 50):
        P = rng.permuted(np.tile(tt, (50, 1)), axis=1)
        null[s:s + 50] = np.sqrt((((P @ Mt) / ss * sd) ** 2).mean(1))
    z, p = (obs - null.mean()) / null.std(), (1 + int((null >= obs).sum())) / (NPERM + 1)
    E = Mt - np.outer(tt, beta)
    V = (E * (tt ** 2)[:, None]).T @ E / ss ** 2
    W = float(beta @ np.linalg.solve(V, beta))
    zw = norm.isf(max(chi2.sf(W, 15), 1e-300))
    print(f"  {name:72s} observed {obs:.4f}  null {null.mean():.4f} +- {null.std():.4f}  z {z:6.1f}  p {p:.4f}"
          f"   [Wald chi2(15) {W:8.1f}, z {zw:5.1f}; residual sd {sd:.3f} of {t.std():.3f}]", flush=True)
    return z, curve


def labels(v, fixed):
    n = len(v)
    strata = np.zeros(n, np.int64)
    for s, k in fixed:
        strata = strata * k + T.q(s, k)
    order = np.argsort(strata, kind="stable")
    groups = np.split(order, np.flatnonzero(np.diff(strata[order])) + 1)
    lab = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab[g] = T.q(v[g], 3)
    return lab, strata, order


def curve_of(M, lab):
    top, bot = (lab == 2).astype(float), (lab == 0).astype(float)
    return (top @ M) / top.sum() - (bot @ M) / bot.sum()


def test_proj(D, rng, name, v, fixed, u):
    """D1's binned test with the statistic replaced by the projection of the difference curve on the unit vector u"""
    M = D["M"]
    lab, strata, order = labels(v, fixed)
    obs = float(curve_of(M, lab) @ u)
    null = np.empty(T.NULLS)
    L = np.empty(len(v), np.int64)
    for i in range(T.NULLS):
        L[order] = lab[np.lexsort((rng.random(len(v)), strata))]
        null[i] = curve_of(M, L) @ u
    z, p = (obs - null.mean()) / null.std(), (1 + int((null >= obs).sum())) / (T.NULLS + 1)
    print(f"  {name:66s} observed {obs:+.4f}  null {null.mean():+.4f} +- {null.std():.4f}  z {z:6.1f}  p {p:.4f}",
          flush=True)
    return z


def s1_curve(D):
    lab, _, _ = labels(D["y"], [(D["N"], 10), (D["reg"], 5)])
    return curve_of(D["M"], lab)


def fmt(c):
    return " ".join(f"{v:+.3f}" for v in c)


def run_C(args):
    D = T.load(args[0])
    Z = np.load(args[0])
    lD = logdisc_cremona(args[1], int(args[2]), int(args[3]), [str(x) for x in Z["label"]])
    N, M, reg, y, lval, om = D["N"], D["M"], D["reg"], D["y"], D["lval"], D["omega"]
    A = np.sqrt(reg) / y
    kap = A / lD
    lN, lR, ly, lk, lL, lO = np.log(N), np.log(reg), np.log(y), np.log(kap), np.log(lval), np.log(om)
    print(f"Set C: {len(N)} rank-2 class representatives, conductors {int(N.min())}-{int(N.max())}; "
          f"log|disc| from exact a-invariants, range {lD.min():.1f}-{lD.max():.1f}")
    dec = T.q(N, 10)
    sp = lambda a, b: np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0, 1]
    print(f"  Spearman inside conductor tenths (mean): log y vs log kappa {np.mean([sp(ly[dec == d], lk[dec == d]) for d in range(10)]):+.3f};"
          f" log A vs log log|disc| {np.mean([sp(np.log(A)[dec == d], np.log(lD)[dec == d]) for d in range(10)]):+.3f}")
    d_s1 = s1_curve(D)
    u = d_s1 / np.linalg.norm(d_s1)
    print("  S1 difference curve on C (top - bottom y tercile, conductor 10 x regulator 5): " + fmt(d_s1))
    rng = np.random.default_rng(SEED)
    C10 = (N, 10)
    print("\nS1c (claudechat's check: S1 with no bins)")
    z_s1c, c1 = cont_test(M, ly, [lN, lR], rng, "S1c  log y | s(log N), s(log Reg)")
    z_s1c2, c2 = cont_test(M, ly, [lN, lR, lL], rng, "S1c' log y | s(log N), s(log Reg), s(log L*)")
    print(f"    curve per sd of log y (first): {fmt(c1)}\n    correlation with the binned S1 curve: "
          f"{np.corrcoef(c1, d_s1)[0, 1]:+.3f} (first), {np.corrcoef(c2, d_s1)[0, 1]:+.3f} (with L*)")
    print("\nC1 (decides half 2: at fixed closeness, raw elongation adds nothing)")
    z1, cc1 = cont_test(M, ly, [lN, lR, lk], rng, "C1   log y | s(log N), s(log Reg), s(log kappa)")
    z1s = T.test(D, rng, "C1s  y | conductor (10), regulator (5), kappa (10)", y, [C10, (reg, 5), (kap, 10)])
    print(f"    C1 curve per sd: {fmt(cc1)}; correlation with S1 curve {np.corrcoef(cc1, d_s1)[0, 1]:+.3f}")
    print("\nC2 (decides half 1: the effect tracks closeness)")
    z2, cc2 = cont_test(M, lk, [lN, lR, ly], rng, "C2   log kappa | s(log N), s(log Reg), s(log y)")
    z2s = T.test(D, rng, "C2s  kappa | conductor (10), regulator (5), y (10)", kap, [C10, (reg, 5), (y, 10)])
    r2 = float(np.corrcoef(cc2, d_s1)[0, 1])
    print(f"    C2 curve per sd: {fmt(cc2)}; correlation with S1 curve {r2:+.3f} (half 1 needs <= -0.5)")
    print("\nC1b, C2b (recorded): the same with s(log L*) and s(log Omega) added")
    z1b, _ = cont_test(M, ly, [lN, lR, lk, lL, lO], rng, "C1b  log y | s(log N, log Reg, log kappa, log L*, log Omega)")
    z2b, cc2b = cont_test(M, lk, [lN, lR, ly, lL, lO], rng, "C2b  log kappa | s(log N, log Reg, log y, log L*, log Omega)")
    print(f"    C2b curve correlation with S1 curve {np.corrcoef(cc2b, d_s1)[0, 1]:+.3f}")

    print("\nrho (recorded): log A and log log|disc| together, controls s(log N), s(log Reg); projections on the S1 curve")
    Q = orth(design([lN, lR]))
    R = np.column_stack([np.log(A), np.log(lD)])

    def fit(idx):
        Qi = orth(design([lN[idx], lR[idx]])) if idx is not None else Q
        Ri = R if idx is None else R[idx]
        Mi = M if idx is None else M[idx]
        Rt, Mt = Ri - Qi @ (Qi.T @ Ri), Mi - Qi @ (Qi.T @ Mi)
        B = np.linalg.lstsq(Rt, Mt, rcond=None)[0]
        a, d = float(B[0] @ u), float(B[1] @ u)
        return -d / a, a, d
    r0, a0, d0 = fit(None)
    boots = np.array([fit(rng.integers(0, len(N), len(N)))[0] for _ in range(200)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"  log A part {a0:+.4f}, log log|disc| part {d0:+.4f}  ->  rho = {r0:+.3f}, 95% bootstrap interval "
          f"[{lo:+.3f}, {hi:+.3f}]  (1 = pure closeness, 0 = pure elongation)")

    h2 = "HOLDS (z < 2)" if z1 < 2 else "FAILS (z >= 3)" if z1 >= 3 else "NOT DECIDED (2 <= z < 3)"
    if z2 >= 3 and r2 <= -0.5:
        h1 = "HOLDS (z >= 3, curve correlation <= -0.5)"
    elif z2 < 2 or (z2 >= 3 and r2 >= 0):
        h1 = "FAILS" + (" (z < 2)" if z2 < 2 else " (z >= 3 but the curve does not match S1's)")
    else:
        h1 = "NOT DECIDED"
    hold2, hold1 = h2.startswith("HOLDS"), h1.startswith("HOLDS")
    fail2, fail1 = h2.startswith("FAILS"), h1.startswith("FAILS")
    if hold1 and hold2:
        reading = "Brayden's reading HOLDS: the shape effect is a closeness effect"
    elif fail2 and hold1:
        reading = "both variables carry part"
    elif fail2 and fail1:
        reading = "it is raw elongation, not closeness"
    elif hold2 and fail1:
        reading = "this set cannot split them"
    else:
        reading = "not decided"
    s1c = ("answered (z >= 5 both ways)" if min(z_s1c, z_s1c2) >= 5 else
           "a binning artefact (z < 3 both ways)" if max(z_s1c, z_s1c2) < 3 else "in between")
    print(f"\nDECISIONS (as registered): half 2 {h2}; half 1 {h1}; reading: {reading}.")
    print(f"S1c reading (registered): the binning worry is {s1c}.")


def run_P(args):
    import json
    Zp = np.load(args[0])
    n_ok = len(Zp["N"])
    drop = [json.loads(str(s)) for s in Zp["dropped"]]
    n_all = n_ok + len(drop)
    sha = Zp["sha"]
    sq = np.round(np.sqrt(np.clip(sha, 0, None))) ** 2
    sha_bad = (np.abs(sha - sq) > 1e-3 * np.maximum(sq, 1)) | (sq == 0)
    disc_bad = int((~Zp["disc_ok"]).sum()) + sum(1 for d in drop if not d["disc_ok"])
    fails = len(drop) + int((sha_bad | ~Zp["disc_ok"]).sum())
    print(f"Set P: {n_all} classes; without two independent points {len(drop)}; |disc| != N {disc_bad}; "
          f"Sha not within 1e-3 of a square {int(sha_bad.sum())}; Sha values {sorted(set(sq[~sha_bad].astype(int)))}")
    if fails > 0.02 * n_all:
        print(f"GATE FAILED: {fails} of {n_all} curves fail a gate (> 2%). Nothing is run.")
        return
    keep = ~sha_bad & Zp["disc_ok"]
    D = T.load(args[0])
    D = {k: v[keep] for k, v in D.items()}
    lD = np.array([np.log(abs(float(disc(ast.literal_eval(s))))) for s in Zp["ai"]])[keep]
    N, M, reg, y, lval = D["N"], D["M"], D["reg"], D["y"], D["lval"]
    kap = (np.sqrt(reg) / y) / lD
    print(f"  gates passed; {len(N)} curves used, conductors {int(N.min())}-{int(N.max())}; "
          f"largest |log|disc| - log N| {np.abs(lD - np.log(N)).max():.1e}")
    Dc = T.load(args[1])
    d_s1 = s1_curve(Dc)
    u = d_s1 / np.linalg.norm(d_s1)
    rng = np.random.default_rng(SEED + 1)
    C10 = (N, 10)
    print("\nP1, P1t (fresh replication of S1; expected z about 1 and 1.7 at C's effect size)")
    zp1 = T.test(D, rng, "P1   y | conductor (10), regulator (5)", y, [C10, (reg, 5)])
    zp1t = test_proj(D, rng, "P1t  P1's curve projected on C's S1 curve", y, [C10, (reg, 5)], u)
    d_p = s1_curve(D)
    print(f"    P's S1 curve: {fmt(d_p)}\n    C's S1 curve: {fmt(d_s1)}\n    correlation {np.corrcoef(d_p, d_s1)[0, 1]:+.3f}")
    print("\nP2 (the words, with the regulator free; the words predict z < 2, I expected z >= 3)")
    zp2s = T.test(D, rng, "P2s  y | conductor (10), kappa (10)", y, [C10, (kap, 10)])
    zp2, _ = cont_test(M, np.log(y), [np.log(N), np.log(kap)], rng, "P2   log y | s(log N), s(log kappa)")
    print("\nP3 (mine: fresh replication of the regulator results)")
    zr1 = T.test(D, rng, "R1   regulator | conductor", reg, [C10])
    zr3 = T.test(D, rng, "R3   regulator | conductor, leading value (5)", reg, [C10, (lval, 5)])
    zr4 = T.test(D, rng, "R4   leading value | conductor, regulator (5)", lval, [C10, (reg, 5)])
    dP, _ = T.diff_curve(D)
    dC, _ = T.diff_curve(Dc)
    rr = float(np.corrcoef(dP, dC)[0, 1])
    print(f"    R1 difference curve, correlation P vs C: {rr:+.3f} (I expected >= 0.8)")
    rep = "REPLICATES" if (zp1 >= 3 or zp1t >= 2) else "NOT REPLICATED AT THIS POWER (not a kill)"
    print(f"\nRECORDED (as registered): S1 on fresh prime conductors {rep}; P2 z {zp2:.1f} continuous, {zp2s:.1f} binned "
          f"(the words: < 2); P3 R1 {zr1:.1f}, R3 {zr3:.1f}, R4 {zr4:.1f} (expected >= 5, >= 3, >= 5), curve r {rr:+.3f}.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "C":
        run_C(a[1:])
    elif a[0] == "P":
        run_P(a[1:])
