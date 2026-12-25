"""The coin view: a_p = 2 sqrt(p) cos(theta_p). Which harmonics of the turning angle carry the regulator and shape
signals in rank-2 murmurations?  U1 = 2cos(theta) = a_p/sqrt(p);  U2 = 4cos^2 - 1;  U3 = 8cos^3 - 4cos.
(U_k averages to zero under the Sato-Tate law for k >= 1.)  EXPLORATORY, on the opened set (conductors 100,000-200,000).
Profile: mean U_k in 15 bins of p/N up to 0.15. Statistic: RMS over bins of (top third - bottom third).
Null: 2,000 label shuffles inside strata. Usage: python3 coin_harmonics.py d1_curves_10_20.npz"""
import sys, numpy as np
rng = np.random.default_rng(20261225)
Z = np.load(sys.argv[1]); N = Z["N"].astype(float); h = Z["h"]; R = Z["reg"]; pr = Z["primes"].astype(float); ap = Z["ap"]
a, c = h.min(1), h.max(1); b = np.sqrt(np.clip(a*c - R, 0, None))
for _ in range(60):
    k = np.round(b/a); c = c - 2*k*b + k*k*a; b = np.abs(b - k*a); sw = c < a; a, c = np.where(sw, c, a), np.where(sw, a, c)
y = np.sqrt(R)/a
edges = np.arange(0, 0.1501, 0.01); nb = 15; sq = np.sqrt(pr); M = {k: np.zeros((len(N), nb)) for k in (1, 2, 3)}
for s in range(0, len(N), 4000):
    A = ap[s:s+4000].astype(np.float64); u = A/sq; U = {1: u, 2: u*u - 1, 3: u*u*u - 2*u}
    ix = np.searchsorted(pr, edges[None, :]*N[s:s+4000, None])
    for k in (1, 2, 3):
        cs = np.concatenate([np.zeros((len(A), 1)), np.cumsum(U[k], 1)], 1)
        M[k][s:s+4000] = (np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1))/np.maximum(ix[:, 1:] - ix[:, :-1], 1)
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k)/k), v)
def test(name, v, strata_vars, cols):
    strata = np.zeros(len(N), int)
    for s, k in strata_vars: strata = strata*k + q(s, k)
    lab = np.ones(len(N), int); order = np.argsort(strata, kind="stable"); groups = np.split(order, np.flatnonzero(np.diff(strata[order])) + 1)
    for g in groups:
        if len(g) >= 30: lab[g] = q(v[g], 3)
    stat = lambda L: np.sqrt(((cols[L == 2].mean(0) - cols[L == 0].mean(0))**2).mean())
    obs = stat(lab); null = np.empty(2000)
    for i in range(2000):
        L = lab.copy()
        for g in groups: L[g] = lab[g][rng.permutation(len(g))]
        null[i] = stat(L)
    print(f"  {name:44s} observed {obs:.4f}  null {null.mean():.4f}+-{null.std():.4f}  z {(obs-null.mean())/null.std():6.1f}")
    return lab
print(f"curves {len(N)}; pooled means over all bins: U1 {M[1].mean():+.4f}  U2 {M[2].mean():+.4f}  U3 {M[3].mean():+.4f}")
for k in (1, 2, 3):
    print(f"harmonic U{k}")
    lab = test("regulator, fixed: conductor", R, [(N, 10)], M[k])
    test("elongation y, fixed: conductor, regulator", y, [(N, 10), (R, 5)], M[k])
    d = M[k][lab == 2].mean(0) - M[k][lab == 0].mean(0)
    print("  large-minus-small regulator, by p/N bin: " + " ".join(f"{t:+.3f}" for t in d))
lo, hi = N < 150000, N >= 150000
dec = q(N, 10); t = np.zeros(len(N), int)
for dd in range(10): t[dec == dd] = q(R[dec == dd], 3)
for k in (1, 2, 3):
    d1 = M[k][lo & (t == 2)].mean(0) - M[k][lo & (t == 0)].mean(0); d2 = M[k][hi & (t == 2)].mean(0) - M[k][hi & (t == 0)].mean(0)
    print(f"U{k}: regulator difference curve, 100-150k vs 150-200k: correlation {np.corrcoef(d1, d2)[0, 1]:+.3f}")
