"""Direction 3: exact replica moments Z_n of the three-qutrit multi-entropy for the colour-singlet code word
(message 1 - message 2)/sqrt 2, which is the totally antisymmetric state eps_abc/sqrt 6.
A REPRODUCTION: Tasuki (arXiv:2611.34715, section on replica moments) gives Z_3 = 0 and Z_4 = -35/(2^12 3^15) for this
state, agreeing with a note of the Omega Institute (github.com/the-omega-institute/trureturing, commit d9395451c3b7,
2026-11-21, "Multi-entropy positivity fails on three qutrits"). Found here independently, then found there.
Method (different from a transfer matrix): each site's ket-bra pair contracts on A,
sum_a eps_abc eps_ab'c' = d_bb' d_cc' - d_bc' d_cb', so each site of the n x n torus of copies is 'straight' (+1) or
'turn' (-1) and Z_n = 6^(-n^2) * sum over 2^(n^2) choices of (-1)^#turns * 3^#loops. Exact rational output.
Usage: python d3_singlet_moments.py [nmax=4]   (n = 4 takes about a minute)
"""
import itertools, sys
from fractions import Fraction
def loops(n, turn):
    # half-edges: horizontal edge h(i,j) joins site (i,j) right port to site (i+1,j) left port; vertical v(i,j) joins
    # site (i,j) up port to site (i,j+1) down port. Union-find over the 2 n^2 edges.
    par = list(range(2 * n * n))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def u(a, b): par[f(a)] = f(b)
    H = lambda i, j: (i % n) * n + (j % n); V = lambda i, j: n * n + (i % n) * n + (j % n)
    for i in range(n):
        for j in range(n):
            left, right, down, up = H(i - 1, j), H(i, j), V(i, j - 1), V(i, j)
            if turn[i * n + j]: u(left, up); u(down, right)
            else: u(left, right); u(down, up)
    return len({f(x) for x in range(2 * n * n)})
for n in range(1, int(sys.argv[1]) if len(sys.argv) > 1 else 4 + 1):
    tot = 0
    for t in itertools.product((0, 1), repeat=n * n):
        tot += (-1) ** sum(t) * 3 ** loops(n, t)
    Z = Fraction(tot, 6 ** (n * n))
    print(f"n={n}: sum = {tot}, Z_n = {Z} = {float(Z):.10e}", flush=True)
