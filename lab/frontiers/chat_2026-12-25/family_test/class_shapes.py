"""How much does lattice shape vary inside an isogeny class? (rank-2 classes, conductors 100,000-200,000, Cremona)
Descriptive only: sizes the within-class test proposed for Claude Code. Usage: python3 class_shapes.py DATA_DIR"""
import sys, ast, collections, numpy as np
def shape(h, R):
    a, c = min(h), max(h); b = np.sqrt(max(a*c - R, 0.0))
    for _ in range(60):
        k = round(b/a); c = c - 2*k*b + k*k*a; b = abs(b - k*a)
        if c < a: a, c = c, a
        else:
            if round(b/a) == 0: break
    return np.sqrt(R)/a
cls = collections.defaultdict(list)
for k in range(10, 20):
    for line in open(f"{sys.argv[1]}/cd{k}"):
        c = line.split()
        if c[28] != "2": continue
        cls[(c[9], c[1])].append((int(c[2]), shape(ast.literal_eval(c[33]), float(c[34])), float(c[34]), int(c[35])))
n = len(cls); multi = {k: sorted(v) for k, v in cls.items() if len(v) > 1}
print(f"rank-2 classes {n}; with more than one curve {len(multi)} ({len(multi)/n:.1%}); sizes {dict(collections.Counter(len(v) for v in cls.values()))}")
y1 = np.array([v[0][1] for v in multi.values()]); ymin = np.array([min(t[1] for t in v) for v in multi.values()]); ymax = np.array([max(t[1] for t in v) for v in multi.values()])
same = np.isclose(ymax, ymin, rtol=1e-6)
print(f"classes where every curve has the same shape: {same.mean():.1%}; where shapes differ: {(~same).mean():.1%}")
r = ymax[~same]/ymin[~same]; print("thinnest/roundest elongation ratio where they differ: " + ", ".join(f"x{q:g}: {np.isclose(r, q, rtol=1e-4).mean():.1%}" for q in (2, 3, 4, 5, 7)) + f", other {1 - sum(np.isclose(r, q, rtol=1e-4).mean() for q in (2, 3, 4, 5, 7)):.1%}")
d = ~same
print(f"in those classes the first (optimal) curve is the roundest {np.isclose(y1[d], ymin[d], rtol=1e-6).mean():.1%}, the thinnest {np.isclose(y1[d], ymax[d], rtol=1e-6).mean():.1%}, in between {1 - np.isclose(y1[d], ymin[d], rtol=1e-6).mean() - np.isclose(y1[d], ymax[d], rtol=1e-6).mean():.1%}")
def terc(v): return np.searchsorted(np.quantile(v, [1/3, 2/3]), v)
print(f"among multi-curve classes, share whose shape third changes when the roundest lattice replaces the optimal one: {(terc(y1) != terc(ymin)).mean():.1%}; thinnest instead: {(terc(y1) != terc(ymax)).mean():.1%}")
from scipy.stats import spearmanr
print(f"rank correlation, optimal-curve elongation vs roundest: {spearmanr(y1, ymin)[0]:.3f}; vs thinnest: {spearmanr(y1, ymax)[0]:.3f}")
