"""Direction 1: Brayden's two questions of 2026-12-24 (exploratory, on opened data, decides nothing; asked before any of
this ran, and answered before the Szpiro test is registered).
 (1) Plot the shape-effect size against Szpiro's ratio minus 1, in fine steps, separately for each conductor range. Does
     it fade smoothly or jump? If it fades, fit the exponent and try a scaling collapse.
 (2) Alternative: is the effect carried by bad-prime structure? Split the curves above ratio 1 by whether both
     generators land on the simplest (identity) component at every bad prime. If the effect is absent there too, that
     is the explanation.

Sets: S = Cremona blocks 1-9 (N 1e4-1e5), F = blocks 10-19 (1e5-2e5, the first look), C = blocks 20-49 (2e5-5e5, held
out), P = the prime set (all at ratio 1).
Effect: the registered S1 measure without bins (log y | s(log N), s(log Reg)), its slope projected on a fixed unit
curve u, divided by c, what an effect of C's size gives along u. For S, F and P, u is C's curve and c = 0.5023 (as
registered). For C, u is the pooled curve of S and F, so it is independent of C, and c = (C's curve) . u. So a ratio
of 1 means "as large as on all of C". Residual permutations: 2000; seed 20261253.
Szpiro's ratio from Cremona's own valuations: |Delta|/N = prod p^(v_p(Delta) - v_p(N)) = prod p^(m_p - 1) (Ogg's
formula; m_p = the number of components of the fibre at p), checked against the a-invariants. sigma - 1 =
log(|Delta|/N) / log N, so it can only take the values log m / log N for whole m >= 1.
On the identity component at p: the generator's reduction mod p is the point at infinity or a nonsingular point. Cremona
writes a point as [X:Y:Z] with x = X/Z^2, y = Y/Z^3 (found when the first run's check, x = X/Z, failed). Only
primes with Tamagawa number > 1 can put a point elsewhere. Every generator is first checked to lie on its curve.
Usage: python d1_posthoc_szpiro2.py S.npz RAW_S 1 10 F.npz RAW_F 10 20 C.npz RAW_C 20 50 P.npz OUT.npz
"""
import ast
import math
import os
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import curve_fit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_small_test as Sm  # noqa: E402
import d1_symmetric_test as Sy  # noqa: E402

C0 = 0.5023
NB = {"S": 8, "F": 8, "C": 16}
L = np.log
rng = np.random.default_rng(20261253)
Sm.NNULL = 2000


def on_curve(a, P):
    a1, a2, a3, a4, a6 = a
    x, y = Fraction(P[0], P[2] ** 2), Fraction(P[1], P[2] ** 3)        # Cremona's [X:Y:Z]: x = X/Z^2, y = Y/Z^3
    return y * y + a1 * x * y + a3 * y == x ** 3 + a2 * x * x + a4 * x + a6


def on_identity(a, P, p):
    a1, a2, a3, a4, a6 = a
    X, Y, Z = P
    if Z % p == 0:
        return True                                                  # reduces to the point at infinity
    zi = pow(Z, -1, p)
    x, y = X * zi * zi % p, Y * zi ** 3 % p
    assert (y * y + a1 * x * y + a3 * y - (x ** 3 + a2 * x * x + a4 * x + a6)) % p == 0
    return not ((2 * y + a1 * x + a3) % p == 0 and (3 * x * x + 2 * a2 * x + a4 - a1 * y) % p == 0)


def read(npz, raw, lo, hi):
    D = T.load(npz)
    labels = [str(s) for s in np.load(npz)["label"]]
    rows = []
    for k in range(int(lo), int(hi)):
        with open(os.path.join(raw, f"cd{k}"), encoding="utf-8") as f:
            for line in f:
                c = line.split()
                if len(c) > 45 and c[28] == "2" and c[2] == "1":
                    rows.append(c)
    assert [c[0] for c in rows] == labels, "curve order differs from the npz"
    logm, g0, tam1, off, tors = [], [], [], [], []
    for c in rows:
        N, a = int(c[9]), ast.literal_eval(c[10])
        bad, tam, vN, vD = (ast.literal_eval(c[i]) for i in (20, 21, 25, 26))
        gens = ast.literal_eval(c[32])
        assert len(gens) == 2 and all(on_curve(a, P) for P in gens)
        m = 1
        for p, x, y in zip(bad, vN, vD):
            assert y >= x
            m *= p ** (y - x)
        assert abs(K.disc(a)) == N * m, "Ogg's formula fails against the a-invariants"
        n_off = sum(not on_identity(a, P, p) for p, cp in zip(bad, tam) if cp > 1 for P in gens)
        logm.append(math.log(m)), g0.append(n_off == 0), tam1.append(all(cp == 1 for cp in tam)), off.append(n_off)
        tors.append(int(c[35]))
    D["logm"], D["g0"], D["tam1"], D["off"], D["tors"] = (np.array(v) for v in (logm, g0, tam1, off, tors))
    D["s1"] = D["logm"] / L(D["N"])                                   # sigma - 1
    return D


def sub(D, m):
    return {k: v[m] for k, v in D.items()}


def ratio(D, u, c):
    beta, nb = Sm.continuous(D, L(D["y"]), [L(D["N"]), L(D["reg"])], rng)
    pj = nb @ u
    return float(beta @ u) / c, float(pj.std()) / c, float(pj.mean()) / c


def show(name, D, u, c):
    r, sd, mu = ratio(D, u, c)
    print(f"  {name:58s} n {len(D['N']):6d}  ratio {r:+.2f} +- {sd:.2f}  z {(r - mu) / sd:+5.2f}", flush=True)
    return r, sd


a = sys.argv[1:]
sets = {"S": read(*a[0:4]), "F": read(*a[4:8]), "C": read(*a[8:12])}
P = Sy.load_P(a[12])
P["s1"] = np.zeros(len(P["N"]))
out_path = a[13]
for k, D in sets.items():
    print(f"{k}: {len(D['N'])} curves, N {int(D['N'].min())}-{int(D['N'].max())}; every generator on its curve, Ogg's formula "
          f"exact; sigma = 1 on {(D['logm'] == 0).sum()}; |Delta|/N = 2: {(np.abs(D['logm'] - L(2)) < 1e-9).sum()}, "
          f"3: {(np.abs(D['logm'] - L(3)) < 1e-9).sum()}, 4: {(np.abs(D['logm'] - L(4)) < 1e-9).sum()}; "
          f"smallest sigma - 1 above 0: {D['s1'][D['s1'] > 0].min():.4f}")
beta_C, _ = Sm.continuous(sets["C"], L(sets["C"]["y"]), [L(sets["C"]["N"]), L(sets["C"]["reg"])], np.random.default_rng(0))
u_C = beta_C / np.linalg.norm(beta_C)
SF = {k: np.concatenate([sets["S"][k], sets["F"][k]]) for k in ("N", "M", "reg", "y")}
beta_SF, _ = Sm.continuous(SF, L(SF["y"]), [L(SF["N"]), L(SF["reg"])], np.random.default_rng(0))
u_SF = beta_SF / np.linalg.norm(beta_SF)
c_SF = float(beta_C @ u_SF)
U = {"S": (u_C, C0), "F": (u_C, C0), "C": (u_SF, c_SF)}
print(f"directions: u_C vs u_SF {float(u_C @ u_SF):+.3f}; C's curve along u_SF {c_SF:.4f} (its own size along u_C: {C0})")

print("\n(1) THE SHAPE EFFECT AGAINST SIGMA - 1 (sigma = 1 first, then equal-count bins of the curves above 1)")
bins = []
for k, D in sets.items():
    u, c = U[k]
    print(f" set {k}")
    r, sd = show("sigma = 1", sub(D, D["logm"] == 0), u, c)
    bins.append((k, 0.0, 0.0, r, sd, int((D["logm"] == 0).sum()), 0.0))
    up = D["s1"] > 0
    edges = np.quantile(D["s1"][up], np.linspace(0, 1, NB[k] + 1))
    for i in range(NB[k]):
        m = up & (D["s1"] >= edges[i]) & ((D["s1"] < edges[i + 1]) if i < NB[k] - 1 else (D["s1"] <= edges[i + 1]))
        x, xm = float(np.median(D["s1"][m])), float(np.median(D["logm"][m]))
        r, sd = show(f"sigma - 1 in [{edges[i]:.3f}, {edges[i + 1]:.3f}]  median {x:.3f}, median log m {xm:.2f}",
                     sub(D, m), u, c)
        bins.append((k, x, xm, r, sd, int(m.sum()), float(np.median(L(D["N"][m])))))
r, sd = show("set P (all sigma = 1)", P, u_C, C0)
bins.append(("P", 0.0, 0.0, r, sd, len(P["N"]), float(np.median(L(P["N"])))))

print("\n    the smallest steps, pooled over S, F and C (inverse-variance weights of the per-set ratios)")
steps = [("|Delta|/N = 1 (sigma = 1)", 1, 1), ("|Delta|/N = 2", 2, 2), ("|Delta|/N = 3", 3, 3), ("|Delta|/N = 4", 4, 4),
         ("|Delta|/N in 5-9", 5, 9), ("|Delta|/N in 10-31", 10, 31), ("|Delta|/N in 32-255", 32, 255),
         ("|Delta|/N >= 256", 256, 1e30)]
for name, lo_m, hi_m in steps:
    rs, ws, ns = [], [], 0
    for k, D in sets.items():
        m = (D["logm"] > L(lo_m) - 1e-9) & (D["logm"] < L(hi_m) + 1e-9)
        if m.sum() >= 300:
            r, sd, _ = ratio(sub(D, m), *U[k])
            rs.append(r), ws.append(1 / sd ** 2)
            ns += int(m.sum())
    rp, sp = float(np.dot(rs, ws) / np.sum(ws)), float(1 / np.sqrt(np.sum(ws)))
    print(f"  {name:28s} n {ns:6d}  pooled ratio {rp:+.2f} +- {sp:.2f}  ({len(rs)} sets with at least 300 curves)")

print("\n    fits on the bins above 1 (each set and all together): ratio = A (sigma - 1)^alpha")
B = [b for b in bins if b[0] != "P" and b[1] > 0]
for k in ("S", "F", "C", "all"):
    pts = [b for b in B if k == "all" or b[0] == k]
    x, y, s = (np.array([b[i] for b in pts]) for i in (1, 3, 4))
    try:
        (A, al), cov = curve_fit(lambda t, A, al: A * t ** al, x, y, p0=(1.5, 0.2), sigma=s, absolute_sigma=True)
        chi = float((((y - A * x ** al) / s) ** 2).sum())
        print(f"  {k:3s}: A {A:.2f} +- {np.sqrt(cov[0, 0]):.2f}, alpha {al:+.2f} +- {np.sqrt(cov[1, 1]):.2f}; chi2 {chi:.1f} "
              f"on {len(x) - 2} degrees of freedom")
    except RuntimeError as e:
        print(f"  {k:3s}: fit failed ({e})")

print("\n    scaling collapse: x_beta = log(|Delta|/N) / (log N)^beta  (beta = 1: sigma - 1; beta = 0: log(|Delta|/N))")
print("    one common curve, ratio = c0 + c1 log x + c2 (log x)^2, fitted to the bins of S, F and C together")
for beta in np.round(np.arange(-0.5, 2.01, 0.25), 2):
    x = np.array([b[2] / b[6] ** beta for b in B])
    y, s = np.array([b[3] for b in B]), np.array([b[4] for b in B])
    X = np.column_stack([np.ones_like(x), L(x), L(x) ** 2]) / s[:, None]
    coef = np.linalg.lstsq(X, y / s, rcond=None)[0]
    chi = float(((y / s - X @ coef) ** 2).sum())
    print(f"  beta {beta:+.2f}: chi2 {chi:6.1f} on {len(x) - 3} degrees of freedom")

print("\n(2) ABOVE RATIO 1: ARE BOTH GENERATORS ON THE IDENTITY COMPONENT AT EVERY BAD PRIME?")
groups = [("all above 1", lambda D: D["s1"] > 0),
          ("G0: both generators on the identity component everywhere", lambda D: (D["s1"] > 0) & D["g0"]),
          ("   G0 with every Tamagawa number 1 (automatic)", lambda D: (D["s1"] > 0) & D["g0"] & D["tam1"]),
          ("   G0 with a Tamagawa number > 1 (they land there anyway)", lambda D: (D["s1"] > 0) & D["g0"] & ~D["tam1"]),
          ("G1: a generator off the identity component somewhere", lambda D: (D["s1"] > 0) & ~D["g0"]),
          ("G0, trivial torsion", lambda D: (D["s1"] > 0) & D["g0"] & (D["tors"] == 1)),
          ("G1, trivial torsion", lambda D: (D["s1"] > 0) & ~D["g0"] & (D["tors"] == 1))]
pooled = {}
for k, D in sets.items():
    print(f" set {k}")
    for name, f in groups:
        m = f(D)
        if m.sum() >= 300:
            r, sd = show(name, sub(D, m), *U[k])
            pooled.setdefault(name, []).append((r, sd, int(m.sum())))
        else:
            print(f"  {name:58s} n {int(m.sum()):6d}  (fewer than 300: skipped)")
print(" pooled over the sets (inverse-variance weights)")
for name, v in pooled.items():
    r, s, n = (np.array([t[i] for t in v]) for i in range(3))
    w = 1 / s ** 2
    print(f"  {name:58s} n {int(n.sum()):6d}  ratio {np.dot(r, w) / w.sum():+.2f} +- {1 / np.sqrt(w.sum()):.2f}")
np.savez(out_path, bins=np.array([b[1:] for b in bins], dtype=float), set=np.array([b[0] for b in bins]))
print(f"\nsaved {os.path.basename(out_path)}")
