"""Before/after: the repository classifier and the repaired one (router_fixed.py), same series.
Original header: Viability check of the classifier in All-or-Nothing-E (tig_engine_real.py: Fitter.fit -> Op.band).
Ground-truth series with known dynamics, 200 samples each, 200 trials per class, seeded.
Usage: python3 -I eval_router.py /path/to/tig_engine_real.py"""
import sys, importlib.util, math, collections, io, contextlib
import numpy as np
spec = importlib.util.spec_from_file_location("tig", sys.argv[1]); tig = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(tig)
import router_fixed as RF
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
 "white noise (uniform 0-1)":                         (lambda: rng.uniform(0, 1, N), {"UNMODELLED"}),
 "white noise (Gaussian)":                            (lambda: rng.normal(0, 1, N), {"UNMODELLED"}),
 "smooth noise (AR1, memory 0.9)":                    (lambda: ar1(.9), set()),
 "random walk":                                       (lambda: np.cumsum(rng.normal(0, 1, N)), set()),
 "steady reading with jitter (50 +- 1)":              (lambda: 50 + rng.normal(0, 1, N), {"UNMODELLED"}),
}
print(f"{'series':50s} {'before':>7s} {'after':>6s}   labels after repair")
tot_b = tot_a = n = 0
for name, (gen, want) in classes.items():
    cb = collections.Counter(); ca = collections.Counter()
    for _ in range(T):
        sr = gen(); cb[NAMES[tig.Fitter.fit(list(sr)).band]] += 1; ca[RF.classify(sr).band_name] += 1
    if want:
        rb, ra = sum(cb[w] for w in want)/T, sum(ca[w] for w in want)/T; tot_b += rb; tot_a += ra; n += 1
        print(f"{name:50s} {rb:7.0%} {ra:6.0%}   " + ", ".join(f"{k} {v/T:.0%}" for k, v in ca.most_common()))
    else:
        print(f"{name:50s} {'n/a':>7s} {'n/a':>6s}   " + ", ".join(f"{k} {v/T:.0%}" for k, v in ca.most_common()))
print(f"mean over the {n} classes with a right answer: before {tot_b/n:.0%}, after {tot_a/n:.0%}")
c = collections.Counter()
for _ in range(T):
    b0 = rng.normal(0, 1, N); c[RF.classify(b0).band_name == RF.classify(b0*37 + 50).band_name] += 1
print("units check, repaired: same label after x*37 + 50 in", c[True], "of", T)
s0 = [0.3]
for _ in range(99): s0.append(3.8*s0[-1]*(1-s0[-1]))
s1 = [0.3]
for _ in range(99): s1.append(3.2*s1[-1]*(1-s1[-1]))
print("repo's own test cases, repaired:", "r=3.8 ->", RF.classify(s0).band_name, "| r=3.2 ->", RF.classify(s1).band_name, "| constant ->", RF.classify([0.5]*20).band_name, "| sinusoid ->", RF.classify([0.5+0.3*math.sin(i*0.3) for i in range(100)]).band_name)
