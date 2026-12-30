"""hecke_proof.py -- the checks behind HECKE_RESULT.md (2026-12-29).

A. Theorem 1' state by state.  Each eigenvector of the chirp (hecke_survey.py) has its S computed from its Wigner
   function.  Its eigenvalue names its character: U = c rho(S0), the eigenvalues are c zeta^j for every j but the one of
   the missing quadratic character, so the gap fixes the labels, and the state's lambda is lambda_s with
   s = (missing label) - j.  S from the formula (hecke_formula.py) must equal S from the Wigner function.
B. Exact identities, every character, at many sizes: the Cayley parameter is one to one (asserted while it is built);
   |K(0)| = 1; Pythagoras, sum_{n != 0} |K(n)|^2 = q^2 - 1, so rung 1 is sum_{n != 0} U_2(cos theta_n) = 1 - 1/q exactly;
   the functional equation, K(n)/conj K(n) the same at every n; the mirror and Frobenius symmetries s -> -s, s -> p s.
C. The fixed vector (lambda the quadratic character of T) has K(n) = sign * Kl(1, n^2/(4d)), a Kloosterman sum, and with
   the stretch face's Legendre state the two split the Kloosterman sums by the class of b:
   (q S_Legendre - 3) + (q S_fixed - 1) = 2 sum_{b != 0} |Kl(1, b)|.
D. Theorem 2': |sum_{n != 0} U_2j(cos theta_n)| <= (2j - 2 floor(j/p)) sqrt q, every character, j = 1 .. 16.
Run from this folder:  python -I -B -X utf8 hecke_proof.py      (writes hecke_proof_out.txt)
"""
import math, os, sys, time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import hecke_formula as hf
import hecke_survey as hs
from torus_lib import below_normal

below_normal()
out = open(os.path.join(HERE, "hecke_proof_out.txt"), "w", encoding="utf-8")
def say(s=""):
    print(s, flush=True); out.write(s + "\n"); out.flush()

ALL_OK = True
def check(name, ok):
    global ALL_OK
    ALL_OK = ALL_OK and bool(ok)
    return "ok" if ok else "FAIL"


def U_even(x, J):
    """U_0, U_2, .., U_2J at x (any shape), by U_{n+1} = 2x U_n - U_{n-1}"""
    res = [np.ones_like(x)]
    u_prev, u = np.ones_like(x), 2 * x                       # U_0, U_1
    for n in range(1, 2 * J):
        u_prev, u = u, 2 * x * u - u_prev                    # u = U_{n+1}
        if (n + 1) % 2 == 0:
            res.append(u)
    return res


def full_K(FF, kofr, ss):
    """complex K_s(n) for s in ss and every n (columns by element index)"""
    q, p, k = FF.q, FF.p, FF.k
    import scipy.fft
    N = q + 1
    R = np.exp(2j * np.pi * np.arange(N) / N)
    f = R[(np.asarray(ss, np.int64)[:, None] * kofr[None, :]) % N]
    if k == 1:
        g = scipy.fft.ifft(f, axis=1, workers=3)
    else:
        g = scipy.fft.ifftn(f.reshape((len(ss),) + (p,) * k), axes=tuple(range(1, 1 + k)), workers=3).reshape(len(ss), q)
    return q * g[:, FF.lidx]


# ---------------------------------------------------------------------------------------------- A: state by state
say("A. Theorem 1' state by state: S from each eigenvector's Wigner function against S from the formula")
say(f"{'q':>5} {'p':>3} {'k':>2} {'tau':>5}  {'same tau':>8}  {'labels':>7}  {'max |S_wigner - S_formula|':>27}  check")
for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (5, 2), (3, 3), (29, 1), (7, 2), (53, 1), (3, 4),
             (11, 2), (5, 3), (13, 2), (3, 5), (17, 2)]:
    A = hs.Arith(p, k); q = A.q
    tau_s, U = hs.chirp(A)
    ev, V = np.linalg.eig(U)
    V = V / np.linalg.norm(V, axis=0, keepdims=True)
    lidx = hs.wigner_setup(A)
    Sw = np.empty(q)
    B = max(1, min(16, int(4e6 // (q * q))))
    for i in range(0, q, B):
        W, _ = hs.wigner(V.T[i:i + B], A, lidx)
        Sw[i:i + B] = np.abs(W).sum(axis=(1, 2))
    N = q + 1
    x = np.angle(ev) * N / (2 * np.pi)
    f0 = np.angle(np.exp(2j * np.pi * x).mean()) / (2 * np.pi)          # the common fractional part
    jj = np.rint(x - f0).astype(np.int64) % N
    labels_ok = np.abs(x - f0 - np.rint(x - f0)).max() < 1e-6 and np.unique(jj).size == q
    missing = int(np.setdiff1d(np.arange(N), jj)[0])
    ss = (missing - jj) % N
    FF = hf.FastField(p, k)
    tau_f, S0, d, kofr = hf.torus(FF)
    Sf, _ = hf.s_values(FF, kofr, ss)
    diff = float(np.abs(Sw - Sf).max())
    say(f"{q:5d} {p:3d} {k:2d} {tau_f:5d}  {str(tau_f == tau_s):>8}  {str(bool(labels_ok)):>7}  {diff:27.2e}  "
        f"{check('A', tau_f == tau_s and labels_ok and diff < 1e-9)}")

# ---------------------------------------------------------------------------------------------- B: exact identities
say()
say("B. Every character s = 1 .. q:  |K(0)| = 1;  Pythagoras sum_{n != 0} |K|^2 = q^2 - 1 (so rung 1 = 1 - 1/q);")
say("   K(n) / conj K(n) one constant over n;  S(s) = S(-s) = S(p s)")
say(f"{'q':>6} {'p':>3} {'k':>2}  {'max ||K(0)| - 1|':>16}  {'max |Pyth - 1|':>14}  {'max |rung1 - (1 - 1/q)|':>23}"
    f"  {'phase spread':>12}  {'symmetries':>10}  check")
for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (5, 2), (3, 3), (7, 2), (3, 4), (11, 2), (5, 3), (3, 5),
             (101, 1), (127, 1), (3, 6), (5, 4), (1009, 1), (31, 2), (3, 7)]:
    FF = hf.FastField(p, k); q = FF.q
    tau, S0, d, kofr = hf.torus(FF)
    ss = np.arange(1, q + 1)
    e0 = pyth = r1 = spread = 0.0
    S = np.empty(q)
    B = max(1, 2_000_000 // q)
    for i in range(0, q, B):
        K = full_K(FF, kofr, ss[i:i + B])
        A2 = np.abs(K) ** 2
        e0 = max(e0, float(np.abs(np.abs(K[:, 0]) - 1).max()))
        pyth = max(pyth, float(np.abs(A2[:, 1:].sum(axis=1) / (q * q - 1) - 1).max()))
        r1 = max(r1, float(np.abs((A2[:, 1:] / q - 1).sum(axis=1) - (1 - 1 / q)).max()))
        Kn = K[:, 1:]; big = A2[:, 1:] > 1e-6 * q
        ph = np.where(big, Kn / np.where(big, Kn.conj(), 1), np.nan)
        ref = np.array([row[np.flatnonzero(~np.isnan(row))[0]] for row in ph])
        spread = max(spread, float(np.nanmax(np.abs(ph - ref[:, None]))))
        S[i:i + B] = (1 + np.abs(K[:, 1:]).sum(axis=1)) / q
    sym = max(float(np.abs(S - S[(q + 1 - ss) - 1]).max()), float(np.abs(S - S[(p * ss) % (q + 1) - 1]).max()))
    ok = e0 < 1e-9 and pyth < 1e-12 and r1 < 1e-8 and spread < 1e-8 and sym < 1e-9
    say(f"{q:6d} {p:3d} {k:2d}  {e0:16.1e}  {pyth:14.1e}  {r1:23.1e}  {spread:12.1e}  {sym:10.1e}  {check('B', ok)}")

# ---------------------------------------------------------------------------------------------- C: the fixed vector
say()
say("C. The fixed vector, s = (q + 1)/2:  K(n) = sign * Kl(1, n^2/(4d));  and with the stretch face's Legendre state,")
say("   (q S_Legendre - 3) + (q S_fixed - 1) = 2 sum_{b != 0} |Kl(1, b)|")
say(f"{'q':>6} {'p':>3} {'k':>2}  {'max ||K| - |Kl||':>16}  {'one sign':>8}  {'coin identity error':>19}  check")
for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (5, 2), (3, 3), (7, 2), (3, 4), (11, 2), (101, 1), (3, 6),
             (1009, 1)]:
    FF = hf.FastField(p, k); q = FF.q
    tau, S0, d, kofr = hf.torus(FF)
    K = full_K(FF, kofr, [(q + 1) // 2])[0]
    # Kloosterman sums Kl(1, b) = sum_{y != 0} psi(1/y) psi(b y): the Fourier transform of y -> psi(1/y)
    g = np.zeros(q, complex)
    ys = np.arange(1, q)
    inv = np.array([FF.inv(int(y)) for y in ys])
    g[ys] = np.exp(2j * np.pi * FF.tr[inv] / p)
    import scipy.fft
    if k == 1:
        Kl = q * scipy.fft.ifft(g)[FF.lidx]
    else:
        Kl = q * scipy.fft.ifftn(g.reshape((p,) * k), workers=3).reshape(q)[FF.lidx]
    assert np.abs(Kl.imag).max() < 1e-6 * q                    # Kloosterman sums are real
    Kl = Kl.real
    c4d = FF.inv(FF.mul(FF.elt(4), d))
    ns = np.arange(1, q)
    bs = np.array([FF.mul(FF.mul(int(n), int(n)), c4d) for n in ns])
    dif = float(np.abs(np.abs(K[ns]) - np.abs(Kl[bs])).max())
    ratio = K[ns] / np.where(np.abs(Kl[bs]) > 1e-6, Kl[bs], 1)
    use = np.abs(Kl[bs]) > 1e-6
    one_sign = bool(np.allclose(ratio[use], ratio[use][0], atol=1e-8) and abs(abs(ratio[use][0]) - 1) < 1e-8)
    S_fixed = (1 + np.abs(K[1:]).sum()) / q
    sqb = np.array([FF.mul(int(n), int(n)) for n in ns])         # n^2: the nonzero squares, each twice
    S_leg = (3 + np.abs(Kl[sqb]).sum()) / q                      # TORUS_RESULT.md Theorem 1, step 4
    coin = abs((q * S_leg - 3) + (q * S_fixed - 1) - 2 * np.abs(Kl[1:]).sum())
    LEG = {3: 5 / 3, 9: 7 / 3, 27: 121 / 27, 81: 609 / 81, 243: 3125 / 243, 729: 16701 / 729}
    if p == 3:
        coin = max(coin, abs(S_leg - LEG[q]))                 # TORUS_RESULT.md, the Legendre table
    ok = dif < 1e-8 and one_sign and coin < 1e-7
    say(f"{q:6d} {p:3d} {k:2d}  {dif:16.1e}  {str(one_sign):>8}  {coin:19.1e}  {check('C', ok)}")

# ---------------------------------------------------------------------------------------------- D: the bound
say()
JMAX = 16
say(f"D. Theorem 2': |sum_(n != 0) U_2j(cos theta_n)| <= h_j sqrt q with h_j = 2j - 2 floor(j/p), every character, j = 1..{JMAX}")
say("   (worst ratio |sum| / (h_j sqrt q) over all characters and all j >= 2; rung 1 is exact: 1 - 1/q)")
say(f"{'q':>6} {'p':>3} {'k':>2}  {'chars':>6}  {'rung 1 error':>12}  {'worst ratio':>11}  {'at j':>4}  {'worst against 2j + 1':>20}  check")
t0 = time.time()
for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (5, 2), (3, 3), (7, 2), (3, 4), (11, 2), (5, 3), (3, 5),
             (101, 1), (127, 1), (3, 6), (5, 4), (1009, 1), (31, 2), (3, 7), (7, 4), (3, 8), (10007, 1)]:
    FF = hf.FastField(p, k); q = FF.q
    tau, S0, d, kofr = hf.torus(FF)
    ss = np.arange(1, (q + 1) // 2 + 1)                          # the mirror s -> -s gives the same values
    worst, wj, worst21, rung1 = 0.0, 0, 0.0, 0.0
    B = max(1, 2_000_000 // q)
    for i in range(0, len(ss), B):
        Ka = hf.circle_abs(FF, kofr, ss[i:i + B])[:, 1:]
        x = np.minimum(Ka / (2 * math.sqrt(q)), 1.0)
        u_prev, u = np.ones_like(x), 2 * x
        for n in range(1, 2 * JMAX):
            u_prev, u = u, 2 * x * u - u_prev                # u = U_{n+1}
            if (n + 1) % 2:
                continue
            j = (n + 1) // 2
            tot = u.sum(axis=1)
            if j == 1:
                rung1 = max(rung1, float(np.abs(tot - (1 - 1 / q)).max()))
                continue
            h = 2 * j - 2 * (j // p)
            r = float(np.abs(tot).max()) / (h * math.sqrt(q))
            if r > worst:
                worst, wj = r, j
            worst21 = max(worst21, float(np.abs(tot).max()) / ((2 * j + 1) * math.sqrt(q)))
    say(f"{q:6d} {p:3d} {k:2d}  {q:6d}  {rung1:12.1e}  {worst:11.4f}  {wj:4d}  {worst21:20.4f}  {check('D', worst <= 1 and rung1 < 1e-8)}"
        f"   [{time.time() - t0:.0f} s]")

say()
say(f"all checks passed: {ALL_OK}")
assert ALL_OK
