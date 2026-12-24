"""T4. Three bodies: an ensemble, a growth rate with its spread, no softening, and the breakups.

B5 (chat_2026-12-23/scripts/two_vs_three_bodies.py) was one softened run. Here:

  ensemble    equal-mass planar 'free-fall' triples (all three start at rest): A = (-1/2, 0),
              B = (1/2, 0), C uniform in the Agekian-Anosova region x >= 0, y >= 0,
              (x + 1/2)^2 + y^2 <= 1, which holds every triangle shape once. Each is scaled to
              energy E = -1 (G = m = 1), so the crossing time is T_cr = G M^(5/2) / (2|E|)^(3/2) = 5.51.
  integrator  no softening. The logarithmic-Hamiltonian leapfrog (Mikkola and Tanikawa 1999; Preto and
              Tremaine 1999) follows two-body close approaches regularly, because it integrates the
              Kepler problem without error in the orbit's shape. It is composed to fourth order
              (Yoshida 1990), with a fixed step in its own time variable, so physical steps shrink
              automatically in close approaches. The energy error of every run is reported
              (the worst seen at any check, and at the end), with each run's closest approach.
  growth      the exact tangent map of the same steps carries a small difference along each run; its
              time shift is removed, so growth is measured at equal physical time. The growth rate
              of a run is ln(growth)/t over its three-body phase, in units of 1/T_cr.
  breakup     a pair plus one, declared when a pair is bound, the third body has positive energy
              relative to the pair's centre of mass, is moving away, and is farther than 20 pair
              semi-major axes. Runs stop at breakup or at 200 T_cr.
  controls    an eccentric pair (two bodies) under the same integrator, and B5's own three-body start
              without softening.

Run: python three_body_ensemble.py OUTDIR [N] [WORKERS] [DS]
     (numba; N = 1000 runs on 6 workers takes a few minutes)
"""
import multiprocessing as mp
import os
import sys
import time

import numpy as np
from numba import njit

TCR = 3.0 ** 2.5 / 2.0 ** 1.5
W1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
W0 = -(2.0 ** (1.0 / 3.0)) * W1


@njit(cache=False)
def forces(q, m, n):
    """Forces F (flat 2n), Omega = sum m_i m_j / r_ij (= -U), and J = dF/dq (2n x 2n)."""
    F = np.zeros(2 * n)
    J = np.zeros((2 * n, 2 * n))
    om = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            dx = q[2 * j] - q[2 * i]
            dy = q[2 * j + 1] - q[2 * i + 1]
            r2 = dx * dx + dy * dy
            r = np.sqrt(r2)
            r3 = r2 * r
            r5 = r3 * r2
            mm = m[i] * m[j]
            om += mm / r
            fx = mm * dx / r3
            fy = mm * dy / r3
            F[2 * i] += fx
            F[2 * i + 1] += fy
            F[2 * j] -= fx
            F[2 * j + 1] -= fy
            kxx = mm * (1.0 / r3 - 3.0 * dx * dx / r5)
            kyy = mm * (1.0 / r3 - 3.0 * dy * dy / r5)
            kxy = -mm * 3.0 * dx * dy / r5
            for (a, b, s) in ((i, j, 1.0), (i, i, -1.0), (j, i, 1.0), (j, j, -1.0)):
                J[2 * a, 2 * b] += s * kxx
                J[2 * a, 2 * b + 1] += s * kxy
                J[2 * a + 1, 2 * b] += s * kxy
                J[2 * a + 1, 2 * b + 1] += s * kyy
    return F, om, J


@njit(cache=False)
def drift(q, p, tl, dq, dp, h, mv, pt):
    """q += h v / W, t += h / W with W = T(p) + pt; tl = [t, dt] (time and its tangent)."""
    T = 0.0
    vdp = 0.0
    for k in range(p.shape[0]):
        T += 0.5 * p[k] * p[k] / mv[k]
        vdp += p[k] / mv[k] * dp[k]
    W = T + pt
    for k in range(q.shape[0]):
        v = p[k] / mv[k]
        dq[k] += h * (dp[k] / mv[k] / W - v * vdp / (W * W))
        q[k] += h * v / W
    tl[1] -= h * vdp / (W * W)
    tl[0] += h / W


@njit(cache=False)
def kick(q, p, dq, dp, h, m, n):
    """p += h F / Omega, with its tangent."""
    F, om, J = forces(q, m, n)
    Fdq = 0.0
    for k in range(2 * n):
        Fdq += F[k] * dq[k]
    Jdq = J @ dq
    for k in range(2 * n):
        dp[k] += h * (Jdq[k] / om - F[k] * Fdq / (om * om))
        p[k] += h * F[k] / om


@njit(cache=False)
def step(q, p, tl, dq, dp, ds, m, mv, pt, n):
    for w in (W1, W0, W1):
        h = w * ds
        drift(q, p, tl, dq, dp, 0.5 * h, mv, pt)
        kick(q, p, dq, dp, h, m, n)
        drift(q, p, tl, dq, dp, 0.5 * h, mv, pt)


@njit(cache=False)
def energy(q, p, m, mv, n):
    T = 0.0
    for k in range(2 * n):
        T += 0.5 * p[k] * p[k] / mv[k]
    F, om, J = forces(q, m, n)
    return T - om


@njit(cache=False)
def phys_lognorm(q, p, tl, dq, dp, m, mv, n, logacc, pos_only):
    """ln |difference at equal physical time| = ln |(dq - v dt, dp - F dt)| + accumulated log
    (positions only if pos_only, as B5 measured)."""
    F, om, J = forces(q, m, n)
    s = 0.0
    for k in range(2 * n):
        a = dq[k] - p[k] / mv[k] * tl[1]
        b = dp[k] - F[k] * tl[1]
        s += a * a if pos_only else a * a + b * b
    return 0.5 * np.log(s) + logacc


@njit(cache=False)
def breakup(q, p, m):
    """For three bodies: index of the escaper, or -1; plus the pair's semi-major axis and eccentricity."""
    for k in range(3):
        i = (k + 1) % 3
        j = (k + 2) % 3
        mi, mj, mk = m[i], m[j], m[k]
        M2 = mi + mj
        rx = q[2 * j] - q[2 * i]
        ry = q[2 * j + 1] - q[2 * i + 1]
        vx = p[2 * j] / mj - p[2 * i] / mi
        vy = p[2 * j + 1] / mj - p[2 * i + 1] / mi
        r = np.sqrt(rx * rx + ry * ry)
        mu = mi * mj / M2
        Eb = 0.5 * mu * (vx * vx + vy * vy) - mi * mj / r
        if Eb >= 0:
            continue
        a = mi * mj / (2.0 * -Eb)
        Rx = q[2 * k] - (mi * q[2 * i] + mj * q[2 * j]) / M2
        Ry = q[2 * k + 1] - (mi * q[2 * i + 1] + mj * q[2 * j + 1]) / M2
        Vx = p[2 * k] / mk - (p[2 * i] + p[2 * j]) / M2
        Vy = p[2 * k + 1] / mk - (p[2 * i + 1] + p[2 * j + 1]) / M2
        R = np.sqrt(Rx * Rx + Ry * Ry)
        mu3 = mk * M2 / (mk + M2)
        E3 = 0.5 * mu3 * (Vx * Vx + Vy * Vy) - mk * M2 / R
        if E3 > 0 and Rx * Vx + Ry * Vy > 0 and R > 20.0 * a:
            L = mu * (rx * vy - ry * vx)
            e = np.sqrt(max(0.0, 1.0 + 2.0 * Eb * L * L / (mu * (mi * mj) ** 2)))
            return k, a, e
    return -1, 0.0, 0.0


@njit(cache=False)
def run(q0, p0, m, dq0, dp0, ds, t_max, n_ckpt, ckpt_dt, check_every, three, pos_only):
    n = m.shape[0]
    mv = np.repeat(m, 2)
    q = q0.copy()
    p = p0.copy()
    dq = dq0.copy()
    dp = dp0.copy()
    tl = np.zeros(2)
    E0 = energy(q, p, m, mv, n)
    pt = -E0
    logacc = 0.0
    series = np.full(n_ckpt, np.nan)
    series[0] = phys_lognorm(q, p, tl, dq, dp, m, mv, n, logacc, pos_only)
    nxt = 1
    worst_dE = 0.0
    steps = 0
    esc, a, e = -1, 0.0, 0.0
    rmin = 1e300
    while tl[0] < t_max:
        step(q, p, tl, dq, dp, ds, m, mv, pt, n)
        steps += 1
        for i in range(n):
            for j in range(i + 1, n):
                r = np.sqrt((q[2 * j] - q[2 * i]) ** 2 + (q[2 * j + 1] - q[2 * i + 1]) ** 2)
                if r < rmin:
                    rmin = r
        nrm = 0.0
        for k in range(2 * n):
            nrm += dq[k] * dq[k] + dp[k] * dp[k]
        nrm += tl[1] * tl[1]
        if nrm > 1e60:
            c = np.sqrt(nrm)
            for k in range(2 * n):
                dq[k] /= c
                dp[k] /= c
            tl[1] /= c
            logacc += np.log(c)
        while nxt < n_ckpt and tl[0] >= nxt * ckpt_dt:
            series[nxt] = phys_lognorm(q, p, tl, dq, dp, m, mv, n, logacc, pos_only)
            nxt += 1
        if steps % check_every == 0:
            dE = abs(energy(q, p, m, mv, n) - E0) / abs(E0)
            if dE > worst_dE:
                worst_dE = dE
            if three:
                esc, a, e = breakup(q, p, m)
                if esc >= 0:
                    break
    final = phys_lognorm(q, p, tl, dq, dp, m, mv, n, logacc, pos_only)
    dE = abs(energy(q, p, m, mv, n) - E0) / abs(E0)
    if dE > worst_dE:
        worst_dE = dE
    return tl[0], esc, a, e, final, series, worst_dE, steps, dE, rmin


def free_fall_start(x, y):
    q = np.array([[-0.5, 0.0], [0.5, 0.0], [x, y]])
    q -= q.mean(axis=0)
    U = -sum(1.0 / np.linalg.norm(q[i] - q[j]) for i in range(3) for j in range(i + 1, 3))
    return (q * -U).reshape(-1)            # scaled so that E = U = -1


def sample_region(rng, N):
    pts = []
    while len(pts) < N:
        x, y = rng.uniform(0, 0.5), rng.uniform(0, 1.0)
        if (x + 0.5) ** 2 + y ** 2 <= 1.0:
            pts.append((x, y))
    return np.array(pts)


def tangent_start(rng, q):
    """Random unit difference on the energy surface (at rest, energy moves only with F . dq)."""
    m = np.ones(3)
    F, om, J = forces(q, m, 3)
    dq = rng.normal(size=6)
    dp = rng.normal(size=6)
    dq -= (dq @ F) / (F @ F) * F
    nrm = np.sqrt(dq @ dq + dp @ dp)
    return dq / nrm, dp / nrm


def worker(args):
    idx, x, y, seed, ds, tmax_cr = args
    rng = np.random.default_rng(seed)
    q = free_fall_start(x, y)
    dq, dp = tangent_start(rng, q)
    n_ckpt = int(tmax_cr) + 1
    t, esc, a, e, final, series, dE, steps, dEf, rmin = run(q, np.zeros(6), np.ones(3), dq, dp, ds,
                                                            tmax_cr * TCR, n_ckpt, TCR, 200, True, False)
    return idx, x, y, t, esc, a, e, final, series, dE, steps, dEf, rmin


def main():
    outdir = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else min(6, os.cpu_count() or 1)
    ds = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-3
    tmax_cr = 200
    os.makedirs(outdir, exist_ok=True)
    rng = np.random.default_rng(20261223)
    pts = sample_region(rng, N)
    seeds = rng.integers(0, 2 ** 31, size=N)
    jobs = [(i, pts[i, 0], pts[i, 1], int(seeds[i]), ds, tmax_cr) for i in range(N)]
    t0 = time.time()
    with mp.Pool(workers) as pool:
        res = sorted(pool.map(worker, jobs, chunksize=4))
    print(f"T4. {N} free-fall triples, ds = {ds}, up to {tmax_cr} T_cr (T_cr = {TCR:.3f}), "
          f"{workers} workers, {time.time() - t0:.0f} s")
    t_end = np.array([r[3] for r in res]) / TCR
    esc = np.array([r[4] for r in res])
    a_b = np.array([r[5] for r in res])
    e_b = np.array([r[6] for r in res])
    final = np.array([r[7] for r in res])
    series = np.array([r[8] for r in res])
    dE = np.array([r[9] for r in res])
    steps = np.array([r[10] for r in res])
    dEf = np.array([r[11] for r in res])
    rmin = np.array([r[12] for r in res])
    np.savez(os.path.join(outdir, f"ensemble_ds{ds:g}.npz"), pts=pts, t_end=t_end, esc=esc, a=a_b, e=e_b,
             final=final, series=series, dE=dE, steps=steps, dEf=dEf, rmin=rmin)
    broke = esc >= 0
    rate = final / t_end                          # ln(growth) per T_cr over the three-body phase
    for label, x in (("worst seen at any check (every 200 steps)", dE), ("at the end of the run", dEf)):
        print(f"energy error |dE/E|, {label}: median {np.median(x):.1e}, 99th percentile"
              f" {np.percentile(x, 99):.1e}, largest {x.max():.1e}; runs above 1e-6: {(x > 1e-6).sum()}")
    print("closest approach of any two bodies (initial size about 1): runs closer than 1e-3, 1e-5, 1e-7, 1e-9:"
          f" {(rmin < 1e-3).sum()}, {(rmin < 1e-5).sum()}, {(rmin < 1e-7).sum()}, {(rmin < 1e-9).sum()}")
    far = rmin >= 1e-5
    print(f"  worst energy error above 1e-6: {(dE[far] > 1e-6).mean():.0%} of runs that never came closer than 1e-5,"
          f" {(dE[~far] > 1e-6).mean():.0%} of runs that did")
    print(f"broke into a pair plus one by 200 T_cr: {broke.sum()} of {N} ({100 * broke.mean():.1f}%)")
    for lim in (10, 30, 100, 200):
        print(f"  by {lim:3d} T_cr: {100 * (broke & (t_end <= lim)).mean():5.1f}%")
    tb = t_end[broke]
    print(f"breakup time (T_cr): quartiles {np.percentile(tb, 25):.1f}, {np.median(tb):.1f},"
          f" {np.percentile(tb, 75):.1f}; 90th percentile {np.percentile(tb, 90):.1f}")
    print(f"pair left behind: median semi-major axis {np.median(a_b[broke]):.3f},"
          f" median eccentricity {np.median(e_b[broke]):.3f}")
    ok = t_end >= 2.0
    for label, sel in (("all runs lasting >= 2 T_cr", ok), ("of those, energy error <= 1e-6", ok & (dE <= 1e-6))):
        r = rate[sel]
        print(f"growth rate, {label} ({sel.sum()} runs): quartiles {np.percentile(r, 25):.2f},"
              f" {np.median(r):.2f}, {np.percentile(r, 75):.2f} per T_cr;"
              f" positive in {100 * (r > 0).mean():.1f}%; e-fold time {1 / np.median(r):.2f} T_cr")
    print("the same statistics on subsets (a check that near-collisions do not drive them):")
    print("  subset                                runs   broke by 200 T_cr   median breakup   growth-rate quartiles")
    for label, sel in (("all", np.ones(N, bool)), ("closest approach never below 1e-5", far),
                       ("worst energy error <= 1e-6", dE <= 1e-6)):
        r = rate[sel & ok]
        print(f"  {label:36s} {sel.sum():5d}   {100 * broke[sel].mean():8.1f}%       {np.median(t_end[sel & broke]):8.1f}"
              f"        {np.percentile(r, 25):.2f} {np.median(r):.2f} {np.percentile(r, 75):.2f}")
    med = np.nanmedian(np.where(np.isfinite(series), series - series[:, :1], np.nan), axis=0)
    alive = np.isfinite(series).sum(axis=0)
    print("median ln(growth) of runs still intact, by time:")
    print("  t/T_cr " + " ".join(f"{k:6d}" for k in (1, 2, 5, 10, 20, 50, 100)))
    print("  ln     " + " ".join(f"{med[k]:6.1f}" for k in (1, 2, 5, 10, 20, 50, 100)))
    print("  intact " + " ".join(f"{alive[k]:6d}" for k in (1, 2, 5, 10, 20, 50, 100)))

    # control 1: an eccentric pair under the same integrator
    q2 = np.array([-1.0, 0.0, 1.0, 0.0])
    p2 = np.array([0.0, -0.35, 0.0, 0.35])
    d2q = np.array([1.0, 0.0, 0.0, 0.0])
    t, _, _, _, fin2, ser2, dE2, _, _, _ = run(q2, p2, np.ones(2), d2q, np.zeros(4), ds, 200 * TCR, 201, TCR, 200, False, True)
    print("control, two bodies (B5's pair, no softening; positions, as B5): ln(growth) at t/T_cr = 10, 50, 200:"
          f" {ser2[10] - ser2[0]:.2f}, {ser2[50] - ser2[0]:.2f}, {ser2[200] - ser2[0]:.2f};"
          f" rate at 200 T_cr = {(ser2[200] - ser2[0]) / 200:.4f} per T_cr; energy error {dE2:.1e}")

    # control 2: B5's three-body start, no softening, growth of a shift of body 0 along x
    q3 = np.array([-1.0, 0.0, 1.0, 0.0, 0.0, 0.6])
    p3 = np.array([0.0, -0.45, 0.0, 0.45, 0.25, 0.0])
    d3q = np.zeros(6)
    d3q[0] = 1.0
    t, esc3, a3, e3, fin3, ser3, dE3, _, _, rmin3 = run(q3, p3, np.ones(3), d3q, np.zeros(6), ds, 60.0, 13, 5.0, 200, False, True)
    tb3, escb, ab3, eb3 = run(q3, p3, np.ones(3), d3q, np.zeros(6), ds, 60.0, 13, 5.0, 200, True, True)[:4]
    print("control, B5's three bodies without softening (positions, as B5): growth factor at t = 5, 10, 20, 40, 60:"
          f" {np.exp(ser3[1] - ser3[0]):.3g}, {np.exp(ser3[2] - ser3[0]):.3g},"
          f" {np.exp(ser3[4] - ser3[0]):.3g}, {np.exp(ser3[8] - ser3[0]):.3g}, {np.exp(ser3[12] - ser3[0]):.3g}"
          f" (B5 softened: 1.15e7 at 60); energy error {dE3:.1e}; closest approach {rmin3:.1e}")
    print("  B5's start " + (f"breaks into a pair plus one at t = {tb3:.1f} (escaper {escb}, pair a = {ab3:.3f}, e = {eb3:.3f})"
                             if escb >= 0 else "is still intact at t = 60"))


if __name__ == "__main__":
    main()
