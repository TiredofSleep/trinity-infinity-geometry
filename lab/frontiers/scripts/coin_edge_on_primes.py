"""The edge-on primes of two curves with extra symmetry (25 December 2026). Brayden's "No simple rule" was a yes to an
option Claude (chat) wrote: the square curve y^2 = x^3 - x has no simple rule for the primes where a_p = 0 (where
the coin a_p = 2 sqrt(p) cos(theta_p) stands on its edge). Counted here with PARI's ellap at every prime
5 <= p < 20,000, where both curves have good reduction, by residue class.
The rule is classical (Deuring): a curve with complex multiplication has a_p = 0 at a good prime p >= 5 exactly when
p does not split in its CM field, Q(i) for y^2 = x^3 - x and Q(sqrt -3) for y^2 = x^3 + 1.
Usage: python coin_edge_on_primes.py"""
from cypari import pari

primes = [int(p) for p in pari.primes(pari.primepi(20000)) if int(p) >= 5]
for name, ai, m in (("y^2 = x^3 - x", [0, 0, 0, -1, 0], 4), ("y^2 = x^3 + 1", [0, 0, 0, 0, 1], 3)):
    E = pari.ellinit(ai); zero = {}; tot = {}
    for p in primes:
        r = p % m; tot[r] = tot.get(r, 0) + 1; zero[r] = zero.get(r, 0) + (int(pari.ellap(E, p)) == 0)
    print(f"{name} (conductor {int(pari.ellglobalred(E)[0])}): " + "; ".join(
        f"a_p = 0 at {zero[r]} of {tot[r]} primes {r} mod {m}" for r in sorted(tot)))
print(f"primes counted: {len(primes)} (5 <= p < 20,000)")
