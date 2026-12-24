"""Checks for TWO_PAIRS_AND_ONE.md: Brayden's reading (2026-12-23) of Erdos problems 376, 406, 503, 101 and 588 as
"2 sets of 2 plus one... for one in 3". Every fact the note states is checked here.  python two_pairs_and_one.py

A. Digits (#376, #406). Kummer (1852): p does not divide C(2n, n) exactly when doubling n in base p carries nowhere,
   i.e. every base-p digit d has 2d < p. The mirror d -> -d (mod p) fixes 0 and pairs the other digits; the carry-free
   digits are 0 and the low member of each pair. Base 5: pairs {1,4}, {2,3} and the fixed 0 (two sets of two plus one).
B. #406 is the base-3 case at n = 2^k: 2^k has only digits 0 and 1 in base 3 exactly when 3 does not divide C(2^(k+1), 2^k).
C. #503. The regular pentagon with its centre: every three of the six points make an isosceles triangle, and each of
   the pentagon's five mirrors fixes one vertex and swaps two pairs.
D. #101 / #588. On two curves of degree two, a line meets each in at most two points, so no line holds five.
   For the parabolas y = x^2 and y = x^2 + c, a line meets them at x1, x2 and x3, x4 exactly when
   x1 + x2 = x3 + x4 and (x3 - x1)(x4 - x1) = c; for xy = 1 and xy = c, t1 + t2 = s1 + s2 and t1*t2 = c*s1*s2.
   Each time one condition adds and the other multiplies. Whole-number points on the parabola pair are counted
   against the best known numbers of four-point lines (OEIS A006065)."""
import itertools, math
import numpy as np

ok = True
def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)

# ---------------------------------------------------------------- A. digits
def digits(n, p):
    out = []
    while n:
        n, d = divmod(n, p); out.append(d)
    return out or [0]

for p in (3, 5, 7):
    mirror_pairs = sorted({tuple(sorted((d, (-d) % p))) for d in range(1, p)})
    fixed = [d for d in range(p) if (-d) % p == d]
    carry_free = [d for d in range(p) if 2 * d < p]
    check(f"base {p}: mirror fixes {fixed}, pairs {mirror_pairs}, carry-free digits {carry_free} = 0 + low side of each pair",
          fixed == [0] and carry_free == [0] + [a for a, b in mirror_pairs])
    bad = [n for n in range(0, 2001) if (math.comb(2 * n, n) % p != 0) != all(2 * d < p for d in digits(n, p))]
    check(f"base {p}: Kummer test against exact C(2n,n) for n <= 2000 (mismatches: {len(bad)})", not bad)

both = [n for n in range(0, 10001) if all(all(2 * d < p for d in digits(n, p)) for p in (3, 5, 7))]
check(f"#376 set up to 10^4 is {both} (OEIS A030979 starts 0,1,10,756,757,3160,3186,3187,3250,7560,7561,7651)",
      both == [0, 1, 10, 756, 757, 3160, 3186, 3187, 3250, 7560, 7561, 7651])
print("   expected count up to x grows like x^e, e = sum over primes of log((p+1)/2)/log p, minus (number of primes - 1):")
for S in ((3,), (3, 5), (3, 5, 7), (3, 5, 7, 11)):
    e = sum(math.log((p + 1) / 2) / math.log(p) for p in S) - (len(S) - 1)
    print(f"     primes {S}: e = {e:+.5f}")
tail = lambda K: sum((2 / 3) ** (k * math.log(2) / math.log(3)) for k in range(K, 20000))
print(f"   #406 heuristic: chance that 2^k has only base-3 digits 0,1 is about (2/3)^(k log2/log3), a convergent sum;"
      f" expected number with k >= 9: {tail(9):.2f}, with k >= 100: {tail(100):.1e} (finite side)")

# ---------------------------------------------------------------- B. #406
agree = all((max(digits(2 ** k, 3)) <= 1) == (math.comb(2 ** (k + 1), 2 ** k) % 3 != 0) for k in range(0, 13))
check("#406: '2^k uses only digits 0,1 in base 3' equals '3 does not divide C(2^(k+1), 2^k)', exact for k <= 12", agree)
d3 = [1]; zero_one = []; one_two = []
for k in range(0, 3001):                                   # base-3 digits of 2^k, doubled in place
    if k:
        c = 0
        for i in range(len(d3)):
            v = 2 * d3[i] + c; d3[i] = v % 3; c = v // 3
        if c: d3.append(c)
    if max(d3) <= 1: zero_one.append(k)
    if min(d3) >= 1: one_two.append(k)
check(f"#406: k <= 3000 with 2^k in digits 0,1 only: {zero_one}", zero_one == [0, 2, 8])
check(f"#406 variant: largest k <= 3000 with 2^k in digits 1,2 only: {one_two[-1]} (statement: 2^15)", one_two[-1] == 15)

# ---------------------------------------------------------------- C. #503
P = [np.array([math.cos(2 * math.pi * j / 5 + math.pi / 2), math.sin(2 * math.pi * j / 5 + math.pi / 2)]) for j in range(5)]
pts = P + [np.zeros(2)]
def isosceles(a, b, c, tol=1e-12):
    s = sorted([np.linalg.norm(a - b), np.linalg.norm(b - c), np.linalg.norm(a - c)])
    return s[1] - s[0] < tol or s[2] - s[1] < tol
check("#503: all 20 triples of pentagon + centre are isosceles",
      all(isosceles(*t) for t in itertools.combinations(pts, 3)))
mirror_ok = True
for j in range(5):                                         # mirror through vertex j and the centre
    u = P[j] / np.linalg.norm(P[j])
    image = [2 * (p @ u) * u - p for p in P]
    perm = [int(np.argmin([np.linalg.norm(q - r) for r in P])) for q in image]
    fixed = [i for i in range(5) if perm[i] == i]
    pairs = {tuple(sorted((i, perm[i]))) for i in range(5) if perm[i] != i}
    mirror_ok &= (fixed == [j] and len(pairs) == 2)
check("#503: each mirror of the pentagon fixes one vertex and swaps two pairs", mirror_ok)

# ---------------------------------------------------------------- D. #101 / #588
rng = np.random.default_rng(20261223); worst = 0.0
for _ in range(1000):                                      # random lines meeting both parabolas twice
    c = rng.uniform(-3, 3); a = rng.uniform(-4, 4); b = rng.uniform(max(0, c) + 0.1, 6)
    r1 = np.roots([1, -a, -b]); r2 = np.roots([1, -a, c - b])
    x1, x2 = r1.real; x3, x4 = r2.real
    worst = max(worst, abs((x1 + x2) - (x3 + x4)), abs((x3 - x1) * (x4 - x1) - c))
check(f"#101: on y = x^2 and y = x^2 + c, x1+x2 = x3+x4 and (x3-x1)(x4-x1) = c (1000 random lines, worst error {worst:.1e})",
      worst < 1e-9)

worst = 0.0
for _ in range(1000):                                      # the same for the hyperbolas xy = 1 and xy = c
    c = rng.uniform(0.2, 3); s1, s2 = rng.uniform(0.3, 3, 2)
    t1, t2 = np.roots([1, -(s1 + s2), c * s1 * s2])        # where the line through (s1,1/s1), (s2,1/s2) meets xy = c
    if abs(t1.imag) > 1e-12: continue
    t1, t2 = t1.real, t2.real
    slope = -1 / (s1 * s2); icpt = (s1 + s2) / (s1 * s2)
    worst = max(worst, abs(t1 * (slope * t1 + icpt) - c), abs(t2 * (slope * t2 + icpt) - c))
check(f"#101: on xy = 1 and xy = c, the line through two points of the first meets the second where t1+t2 = s1+s2 and "
      f"t1*t2 = c*s1*s2 (worst error {worst:.1e})", worst < 1e-9)

def lines_formula(m, c):
    """Lines with two points on y = x^2 and two on y = x^2 + c, x-coordinates from 1..m: t*u = c with
    t = x3 - x1, u = x4 - x1; each line is counted 4 times over the orderings."""
    tot = 0
    for t in range(-c, c + 1):
        if t == 0 or c % t: continue
        u = c // t
        if t == u or t + u == 0: continue
        vals = (0, t, u, t + u); tot += max(0, m - (max(vals) - min(vals)))
    return tot // 4

def lines_brute(m, c):
    B = set(range(1, m + 1)); n = 0
    for x1, x2 in itertools.combinations(range(1, m + 1), 2):
        a = x1 + x2; disc = a * a - 4 * (c + x1 * x2)
        if disc <= 0: continue
        r = math.isqrt(disc)
        if r * r == disc and (a + r) % 2 == 0 and (a + r) // 2 in B and (a - r) // 2 in B: n += 1
    return n

check("#101: divisor count equals brute force (m = 6, 11, 20; c < 200)",
      all(lines_formula(m, c) == lines_brute(m, c) for m in (6, 11, 20) for c in range(1, 200)))
A006065 = [0, 0, 0, 1, 1, 1, 2, 2, 3, 5, 6, 7, 9, 10, 12, 15, 16, 18, 20, 23]       # n = 1..20, the best known
print("   2m points with whole-number x on two parabolas, best gap c: four-point lines   (A006065 where listed)")
prev = None; small_ok = True
for m in (4, 5, 6, 7, 8, 9, 10, 20, 40, 80, 160, 320, 640, 1280):
    cnt, c = max((lines_formula(m, c), c) for c in range(1, min(m * m // 4 + 2, 20000)))
    ref = A006065[2 * m - 1] if 2 * m <= 20 else None
    if ref is not None: small_ok &= cnt <= ref
    g = f"   growth exponent since previous row {math.log(cnt / prev[1]) / math.log(m / prev[0]):.2f}" if prev and m >= 20 else ""
    print(f"     n = {2*m:5d}  lines = {cnt:6d}  (c = {c:5d})" + (f"   best known {ref}" if ref is not None else "") + g)
    prev = (m, cnt)
check("#101: at n <= 20 these configurations stay at or below the best known counts", small_ok)
print("   bound: lines <= (m/2) * d(c) with c < m^2/4 (span of 0, t, u, t+u is at least 2*sqrt(c)), and the divisor")
print("   count d(c) grows slower than any power, so for these point sets the count is n^(1+o(1)), far below n^2.")

print("\nALL CHECKS PASS" if ok else "\nSOME CHECK FAILED")
