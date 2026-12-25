"""Low-power run of FAMILY_REGISTRATION.md on the opened set. Usage: python3 family_test_lowpower.py DATA_DIR NPZ"""
import sys, ast, collections, numpy as np
rng = np.random.default_rng(20261225)
def shape(h, R):
    a, c = min(h), max(h); b = np.sqrt(max(a*c - R, 0.0))
    for _ in range(80):
        k = round(b/a); c = c - 2*k*b + k*k*a; b = abs(b - k*a)
        if c < a: a, c = c, a
        elif round(b/a) == 0: break
    return np.sqrt(R)/a
cls = collections.defaultdict(list)
for k in range(10, 20):
    for line in open(f"{sys.argv[1]}/cd{k}"):
        c = line.split()
        if c[28] == "2": R = float(c[34]); cls[(c[9], c[1])].append((int(c[2]), shape(ast.literal_eval(c[33]), R), R, c[0]))
Z = np.load(sys.argv[2]); N = Z["N"].astype(float); pr = Z["primes"].astype(float); lab = list(Z["label"]); pos = {l: i for i, l in enumerate(lab)}
rows = []
for key, v in cls.items():
    v.sort()
    ys = [t[1] for t in v]
    if len(v) < 2 or np.isclose(max(ys), min(ys), rtol=1e-6) or v[0][3] not in pos: continue
    r = min(v, key=lambda t: t[1]); th = max(v, key=lambda t: t[1]); rows.append((pos[v[0][3]], v[0][1], v[0][2], r[1], r[2], th[1], th[2]))
rows = np.array(rows); idx = rows[:, 0].astype(int); n = len(idx); print("classes whose lattices differ:", n)
edges = np.arange(0, 0.1501, 0.01); A = Z["ap"][np.sort(idx)].astype(np.float64); order = np.argsort(idx); inv = np.argsort(order)
U = A/np.sqrt(pr); cs = np.concatenate([np.zeros((n, 1)), np.cumsum(U, 1)], 1); Ns = N[np.sort(idx)]; ix = np.searchsorted(pr, edges[None, :]*Ns[:, None])
M = ((np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1))/np.maximum(ix[:, 1:] - ix[:, :-1], 1))[inv]; Nn = N[idx]
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k)/k), v)
def z(y, R):
    strata = q(Nn, 5)*4 + q(R, 4); L = np.ones(n, int); groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    for g in groups:
        if len(g) >= 30: L[g] = q(y[g], 3)
    stat = lambda l: np.sqrt(((M[l == 2].mean(0) - M[l == 0].mean(0))**2).mean()); obs = stat(L); null = np.empty(2000)
    for i in range(2000):
        l = L.copy()
        for g in groups: l[g] = L[g][rng.permutation(len(g))]
        null[i] = stat(l)
    return obs, null.mean(), null.std(), (obs - null.mean())/null.std()
for name, (yc, rc) in {"optimal": (1, 2), "roundest": (3, 4), "thinnest": (5, 6)}.items():
    o, m, s, zz = z(rows[:, yc], rows[:, rc]); print(f"  {name:9s} observed {o:.4f}  null {m:.4f}+-{s:.4f}  z {zz:5.1f}")
