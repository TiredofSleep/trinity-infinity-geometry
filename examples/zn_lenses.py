"""Z/nZ lenses from the J06 paper, as orthojump measurements.

Additive projections A_d (x mod d), multiplicative orbit partitions DYN(g), and the
reflection SPEC (x ~ -x). Picks the fewest lenses that identify every element of Z/30,
then reproduces the J06 SPEC+DYN theorem as a separation check."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from math import gcd
from orthojump import Measurement, Problem

n = 30

def orbit_label(g):
    lab = {}
    for x in range(n):
        if x not in lab:
            y = x
            while y not in lab:
                lab[y] = x
                y = g * y % n
    return lambda x: lab[x]

lenses = [Measurement(f"A_{d}", (lambda d: lambda x: x % d)(d)) for d in (2, 3, 5, 6, 10, 15)]
lenses += [Measurement(f"DYN({g})", orbit_label(g)) for g in range(2, n) if gcd(g, n) == 1]
lenses.append(Measurement("SPEC", lambda x: min(x, (-x) % n)))

p = Problem(range(n), lenses)
print(f"Z/{n}: {len(lenses)} candidate lenses")
print("greedy:"); print(p.greedy().report())
print("\nexact minimum:"); print(p.exact().report())

# J06 SPEC+DYN: {SPEC, DYN(g)} separates Z/n iff -1 is not in <g mod p> for every odd p | n
def subgroup(m, g):
    s, y = {1}, g % m
    while y not in s:
        s.add(y); y = y * g % m
    return s
agree = 0; units = [g for g in range(1, n) if gcd(g, n) == 1]
for g in units:
    sep = Problem(range(n), [lenses[-1], Measurement("D", orbit_label(g))]).is_separating(["SPEC", "D"])
    pred = all((q - 1) not in subgroup(q, g) for q in (3, 5))
    agree += sep == pred
print(f"\nJ06 SPEC+DYN theorem on Z/{n}: {agree}/{len(units)} units agree")
