"""Set W's power calculation, part 1: the noise of the shape test, measured on opened data (Cremona's conductors below
500,000: sets S, F and C; no trace of set W exists when this runs).

For a group of curves, the shape effect is the registered no-bins S1 slope (log y | s(log N), s(log Reg), fitted
inside the group), projected on u and scaled by c (d1_szpiro_lib.directions: u_C and c = 0.5023 for S and F; for C,
u_SF and C's curve along it). Its residual-permutation sd is, exactly up to the permutation's own noise,
    sd = sqrt(sum m^2 / (n - 1)) / (c sqrt(sum tt^2)),
with tt the residual of log y after the controls and m the residual profile projected on u. So the sd needs two
things: the spread of the shape inside the group (sum tt^2, which set W's points give before any trace exists) and
the profile noise sigma_m = rms(m) / c, which only traces give. This script measures sigma_m on opened data, checks
the formula against 2,000 permutations, and prints how sigma_m moves with the conductor, for scaling to set W.
It also prints the opened estimates the registration quotes (exploratory: they decide nothing).
Seed 20261257.
Usage: python d1w_power_calib.py S.npz RAW_S 1 10 F.npz RAW_F 10 20 C.npz RAW_C 20 50 LP_S LP_F LP_C1,LP_C2
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_posthoc_mechanism as PL  # noqa: E402
import d1_szpiro_lib as Z  # noqa: E402

L = np.log
PL.rng = np.random.default_rng(20261257)


def pieces(D, t, u, c):
    """tt, ss, m (residual profile on u, in ratio units) inside the group D."""
    Q = K.orth(K.design([L(D["N"]), L(D["reg"])]))
    tt = t - Q @ (Q.T @ t)
    Mt = D["M"] - Q @ (Q.T @ D["M"])
    return tt, float(tt @ tt), (Mt @ u) / c, Q.shape[1]


def groups(D):
    g0 = D["g0k"]
    return {"all": np.ones(len(g0), bool), "G0 (every generator on the identity components, torsion allowed)": g0,
            "G1 (a generator off somewhere)": ~g0, "T1 (every Tamagawa number 1)": D["tam1"],
            "T2 and G0 (Tamagawa > 1, generators on the identity anyway)": g0 & ~D["tam1"],
            "|Delta|/N = 1": np.isclose(D["logm"], 0.0), "|Delta|/N = 4": np.isclose(D["logm"], L(4.0))}


def main():
    a = sys.argv[1:]
    sets = {"S": Z.read(*a[0:4]), "F": Z.read(*a[4:8]), "C": Z.read(*a[8:12])}
    for (k, D), lp in zip(sets.items(), a[12:15]):
        PL.attach(D, lp.split(","))
    U = Z.directions(sets)
    print("THE FORMULA AGAINST THE PERMUTATIONS, AND THE OPENED ESTIMATES (ratio units: 1 = the effect on all of C)")
    print("  sigma_m = rms of the residual profile on u / c;  sd_t = rms of the residual log y;  per-curve = sigma_m/sd_t")
    pool = {}
    for k, D in sets.items():
        u, c = U[k]
        print(f" set {k}")
        for gname, m in groups(D).items():
            S = Z.sub(D, m)
            n = int(m.sum())
            if n < 300:
                print(f"  {gname:62s} n {n:6d}  (fewer than 300)")
                continue
            tt, ss, mm, p = pieces(S, L(S["y"]), u, c)
            sig = float(np.sqrt(mm @ mm / (n - 1)))
            sd_f = sig / np.sqrt(ss)
            r, sd_p, mu = PL.partial(S, L(S["y"]), [], u, c)
            print(f"  {gname:62s} n {n:6d}  ratio {r:+.2f}  sd: permutations {sd_p:.3f}, formula {sd_f:.3f}  "
                  f"sigma_m {sig:.2f}  sd_t {np.sqrt(ss / n):.4f}  per-curve {sig / np.sqrt(ss / n):.1f}", flush=True)
            pool.setdefault(gname, []).append((r, sd_p, n))
    print("\n pooled over S, F and C (inverse-variance weights)")
    for gname, v in pool.items():
        r, s, n = (np.array([t[i] for t in v]) for i in range(3))
        w = 1 / s ** 2
        print(f"  {gname:62s} n {int(n.sum()):6d}  ratio {np.dot(r, w) / w.sum():+.2f} +- {1 / np.sqrt(w.sum()):.2f}")
    print("\nTHE PROFILE NOISE AGAINST THE CONDUCTOR (all curves of each set, residual profile on u_C / 0.5023)")
    xs, ys, ws = [], [], []
    for k, D in sets.items():
        tt, ss, mm, p = pieces(D, L(D["y"]), U["S"][0], Z.C0)
        e = np.quantile(D["N"], np.linspace(0, 1, 6))
        for i in range(5):
            sel = (D["N"] >= e[i]) & (D["N"] <= e[i + 1])
            s2 = float((mm[sel] ** 2).mean())
            xs.append(float(np.median(L(D["N"][sel])))), ys.append(s2), ws.append(int(sel.sum()))
            print(f"  {k}: N in [{e[i]:9.0f}, {e[i + 1]:9.0f}]  n {int(sel.sum()):6d}  median log N {xs[-1]:.3f}  "
                  f"sigma_m {np.sqrt(s2):.2f}")
    xs, ys, ws = np.array(xs), np.array(ys), np.array(ws, float)
    A = np.column_stack([np.ones_like(xs), xs])
    coef = np.linalg.lstsq(A * np.sqrt(ws)[:, None], ys * np.sqrt(ws), rcond=None)[0]
    print(f"  weighted fit: sigma_m^2 = {coef[0]:+.1f} {coef[1]:+.2f} log N;  at log N = 13.3 (N 600,000): "
          f"{np.sqrt(coef[0] + coef[1] * 13.3):.2f};  at log N = 14.5 (N 2,000,000): {np.sqrt(coef[0] + coef[1] * 14.5):.2f}")
    print("\nDOSE-RESPONSE TERCILES ON OPENED DATA (as in d1_posthoc_mechanism.txt; G1 only) and the per-curve noise inside")
    for k, D in sets.items():
        u, c = U[k]
        m = D["pd"] & ~D["g0k"]
        e = np.quantile(D["rho"][m], [0, 1 / 3, 2 / 3, 1])
        for i in range(3):
            mm_ = m & (D["rho"] >= e[i]) & ((D["rho"] < e[i + 1]) if i < 2 else (D["rho"] <= e[i + 1]))
            S = Z.sub(D, mm_)
            tt, ss, mm, p = pieces(S, L(S["y"]), u, c)
            n = int(mm_.sum())
            sig = float(np.sqrt(mm @ mm / (n - 1)))
            print(f"  {k} tercile {i + 1}: n {n:6d}  sigma_m {sig:.2f}  sd_t {np.sqrt(ss / n):.4f}  formula sd "
                  f"{sig / np.sqrt(ss):.3f}")


if __name__ == "__main__":
    main()
