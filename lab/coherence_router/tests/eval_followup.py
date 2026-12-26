"""Follow-up: (1) period 2 under the repo's own test condition (start at 0.3, no settling time);
(2) is the CELLULAR ('periodic') label on sines and noise really a period detection, or the fitted map settling to a point?
(3) does the label depend on the units of the data?"""
import sys, importlib.util, io, contextlib, collections, numpy as np
spec = importlib.util.spec_from_file_location("tig", sys.argv[1]); tig = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(tig)
rng = np.random.default_rng(1); NAMES = [tig.BANDS[i][0] for i in range(7)]
lab = lambda s: NAMES[tig.Fitter.fit(list(s)).band]
c = collections.Counter()
for _ in range(200):
    r = rng.uniform(3.05, 3.40); s = [0.3]
    for _ in range(99): s.append(r*s[-1]*(1-s[-1]))
    c[lab(s)] += 1
print("(1) period 2, started at 0.3 with its transient:", dict(c))
def settle(s):
    op = tig.Fitter.fit(list(s)); t = op.orbit(0.5, 300); tail = t[-20:]
    return op.band, (max(tail)-min(tail)) < 1e-6
for name, gen in [("sine wave", lambda: .5+.3*np.sin(2*np.pi*np.arange(200)/rng.uniform(8, 40))),
                  ("smooth noise (AR1 0.9)", lambda: np.array([0.]+[0]*199)), ("Lorenz-like slow drift (AR1 0.98)", None)]:
    if name.startswith("smooth") or name.startswith("Lorenz"):
        phi = .9 if name.startswith("smooth") else .98
        def gen(phi=phi):
            x = 0; o = []
            for _ in range(200): x = phi*x + rng.normal(); o.append(x)
            return np.array(o)
    cell = flat = 0
    for _ in range(200):
        b, f = settle(gen()); cell += (b == 4); flat += (b == 4 and f)
    print(f"(2) {name:34s} labelled CELLULAR {cell}/200; of those, fitted map's orbit had settled to a single point: {flat}/{cell}")
print("(3) the same 200-sample Gaussian noise series in different units:")
base = rng.normal(0, 1, 200)
for scale, off in [(1, 0), (0.01, 0.5), (1, 50), (10, 500), (0.001, 0)]:
    print(f"    x*{scale} + {off:<5}: {lab(base*scale + off)}")
c = collections.Counter()
for _ in range(200):
    b = rng.normal(0, 1, 200); c[(lab(b), lab(b + 50))] += 1
print("    Gaussian noise, label at offset 0 vs offset 50, 200 series:", {f"{a}->{b}": v for (a, b), v in c.most_common()})
