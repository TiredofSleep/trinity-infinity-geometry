"""Erdos #1186, step 2: the Parrilo-Robertson-Saracino floor with a larger L (their Section 3.2; their remark 5 says
larger L should do slightly better). For each L: solve  min tr(A X)  s.t. X >= 0, X_ii = 1  by the low-rank mixing
method (Wang, Chang, Kolter 2017), read off the dual d_i = |g_i| - A_ii, shift d by the most negative eigenvalue of
A + D, and raise any negative d_i to 0. (Their Lemma 3 bounds x^T A x on the box [-1, 1]^L, which needs every d_i >= 0;
raising a d_i keeps A + D positive semidefinite.) Then report
    c(L) = 1/(4L) + 1/4 + sum(d)/(4L^2),   floor(L) = (3/8 - c(L))/2   (V(n) >= floor * n^2 (1 + o(1))).
With --exact L, the shifted d is rounded up to multiples of 2^-20 and A + D is checked positive definite exactly
(whole-number Bareiss elimination), which makes floor(L) a proved bound.
Usage: python d4_1186_sdp_floor.py 128 256 512 1024 [--exact 256]"""
import sys, time
from fractions import Fraction as Fr
import numpy as np

def A_matrix(L):
    i = np.arange(1, L + 1)[:, None]; j = np.arange(1, L + 1)[None, :]
    B = ((j + 1 <= 2 * i) & (2 * i <= j + L)).astype(np.float64)
    return B + B.T

def mixing(A, k, sweeps=20000, tol=1e-13, seed=1):
    L = len(A); rng = np.random.default_rng(seed)
    V = rng.standard_normal((L, k)); V /= np.linalg.norm(V, axis=1, keepdims=True)
    diag = np.diag(A).copy(); Aoff = A - np.diag(diag); last = np.inf
    for s in range(sweeps):
        for i in range(L):
            g = Aoff[i] @ V
            V[i] = -g / np.linalg.norm(g)
        if s % 25 == 0:
            obj = float(np.sum((Aoff @ V) * V) + diag.sum())
            if abs(last - obj) < tol * max(1.0, abs(obj)): break
            last = obj
    G = Aoff @ V
    obj = float(np.sum(G * V) + diag.sum())
    d = np.linalg.norm(G, axis=1) - diag
    return obj, d, s

def positive_definite_exact(M):
    a = [[int(v) for v in row] for row in M]; n = len(a); prev = 1
    for k in range(n):
        if a[k][k] <= 0: return False
        akk = a[k][k]; rowk = a[k]
        for i in range(k + 1, n):
            aik = a[i][k]; rowi = a[i]
            for j in range(k + 1, n):
                rowi[j] = (rowi[j] * akk - aik * rowk[j]) // prev
        prev = akk
    return True

args = sys.argv[1:]; exact = set()
if "--exact" in args:
    p = args.index("--exact"); exact = {int(x) for x in args[p + 1:]}; args = args[:p]
Ls = [int(x) for x in args] or [128, 256, 512]
print(f"{'L':>5} {'sweeps':>6} {'SDP min tr(AX)':>16} {'min d':>8} {'#d<0':>5} {'sum d (valid)':>14} {'sum d/(4L^2)':>13} {'c(L)':>10} {'floor(L)':>10}  time")
for L in Ls:
    t0 = time.time(); A = A_matrix(L)
    k = int(np.ceil(np.sqrt(2 * L))) + 2
    obj, d, s = mixing(A, k)
    lam = np.linalg.eigvalsh(A + np.diag(d))[0]
    d_valid = d + max(0.0, -lam) + 1e-9
    neg = int(np.sum(d_valid < 0)); dmin = float(d_valid.min()); d_valid = np.maximum(d_valid, 0.0)
    sd = float(d_valid.sum()); c = 1 / (4 * L) + 0.25 + sd / (4 * L * L); fl = (0.375 - c) / 2
    print(f"{L:5d} {s:6d} {obj:16.6f} {dmin:8.4f} {neg:5d} {sd:14.6f} {sd/(4*L*L):13.8f} {c:10.7f} {fl:10.7f}  {time.time()-t0:6.1f}s", flush=True)
    if L in exact:
        q = 2 ** 20
        dq = [Fr(int(np.ceil(x * q)), q) for x in d_valid]
        M = np.array([[int(A[i, j]) * q + (dq[i].numerator * (q // dq[i].denominator) if i == j else 0)
                       for j in range(L)] for i in range(L)], dtype=object)
        ok = positive_definite_exact(M)
        sdq = sum(dq); cq = Fr(1, 4 * L) + Fr(1, 4) + sdq / (4 * L * L); flq = (Fr(3, 8) - cq) / 2
        print(f"      exact check L = {L}: A + D positive definite: {ok}; proved floor = {float(flq):.7f} "
              f"(vs 1675/32768 = {1675/32768:.7f})", flush=True)
