"""Direction 1: the registered held-out test of D1_REGISTRATION.md, run as registered.
Input: an npz from d1_traces_heldout.py (fine bins of a_p by p/N, BSD invariants). With --compare TRAIN.npz it also
prints the secondary prediction (correlation of the large-minus-small regulator difference curves of the two ranges).
Usage: python d1_registered_test.py DATA.npz [--compare OTHER.npz] [--label TEXT]
"""
import sys
import numpy as np

SEED, NULLS = 20261224, 2000
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k) / k), v)


def load(path):
    Z = np.load(path); N = Z["N"].astype(float); h = Z["h"].astype(float); R = Z["reg"].astype(float)
    S15 = Z["S"].astype(np.int64).reshape(len(N), 15, 10).sum(2); n15 = Z["n"].astype(np.int64).reshape(len(N), 15, 10).sum(2)
    assert n15.min() > 0, "an empty bin"
    a, c = h.min(1), h.max(1); b = np.sqrt(np.clip(a * c - R, 0, None))
    for _ in range(60):                                   # Gauss reduction, as in d1_shape_murmuration.py
        k = np.round(b / a); c = c - 2 * k * b + k * k * a; b = b - k * a
        b = np.abs(b); sw = c < a; a, c = np.where(sw, c, a), np.where(sw, a, c)
    assert np.allclose(a * c - b * b, R, rtol=1e-6), "reduction lost the regulator"
    return dict(N=N, M=S15 / n15, reg=R, y=np.sqrt(R) / a, x=b / a, omega=Z["omega"].astype(float),
                tam=Z["tam"].astype(float), lval=Z["lval"].astype(float))


def stat(M, L):
    top, bot = (L == 2).astype(float), (L == 0).astype(float)
    return float(np.sqrt((((top @ M) / top.sum() - (bot @ M) / bot.sum()) ** 2).mean()))


def test(D, rng, name, v, fixed):
    N, M = D["N"], D["M"]; n = len(N); strata = np.zeros(n, np.int64)
    for s, k in fixed:
        strata = strata * k + q(s, k)
    order = np.argsort(strata, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(strata[order])) + 1)
    lab = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab[g] = q(v[g], 3)
    obs = stat(M, lab); null = np.empty(NULLS); L = np.empty(n, np.int64)
    for i in range(NULLS):
        L[order] = lab[np.lexsort((rng.random(n), strata))]           # labels shuffled inside each stratum
        null[i] = stat(M, L)
    z = (obs - null.mean()) / null.std(); p = (1 + int((null >= obs).sum())) / (NULLS + 1)
    print(f"  {name:66s} observed {obs:.4f}  null {null.mean():.4f} +- {null.std():.4f}  z {z:6.1f}  p {p:.4f}"
          f"  ({len(groups)} strata)", flush=True)
    return z


def diff_curve(D):
    dec = q(D["N"], 10); t = np.zeros(len(D["N"]), int)
    for d in range(10):
        t[dec == d] = q(D["reg"][dec == d], 3)
    return D["M"][t == 2].mean(0) - D["M"][t == 0].mean(0), t


if __name__ == "__main__":
    args = sys.argv[1:]; D = load(args[0]); label = args[args.index("--label") + 1] if "--label" in args else args[0]
    print(f"{label}: {len(D['N'])} rank-2 class representatives, conductors {int(D['N'].min())}-{int(D['N'].max())}")
    rng = np.random.default_rng(SEED); C = (D["N"], 10); z = {}
    z["S1"] = test(D, rng, "S1  y (elongation) | conductor, regulator", D["y"], [C, (D["reg"], 5)])
    z["S2"] = test(D, rng, "S2  x (skew) | conductor, regulator, y", D["x"], [C, (D["reg"], 4), (D["y"], 4)])
    z["R1"] = test(D, rng, "R1  regulator | conductor", D["reg"], [C])
    z["R2"] = test(D, rng, "R2  regulator | conductor, real period, Tamagawa product", D["reg"],
                   [C, (D["omega"], 4), (D["tam"], 4)])
    z["R3"] = test(D, rng, "R3  regulator | conductor, leading value", D["reg"], [C, (D["lval"], 5)])
    z["R4"] = test(D, rng, "R4  leading value | conductor, regulator", D["lval"], [C, (D["reg"], 5)])
    shape = ("DEAD (S1 and S2 both z < 3)" if z["S1"] < 3 and z["S2"] < 3 else
             "REOPENS (a z >= 5)" if max(z["S1"], z["S2"]) >= 5 else "INCONCLUSIVE (a z in [3, 5))")
    reg = "DIES (R2 z < 3)" if z["R2"] < 3 else "SURVIVES (R2 z >= 3)"
    if z["R2"] < 3:
        reading = "not needed (the regulator claim died)"
    elif z["R3"] < 3:
        reading = "R3 < 3: the effect is the leading L-value seen through the regulator, not a regulator effect"
    elif z["R4"] < 3:
        reading = "R3 >= 3 and R4 < 3: the regulator carries it"
    else:
        reading = "R3 and R4 both >= 3: neither variable alone explains it"
    print(f"DECISIONS (as registered): shape claim {shape}; regulator claim {reg}; reading: {reading}")
    d, t = diff_curve(D)
    print("  profile by regulator third (thirds inside conductor tenths), mean a_p per bin of p/N:")
    print("    p/N    " + " ".join(f"{e:6.2f}" for e in np.arange(0, 0.15, 0.01)))
    for k, nm in enumerate(["small ", "middle", "large "]):
        print("    " + nm + " " + " ".join(f"{v:6.2f}" for v in D["M"][t == k].mean(0)))
    print("    large-small " + " ".join(f"{v:6.2f}" for v in d))
    print("    median regulator by third: " + ", ".join(f"{np.median(D['reg'][t == k]):.3f}" for k in range(3)))
    if "--compare" in args:
        d2, _ = diff_curve(load(args[args.index("--compare") + 1]))
        r = np.corrcoef(d, d2)[0, 1]
        print(f"SECONDARY (registered, no kill): correlation of the difference curves between the two ranges = {r:.3f}"
              f" (predicted >= 0.9: {'held' if r >= 0.9 else 'missed'})")
