# The triangle coin: Brayden's picture, made exact
*"trinity infinity geometry, as a euclidian coin of triangles on a wrapped surface, where the edge is indefinitely
zoomable"* — Brayden, 25 December 2026 (chat). Everything below the quote is Claude's reading. **None of it is new
mathematics.** It is a dictionary between things this repository already contains.

| His words | Exact object | Status |
|---|---|---|
| a coin of triangles | two equilateral triangles glued along their edges: a flat sphere with three cone points | standard |
| on a wrapped surface | its unfolding tiles the plane; wrapped up, the hexagonal torus. The coin is that torus divided by a one-third turn | standard |
| (the torus itself) | the elliptic curve with three-fold symmetry, y^2 = x^3 + k (j = 0) | standard |
| the edge is indefinitely zoomable | the torus maps onto itself by scaling; the tower of finer grids is the Tate module, and a_p is the trace of Frobenius on it | standard |
| *"sine waves are like flipping the coin back and forth"* (same day; he chose the reading "the wave is the coin's turning") | a_p = 2 sqrt(p) cos(theta_p): each trace is the side view of a coin turned by the Frobenius angle | standard (Hasse) |

## What it ties together in this repository
| Strand | Where it sits | Status |
|---|---|---|
| p-level qudits (towers/seven_levels) | the p-fold zoom level has p^2 points; its Heisenberg group acts on a p-dimensional space | theorem (Mumford 1966, theta groups) |
| the "two wheels" / two tori of rounds 9-12 | split vs non-split torus at level p; for the triangle curve this is p = 1 or 2 mod 3 | standard; already in the rounds in other words |
| T gate by p mod 3 | the same fact as "cubing is reversible when p = 2 mod 3", which is the same fact as "the triangle curve has a_p = 0 there" (checked: 1,136 of 1,136 primes 2 mod 3 below 20,000, and 0 of 1,124 primes 1 mod 3) | no separate test exists; round 32 already closed this thread |
| 12 zero-gap messages of the three-qutrit code | the 12 lines through the 9 points at zoom level 3 (Hesse configuration) | known; proved by Claude Code 24 Dec |
| rank-2 lattice shapes | over Q(cube root of 1), a rank-1 triangle curve has an exactly hexagonal lattice: pairing <P, wP> = -h/2 | theorem, two lines; calibrated on k = 2, 3, 5, 10, 11, 12 (RESULTS.txt) |

## Checks run in chat (exploratory)
- Five levels: all 30 stabilizer states have zero gap; 66 of 80 searches reached zero, each at one of the 30 (zoom5.txt).
- Nine levels: see zoom9.txt and ../PREDICTIONS.md.
- Coin harmonics: the regulator signal is entirely in the first harmonic of the angle (coin_harmonics.txt).

## Not recommended
The SIC problem (Zauner's conjecture) has an unexplained order-three symmetry in exactly this setting. It is deep
specialist ground with no visible way in from here.
