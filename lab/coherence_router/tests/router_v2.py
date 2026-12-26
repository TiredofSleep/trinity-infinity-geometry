"""coherence_router v2: the same idea, with memory of two past values.
Fits x[n+1] = g(x[n], x[n-1]), g a quadratic in two variables (6 coefficients), then classifies the fitted map.
All rules and thresholds below were fixed before the held-out test (see REGISTRATION_v2.md). Needs numpy.
Labels: CRYSTAL / ORGANIC  settles to a steady value (fast / slow)
        CELLULAR           oscillation: periodic or quasi-periodic
        MOLECULAR          chaos
        DRIVEN             random fluctuation about a stable level (the fitted map settles, the data do not)
        UNMODELLED         the fit explains under half the variation; no label given
        VOID / SPARK       the fitted map diverges (fast / slow)"""
import math, numpy as np
R2_MIN, SETTLED, LYAP = 0.5, 0.02, 0.05
def _fit(z):
    u, w, v = z[1:-1], z[:-2], z[2:]
    A = np.column_stack([u*u, u*w, w*w, u, w, np.ones_like(u)]); co = np.linalg.lstsq(A, v, rcond=None)[0]
    sst = float(((v - v.mean())**2).sum()); r2 = 1 - float(((v - A@co)**2).sum())/sst if sst > 0 else 1.0
    return [float(t) for t in co], r2
def _jac(co, u, w): a, b, c, d, e, f = co; return 2*a*u + b*w + d, b*u + 2*c*w + e
def classify(series):
    x = np.asarray(series, float)
    if len(x) < 8: return "UNMODELLED"
    lo, hi = x.min(), x.max()
    if hi - lo < 1e-12: return "CRYSTAL"
    z = (x - lo)/(hi - lo)
    if len(np.unique(np.round(z, 9))) <= 6: return "CELLULAR"          # fewer distinct values than coefficients: a cycle
    co, r2 = _fit(z); a, b, c, d, e, f = co
    half = z[len(z)//2:]; data_settled = (half.max() - half.min()) < SETTLED
    if data_settled:
        gu, gw = _jac(co, z[-1], z[-1]); disc = gu*gu + 4*gw
        rad = math.sqrt(abs(gw)) if disc < 0 else max(abs((gu + math.sqrt(disc))/2), abs((gu - math.sqrt(disc))/2))
        return "CRYSTAL" if rad < 0.5 else "ORGANIC"
    if r2 < R2_MIN: return "UNMODELLED"
    u, w = float(z[1]), float(z[0]); orb = []; v = np.array([1.0, 0.0]); lsum = 0.0; ln = 0
    for i in range(500):
        gu, gw = _jac(co, u, w); nxt = a*u*u + b*u*w + c*w*w + d*u + e*w + f
        if not math.isfinite(nxt) or abs(nxt) > 1e10: return "SPARK" if i > 30 else "VOID"
        v = np.array([gu*v[0] + gw*v[1], v[0]]); nv = float(np.hypot(*v))
        if nv < 1e-300: nv = 1e-300
        if i >= 100: lsum += math.log(nv); ln += 1
        v /= nv; w, u = u, nxt; orb.append(u)
    tail = orb[-100:]
    if max(tail) - min(tail) < 1e-6:
        gu, gw = _jac(co, tail[-1], tail[-1]); return "CELLULAR" if gu*gu + 4*gw < 0 else "DRIVEN"
    return "MOLECULAR" if lsum/ln > LYAP else "CELLULAR"
