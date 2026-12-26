"""Held-out test, run once after REGISTRATION_v2.md. Same four classifiers, new systems, seed 777."""
import sys, math, numpy as np
import runpy
ns = runpy.run_path(sys.argv[2], run_name="lib"); run, N, ode, henon, ar, lyap_map = ns["run"], ns["N"], ns["ode"], ns["henon"], ns["ar"], ns["lyap_map"]
t = np.arange(N)
def mackey(rng):
    dt, tau = 0.1, 170; h = list(1.2 + 0.2*rng.uniform(-1, 1, tau+1)); o = []
    for i in range(5000 + N*60):
        xd = h[-tau-1]; h.append(h[-1] + dt*(0.2*xd/(1 + xd**10) - 0.1*h[-1]))
        if i >= 5000 and (i-5000) % 60 == 0: o.append(h[-1])
        if len(h) > 400: h = h[-200:]
    return np.array(o)
def ikeda(rng):
    x, y = rng.uniform(-.1, .1), rng.uniform(-.1, .1); o = []
    for i in range(N+300):
        tt = 0.4 - 6/(1 + x*x + y*y); x, y = 1 + 0.9*(x*math.cos(tt) - y*math.sin(tt)), 0.9*(x*math.sin(tt) + y*math.cos(tt))
        if i >= 300: o.append(x)
    return np.array(o)
def sinemap(rng):
    while True:
        r = rng.uniform(0.9, 1.0)
        if lyap_map(lambda x: r*math.sin(math.pi*x), lambda x: r*math.pi*math.cos(math.pi*x)) > 0.2: break
    x = rng.uniform(.2, .8); o = []
    for i in range(N+200):
        x = r*math.sin(math.pi*x)
        if i >= 200: o.append(x)
    return np.array(o)
def logi4(rng):
    r = rng.uniform(3.46, 3.54); x = rng.uniform(.2, .8)
    for _ in range(2000): x = r*x*(1-x)
    o = []
    for _ in range(N): o.append(x); x = r*x*(1-x)
    return np.array(o)
rossler = lambda g: ode(g, lambda v: np.array([-v[1]-v[2], v[0]+.2*v[1], .2+v[2]*(v[0]-5.7)]), [1, 1, 1], .05, 10, 4000)
vdp = lambda g: ode(g, lambda v: np.array([v[1], 2*(1-v[0]**2)*v[1]-v[0]]), [1, 0], .01, 30, 3000)
def ring(g): tau, P = g.uniform(10, 25), g.uniform(8, 20); return .5 + .4*np.exp(-t/tau)*np.cos(2*np.pi*t/P)
def twosines(g): P = g.uniform(8, 30); return np.sin(2*np.pi*t/P + g.uniform(0, 6)) + .6*np.sin(2*np.pi*t/(P*1.6180339887))
HELD = {
 "Rossler system (chaos, 3 variables)":      (rossler, {"chaotic"}),
 "Mackey-Glass (chaos with a delay)":        (mackey, {"chaotic"}),
 "Ikeda map (chaos, 2 variables)":           (ikeda, {"chaotic"}),
 "sine map (chaos, 1 variable, not quadratic)": (sinemap, {"chaotic"}),
 "Henon map + 5% noise":                     (lambda g: henon(g, .05), {"chaotic"}),
 "logistic, period 4, settled":              (logi4, {"periodic"}),
 "two sines, incommensurate periods":        (twosines, {"periodic"}),
 "square wave":                              (lambda g: np.sign(np.sin(2*np.pi*(t + .5)/int(g.integers(6, 21)))), {"periodic"}),
 "sawtooth":                                 (lambda g: (t % int(g.integers(7, 26)))/10.0, {"periodic"}),
 "van der Pol oscillator":                   (vdp, {"periodic"}),
 "damped ring-down to rest":                 (ring, {"settles"}),
 "exponential approach to a level":          (lambda g: 1 - np.exp(-t/g.uniform(5, 20)), {"settles"}),
 "heavy-tailed noise (Student t, 3)":        (lambda g: g.standard_t(3, N), {"noise"}),
 "random walk with drift":                   (lambda g: np.cumsum(g.normal(.2, 1, N)), {"driven"}),
 "smoothed noise (MA 3)":                    (lambda g: np.convolve(g.normal(0, 1, N+2), np.ones(3)/3, "valid"), set()),
 "noisy oscillator (AR2)":                   (lambda g: ar(g, [2*.95*math.cos(2*np.pi/12), -.95**2]), set()),
}
run(HELD, 100, 777)
