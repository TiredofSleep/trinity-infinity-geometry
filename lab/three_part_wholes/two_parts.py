"""T1. Two parts cannot do what three can.

A message (one qutrit, d = 3) is encoded into parts. A reference R holds the message's
partner, so R and the message start maximally entangled. The share of a set S of parts is

    share(S) = I(R:S) / (2 log d)        1 = S holds the whole message, 0 = S is pure noise.

The identity behind everything here (pure states, nothing thrown away):

    share(S) + share(rest) = 1,   because S(RS) = S(rest) and S(R rest) = S(S).

If something is thrown away (an environment E), share(rest) <= share(rest + E) by data
processing, so share(S) + share(rest) <= 1.

Consequences for two parts A, B:
  * "survives the loss of B" means share(A) = 1, which forces share(B) = 0; "survives the loss
    of A" needs share(B) = 1. Both at once is impossible. This is no-cloning.
  * The best worst case is share(A) = share(B) = 1/2. The repetition encoding |m> -> |m>|m>
    reaches it: each part keeps the basis label (the copyable, classical half), and the phases
    are in neither part alone.
For three parts the same identity says: if every pair holds the message, every single part is
noise. "Survives any one loss" and "each part alone is noise" are one property, not two.

Part (g) asks why the parts have three levels. The three-qutrit code is a line: the message j
is the slope, the parts hold the heights k + j*x at x = 0, 1, 2, and the intercept k is in
superposition. One height says nothing about the slope; two heights fix it. With two-level
parts there are only two places x = 0, 1, so a third part would repeat one. A numerical search
over all encodings of a qubit into three qubits finds no code of this kind.

Run: python two_parts.py   (numpy, scipy; about a minute)
"""
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(20261223)


def entropy(rho):
    ev = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    ev = ev[ev > 1e-14]
    return float(-(ev * np.log2(ev)).sum())


def reduced(psi, dims, keep):
    n = len(dims)
    T = psi.reshape(dims)
    other = [i for i in range(n) if i not in keep]
    T = np.transpose(T, keep + other).reshape(int(np.prod([dims[i] for i in keep])), -1)
    return T @ T.conj().T


def share(psi, dims, S):
    """I(R:S) / (2 log d_R); R is index 0 of dims."""
    sR = entropy(reduced(psi, dims, [0]))
    return (sR + entropy(reduced(psi, dims, S)) - entropy(reduced(psi, dims, [0] + S))) / (2 * np.log2(dims[0]))


def encoded_state(V):
    """sum_j |j>_R (x) V|j> / sqrt(d), for an isometry V of shape (D, d)."""
    d = V.shape[1]
    return (V.T / np.sqrt(d)).reshape(-1)


def random_isometry(D, d):
    M = rng.normal(size=(D, d)) + 1j * rng.normal(size=(D, d))
    Q, _ = np.linalg.qr(M)
    return Q


d = 3
print("T1. Two parts versus three. share(S) = I(R:S)/(2 log d); message = one qutrit.\n")

# (a) two parts, nothing thrown away: share(A) + share(B) = 1 exactly
print("(a) random encodings into two parts, nothing thrown away (2000 each)")
for dA, dB in [(3, 3), (9, 9), (3, 27)]:
    worst_sum_err, best_min = 0.0, 0.0
    for _ in range(2000):
        psi = encoded_state(random_isometry(dA * dB, d))
        dims = [d, dA, dB]
        sA, sB = share(psi, dims, [1]), share(psi, dims, [2])
        worst_sum_err = max(worst_sum_err, abs(sA + sB - 1))
        best_min = max(best_min, min(sA, sB))
    print(f"    parts {dA}x{dB}: max |share(A)+share(B)-1| = {worst_sum_err:.1e};"
          f"  best min(share(A), share(B)) found = {best_min:.4f}")

# (b) two parts with an environment thrown away: share(A) + share(B) <= 1
print("\n(b) random encodings into two parts plus a discarded environment E (2000 each)")
for dA, dB, dE in [(3, 3, 3), (3, 3, 9), (9, 9, 3)]:
    largest_sum = 0.0
    for _ in range(2000):
        psi = encoded_state(random_isometry(dA * dB * dE, d))
        dims = [d, dA, dB, dE]
        largest_sum = max(largest_sum, share(psi, dims, [1]) + share(psi, dims, [2]))
    print(f"    parts {dA}x{dB}, E = {dE}: largest share(A)+share(B) = {largest_sum:.4f}  (bound 1)")

# (c) the repetition encoding reaches the bound 1/2 for both parts
V_rep = np.zeros((9, 3), dtype=complex)
for m in range(3):
    V_rep[m * 3 + m, m] = 1
psi = encoded_state(V_rep)
print(f"\n(c) repetition |m> -> |m>|m>: share(A) = {share(psi, [3, 3, 3], [1]):.4f},"
      f" share(B) = {share(psi, [3, 3, 3], [2]):.4f}, share(AB) = {share(psi, [3, 3, 3], [1, 2]):.4f}")

# (d) the classical contrast: a classical message CAN survive the loss of either part
rho = np.outer(psi, psi.conj()).reshape(3, 9, 3, 9)
rho_cl = np.zeros_like(rho)
for j in range(3):                      # dephase R: the message is a classical symbol
    rho_cl[j, :, j, :] = rho[j, :, j, :]
rho_cl = rho_cl.reshape(27, 27)


def ptrace_keep(rho_full, dims, keep):
    n = len(dims)
    r = rho_full.reshape(dims + dims)
    for i in sorted([i for i in range(n) if i not in keep], reverse=True):
        r = np.trace(r, axis1=i, axis2=i + r.ndim // 2)
    k = int(np.prod([dims[i] for i in keep]))
    return r.reshape(k, k)


def classical_share(rho_full, dims, S):
    sM = entropy(ptrace_keep(rho_full, dims, [0]))
    return (sM + entropy(ptrace_keep(rho_full, dims, S)) - entropy(ptrace_keep(rho_full, dims, [0] + S))) / np.log2(dims[0])


print(f"(d) same encoding, classical message: I(M:A)/log d = {classical_share(rho_cl, [3, 3, 3], [1]):.4f},"
      f" I(M:B)/log d = {classical_share(rho_cl, [3, 3, 3], [2]):.4f}"
      "  -> a classical symbol survives the loss of either part; a quantum one cannot")


# (e) three parts: the three-qutrit code
def ket(i, j, k):
    v = np.zeros(27, dtype=complex)
    v[i * 9 + j * 3 + k] = 1
    return v


L = [sum(ket(k, (k + j) % 3, (k + 2 * j) % 3) for k in range(3)) / np.sqrt(3) for j in range(3)]
V_code = np.column_stack(L)
psi = encoded_state(V_code)
dims = [3, 3, 3, 3]
singles = [share(psi, dims, [x]) for x in (1, 2, 3)]
pairs = [share(psi, dims, p) for p in ([2, 3], [1, 3], [1, 2])]
print("\n(e) the three-qutrit code (message = slope j, part x holds k + j*x, k in superposition)")
print("    single parts A, B, C:", " ".join(f"{round(s, 4) + 0.0:.4f}" for s in singles))
print("    the other two (BC, AC, AB):", " ".join(f"{s:.4f}" for s in pairs),
      "   sums:", " ".join(f"{a + b:.4f}" for a, b in zip(singles, pairs)))

# (f) for three parts, "survives any one loss" forces "each part alone is noise"
print("\n(f) random three-part encodings into qutrits (2000): share(X) + share(other two) = 1 for each X")
worst = 0.0
for _ in range(2000):
    psi = encoded_state(random_isometry(27, 3))
    for x, rest in ((1, [2, 3]), (2, [1, 3]), (3, [1, 2])):
        worst = max(worst, abs(share(psi, dims, [x]) + share(psi, dims, rest) - 1))
print(f"    max deviation = {worst:.1e}  (so other two = 1 exactly when X = 0)")


# (g) why three levels: search for a three-part code with two-level parts
def iso_from_params(p, D, k):
    M = (p[:D * k] + 1j * p[D * k:]).reshape(D, k)
    w, U = np.linalg.eigh(M.conj().T @ M)
    return M @ U @ np.diag(w ** -0.5) @ U.conj().T


def leak(p, q):
    """Sum over single parts of ||rho_RX - rho_R (x) rho_X||^2 for a code of one q-level
    message in three q-level parts (zero exactly when every single part is noise)."""
    V = iso_from_params(p, q ** 3, q)
    psi = encoded_state(V)
    dd = [q, q, q, q]
    tot = 0.0
    rR = reduced(psi, dd, [0])
    for x in (1, 2, 3):
        rRX = reduced(psi, dd, [0, x])
        tot += np.linalg.norm(rRX - np.kron(rR, reduced(psi, dd, [x]))) ** 2
    return tot


print("\n(g) is there a three-part code with q-level parts? minimise the single-part leak, 12 random starts")
for q in (2, 3):
    best_p, best_val = None, np.inf
    for _ in range(12):
        p0 = rng.normal(size=2 * q ** 3 * q)
        res = minimize(leak, p0, args=(q,), method="BFGS", options={"maxiter": 4000, "gtol": 1e-12})
        if res.fun < best_val:
            best_val, best_p = res.fun, res.x
    psi = encoded_state(iso_from_params(best_p, q ** 3, q))
    dd = [q, q, q, q]
    worst_single = round(max(share(psi, dd, [x]) for x in (1, 2, 3)), 6) + 0.0
    verdict = "a code exists (every single part is noise)" if worst_single < 1e-6 else \
        "no code found (some single part always keeps a share)"
    print(f"    q = {q}: smallest leak found = {best_val:.2e};"
          f" its largest single-part share = {worst_single:.4f} -> {verdict}")
