"""Viability check of the classifier in All-or-Nothing-E (tig_engine_real.py: Fitter.fit -> Op.band).
Ground-truth series with known dynamics, 200 samples each, 200 trials per class, seeded.
Usage: python3 -I eval_router.py /path/to/tig_engine_real.py"""
import sys, importlib.util, math, collections, io, contextlib
import numpy as np
spec = importlib.util.spec_from_file_location("tig", sys.argv[1]); tig = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(tig)
rng = np.random.default_rng(20261225); N = 200; T = 200
NAMES = [tig.BANDS[i][0] for i in range(7)]
def logistic(r, n=N, burn=200):
    x = rng.uniform(.2, .8)
    for _ in range(burn): x = r*x*(1-x)
    out = []
    for _ in range(n): out.append(x); x = r*x*(1-x)
    return np.array(out)
def lyap_logistic(r):
    x = .3; s = 0
    for i in range(3000):
        x = r*x*(1-x)
        if i >= 500: s += math.log(abs(r*(1-2*x)) + 1e-300)
    return s/2500
def chaotic_r():
    while True:
        r = rng.uniform(3.6, 4.0)
        if lyap_logistic(r) > 0.2: return r
def henon():
    x, y = rng.uniform(-.1, .1), rng.uniform(-.1, .1); out = []
    for i in range(N+200):
        x, y = 1 - 1.4*x*x + y, 0.3*x
        if i >= 200: out.append(x)
    return np.array(out)
def lorenz():
    s = np.array([1., 1., 1.]) + rng.normal(0, .1, 3); dt = 0.01; out = []
    f = lambda v: np.array([10*(v[1]-v[0]), v[0]*(28-v[2])-v[1], v[0]*v[1]-8/3*v[2]])
    for i in range(3000 + N*10):
        k1 = f(s); k2 = f(s+dt/2*k1); k3 = f(s+dt/2*k2); k4 = f(s+dt*k3); s = s + dt/6*(k1+2*k2+2*k3+k4)
        if i >= 3000 and i % 10 == 0: out.append(s[0])
    return np.array(out)
def ar1(phi):
    x = 0; out = []
    for _ in range(N): x = phi*x + rng.normal(); out.append(x)
    return np.array(out)
classes = {
 "logistic, chaotic (r 3.6-4.0, Lyapunov > 0.2)":      (lambda: logistic(chaotic_r()), {"MOLECULAR"}),
 "logistic, period 2 (r 3.05-3.40)":                  (lambda: logistic(rng.uniform(3.05, 3.40)), {"CELLULAR"}),
 "logistic, settles to a fixed point (r 1.5-2.8)":    (lambda: logistic(rng.uniform(1.5, 2.8), burn=0), {"CRYSTAL", "ORGANIC"}),
 "same chaos, in other units (x*1000 + 5000)":        (lambda: logistic(chaotic_r())*1000 + 5000, {"MOLECULAR"}),
 "same chaos, 2% measurement noise":                  (lambda: logistic(chaotic_r()) + rng.normal(0, .02, N), {"MOLECULAR"}),
 "Henon map (chaos, two variables)":                  (henon, {"MOLECULAR"}),
 "Lorenz system (chaos, three variables)":            (lorenz, {"MOLECULAR"}),
 "sine wave (period 8-40 samples)":                   (lambda: .5 + .3*np.sin(2*np.pi*np.arange(N)/rng.uniform(8, 40) + rng.uniform(0, 6)), {"CELLULAR"}),
 "sine wave + 5% noise":                              (lambda: .5 + .3*np.sin(2*np.pi*np.arange(N)/rng.uniform(8, 40)) + rng.normal(0, .015, N), {"CELLULAR"}),
 "white noise (uniform 0-1)":                         (lambda: rng.uniform(0, 1, N), set()),
 "white noise (Gaussian)":                            (lambda: rng.normal(0, 1, N), set()),
 "smooth noise (AR1, memory 0.9)":                    (lambda: ar1(.9), set()),
 "random walk":                                       (lambda: np.cumsum(rng.normal(0, 1, N)), set()),
 "steady reading with jitter (50 +- 1)":              (lambda: 50 + rng.normal(0, 1, N), set()),
}
print(f"{'series':52s} {'right':>6s}   labels given (share of {T} trials)")
for name, (gen, want) in classes.items():
    c = collections.Counter()
    for _ in range(T): c[NAMES[tig.Fitter.fit(list(gen())).band]] += 1
    right = f"{sum(c[w] for w in want)/T:5.0%}" if want else "  n/a"
    print(f"{name:52s} {right:>6s}   " + ", ".join(f"{k} {v/T:.0%}" for k, v in c.most_common()))
print("\nR^2 of the quadratic next-value fit (median over 200 trials): how much of the series the model explains")
for name in ["logistic, chaotic (r 3.6-4.0, Lyapunov > 0.2)", "Henon map (chaos, two variables)", "Lorenz system (chaos, three variables)", "sine wave (period 8-40 samples)", "white noise (uniform 0-1)", "random walk"]:
    r2 = []
    for _ in range(T):
        s = classes[name][0](); x, y = s[:-1], s[1:]; p = np.polyfit(x, y, 2); r2.append(1 - np.var(y - np.polyval(p, x))/np.var(y))
    print(f"  {name:50s} {np.median(r2):.3f}")
