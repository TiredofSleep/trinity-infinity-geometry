"""T2. A five-part code under flagged loss, checked against the formula used in B4.

B4 (chat_2026-12-23/scripts/loss_and_temperature.py) quoted, for a five-part code that survives
any two losses, the closed formula

    five(p) = sum_{k=0..2} C(5,k) p^k (1-p)^(5-k)     (the chance that at most two parts are lost),

without simulating it. Here it is simulated in the same way B4 simulated the three-part code:
each part is lost with probability p and replaced by an orthogonal flag level, and the
surviving share is I(R : all parts with their flags) / (2 log d).

The five-part code is the five-qudit code with stabilizers X Z Z^-1 X^-1 I and its cyclic
shifts (for qubits this is the five-qubit code XZZXI of Laflamme, Miquel, Paz and Zurek, and of
Bennett, DiVincenzo, Smolin and Wootters, both 1996). It is built from its stabilizers and checked:
every two parts are noise and every three hold the message.

Run: python five_part_code.py   (numpy; about two minutes, mostly 3072 x 3072 eigenvalues)
"""
import itertools
from math import comb

import numpy as np


def entropy(rho):
    ev = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    ev = ev[ev > 1e-13]
    return float(-(ev * np.log2(ev)).sum())


def paulis(q):
    w = np.exp(2j * np.pi / q)
    X = np.roll(np.eye(q), 1, axis=0)          # X|j> = |j+1>
    Z = np.diag(w ** np.arange(q))             # Z|j> = w^j |j>
    return X, Z


def kron_all(ops):
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


def five_part_code(q):
    X, Z = paulis(q)
    I = np.eye(q)
    Xi, Zi = np.linalg.inv(X), np.linalg.inv(Z)
    base = [X, Z, Zi, Xi, I]
    gens = [kron_all(base[-s:] + base[:-s]) for s in range(4)]    # cyclic shifts
    for a, b in itertools.combinations(gens, 2):
        assert np.allclose(a @ b, b @ a), "generators do not commute"
    P = np.eye(q ** 5, dtype=complex)
    for g in gens:                                                 # projector onto eigenvalue 1
        P = P @ sum(np.linalg.matrix_power(g, m) for m in range(q)) / q
    w, U = np.linalg.eigh((P + P.conj().T) / 2)
    V = U[:, w > 0.5]
    assert V.shape[1] == q, f"code dimension {V.shape[1]}"
    return V


def reduced(psi, dims, keep):
    n = len(dims)
    T = psi.reshape(dims)
    other = [i for i in range(n) if i not in keep]
    T = np.transpose(T, keep + other).reshape(int(np.prod([dims[i] for i in keep])), -1)
    return T @ T.conj().T


def share(psi, dims, S):
    return (entropy(reduced(psi, dims, [0])) + entropy(reduced(psi, dims, S))
            - entropy(reduced(psi, dims, [0] + S))) / (2 * np.log2(dims[0]))


def flagged_state(psi, q, p):
    """Density matrix of R + five parts, each part embedded in q+1 levels (level q = lost flag)."""
    T = psi.reshape([q] * 6)
    out = np.zeros([q] + [q + 1] * 5 + [q] + [q + 1] * 5, dtype=complex)
    ket_letters, bra_letters, lost_letters = "bcdef", "hijkl", "BCDEF"
    for lost in itertools.product([0, 1], repeat=5):
        weight = np.prod([p if l else 1 - p for l in lost])
        if weight == 0:
            continue
        ket = "a" + "".join(lost_letters[i] if lost[i] else ket_letters[i] for i in range(5))
        bra = "g" + "".join(lost_letters[i] if lost[i] else bra_letters[i] for i in range(5))
        keep = ("a" + "".join(ket_letters[i] for i in range(5) if not lost[i])
                + "g" + "".join(bra_letters[i] for i in range(5) if not lost[i]))
        rho_S = np.einsum(f"{ket},{bra}->{keep}", T, T.conj())     # trace out the lost parts
        idx = [slice(None)] + [q if lost[i] else slice(0, q) for i in range(5)]
        out[tuple(idx + idx)] += weight * rho_S                     # lost parts sit in the flag level
    D = q * (q + 1) ** 5
    return out.reshape(D, D)


def surviving_share(rho, q):
    D = rho.shape[0]
    r = rho.reshape(q, D // q, q, D // q)
    rho_R = np.trace(r, axis1=1, axis2=3)
    rho_parts = np.trace(r, axis1=0, axis2=2)
    return (entropy(rho_R) + entropy(rho_parts) - entropy(rho)) / (2 * np.log2(q))


def formula5(p):
    return sum(comb(5, k) * p ** k * (1 - p) ** (5 - k) for k in range(3))


for q, name in [(2, "five-qubit code"), (3, "five-qutrit code")]:
    V = five_part_code(q)
    psi = (V.T / np.sqrt(q)).reshape(-1)
    dims = [q] * 6
    print(f"===== {name} (message = one {q}-level system, parts = five {q}-level systems) =====")
    s2 = [share(psi, dims, list(S)) for S in itertools.combinations(range(1, 6), 2)]
    s3 = [share(psi, dims, list(S)) for S in itertools.combinations(range(1, 6), 3)]
    print(f"every two parts: share between {min(s2):+.1e} and {max(s2):+.1e}   (10 pairs)")
    print(f"every three parts: share between {min(s3):.6f} and {max(s3):.6f}   (10 triples)")
    print("p     simulated   formula(5)   three-part   lone")
    worst = 0.0
    for p in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        sim = surviving_share(flagged_state(psi, q, p), q)
        f5, f3 = formula5(p), (1 - p) ** 2 * (1 + 2 * p)
        worst = max(worst, abs(sim - f5))
        print(f"{p:.1f}   {sim + 0.0:.6f}    {f5:.6f}     {f3:.6f}     {1 - p:.3f}")
    print(f"largest |simulated - formula| = {worst:.1e}\n")
print("At p = 1/2 all four curves equal 1/2; below it more parts protect better, above it worse.")
