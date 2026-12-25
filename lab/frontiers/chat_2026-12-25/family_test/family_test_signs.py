"""F3a at low power: do the roundest-based and thinnest-based difference curves have opposite signs?
Usage: python3 family_test_signs.py DATA_DIR NPZ"""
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
Z = np.load(sys.argv[2]); N = Z["N"].astype(float); pr = Z["primes"].astype(float); pos = {l: i for i, l in enumerate(Z["label"])}
rows = []
for v in cls.values():
    v.sort(); ys = [t[1] for t in v]
    if len(v) < 2 or np.isclose(max(ys), min(ys), rtol=1e-6) or v[0][3] not in pos: continue
    r = min(v, key=lambda t: t[1]); th = max(v, key=lambda t: t[1]); rows.append((pos[v[0][3]], v[0][1], v[0][2], r[1], r[2], th[1], th[2]))
rows = np.array(rows); idx = rows[:, 0].astype(int); n = len(idx); o = np.argsort(idx); inv = np.argsort(o)
A = Z["ap"][idx[o]].astype(np.float64)/np.sqrt(pr); cs = np.concatenate([np.zeros((n, 1)), np.cumsum(A, 1)], 1); edges = np.arange(0, 0.1501, 0.01)
ix = np.searchsorted(pr, edges[None, :]*N[idx[o]][:, None]); M = ((np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1))/np.maximum(ix[:, 1:] - ix[:, :-1], 1))[inv]
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k)/k), v); Nn = N[idx]
def labels(y, R):
    strata = q(Nn, 5)*4 + q(R, 4); L = np.ones(n, int); groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    for g in groups:
        if len(g) >= 30: L[g] = q(y[g], 3)
    return L, groups
diff = lambda L: M[L == 2].mean(0) - M[L == 0].mean(0)
Lr, gr = labels(rows[:, 3], rows[:, 4]); Lt, gt = labels(rows[:, 5], rows[:, 6]); Lo, go = labels(rows[:, 1], rows[:, 2])
obs = np.corrcoef(diff(Lr), diff(Lt))[0, 1]; null = np.empty(2000)
for i in range(2000):
    a = Lr.copy(); b = Lt.copy()
    for g in gr: a[g] = Lr[g][rng.permutation(len(g))]
    for g in gt: b[g] = Lt[g][rng.permutation(len(g))]
    null[i] = np.corrcoef(diff(a), diff(b))[0, 1]
print(f"classes {n}; share whose third is the same under roundest and thinnest labels: {(Lr == Lt).mean():.1%}")
print(f"correlation of the two faces' difference curves: {obs:+.3f}; shuffle null mean {null.mean():+.3f}, 2.5% point {np.quantile(null, .025):+.3f}, 97.5% point {np.quantile(null, .975):+.3f}")
print(f"optimal vs roundest curve: {np.corrcoef(diff(Lo), diff(Lr))[0, 1]:+.3f}; optimal vs thinnest: {np.corrcoef(diff(Lo), diff(Lt))[0, 1]:+.3f}")
