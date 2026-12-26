"""coherence_router, repaired core. Same idea as tig_engine_real.py (fit x[n+1] = a x^2 + b x + c, classify the
fitted map), with three fixes:
  1. A map that settles to a single point is a fixed point, never 'periodic'.
  2. Data are rescaled to 0..1 before fitting and the test orbit starts at the series' first value,
     so the label cannot depend on the units.
  3. If the fit explains less than half the variance (R^2 < 0.5, chosen before any run) the answer is
     UNMODELLED: the tool declines instead of labelling noise.
Needs numpy. Band names and thresholds otherwise as in the repository."""
import math, numpy as np
BANDS = ["VOID", "SPARK", "FLOW", "MOLECULAR", "CELLULAR", "ORGANIC", "CRYSTAL", "UNMODELLED"]
R2_MIN = 0.5
class Result:
    def __init__(s, band, r2=float("nan"), a=0, b=0, c=0, lyap=float("nan")): s.band, s.r2, s.coef, s.lyapunov = band, r2, (a, b, c), lyap
    @property
    def band_name(s): return BANDS[s.band]
def classify(series):
    x = np.asarray(series, float)
    if len(x) < 4: return Result(7)
    lo, hi = x.min(), x.max()
    if hi - lo < 1e-12: return Result(6, 1.0)                       # constant
    z = (x - lo)/(hi - lo); u, v = z[:-1], z[1:]
    A = np.column_stack([u*u, u, np.ones_like(u)]); coef = np.linalg.lstsq(A, v, rcond=None)[0]; a, b, c = map(float, coef)
    sst = float(((v - v.mean())**2).sum()); r2 = 1 - float(((v - A@coef)**2).sum())/sst if sst > 0 else 1.0
    if r2 < R2_MIN: return Result(7, r2, a, b, c)
    f = lambda t: a*t*t + b*t + c; d = lambda t: 2*a*t + b
    t = float(z[0]); orb = [t]
    for _ in range(300):
        t = f(t)
        if not math.isfinite(t) or abs(t) > 1e10: return Result(1 if len(orb) > 30 else 0, r2, a, b, c)
        orb.append(t)
    tail = orb[-60:]
    if max(tail) - min(tail) < 1e-6:                                 # fix 1: settled to a point
        return Result(6 if abs(d(tail[-1])) < 0.5 else 5, r2, a, b, c)
    for p in range(2, 8):
        if all(abs(tail[-(i+1)] - tail[-(i+1+p)]) < 1e-6 for i in range(3*p)): return Result(4, r2, a, b, c)
    lam = sum(math.log(max(abs(d(t)), 1e-15)) for t in orb[50:])/len(orb[50:])
    return Result(2 if abs(lam) < 0.05 else (3 if lam > 0 else 5), r2, a, b, c, lam)
