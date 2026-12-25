"""Direction 1: the mechanism test Brayden sent on 2026-12-24, evening (exploratory, on opened data, decides nothing; asked
before any of this ran, and it changes what is registered next):
  "Test the mechanism directly. Split each height pairing into its local pieces. Rebuild the lattice with the bad-prime
   corrections removed and rerun the shape test on that lattice. Then run it on the correction part alone. If the
   effect vanishes from the stripped lattice and lives in the corrections, the 'shape effect' is bad-prime structure
   seen through the lattice."

Inputs: D1's npz files and Cremona's blocks (as in d1_posthoc_szpiro2.py), and the local pieces from
d1_local_pieces.py: per curve, in a Gauss-reduced basis whose generators sit as close to the identity components as
torsion allows, the height matrix H = A + D + K (archimedean, denominators, bad-prime corrections; K <= 0 on the
diagonal).
- Stripped lattice: H0 = H - K, the height matrix with the bad-prime corrections removed; its shape y0 (Gauss-reduced
  as a real form). On curves with every generator on the identity components, K = 0 and y0 = y.
- Correction part of the shape: delta = log y - log y0, so log y = log y0 + delta exactly.
- Correction share: rho = -tr K / tr H0, the fraction of the generators' height that the corrections take away.
Tests: the registered no-bins S1 measure (log of the variable | s(log N), s(log Reg)), projected and scaled as in
d1_posthoc_szpiro2.py (u_C and c = 0.5023 for S and F; for C, u_SF and c = C's curve along u_SF). The joint test fits
log y0 and delta together (linear partial regression after the smooth controls; residual permutations of the tested
variable); in that test a ratio is the slope per unit log of shape, so it compares directly with the ratio of log y.
- If the whole shape carries the effect, both joint slopes equal the log y slope.
- If the corrections carry it, the log y0 slope is zero and the delta slope carries the effect.
Seed 20261254; 2,000 permutations.
Usage: python d1_posthoc_mechanism.py S.npz RAW_S 1 10 F.npz RAW_F 10 20 C.npz RAW_C 20 50 LP_S LP_F LP_C1,LP_C2
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_szpiro_lib as Z  # noqa: E402
import d1_small_test as Sm  # noqa: E402

L = np.log
rng = np.random.default_rng(20261254)
Sm.NNULL = 2000
NN = 2000


def shape(a, c, b):
    """y and |x| of real 2 x 2 forms [[a, b], [b, c]] after Gauss reduction (arrays)."""
    a, c, b = a.astype(float).copy(), c.astype(float).copy(), b.astype(float).copy()
    for _ in range(100):
        k = np.round(b / a)
        c, b = c - 2 * k * b + k * k * a, b - k * a
        sw = c < a
        a, c = np.where(sw, c, a), np.where(sw, a, c)
    return np.sqrt(a * c - b * b) / a, np.abs(b) / a


def attach(D, paths):
    parts = [np.load(p) for p in paths]
    lab = np.concatenate([q["label"] for q in parts])
    assert [str(s) for s in lab] == D["label"], "local pieces out of order"
    for k in ("H", "A", "D", "K"):
        D[k] = np.concatenate([q[k] for q in parts])
    D["moved"] = np.concatenate([q["moved"] for q in parts])
    H, Kc = D["H"], D["K"]
    y, _ = shape(H[:, 0], H[:, 1], H[:, 2])
    assert np.allclose(y, D["y"], rtol=1e-7), "the height matrix does not give D1's shape"
    H0 = H - Kc
    D["pd"] = (H0[:, 0] > 0) & (H0[:, 0] * H0[:, 1] - H0[:, 2] ** 2 > 0)
    y0 = np.full(len(y), np.nan)
    y0[D["pd"]], _ = shape(H0[D["pd"], 0], H0[D["pd"], 1], H0[D["pd"], 2])
    D["y0"], D["delta"] = y0, L(y) - L(y0)
    D["rho"] = -(Kc[:, 0] + Kc[:, 1]) / (H0[:, 0] + H0[:, 1])
    D["g0k"] = (Kc[:, 0] == 0) & (Kc[:, 1] == 0)
    return D


def partial(D, t, others, u, c):
    """Ratio and sd of the slope on t after the smooth controls and the linear terms in `others`."""
    Q = K.orth(np.column_stack([K.design([L(D["N"]), L(D["reg"])])] + [o[:, None] for o in others]))
    tt = t - Q @ (Q.T @ t)
    Mt = D["M"] - Q @ (Q.T @ D["M"])
    ss = tt @ tt
    beta = (tt @ Mt) / ss
    nb = np.empty(NN)
    for s in range(0, NN, 50):
        nb[s:s + 50] = (rng.permuted(np.tile(tt, (50, 1)), axis=1) @ Mt) @ u / ss
    return float(beta @ u) / c, float(nb.std()) / c, float(nb.mean()) / c


def line(name, n, r, sd, mu):
    print(f"  {name:62s} n {n:6d}  ratio {r:+.2f} +- {sd:.2f}  z {(r - mu) / sd:+5.2f}", flush=True)


def run_set(k, D, u, c, acc):
    print(f" set {k}")
    for gname, m in (("all curves", D["pd"]), ("G1 only (a generator off the identity components)", D["pd"] & ~D["g0k"])):
        S = Z.sub(D, m)
        n = int(m.sum())
        rows = [("log y (the full lattice)", partial(S, L(S["y"]), [], u, c)),
                ("log y0 (the stripped lattice, H - K)", partial(S, L(S["y0"]), [], u, c)),
                ("delta = log y - log y0 (the correction part alone)", partial(S, S["delta"], [], u, c)),
                ("joint: log y0, with delta held", partial(S, L(S["y0"]), [S["delta"]], u, c)),
                ("joint: delta, with log y0 held", partial(S, S["delta"], [L(S["y0"])], u, c))]
        print(f"  [{gname}]")
        for name, (r, sd, mu) in rows:
            line(name, n, r, sd, mu)
            acc.setdefault((gname, name), []).append((r, sd, n))


def main():
    a = sys.argv[1:]
    sets = {"S": Z.read(*a[0:4]), "F": Z.read(*a[4:8]), "C": Z.read(*a[8:12])}
    for (k, D), lp in zip(sets.items(), a[12:15]):
        attach(D, lp.split(","))
    U = Z.directions(sets)
    print("THE LOCAL PIECES (every point's archimedean, denominator and bad-prime pieces add up to PARI's height; the "
          "height matrix gives D1's shape on every curve)")
    for k, D in sets.items():
        Kc, H0 = D["K"], D["H"] - D["K"]
        g1 = ~D["g0k"]
        print(f" {k}: {len(D['N'])} curves; with the torsion choice, both generators on the identity components on "
              f"{int(D['g0k'].sum())} (Cremona's own generators: {int(D['g0'].sum())}); stripped matrix not positive on "
              f"{int((~D['pd']).sum())}")
        print(f"    on G1: correction share rho median {np.median(D['rho'][g1]):.3f} (quartiles "
              f"{np.quantile(D['rho'][g1], 0.25):.3f}, {np.quantile(D['rho'][g1], 0.75):.3f}); sd of log y "
              f"{np.nanstd(L(D['y'][g1])):.3f}, of log y0 {np.nanstd(L(D['y0'][g1])):.3f}, of delta "
              f"{np.nanstd(D['delta'][g1]):.3f}; corr(log y, delta) {np.corrcoef(L(D['y'][g1 & D['pd']]), D['delta'][g1 & D['pd']])[0, 1]:+.3f}")
    print("\nTHE SHAPE TEST ON EACH PIECE (ratio 1 = the size of the log y effect on all of C)")
    acc = {}
    for k, D in sets.items():
        run_set(k, D, *U[k], acc)
    print("\n pooled over the sets (inverse-variance weights)")
    for (gname, name), v in acc.items():
        r, s, n = (np.array([t[i] for t in v]) for i in range(3))
        w = 1 / s ** 2
        print(f"  [{gname[:2]}] {name:56s} n {int(n.sum()):6d}  ratio {np.dot(r, w) / w.sum():+.2f} +- "
              f"{1 / np.sqrt(w.sum()):.2f}")
    print("\nDOSE-RESPONSE, LOOKED AT (G1 only; terciles of the correction share rho inside each set; log y effect)")
    pool = {}
    for k, D in sets.items():
        m = D["pd"] & ~D["g0k"]
        e = np.quantile(D["rho"][m], [0, 1 / 3, 2 / 3, 1])
        for i in range(3):
            mm = m & (D["rho"] >= e[i]) & ((D["rho"] < e[i + 1]) if i < 2 else (D["rho"] <= e[i + 1]))
            S = Z.sub(D, mm)
            r, sd, mu = partial(S, L(S["y"]), [], *U[k])
            line(f"{k} tercile {i + 1}: rho in [{e[i]:.3f}, {e[i + 1]:.3f}]", int(mm.sum()), r, sd, mu)
            pool.setdefault(i, []).append((r, sd, int(mm.sum())))
    for i, v in pool.items():
        r, s, n = (np.array([t[j] for t in v]) for j in range(3))
        w = 1 / s ** 2
        print(f"  pooled tercile {i + 1}: n {int(n.sum())}  ratio {np.dot(r, w) / w.sum():+.2f} +- {1 / np.sqrt(w.sum()):.2f}")


if __name__ == "__main__":
    main()
