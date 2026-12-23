"""watkins_squared.py -- round 11, the squared lead (registered/REGISTERED_2026-12-23_the_squared_lead.md).

  python -I watkins_squared.py selftest              synthetic lattices only; computes no curve
  python -I watkins_squared.py score RESULTS.json    the registered criteria, on watkins_round.py's output

RESULTS.json is the output of `watkins_round.py compute` (round 10's script, unchanged): one record per curve,
with its stratum, its height Gram matrix G and its reduced shape (x, y).
"""
import json
import math
import random
import sys

WATKINS = {1: 0.935, 2: 0.354, 4: 0.094, 8: 0.017, 16: 0.002}
WATKINS_X = [0.090, 0.096, 0.098, 0.099, 0.100, 0.100, 0.102, 0.105, 0.106, 0.105]
ROUND10 = {'A': (106, 1052), 'B': (163, 1998), 'C': (172, 1985), 'D': (194, 1974), 'U': (364, 3968)}
LEVELS = (1, 2, 4, 8, 16)


def reduce_gram(G):
    """Gauss reduction of a 2x2 Gram matrix; returns (A, B, C) with |2B| <= A <= C (as in watkins_round.shape)"""
    A, B, C = G[0][0], G[0][1], G[1][1]
    for _ in range(300):
        if A > C:
            A, C = C, A
        k = round(B / A)
        if k == 0:
            break
        C, B = C - 2 * k * B + k * k * A, B - k * A
    if A > C:
        A, C = C, A
    return A, B, C


def shape(G):
    A, B, C = reduce_gram(G)
    return abs(B) / A, math.sqrt(A * C - B * B) / A


def reduce_point(zx, zy):
    """z = zx + i*zy, zy > 0, into the fundamental domain; returns (|Re z|, Im z)"""
    for _ in range(1000):
        zx -= round(zx)
        d = zx * zx + zy * zy
        if d < 1 - 1e-15:
            zx, zy = -zx / d, zy / d
        else:
            break
    return abs(zx), zy


def t_identity(x, y):
    return x, y


def t_slip(x, y):
    """S: heights used as lengths. z' = |z| z, reduced again."""
    r = math.hypot(x, y)
    return reduce_point(r * x, r * y)


def t_proj(x, y):
    """T: x kept, |z'| = |z|^2."""
    r2 = x * x + y * y
    return x, math.sqrt(r2 * r2 - x * x)


def t_square(x, y):
    """Q: y' = y^2, x kept (the literal rival; not reduced)."""
    return x, y * y


TRANSFORMS = [('I', "true shapes (round 10's quantity)", t_identity),
              ('S', "heights as lengths, z' = |z| z, reduced (primary)", t_slip),
              ('T', "x kept, |z'| = |z|^2 (secondary)", t_proj),
              ('Q', "y' = y^2, x kept (rival)", t_square)]


def shares(pts):
    n = len(pts)
    return {Y: sum(1 for x, y in pts if y >= Y) / n for Y in LEVELS}


def x_tenths(pts):
    sel = [x for x, y in pts if y >= 1]
    cnt = [0] * 10
    for x in sel:
        cnt[min(int(x / 0.05), 9)] += 1
    return cnt, len(sel)


def se(p, n):
    return math.sqrt(p * (1 - p) / n)


def haar_points(n, rng):
    """uniform (Haar) shapes on SL2(Z)\\H with 0 <= x <= 1/2: x has density proportional to 1/sqrt(1 - x^2),
    and given x, y = sqrt(1 - x^2)/u with u uniform on (0, 1]"""
    out = []
    while len(out) < n:
        x = rng.uniform(0, 0.5)
        if rng.random() * math.sqrt(1 - x * x) > math.sqrt(0.75):
            continue
        u = 1.0 - rng.random()
        out.append((x, math.sqrt(1 - x * x) / u))
    return out


def selftest():
    rng = random.Random(20261223)
    ok = True
    # 1. Haar shapes: the identity must give the uniform law's tail (3/pi)/Y
    pts = haar_points(200000, rng)
    sh = shares(pts)
    print("1. Haar sample, 200 000 synthetic shapes: share with y >= Y against (3/pi)/Y")
    for Y in LEVELS:
        expect = 3 / (math.pi * Y)
        z = (sh[Y] - expect) / se(expect, len(pts))
        good = abs(z) < 4
        ok &= good
        print(f"   Y = {Y:2d}: {sh[Y]:.4f} against {expect:.4f} ({z:+.1f} s.e.) {'ok' if good else 'FAIL'}")
    # 2. the closed form of S equals the literal mechanism: lengths ĥ(P), ĥ(Q), angle from the pairing
    worst = 0.0
    for _ in range(20000):
        a = math.exp(rng.uniform(-3, 3))
        c = a * math.exp(rng.uniform(0, 4))
        b = rng.uniform(-1, 1) * math.sqrt(a * c) * 0.999
        A, B, C = reduce_gram([[a, b], [b, c]])
        x, y = abs(B) / A, math.sqrt(A * C - B * B) / A
        cos_t = B / math.sqrt(A * C)
        literal = [[A * A, A * C * cos_t], [A * C * cos_t, C * C]]   # P' = (A, 0), Q' = C (cos t, sin t)
        xs, ys = shape(literal)
        xc, yc = t_slip(x, y)
        worst = max(worst, abs(xs - xc), abs(ys - yc) / ys)
    good = worst < 1e-9
    ok &= good
    print(f"2. S against the literal mechanism on 20 000 random lattices: largest difference {worst:.1e} "
          f"{'ok' if good else 'FAIL'}")
    # 3. every transform returns a point with 0 <= x <= 1/2; S and T stay in the fundamental domain
    bad = 0
    for x, y in pts[:50000]:
        for name, _, f in TRANSFORMS:
            xx, yy = f(x, y)
            if not (0 <= xx <= 0.5 + 1e-12 and yy > 0):
                bad += 1
            if name in 'ST' and xx * xx + yy * yy < 1 - 1e-9:
                bad += 1
    good = bad == 0
    ok &= good
    print(f"3. range checks on 50 000 shapes x 4 transforms: {bad} violations {'ok' if good else 'FAIL'}")
    # 4. for information only: the transforms applied to Haar shapes (no criterion)
    print("4. for information, the transforms on Haar shapes (no criterion):")
    for name, label, f in TRANSFORMS:
        s = shares([f(x, y) for x, y in pts])
        print(f"   {name}  " + "  ".join(f"y>={Y}: {s[Y]:.4f}" for Y in LEVELS) + f"   {label}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


def score(results_path):
    res = json.load(open(results_path))
    by = {}
    for r in res:
        by.setdefault(r['stratum'], []).append(r)
    print(f"{len(res)} records; strata: " + ", ".join(f"{k} {len(v)}" for k, v in sorted(by.items())))

    # R0: the reproduction of round 10
    r0 = True
    print("R0 (reproduction of round 10):")
    for k in ('A', 'B', 'C', 'D', 'U'):
        good_rows = [r for r in by.get(k, []) if r.get('ok')]
        thin = sum(1 for r in good_rows if r['y'] >= 2)
        n = len(good_rows)
        t10, n10 = ROUND10[k]
        share, share10 = thin / n if n else float('nan'), t10 / n10
        tol = 0.003 if k == 'U' else 0.005
        good = n > 0 and abs(share - share10) <= tol and (k != 'U' or abs(n - n10) <= 10)
        r0 &= good
        print(f"   {k}: {thin}/{n} = {share:.4f}; round 10 {t10}/{n10} = {share10:.4f}  {'ok' if good else 'MISS'}")
    print("R0 ->", "PASS" if r0 else "FAIL: the round is void")
    if not r0:
        return

    U = [(r['x'], r['y']) for r in by['U'] if r.get('ok')]
    n = len(U)
    print(f"\nstratum U, Watkins's population: n = {n}")
    print("   Watkins (2006), published   " + "  ".join(f"y>={Y}: {WATKINS[Y]:.4f}" for Y in LEVELS))
    table = {}
    for name, label, f in TRANSFORMS:
        P = [f(x, y) for x, y in U]
        s = shares(P)
        cnt, nx = x_tenths(P)
        table[name] = (P, s, cnt, nx)
        print(f"   {name}  " + "  ".join(f"y>={Y}: {s[Y]:.4f}" for Y in LEVELS)
              + f"   largest y' {max(y for x, y in P):.2f}   {label}")
        zs = "  ".join(f"{(s[Y] - WATKINS[Y]) / se(WATKINS[Y], n):+6.1f}" for Y in LEVELS)
        print(f"      distance from Watkins, in s.e. at y >= 1, 2, 4, 8, 16: {zs}")

    # R1 (decisive): S at 2 and 8
    s = table['S'][1]
    z2 = (s[2] - WATKINS[2]) / se(WATKINS[2], n)
    z8 = (s[8] - WATKINS[8]) / se(WATKINS[8], n)
    if abs(z2) <= 3 and abs(z8) <= 3:
        v1 = 'HOLDS'
    elif abs(z2) > 6 or abs(z8) > 6:
        v1 = 'DIES'
    else:
        v1 = 'UNDECIDED'
    print(f"\nR1 (S reproduces y' >= 2 and y' >= 8): {s[2]:.4f} ({z2:+.1f} s.e.) and {s[8]:.4f} ({z8:+.1f} s.e.) -> {v1}")

    # R2 (not independent): S at 1, 4, 16
    zz = {Y: (s[Y] - WATKINS[Y]) / se(WATKINS[Y], n) for Y in (1, 4, 16)}
    v2 = all(abs(z) <= 3 for z in zz.values())
    print("R2 (S at y' >= 1, 4, 16 within 3 s.e.; not independent): "
          + ", ".join(f"{s[Y]:.4f} ({zz[Y]:+.1f})" for Y in (1, 4, 16)) + f" -> {'HOLDS' if v2 else 'MISSES'}")

    # R3 (blind): the lean toward 1/2 among y' >= 1
    def lean(name):
        cnt, nx = table[name][2], table[name][3]
        p = sum(cnt[5:]) / nx
        d, sd = 2 * p - 1, 2 * se(p, nx)
        return p, d, sd, nx
    p, d, sd, nx = lean('S')
    print(f"R3 (S leans toward 1/2): share with x' >= 1/4 among {nx} curves with y' >= 1 is {p:.4f}; "
          f"2p - 1 = {d:+.4f} ({d / sd:+.1f} s.e.) -> {'HOLDS' if d >= 2 * sd else 'MISSES'}   (Watkins: p = 0.517)")
    p, d, sd, nx = lean('I')
    print(f"   control, I: p = {p:.4f}; 2p - 1 = {d:+.4f} ({d / sd:+.1f} s.e.)")

    # R4 (known): the rival at y >= 1
    q = table['Q'][1]
    print(f"R4 (rival Q at y' >= 1): {q[1]:.4f} ({(q[1] - WATKINS[1]) / se(WATKINS[1], n):+.1f} s.e. from 0.935)")

    # the horizontal distribution, beside Watkins's Table 1 (descriptive)
    print("\nx in ten bins of width 0.05 for y' >= 1 (Watkins's Table 1); chi-square against his shares, 9 d.f.:")
    print("   Watkins  " + " ".join(f"{v:.3f}" for v in WATKINS_X))
    for name, _, _ in TRANSFORMS:
        cnt, nx = table[name][2], table[name][3]
        chi = sum((c - nx * w) ** 2 / (nx * w) for c, w in zip(cnt, WATKINS_X))
        print(f"   {name}        " + " ".join(f"{c / nx:.3f}" for c in cnt) + f"   (n = {nx}, chi2 = {chi:.1f})")


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'selftest':
        sys.exit(0 if selftest() else 1)
    elif len(sys.argv) >= 3 and sys.argv[1] == 'score':
        score(sys.argv[2])
    else:
        print(__doc__)
