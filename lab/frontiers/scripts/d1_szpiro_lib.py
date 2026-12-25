"""Shared pieces of d1_posthoc_szpiro2.py, importable (that script runs on import): reading Cremona's blocks next to D1's
npz files (Szpiro's ratio by Ogg's formula, generators on the identity components), and the directions u and scales c
of its ratios (u_C and c = 0.5023 for S and F; for C, the pooled curve of S and F, and C's curve along it).
"""
import ast
import math
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402

C0 = 0.5023
L = np.log


def on_curve(a, P):
    a1, a2, a3, a4, a6 = a
    x, y = Fraction(P[0], P[2] ** 2), Fraction(P[1], P[2] ** 3)        # Cremona's [X:Y:Z]: x = X/Z^2, y = Y/Z^3
    return y * y + a1 * x * y + a3 * y == x ** 3 + a2 * x * x + a4 * x + a6


def on_identity(a, P, p):
    a1, a2, a3, a4, a6 = a
    X, Y, Z = P
    if Z % p == 0:
        return True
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
    logm, g0, tam1, tors = [], [], [], []
    for c in rows:
        N, a = int(c[9]), ast.literal_eval(c[10])
        bad, tam, vN, vD = (ast.literal_eval(c[i]) for i in (20, 21, 25, 26))
        gens = ast.literal_eval(c[32])
        assert len(gens) == 2 and all(on_curve(a, P) for P in gens)
        m = 1
        for p, x, y in zip(bad, vN, vD):
            m *= p ** (y - x)
        assert abs(K.disc(a)) == N * m, "Ogg's formula fails against the a-invariants"
        n_off = sum(not on_identity(a, P, p) for p, cp in zip(bad, tam) if cp > 1 for P in gens)
        logm.append(math.log(m)), g0.append(n_off == 0), tam1.append(all(cp == 1 for cp in tam)), tors.append(int(c[35]))
    D["logm"], D["g0"], D["tam1"], D["tors"] = (np.array(v) for v in (logm, g0, tam1, tors))
    D["s1"] = D["logm"] / L(D["N"])
    D["label"] = labels
    return D


def sub(D, m):
    return {k: (v[m] if isinstance(v, np.ndarray) else [s for s, keep in zip(v, m) if keep]) for k, v in D.items()}


def slope(D, t):
    Q = K.orth(K.design([L(D["N"]), L(D["reg"])]))
    tt = t - Q @ (Q.T @ t)
    return (tt @ (D["M"] - Q @ (Q.T @ D["M"]))) / (tt @ tt)


def directions(sets):
    beta_C = slope(sets["C"], L(sets["C"]["y"]))
    u_C = beta_C / np.linalg.norm(beta_C)
    SF = {k: np.concatenate([sets["S"][k], sets["F"][k]]) for k in ("N", "M", "reg", "y")}
    beta_SF = slope(SF, L(SF["y"]))
    u_SF = beta_SF / np.linalg.norm(beta_SF)
    return {"S": (u_C, C0), "F": (u_C, C0), "C": (u_SF, float(beta_C @ u_SF))}
