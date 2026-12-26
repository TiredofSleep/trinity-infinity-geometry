"""Development table: original, repaired one-value, two-value (v2) and the plain baseline, on the same series.
Usage: python3 -I eval_v2_dev.py /path/to/tig_engine_real.py   (run from this folder's parent with sys.path set)"""
import sys, importlib.util, math, collections, io, contextlib, numpy as np
import router_fixed as RF, router_v2 as V2, baseline_std as BL
spec = importlib.util.spec_from_file_location("tig", sys.argv[1]); tig = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(tig)
NAMES = [tig.BANDS[i][0] for i in range(7)]
CLASS = {"CRYSTAL": "settles", "ORGANIC": "settles", "CELLULAR": "periodic", "MOLECULAR": "chaotic", "UNMODELLED": "noise", "DRIVEN": "driven"}
def run(classes, T, seed):
    rng = np.random.default_rng(seed); tot = collections.Counter(); n = 0; rows = []
    for name, (gen, want) in classes.items():
        c = {k: collections.Counter() for k in "ofvb"}
        for _ in range(T):
            s = gen(rng)
            c["o"][CLASS.get(NAMES[tig.Fitter.fit(list(s)).band], "other")] += 1; c["f"][CLASS.get(RF.classify(s).band_name, "other")] += 1
            c["v"][CLASS.get(V2.classify(s), "other")] += 1; c["b"][BL.classify(s, rng)] += 1
        if want:
            acc = {k: sum(c[k][w] for w in want)/T for k in "ofvb"}; n += 1
            for k in "ofvb": tot[k] += acc[k]
            rows.append(f"{name:44s} {'/'.join(sorted(want)):16s} {acc['o']:5.0%} {acc['f']:6.0%} {acc['v']:5.0%} {acc['b']:6.0%}   v2: " + ", ".join(f"{a} {b/T:.0%}" for a, b in c["v"].most_common(3)))
        else:
            rows.append(f"{name:44s} {'(no single answer)':16s} {'':5s} {'':6s} {'':5s} {'':6s}   v2: " + ", ".join(f"{a} {b/T:.0%}" for a, b in c["v"].most_common(3)) + " | baseline: " + ", ".join(f"{a} {b/T:.0%}" for a, b in c["b"].most_common(2)))
    print(f"{'series':44s} {'truth':16s} {'orig':>5s} {'fixed':>6s} {'v2':>5s} {'basel':>6s}")
    print("\n".join(rows)); print(f"{'MEAN over classes with one right answer':61s} {tot['o']/n:5.0%} {tot['f']/n:6.0%} {tot['v']/n:5.0%} {tot['b']/n:6.0%}")
N = 200
def logistic(rng, r, burn=200):
    x = rng.uniform(.2, .8)
    for _ in range(burn): x = r*x*(1-x)
    o = []
    for _ in range(N): o.append(x); x = r*x*(1-x)
    return np.array(o)
def lyap_map(f, df, x=.3):
    s = 0
    for i in range(3000):
        x = f(x)
        if i >= 500: s += math.log(abs(df(x)) + 1e-300)
    return s/2500
def chaotic_r(rng):
    while True:
        r = rng.uniform(3.6, 4.0)
        if lyap_map(lambda x: r*x*(1-x), lambda x: r*(1-2*x)) > 0.2: return r
def henon(rng, noise=0):
    x, y = rng.uniform(-.1, .1), rng.uniform(-.1, .1); o = []
    for i in range(N+200):
        x, y = 1 - 1.4*x*x + y, 0.3*x
        if i >= 200: o.append(x)
    o = np.array(o); return o + rng.normal(0, noise*o.std(), N) if noise else o
def ode(rng, f, s0, dt, every, burn):
    s = np.array(s0, float) + rng.normal(0, .1, len(s0)); o = []
    for i in range(burn + N*every):
        k1 = f(s); k2 = f(s+dt/2*k1); k3 = f(s+dt/2*k2); k4 = f(s+dt*k3); s = s + dt/6*(k1+2*k2+2*k3+k4)
        if i >= burn and (i-burn) % every == 0: o.append(s[0])
    return np.array(o)
lorenz = lambda rng: ode(rng, lambda v: np.array([10*(v[1]-v[0]), v[0]*(28-v[2])-v[1], v[0]*v[1]-8/3*v[2]]), [1, 1, 1], .01, 10, 3000)
def ar(rng, coefs, drift=0):
    h = [0.0]*len(coefs); o = []
    for _ in range(N):
        v = sum(c*h[-1-i] for i, c in enumerate(coefs)) + rng.normal() + drift; h.append(v); o.append(v)
    return np.array(o)
t = np.arange(N)
DEV = {
 "logistic, chaotic":                        (lambda g: logistic(g, chaotic_r(g)), {"chaotic"}),
 "same chaos, other units":                  (lambda g: logistic(g, chaotic_r(g))*1000 + 5000, {"chaotic"}),
 "same chaos, 2% noise":                     (lambda g: logistic(g, chaotic_r(g)) + g.normal(0, .02, N), {"chaotic"}),
 "Henon map":                                (lambda g: henon(g), {"chaotic"}),
 "Lorenz system":                            (lorenz, {"chaotic"}),
 "logistic, period 2, settled":              (lambda g: logistic(g, g.uniform(3.05, 3.40)), {"periodic"}),
 "sine wave":                                (lambda g: .5 + .3*np.sin(2*np.pi*t/g.uniform(8, 40) + g.uniform(0, 6)), {"periodic"}),
 "sine wave + 5% noise":                     (lambda g: .5 + .3*np.sin(2*np.pi*t/g.uniform(8, 40)) + g.normal(0, .015, N), {"periodic"}),
 "logistic, settles to a fixed point":       (lambda g: logistic(g, g.uniform(1.5, 2.8), burn=0), {"settles"}),
 "white noise, uniform":                     (lambda g: g.uniform(0, 1, N), {"noise"}),
 "white noise, Gaussian":                    (lambda g: g.normal(0, 1, N), {"noise"}),
 "steady reading with jitter":               (lambda g: 50 + g.normal(0, 1, N), {"noise"}),
 "smooth noise (AR1, memory 0.9)":           (lambda g: ar(g, [.9]), {"driven"}),
 "random walk":                              (lambda g: np.cumsum(g.normal(0, 1, N)), {"driven"}),
}
if __name__ == "__main__": run(DEV, 100, 20261225)
