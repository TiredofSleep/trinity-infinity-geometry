"""A fast upper bound for CellCover's certificate: the Lagrangian dual of its LP (queue item 13).

CellCover's LP (cellcover.py, _lp), for n measurements, cover matrix C (measurements x items, C[g,i] = 1 if g's
cut sorts item i) and item weights w:

    max  sum_i w_i z1_i + 0.5 w_i z2_i
    s.t. z1_i + z2_i <= sum_g C[g,i] x_g      (cut rows: first and second cut of item i)
         z2_i <= z1_i,  sum_g x_g <= n,  all variables in [0, 1].

Relax the cut rows with multipliers u_i >= 0. For every such u,

    B(u) = sum_i max(0, w_i - u_i, 1.5 w_i - 2 u_i) + (sum of the n largest c_g(u)),  c_g(u) = sum_i C[g,i] u_i,

is an upper bound on the LP (weak duality), hence on every panel of n measurements; min over u of B(u) equals the
LP optimum. The item term is the best of the three vertices (z1, z2) = (0, 0), (1, 0), (1, 1) of z2 <= z1 in [0, 1]^2;
the second term is the best x. Restricting u_i to [0, w_i] loses nothing. With one level only (no z2) the item term is
w_i - u_i, the form given by the claude.ai session on 10 December.

Each evaluation is one sparse product C u. B is minimized by projected subgradient steps (Polyak step towards a
known lower bound, Held-Karp halving of the step factor after `patience` steps without improvement, restart from the
best u at each halving), warm-started from a panel: u_i = w_i if no panel measurement cuts item i, 0.5 w_i if one
does, 0 if two or more do (the panel's marginal values). The best B found is the bound; any u gives a valid one.
"""
import time

import numpy as np
import scipy.sparse as sps


def sparse_cover(C, chunk=128):
    """CSR float64 copy of a dense boolean measurements x items matrix, built in row chunks (no dense float copy)."""
    parts = [sps.csr_matrix(np.asarray(C[i:i + chunk], dtype=bool)) for i in range(0, C.shape[0], chunk)]
    return sps.vstack(parts, format="csr").astype(np.float64)


def item_terms(u, w):
    return np.maximum(np.maximum(0.0, w - u), 1.5 * w - 2.0 * u)


def evaluate(Cs, w, n, u):
    """B(u), the n measurements with the largest c_g(u), and c."""
    c = Cs @ u
    top = np.arange(len(c)) if n >= len(c) else np.argpartition(-c, n - 1)[:n]
    return float(item_terms(u, w).sum() + c[top].sum()), top, c


def subgradient(Cs, w, u, top):
    """A subgradient of B at u: the slope of the maximizing item vertex (ties to more cover) plus the number of
    chosen measurements that cut each item."""
    v11, v10 = 1.5 * w - 2.0 * u, w - u
    d = np.where(v11 >= np.maximum(v10, 0.0), -2.0, np.where(v10 >= 0.0, -1.0, 0.0))
    return d + np.asarray(Cs[top].sum(0)).ravel()


def lagrangian_bound(Cs, w, n, panel, lower, time_limit=60.0, lam0=1.0, patience=25, lam_min=1e-6, t_start=None):
    """Minimize B(u) from the panel's warm start until time_limit seconds have passed since t_start (default: now).
    lower = a known lower bound on the LP optimum (the panel's own value). Returns the best bound and a trace of
    (seconds, best bound) after every step."""
    t0 = time.perf_counter() if t_start is None else t_start
    w = np.asarray(w, dtype=np.float64)
    cnt = np.asarray(Cs[list(panel)].sum(0)).ravel() if len(panel) else np.zeros(Cs.shape[1])
    u = w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))
    Bu, top, _ = evaluate(Cs, w, n, u)
    start = best = Bu
    best_u = u.copy()
    lam, stall, it = lam0, 0, 0
    trace = [(time.perf_counter() - t0, best)]
    while time.perf_counter() - t0 < time_limit:
        s = subgradient(Cs, w, u, top)
        ss = float(s @ s)
        if ss == 0.0:                       # zero subgradient: u is optimal
            break
        step = lam * max(Bu - lower, 1e-12 * abs(Bu)) / ss
        u = np.clip(u - step * s, 0.0, w)
        Bu, top, _ = evaluate(Cs, w, n, u)
        it += 1
        if Bu < best:
            best, best_u, stall = Bu, u.copy(), 0
        else:
            stall += 1
            if stall >= patience:
                lam, stall = max(lam / 2.0, lam_min), 0
                u = best_u.copy()
                Bu, top, _ = evaluate(Cs, w, n, u)
        trace.append((time.perf_counter() - t0, best))
    return dict(bound=best, start=start, iters=it, sec=time.perf_counter() - t0, lam_end=lam, trace=trace)


def first_within(trace, ref, rel):
    """Seconds at which the best bound first came within rel of ref (None if never)."""
    for t, b in trace:
        if b <= ref * (1.0 + rel):
            return t
    return None
