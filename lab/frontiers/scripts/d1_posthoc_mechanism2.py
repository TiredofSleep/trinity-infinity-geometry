"""Direction 1: robustness of d1_posthoc_mechanism.py (exploratory, on opened data, decides nothing). Run after its result
was seen, to ask whether it is the leading value or the Tamagawa product leaking in. The profile moves strongly with
the leading value L* at fixed conductor and regulator (R4), and L* = period x regulator x Tamagawa x Sha / torsion^2.
The corrections grow with the Tamagawa numbers, so the stripped shape, the correction part and the correction share
could all stand in for it.
Each line repeats a test of d1_posthoc_mechanism.py with more smooth controls added to s(log N), s(log Reg):
log L*, log Tamagawa product, log period, log det H0 (the stripped regulator), rho (the correction share).
Seed 20261255; 2,000 permutations. Same usage as d1_posthoc_mechanism.py.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_posthoc_mechanism as PL  # noqa: E402
import d1_szpiro_lib as Z  # noqa: E402

L = np.log
rng = np.random.default_rng(20261255)
NN = 2000


def partial2(D, t, smooth, linear, u, c):
    Q = K.orth(np.column_stack([K.design(smooth)] + [o[:, None] for o in linear]))
    tt = t - Q @ (Q.T @ t)
    Mt = D["M"] - Q @ (Q.T @ D["M"])
    ss = tt @ tt
    beta = (tt @ Mt) / ss
    nb = np.empty(NN)
    for s in range(0, NN, 50):
        nb[s:s + 50] = (rng.permuted(np.tile(tt, (50, 1)), axis=1) @ Mt) @ u / ss
    return float(beta @ u) / c, float(nb.std()) / c, float(nb.mean()) / c


def main():
    a = sys.argv[1:]
    sets = {"S": Z.read(*a[0:4]), "F": Z.read(*a[4:8]), "C": Z.read(*a[8:12])}
    for (k, D), lp in zip(sets.items(), a[12:15]):
        PL.attach(D, lp.split(","))
        H0 = D["H"] - D["K"]
        D["ldet0"] = L(H0[:, 0] * H0[:, 1] - H0[:, 2] ** 2)
    U = Z.directions(sets)
    extras = [("", lambda S: []), ("+ log L*", lambda S: [L(S["lval"])]), ("+ log Tamagawa", lambda S: [L(S["tam"])]),
              ("+ log period", lambda S: [L(S["omega"])]), ("+ log det H0", lambda S: [S["ldet0"]]),
              ("+ rho", lambda S: [S["rho"]]), ("+ log L*, log Tamagawa, rho", lambda S: [L(S["lval"]), L(S["tam"]), S["rho"]])]
    acc = {}
    for k, D in sets.items():
        u, c = U[k]
        G1 = Z.sub(D, D["pd"] & ~D["g0k"])
        base = lambda S: [L(S["N"]), L(S["reg"])]                      # noqa: E731
        for ename, ex in extras:
            sm = base(G1) + ex(G1)
            rows = [("G1: log y", partial2(G1, L(G1["y"]), sm, [], u, c)),
                    ("G1: joint log y0 (delta held)", partial2(G1, L(G1["y0"]), sm, [G1["delta"]], u, c)),
                    ("G1: joint delta (log y0 held)", partial2(G1, G1["delta"], sm, [L(G1["y0"])], u, c))]
            if ename != "+ rho" and "rho" not in ename:
                e = np.quantile(G1["rho"], [0, 1 / 3, 2 / 3, 1])
                for i in (0, 2):
                    m = (G1["rho"] >= e[i]) & (G1["rho"] <= e[i + 1])
                    S = Z.sub(G1, m)
                    rows.append((f"G1 rho tercile {i + 1}: log y", partial2(S, L(S["y"]), base(S) + ex(S), [], u, c)))
            for name, (r, sd, mu) in rows:
                acc.setdefault((name, ename), []).append((r, sd))
        print(f"set {k} done", flush=True)
    print("\nPOOLED OVER S, F, C (inverse-variance weights); ratio 1 = the log y effect on all of C at s(log N), s(log Reg)")
    names = sorted({n for n, _ in acc}, key=lambda s: ["G1: log y", "G1: joint log y0 (delta held)",
                                                      "G1: joint delta (log y0 held)", "G1 rho tercile 1: log y",
                                                      "G1 rho tercile 3: log y"].index(s))
    for name in names:
        print(f" {name}")
        for ename, _ in extras:
            v = acc.get((name, ename))
            if not v:
                continue
            r, s = np.array([t[0] for t in v]), np.array([t[1] for t in v])
            w = 1 / s ** 2
            print(f"   controls s(log N), s(log Reg) {ename:30s} ratio {np.dot(r, w) / w.sum():+.2f} +- "
                  f"{1 / np.sqrt(w.sum()):.2f}   (S, F, C: {', '.join(f'{x:+.2f}' for x in r)})")


if __name__ == "__main__":
    main()
