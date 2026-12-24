"""Erdos #1186, step 1: re-check both published bounds of Parrilo, Robertson and Saracino (arXiv math/0609532).
V(n) = fewest one-colour 3-term progressions over 2-colourings of 1..n;  1675/32768 <= V(n)/n^2 <= 117/2192 (limits).

Floor (their Section 3.2): |N+| <= n^2/(4L) + n^2/4 + (n^2/(4L^2)) * sum(d) whenever A + diag(d) is positive semidefinite,
where A = B + B^T, B_ij = 1 if j + 1 <= 2i <= j + L (1-based, L x L). Then V >= (3/8 - c)/2 n^2 with
c = 1/(4L) + 1/4 + sum(d)/(4L^2) (their Lemma 1). Their appendix gives d for L = 128; positivity is checked here
exactly, with whole numbers (all leading principal minors of 4(A + D) > 0, Bareiss elimination).
Ceiling (their Theorem 5): the 12-block colouring, counted exactly at growing n.   python d4_1186_prs_check.py"""
from fractions import Fraction as Fr
import numpy as np

L = 128
d4 = [27, 22, 14, 14, 13, 11, 5, 2, 9, 14, 20, 24, 26, 29, 28, 26,      # 4 * d_i, their appendix
      26, 26, 26, 25, 24, 23, 23, 21, 22, 21, 27, 30, 37, 41, 48, 50,
      54, 53, 53, 53, 53, 55, 59, 65, 70, 76, 79, 83, 84, 86, 84, 81,
      74, 69, 61, 53, 49, 50, 56, 61, 66, 65, 61, 51, 46, 46, 41, 37,
      37, 41, 46, 46, 51, 61, 65, 66, 61, 56, 50, 49, 53, 61, 69, 74,
      81, 84, 86, 84, 83, 79, 76, 70, 65, 59, 55, 53, 53, 53, 53, 54,
      50, 48, 41, 37, 30, 27, 21, 22, 21, 23, 23, 24, 25, 26, 26, 26,
      26, 28, 29, 26, 24, 20, 14, 9, 2, 5, 11, 13, 14, 14, 22, 27]
assert len(d4) == L and d4 == d4[::-1]

def A_matrix(L):
    B = np.zeros((L, L), dtype=np.int64)
    for i in range(1, L + 1):
        for j in range(1, L + 1):
            if j + 1 <= 2 * i <= j + L: B[i - 1, j - 1] = 1
    return B + B.T

def positive_definite_exact(M):
    """All leading principal minors > 0 (Sylvester), by fraction-free Bareiss elimination on Python integers."""
    a = [[int(v) for v in row] for row in M]; n = len(a); prev = 1
    for k in range(n):
        if a[k][k] <= 0: return False, k
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // prev
        prev = a[k][k]
    return True, n

A = A_matrix(L)
M = 4 * A + np.diag(d4)
pd, k = positive_definite_exact(M)
sum_d = Fr(sum(d4), 4)
c = Fr(1, 4 * L) + Fr(1, 4) + sum_d / (4 * L * L)
floor = (Fr(3, 8) - c) / 2
print(f"L = {L}: sum(d) = {sum_d} (paper: 1364); 4(A + D) positive definite exactly: {pd}")
print(f"c = {c} (paper: 4469/16384); floor V/n^2 >= {floor} = {float(floor):.6f} (paper: 1675/32768)")
assert pd and sum_d == 1364 and c == Fr(4469, 16384) and floor == Fr(1675, 32768)

blocks = [(0, 28), (1, 6), (0, 28), (1, 37), (0, 59), (1, 116), (0, 116), (1, 59), (0, 37), (1, 28), (0, 6), (1, 28)]
assert sum(w for _, w in blocks) == 548
def mono_count(col):
    n = len(col); tot = 0
    for g in range(1, (n - 1) // 2 + 1):                    # progressions a, a+g, a+2g
        x, y, z = col[:n - 2 * g], col[g:n - g], col[2 * g:]
        tot += int(np.count_nonzero((x == y) & (y == z)))
    return tot
print("their 12-block colouring, one-colour progressions / n^2 (limit 117/2192 = %.6f):" % (117 / 2192))
for k in (1, 4, 16, 32):
    col = np.concatenate([np.full(w * k, c_, dtype=np.int8) for c_, w in blocks]); n = len(col)
    print(f"  n = {n:6d}: {mono_count(col) / n**2:.6f}")
ratio = Fr(1675, 32768) / Fr(117, 2192)
print(f"floor / ceiling = {float(ratio):.4f} (ProofPanel's 'certificate': the proven share of the best colouring found)")
