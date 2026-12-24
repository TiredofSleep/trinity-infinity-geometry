"""Erdos #1186, step 3: exact certificates for the Parrilo-Robertson-Saracino floor at larger L, checked quickly.

Their Section 3.2: if A + D is positive semidefinite with every d_i >= 0 (Lemma 3, on the box [-1, 1]^L), then
    delta_3 >= (3/8 - c)/2,   c = 1/(4L) + 1/4 + sum(d)/(4L^2),
where A = B + B^T and B_ij = 1 if j + 1 <= 2i <= j + L (1-based). Here d comes from the low-rank SDP solve of
d4_1186_sdp_floor.py, plus 2*delta, rounded up to multiples of 2^-20.

Proof that A + D is positive definite, with whole numbers only: take any integer matrix C (a rounded floating Cholesky
factor of A + D - delta*I, times 2^s) and compute E = 2^(2s) (A + D) - C C^T exactly in int64. If E is strictly
diagonally dominant with a positive diagonal, E is positive definite, so 2^(2s) (A + D) = C C^T + E is too.
int64 cannot overflow: every partial sum of a row-times-row product is at most max_i |C_i|^2 (Cauchy-Schwarz),
asserted below 2^61. The floating point only chooses C; the check itself is exact.

    python d4_1186_certify.py 128 256 512 1024 2048      (writes results/d4_1186_certificate_L<L>.txt)
    python d4_1186_certify.py --verify <certificate file>  (re-checks a written certificate from scratch)
    python d4_1186_certify.py --paper                     (the same check on the paper's own L = 128 certificate)
    python d4_1186_certify.py --json <file>               (a certificate in another project's JSON form)
"""
import sys, os, time
from fractions import Fraction as Fr
import numpy as np

S_BITS, D_BITS, DELTA = 25, 20, 0.01
CEILING = Fr(117, 2192)
RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")

def A_matrix(L):
    i = np.arange(1, L + 1)[:, None]; j = np.arange(1, L + 1)[None, :]
    B = ((j + 1 <= 2 * i) & (2 * i <= j + L)).astype(np.int64)
    return B + B.T

def mixing(A, k, sweeps=20000, tol=1e-13, seed=1):
    L = len(A); rng = np.random.default_rng(seed)
    V = rng.standard_normal((L, k)); V /= np.linalg.norm(V, axis=1, keepdims=True)
    diag = np.diag(A).astype(float); Aoff = A - np.diag(diag); last = np.inf
    for s in range(sweeps):
        for i in range(L):
            g = Aoff[i] @ V; V[i] = -g / np.linalg.norm(g)
        if s % 25 == 0:
            obj = float(np.sum((Aoff @ V) * V) + diag.sum())
            if abs(last - obj) < tol * max(1.0, abs(obj)): break
            last = obj
    return np.linalg.norm(Aoff @ V, axis=1) - diag, s

def certify(A, D20):
    """(True, margin) if A + diag(D20 / 2^20) is positive definite, proved in exact integer arithmetic."""
    L = len(A); D20 = np.asarray(D20, dtype=np.int64)
    assert int(D20.min()) > 0, "Lemma 3 needs every d_i >= 0"
    Mi = A * (1 << D_BITS) + np.diag(D20)
    assert int(np.abs(Mi).max()) < 2**31
    Mf = A + np.diag(D20 / 2.0**D_BITS)
    delta = min(DELTA, 0.5 * float(np.linalg.eigvalsh(Mf)[0]))
    if delta <= 0: return False, 0.0
    Ci = np.rint(np.linalg.cholesky(Mf - delta * np.eye(L)) * 2.0**S_BITS).astype(np.int64)
    rowsq = max(sum(int(v) * int(v) for v in row) for row in Ci)
    assert rowsq < 2**61, "int64 headroom"
    E = (Mi << (2 * S_BITS - D_BITS)) - Ci @ Ci.T
    assert int(np.abs(E).max()) < 2**50, "int64 headroom for row sums"
    dg = np.diag(E); off = np.abs(E).sum(axis=1) - np.abs(dg)
    return bool(np.all(dg > off)), float((dg - off).min()) / 2.0**(2 * S_BITS)

def floor_of(L, D20):
    c = Fr(1, 4 * L) + Fr(1, 4) + Fr(sum(int(x) for x in D20), 2**D_BITS) / (4 * L * L)
    return (Fr(3, 8) - c) / 2

def write_cert(L, D20, fl):
    path = os.path.join(RESULTS, f"d4_1186_certificate_L{L}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Erdos #1186: certificate for the Parrilo-Robertson-Saracino floor, L = {L}\n"
                f"# d_i = D_i / 2^{D_BITS} (i = 1..L, all D_i > 0); A = B + B^T, B_ij = 1 if j + 1 <= 2i <= j + L (1-based)\n"
                f"# claim: A + diag(d) is positive definite, so delta_3 >= (3/8 - c)/2 with c = 1/(4L) + 1/4 + sum(d)/(4L^2)\n"
                f"# floor = {fl.numerator}/{fl.denominator} = {float(fl):.9f}\n"
                f"# check: python d4_1186_certify.py --verify d4_1186_certificate_L{L}.txt\n"
                f"L {L}\nD\n")
        for r in range(0, L, 12): f.write(" ".join(str(int(x)) for x in D20[r:r + 12]) + "\n")
    return path

def read_cert(path):
    L = None; D = []; inD = False
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        if line.startswith("L "): L = int(line.split()[1]); continue
        if line == "D": inD = True; continue
        if inD: D.extend(int(t) for t in line.split())
    assert L is not None and len(D) == L
    return L, D

args = sys.argv[1:]
if args and args[0] == "--verify":
    L, D20 = read_cert(args[1] if os.path.isabs(args[1]) or os.path.exists(args[1]) else os.path.join(RESULTS, args[1]))
    t0 = time.time(); ok, margin = certify(A_matrix(L), D20); fl = floor_of(L, D20)
    print(f"L = {L}: positive definite, proved exactly: {ok} (diagonal-dominance margin {margin:.2e}); "
          f"floor = {float(fl):.9f}; floor/ceiling = {float(fl / CEILING):.5f}; {time.time() - t0:.1f}s")
    sys.exit(0 if ok else 1)
if args and args[0] == "--json":
    # another project's certificate in the form {"L": L, "Q": Q, "dn": [...]}, d_i = dn_i / Q (Snively, Quana Labs,
    # github.com/dreadpiratechan/erdos-1186, computation/theorem-b/data/sdp_dn_L*.json); checked with this file's method
    import json
    cert = json.load(open(args[1], encoding="utf-8")); L, Q, dn = int(cert["L"]), int(cert["Q"]), [int(x) for x in cert["dn"]]
    assert len(dn) == L and (2**D_BITS) % Q == 0
    D20 = [x * (2**D_BITS // Q) for x in dn]
    t0 = time.time(); ok, margin = certify(A_matrix(L), D20); fl = floor_of(L, D20)
    print(f"{os.path.basename(args[1])}: L = {L}, all d_i > 0: {min(dn) > 0}; positive definite, proved exactly: {ok} "
          f"(margin {margin:.2e}); floor = {fl.numerator}/{fl.denominator} = {float(fl):.9f}; {time.time() - t0:.1f}s")
    sys.exit(0 if ok else 1)
if args and args[0] == "--paper":
    d4 = [27, 22, 14, 14, 13, 11, 5, 2, 9, 14, 20, 24, 26, 29, 28, 26, 26, 26, 26, 25, 24, 23, 23, 21, 22, 21, 27, 30,
          37, 41, 48, 50, 54, 53, 53, 53, 53, 55, 59, 65, 70, 76, 79, 83, 84, 86, 84, 81, 74, 69, 61, 53, 49, 50, 56, 61,
          66, 65, 61, 51, 46, 46, 41, 37]
    d4 = d4 + d4[::-1]; D20 = [x << (D_BITS - 2) for x in d4]
    ok, margin = certify(A_matrix(128), D20); fl = floor_of(128, D20)
    print(f"paper's L = 128 certificate: positive definite, proved exactly: {ok} (margin {margin:.2e}); "
          f"floor = {fl} (paper: 1675/32768)")
    sys.exit(0 if ok and fl == Fr(1675, 32768) else 1)

print(f"{'L':>5} {'sweeps':>6} {'min d':>8} {'proved':>6} {'margin':>9} {'floor (exact)':>14} {'floor/ceiling':>13}  time")
for L in [int(x) for x in args] or [256, 512, 1024, 2048]:
    t0 = time.time(); A = A_matrix(L)
    d, sweeps = mixing(A, int(np.ceil(np.sqrt(2 * L))) + 2)
    lam = float(np.linalg.eigvalsh(A + np.diag(d))[0])
    d_valid = np.maximum(d + max(0.0, -lam) + 1e-9, 0.0)
    D20 = [int(np.ceil((x + 2 * DELTA) * 2**D_BITS)) for x in d_valid]
    ok, margin = certify(A, D20); fl = floor_of(L, D20)
    print(f"{L:5d} {sweeps:6d} {min(D20) / 2**D_BITS:8.4f} {str(ok):>6} {margin:9.2e} {float(fl):14.9f} "
          f"{float(fl / CEILING):13.5f}  {time.time() - t0:5.1f}s", flush=True)
    if ok: write_cert(L, D20, fl)
print(f"for comparison: 1675/32768 = {1675/32768:.9f} (2008 floor), 117/2192 = {117/2192:.9f} (best colouring)")
