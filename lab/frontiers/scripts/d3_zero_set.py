"""Direction 3, follow-up. Which messages does the three-part code store with Markov gap exactly zero?
Tests the 12 vectors of the four mutually unbiased bases of a three-level system, then searches
for other zeros by minimising the gap from 300 random starts."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from scipy.optimize import minimize
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from d3_markov_gap import gap, L, eps
w = np.exp(2j*np.pi/3)
enc = lambda c: sum(ci*Li for ci, Li in zip(c, L))/np.linalg.norm(c)
mub = [np.eye(3)[i].astype(complex) for i in range(3)] + [np.array([1, w**a, w**b]) for a in range(3) for b in range(3)]
g = [gap(enc(c), 3)[0] for c in mub]
print("gap on the 12 unbiased-basis messages: max %.2e" % max(abs(x) for x in g))
print("colour singlet = (message 1 - message 2)/sqrt2 : overlap %.6f" % abs(np.vdot(eps, (L[1]-L[2])/np.sqrt(2))))
rng = np.random.default_rng(7)
def f(x):
    c = x[:3] + 1j*x[3:]; return gap(enc(c), 3)[0]
zeros = []
for _ in range(300):
    r = minimize(f, rng.normal(size=6), method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-13, maxiter=4000))
    c = r.x[:3] + 1j*r.x[3:]; c /= np.linalg.norm(c)
    zeros.append((r.fun, max(abs(np.vdot(m/np.linalg.norm(m), c)) for m in mub)))
z = np.array(zeros)
print("300 minimisations: final gap max %.2e ; share landing on one of the 12 (overlap > 0.999): %.3f" % (z[:,0].max(), (z[:,1] > 0.999).mean()))
print("lowest overlap with the 12 among runs that reached gap < 1e-6: %.4f" % z[z[:,0] < 1e-6, 1].min())
mx = max(gap(enc(c), 3)[0] for c in [np.array([1, -1, 0]), np.array([0, 1, -1]), np.array([1, 0, -1]), np.array([1, -w, 0])])
print("gap on difference-of-two messages: %.4f bits (colour singlet value 1.3333)" % mx)
