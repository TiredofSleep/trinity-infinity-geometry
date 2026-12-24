"""Direction 1, after the registered run on set S (2026-12-24, exploratory, decides nothing).
Szpiro's ratio sigma = log|Delta_min| / log N is at least 1 (Ogg's formula), with sigma = 1 exactly when |Delta| = N.
Set P is all sigma = 1. S1 held on Cremona's sets C and S but did not carry over to P.
Question, stated before this ran: does S1 fade at low Szpiro ratio? Measured as in the registered S1 (no bins: log y |
s(log N), s(log Reg); slope projected on C's S1 curve u; ratio to the registered C-sized value c0 = 0.5023), in thirds
of sigma on C and on S, on their sigma = 1 curves, and on P. On C the thirds overlap the data u came from, so their z
are inflated; S and P are independent of u. Seed 20261252.
Usage: python d1_posthoc_szpiro.py C.npz RAW_C 20 50 S.npz RAW_S 1 10 P.npz
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_small_test as Sm  # noqa: E402
import d1_symmetric_test as Sy  # noqa: E402

C0 = 0.5023                                       # registered in D1_REGISTRATION_SMALL.md
L = np.log
rng = np.random.default_rng(20261252)
a = sys.argv[1:]


def load(npz, raw, lo, hi):
    D = T.load(npz)
    ld = K.logdisc_cremona(raw, int(lo), int(hi), [str(s) for s in np.load(npz)["label"]])
    D["sigma"] = ld / L(D["N"])
    return D


def sub(D, m):
    return {k: v[m] for k, v in D.items()}


def proj(D, u, name):
    beta, nb = Sm.continuous(D, L(D["y"]), [L(D["N"]), L(D["reg"])], rng)
    pj = nb @ u
    est = float(beta @ u)
    print(f"  {name:44s} n {len(D['N']):6d}  along C: {est:+.4f} +- {pj.std():.4f}  ratio to C-sized "
          f"{est / C0:+.2f} +- {pj.std() / C0:.2f}  z {(est - pj.mean()) / pj.std():+5.2f}", flush=True)


C = load(*a[0:4])
S = load(*a[4:8])
P = Sy.load_P(a[8])
P["sigma"] = np.ones(len(P["N"]))
beta_C, _ = Sm.continuous(C, L(C["y"]), [L(C["N"]), L(C["reg"])], np.random.default_rng(0))
u = beta_C / np.linalg.norm(beta_C)
for name, D in (("C", C), ("S", S)):
    sg = D["sigma"]
    one = np.abs(sg - 1) < 1e-9
    print(f"{name}: sigma quartiles {np.quantile(sg, [0, 0.25, 0.5, 0.75, 1]).round(3)}; sigma = 1 on {one.sum()}")
    cut = np.quantile(sg, [1 / 3, 2 / 3])
    for i, m in enumerate((sg <= cut[0], (sg > cut[0]) & (sg <= cut[1]), sg > cut[1])):
        proj(sub(D, m), u, f"{name}, sigma third {i + 1} ({sg[m].min():.3f}-{sg[m].max():.3f})")
    proj(sub(D, one), u, f"{name}, sigma = 1 (|disc| = N)")
    proj(sub(D, ~one), u, f"{name}, sigma > 1")
both = {k: np.concatenate([C[k][np.abs(C["sigma"] - 1) < 1e-9], S[k][np.abs(S["sigma"] - 1) < 1e-9]])
        for k in ("N", "M", "reg", "y")}
proj(both, u, "C and S together, sigma = 1")
proj(P, u, "P (all sigma = 1)")
