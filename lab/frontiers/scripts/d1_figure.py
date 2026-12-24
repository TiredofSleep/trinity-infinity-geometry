"""Direction 1: the one figure for the note (Extend 4). Difference curves of mean a_p against p/N, with a grey band of
+-2 standard deviations of the same curve under 200 within-stratum shuffles (held-out range, seed 20261232).
  left:  most minus least elongated third of the rank-2 Mordell-Weil lattice, at fixed conductor and regulator (S1)
  right: largest minus smallest regulator third at fixed conductor and leading value (R3; Q3 at rank 1 if given)
Usage: python d1_figure.py RANK2_10_20.npz RANK2_20_50.npz OUT.png [RANK1_10_20.npz]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def strata_labels(D, v, fixed):
    n = len(D["N"]); s = np.zeros(n, np.int64)
    for a, k in fixed:
        s = s * k + T.q(a, k)
    order = np.argsort(s, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(s[order])) + 1)
    lab = np.ones(n, np.int64)
    for g in groups:
        if len(g) >= 30:
            lab[g] = T.q(v[g], 3)
    return lab, s, order


def curve(M, lab):
    return M[lab == 2].mean(0) - M[lab == 0].mean(0)


def band(D, lab, s, order, rng, k=200):
    L = np.empty(len(lab), np.int64); out = []
    for _ in range(k):
        L[order] = lab[np.lexsort((rng.random(len(lab)), s))]
        out.append(curve(D["M"], L))
    return 2 * np.std(out, axis=0)


def load1(path):
    Z = np.load(path); N = Z["N"].astype(float)
    S15 = Z["S"].astype(np.int64).reshape(len(N), 15, 10).sum(2); n15 = Z["n"].astype(np.int64).reshape(len(N), 15, 10).sum(2)
    return dict(N=N, M=S15 / n15, reg=Z["reg"].astype(float), lval=Z["lval"].astype(float))


A, B = T.load(sys.argv[1]), T.load(sys.argv[2]); out = sys.argv[3]
rng = np.random.default_rng(20261232); x = (np.arange(15) + 0.5) / 100
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
for k, (var, fix, title) in enumerate([("y", "reg", "Elongation of the Mordell–Weil lattice\nat fixed regulator (rank 2)"),
                                        ("reg", "lval", "Regulator at fixed leading value\nL$^{(r)}$(E,1)/r!")]):
    lb, sb, ob = strata_labels(B, B[var], [(B["N"], 10), (B[fix], 5)])
    la, _, _ = strata_labels(A, A[var], [(A["N"], 10), (A[fix], 5)])
    w = band(B, lb, sb, ob, rng)
    ax[k].fill_between(x, -w, w, color="0.85", lw=0, label="±2 sd, shuffled (N 200k–500k)")
    ax[k].plot(x, curve(B["M"], lb), "-o", color="#1f4e79", ms=3.5, lw=2, label="rank 2, N 200k–500k (held out)")
    ax[k].plot(x, curve(A["M"], la), "--", color="#1f4e79", lw=1.2, label="rank 2, N 100k–200k")
    if k == 1 and len(sys.argv) > 4:
        R1 = load1(sys.argv[4]); l1, _, _ = strata_labels(R1, R1["reg"], [(R1["N"], 10), (R1["lval"], 5)])
        ax[k].plot(x, curve(R1["M"], l1), "-s", color="#b5520f", ms=3, lw=1.5, label="rank 1, N 100k–200k")
    ax[k].axhline(0, color="0.4", lw=0.6); ax[k].set_title(title, fontsize=10)
    ax[k].set_xlabel("p / N"); ax[k].legend(fontsize=7, frameon=False, loc="lower left")
ax[0].set_ylabel("difference in mean $a_p$\n(top third − bottom third)")
fig.tight_layout(); fig.savefig(out, dpi=150)
print("saved", os.path.basename(out))
