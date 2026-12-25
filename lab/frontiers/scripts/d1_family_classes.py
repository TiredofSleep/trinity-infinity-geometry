"""Family test, step 1 (descriptive, no traces): rank-2 isogeny classes of Cremona's curvedata, every curve's lattice
shape, and the classes whose curves do not all share one shape. Writes the class table used by the test.
Shapes only: heights and regulators, columns 34-35, already used throughout the shapes tower.
Usage: python d1_family_classes.py OUT.npz BLOCK_DIR:LO:HI [BLOCK_DIR:LO:HI ...]"""
import ast, collections, sys
import numpy as np

def shape(h, R):                                   # Lagrange reduction, as in the handoff's family_test_lowpower.py
    a, c = min(h), max(h); b = np.sqrt(max(a * c - R, 0.0))
    for _ in range(80):
        k = round(b / a); c = c - 2 * k * b + k * k * a; b = abs(b - k * a)
        if c < a: a, c = c, a
        elif round(b / a) == 0: break
    return float(np.sqrt(R) / a)

out = sys.argv[1]; cls = collections.defaultdict(list); nlines = 0
for spec in sys.argv[2:]:
    d, lo, hi = spec.rsplit(":", 2)
    for k in range(int(lo), int(hi)):
        with open(f"{d}/cd{k}", encoding="utf-8") as fh:
            for line in fh:
                c = line.split(); nlines += 1
                if c[28] != "2": continue
                h = ast.literal_eval(c[33]); R = float(c[34]); assert len(h) == 2
                cls[(int(c[9]), c[1])].append((int(c[2]), shape(h, R), R, c[0], c[10]))
rows, sizes = [], collections.Counter()
for (N, iso), v in cls.items():
    v.sort(); sizes[len(v)] += 1
    assert v[0][0] == 1, (N, iso)
    ys = [t[1] for t in v]
    if len(v) < 2 or np.isclose(max(ys), min(ys), rtol=1e-6): continue
    r = min(v, key=lambda t: t[1]); th = max(v, key=lambda t: t[1])
    rows.append((N, v[0][3], v[0][4], v[0][1], v[0][2], r[1], r[2], th[1], th[2], len(v)))
rows.sort()
N = np.array([r[0] for r in rows]); opt_is = {"roundest": 0, "thinnest": 0, "between": 0}
for r in rows:
    if np.isclose(r[3], r[5], rtol=1e-6): opt_is["roundest"] += 1
    elif np.isclose(r[3], r[7], rtol=1e-6): opt_is["thinnest"] += 1
    else: opt_is["between"] += 1
np.savez_compressed(out, N=N, label=[r[1] for r in rows], ai=[r[2] for r in rows],
                    y_opt=[r[3] for r in rows], R_opt=[r[4] for r in rows], y_round=[r[5] for r in rows],
                    R_round=[r[6] for r in rows], y_thin=[r[7] for r in rows], R_thin=[r[8] for r in rows],
                    size=[r[9] for r in rows])
n = len(cls); m = sum(v for s, v in sizes.items() if s > 1)
print(f"{sys.argv[2:]}: curvedata lines {nlines}; rank-2 classes {n}; with more than one curve {m} ({m/n:.1%}); "
      f"whose shapes differ {len(rows)} ({len(rows)/n:.1%} of classes)")
print(f"  class sizes {dict(sorted(sizes.items()))}; optimal curve is the roundest {opt_is['roundest']}, the thinnest "
      f"{opt_is['thinnest']}, strictly between {opt_is['between']}; conductors {N.min()}-{N.max()}")
