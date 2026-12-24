"""Direction 1, step 2. Do rank-2 curves with differently shaped Mordell-Weil lattices 'murmur' differently?
EXPLORATORY: no prediction was registered before this ran. Conductors 200,000-500,000 were not touched and
are held out for a registered test.
Lattice: Gram matrix from the two generator heights and the regulator, Gauss-reduced.
  hmin = smallest height;  y = sqrt(regulator)/hmin (height of the lattice point tau; y >= 0.866);  x = |Re tau| in [0, 0.5]
Murmuration profile: mean a_p in bins of p/N (width 0.01, up to 0.15), averaged over curves.
Statistic: root-mean-square over bins of (top-third profile minus bottom-third profile).
Null: shuffle the labels inside strata, 2000 times. Each test names what is held fixed."""
import numpy as np, sys
rng = np.random.default_rng(20261223)
Z = np.load(sys.argv[1]); N = Z["N"].astype(float); h = Z["h"]; R = Z["reg"]; ap = Z["ap"]; pr = Z["primes"]
a, c = h.min(1), h.max(1); b = np.sqrt(np.clip(a*c - R, 0, None))
for _ in range(60):                                   # Gauss reduction of the form (a, b; b, c)
    k = np.round(b/a); c = c - 2*k*b + k*k*a; b = b - k*a           # second vector minus k times the first
    b = np.abs(b); sw = c < a; a, c = np.where(sw, c, a), np.where(sw, a, c)
assert np.allclose(a*c - b*b, R, rtol=1e-6), "reduction lost the regulator"
hmin, y, x = a, np.sqrt(R)/a, b/a
print(f"curves {len(N)}  conductors {int(N.min())}-{int(N.max())}  primes below {pr.max()+1}")
print("share with y >= 2: %.3f   y >= 4: %.3f   y >= 8: %.3f   (uniform-shape law 3/(pi*Y): 0.477, 0.239, 0.119)" % ((y>=2).mean(), (y>=4).mean(), (y>=8).mean()))
edges = np.arange(0, 0.1501, 0.01); nb = len(edges)-1
cs = np.concatenate([np.zeros((len(N), 1)), np.cumsum(ap, 1, dtype=np.int64)], 1)
ix = np.searchsorted(pr, edges[None, :]*N[:, None])
M = (np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1))/np.maximum(ix[:, 1:]-ix[:, :-1], 1)
small = ap[:, pr < 200].mean(1)
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k)/k), v)
def test(name, v, strata_vars, cols=M):
    strata = np.zeros(len(N), int)
    for s, k in strata_vars: strata = strata*k + q(s, k)
    lab = np.zeros(len(N), int)                         # terciles of v inside each stratum
    order = np.argsort(strata, kind="stable"); bounds = np.flatnonzero(np.diff(strata[order]))+1
    groups = np.split(order, bounds)
    for g in groups: lab[g] = q(v[g], 3) if len(g) >= 30 else 1
    stat = lambda L: np.sqrt((((cols[L == 2].mean(0) - cols[L == 0].mean(0)))**2).mean())
    obs = stat(lab); null = np.empty(2000)
    for i in range(2000):
        L = lab.copy()
        for g in groups: L[g] = lab[g][rng.permutation(len(g))]
        null[i] = stat(L)
    z = (obs - null.mean())/null.std()
    print(f"{name:62s} observed {obs:.4f}  null {null.mean():.4f}+-{null.std():.4f}  z {z:6.1f}  p {((null >= obs).sum()+1)/2001:.4f}")
    return lab
C = (N, 10)
print("\nA. profile over p/N in [0, 0.15]")
lab = test("y (elongation), fixed: conductor", y, [C])
test("y, fixed: conductor, regulator", y, [C, (R, 5)])
test("y, fixed: conductor, smallest height", y, [C, (hmin, 5)])
test("smallest height, fixed: conductor, regulator", hmin, [C, (R, 5)])
test("regulator, fixed: conductor", R, [C])
test("x (skew), fixed: conductor, regulator, y", x, [C, (R, 4), (y, 4)])
print("\nB. same tests on the mean of a_p over primes below 200 only")
S = small[:, None]
test("y, fixed: conductor", y, [C], S); test("y, fixed: conductor, smallest height", y, [C, (hmin, 5)], S)
test("regulator, fixed: conductor", R, [C], S); test("x (skew), fixed: conductor, regulator, y", x, [C, (R, 4), (y, 4)], S)
print("\nC. profile without the first bin (primes above N/100)")
test("y, fixed: conductor", y, [C], M[:, 1:]); test("regulator, fixed: conductor", R, [C], M[:, 1:]); test("x (skew), fixed: conductor, regulator, y", x, [C, (R, 4), (y, 4)], M[:, 1:])
t = q(y, 3); print("\nprofiles by y third (conductor not held fixed), mean a_p per p/N bin:")
print("p/N    " + " ".join(f"{e:6.2f}" for e in edges[:-1]))
for k, nm in enumerate(["round ", "middle", "thin  "]): print(nm + " " + " ".join(f"{v:6.3f}" for v in M[t == k].mean(0)))
print("mean a_p over primes below 200:  round %.4f  middle %.4f  thin %.4f" % tuple(small[t == k].mean() for k in range(3)))
t = q(R, 3); print("mean a_p over primes below 200 by regulator third:  small %.4f  middle %.4f  large %.4f" % tuple(small[t == k].mean() for k in range(3)))
