"""T3. Replace flagged loss with unlocated thermal noise. Does the three-part code still help?

B4 lost each part with probability p and *told* the receiver which part was gone (a flag). Real heat
does not tell. Here each qutrit is hit by one of two channels, and nobody is told which part was hit:

  replace(lam, T):  rho -> (1 - lam) rho + lam tau_T                         (swapped for a thermal one)
  damp(gt, T):      Lindblad ladder damping toward tau_T for time t (rate g),
                    jumps a = |0><1| + sqrt2 |1><2| down and a^dagger up, with detailed balance.

tau_T is the thermal state of levels 0, 1, 2 (gap 1): T = 0 is the ground state, T = inf is I/3.

For one part alone and for the three-qutrit code (message = one qutrit, R its reference) we report:
  F*     best one-shot recovery fidelity <Phi|(id x R.N)(Phi)|Phi>, maximised over all recoveries R
         (a semidefinite programme; solved by L-BFGS over Stinespring operators, and certified by a
         dual feasible point: 'gap' is the certified distance to the true optimum);
  Ic     coherent information share (S(out) - S(R,out)) / log 3  (the quantum share; 1 = all of it);
  MI     B4's measure, I(R:out) / (2 log 3);
  det    the code as a detector: fraction of runs whose syndrome is clean, and F of those runs.
Self-checks: at T = inf the replace channel is a Pauli channel, and the best recovery is then a
syndrome measurement plus the most likely correction, computed exactly by enumerating all 729 errors.

Run: python unlocated_noise.py   (numpy, scipy, torch; several minutes)
"""
import itertools

import numpy as np
import torch
from scipy.linalg import expm

torch.set_num_threads(4)
LOG3 = np.log2(3)


def entropy(rho):
    ev = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    ev = ev[ev > 1e-14]
    return float(-(ev * np.log2(ev)).sum())


def ket(i, j, k):
    v = np.zeros(27, dtype=complex)
    v[i * 9 + j * 3 + k] = 1
    return v


V = np.column_stack([sum(ket(k, (k + j) % 3, (k + 2 * j) % 3) for k in range(3)) / np.sqrt(3) for j in range(3)])


def thermal(T):
    if T == 0:
        w = np.array([1.0, 0, 0])
    elif np.isinf(T):
        w = np.ones(3)
    else:
        w = np.exp(-np.arange(3) / T)
    return np.diag(w / w.sum())


# superoperators in row-major vec convention: vec(A X B) = (A kron B^T) vec(X)
def superop_replace(lam, T):
    return (1 - lam) * np.eye(9) + lam * np.outer(thermal(T).reshape(-1), np.eye(3).reshape(-1))


def superop_damp(gt, T):
    a = np.diag([1.0, np.sqrt(2)], k=1)              # a|1> = |0>, a|2> = sqrt2 |1>
    if np.isinf(T):
        down, up = 0.5, 0.5
    else:
        nbar = 0.0 if T == 0 else 1 / np.expm1(1 / T)
        down, up = (nbar + 1) / (2 * nbar + 1), nbar / (2 * nbar + 1)
    Lio = np.zeros((9, 9), dtype=complex)
    for rate, Lk in ((down, a), (up, a.T)):
        LdL = Lk.conj().T @ Lk
        Lio += rate * (np.kron(Lk, Lk.conj()) - 0.5 * np.kron(LdL, np.eye(3)) - 0.5 * np.kron(np.eye(3), LdL.T))
    return expm(Lio * gt)


def apply_parts(S, X, nparts):
    """Apply the one-qutrit superoperator S to every part of an operator X on nparts qutrits."""
    S4 = S.reshape(3, 3, 3, 3)                         # [n, n', a, a']
    T = X.reshape([3] * (2 * nparts))
    for i in range(nparts):
        T = np.moveaxis(np.tensordot(S4, T, axes=([2, 3], [i, i + nparts])), [0, 1], [i, i + nparts])
    D = 3 ** nparts
    return T.reshape(D, D)


def choi(S, code):
    """Choi matrix sum_{jj'} |j><j'| (x) Channel(|j><j'|) of (noise on every part) o (encoding)."""
    D = 27 if code else 3
    C = np.zeros((3 * D, 3 * D), dtype=complex)
    for j in range(3):
        for jp in range(3):
            E = np.zeros((3, 3))
            E[j, jp] = 1
            X = V @ E @ V.conj().T if code else E
            C[j * D:(j + 1) * D, jp * D:(jp + 1) * D] = apply_parts(S, X, 3 if code else 1)
    return C


def info_shares(C):
    D = C.shape[0] // 3
    rho = C / 3
    r = rho.reshape(3, D, 3, D)
    s_out = entropy(np.trace(r, axis1=0, axis2=2))
    s_all = entropy(rho)
    return (s_out - s_all) / LOG3, (LOG3 + s_out - s_all) / (2 * LOG3)


def best_recovery(C, restarts=2, seed=0):
    """max tr(X J) over J >= 0 with tr_out J = I_in, X = C / 9 (row-major Choi of the recovery).
    Returns (F, certified upper bound)."""
    d = 3
    D = C.shape[0] // d
    n = d * D
    X = torch.tensor(C / d ** 2, dtype=torch.complex128)
    gen = torch.Generator().manual_seed(seed)
    best_F, best_J = -1.0, None
    for _ in range(restarts):
        Kr = torch.randn(n, n, generator=gen, dtype=torch.float64).requires_grad_(True)
        Ki = torch.randn(n, n, generator=gen, dtype=torch.float64).requires_grad_(True)

        def normalized(Kr, Ki):
            K = torch.complex(Kr, Ki)
            J0 = K @ K.conj().T
            S = torch.einsum("mamb->ab", J0.reshape(d, D, d, D))
            L = torch.linalg.cholesky(S)
            Kn = torch.linalg.solve_triangular(L, K.reshape(d, D, n).permute(1, 0, 2).reshape(D, d * n),
                                               upper=False).reshape(D, d, n).permute(1, 0, 2).reshape(n, n)
            return Kn @ Kn.conj().T

        opt = torch.optim.LBFGS([Kr, Ki], lr=1, max_iter=400, tolerance_grad=1e-13, tolerance_change=1e-15,
                                history_size=60, line_search_fn="strong_wolfe")

        def closure():
            opt.zero_grad()
            loss = -torch.real(torch.trace(X @ normalized(Kr, Ki)))
            loss.backward()
            return loss

        for _ in range(12):
            opt.step(closure)
        with torch.no_grad():
            J = normalized(Kr, Ki)
            F = float(torch.real(torch.trace(X @ J)))
        if F > best_F:
            best_F, best_J = F, J.numpy()
    Xn = C / d ** 2
    Y = np.einsum("mamb->ab", (Xn @ best_J).reshape(d, D, d, D))
    Y = (Y + Y.conj().T) / 2
    mu = np.linalg.eigvalsh(Xn - np.kron(np.eye(d), Y)).max()
    upper = float(np.real(np.trace(Y)) + D * max(mu, 0.0))
    return best_F, upper


def detection(C):
    """Fraction of runs with a clean syndrome, and the fidelity of those runs (decode with V^dagger)."""
    rho = C / 3                                          # on R (x) ABC
    W = np.kron(np.eye(3), V.conj().T)                   # R (x) ABC -> R (x) logical
    acc = W @ rho @ W.conj().T
    p_acc = float(np.real(np.trace(acc)))
    phi = np.eye(3).reshape(-1) / np.sqrt(3)
    return p_acc, float(np.real(phi @ acc @ phi)) / p_acc


def pauli_ml_code(lam):
    """Exact best recovery at T = inf (depolarising): sum over syndromes of the likeliest logical class."""
    w = np.exp(2j * np.pi / 3)
    Xp = np.roll(np.eye(3), 1, axis=0)
    Zp = np.diag(w ** np.arange(3))
    P1 = [np.linalg.matrix_power(Xp, a) @ np.linalg.matrix_power(Zp, b) for a in range(3) for b in range(3)]
    q1 = [1 - 8 * lam / 9] + [lam / 9] * 8
    g = [np.kron(np.kron(Xp, Xp), Xp), np.kron(np.kron(Zp, Zp), Zp)]
    groups = {}
    for i, j, k in itertools.product(range(9), repeat=3):
        E = np.kron(np.kron(P1[i], P1[j]), P1[k])
        syn = tuple(int(round(np.angle((E @ gg @ E.conj().T @ gg.conj().T)[0, 0]) / (2 * np.pi / 3))) % 3 for gg in g)
        groups.setdefault(syn, []).append((E, q1[i] * q1[j] * q1[k]))
    total = 0.0
    for errs in groups.values():
        classes = []                                     # [representative, probability]
        for E, p in errs:
            for c in classes:
                if abs(np.trace(V.conj().T @ c[0].conj().T @ E @ V)) > 2.9:
                    c[1] += p
                    break
            else:
                classes.append([E, p])
        total += max(c[1] for c in classes)
    return total


def row(label, S):
    Cl, Cc = choi(S, False), choi(S, True)
    Fl, Ul = best_recovery(Cl)
    Fc, Uc = best_recovery(Cc)
    icl, mil = info_shares(Cl)
    icc, mic = info_shares(Cc)
    pa, fa = detection(Cc)
    gap = max(Ul - Fl, Uc - Fc)
    print(f"{label}  F* {Fl:.4f} {Fc:.4f}   Ic {icl:+.4f} {icc:+.4f}   MI {mil:.4f} {mic:.4f}"
          f"   det {pa:.4f} {fa:.6f}   gap {gap:.0e}")
    return Fl, Fc, icl, icc, mil, mic


HEAD = "                  [lone code]          [lone code]          [lone code]     [clean-run F]"

print("T3. Unlocated noise on each part. Columns give one part alone, then the three-part code.\n")
print("Self-check at T = inf (replace = depolarising): best recovery found vs exact enumeration")
for lam in (0.03, 0.1, 0.3):
    Fc, Uc = best_recovery(choi(superop_replace(lam, np.inf), True))
    print(f"  lam {lam:.2f}: found {Fc:.8f}, certified bound {Uc:.8f}, exact {pauli_ml_code(lam):.8f};"
          f"  lone part exact 1 - 8 lam/9 = {1 - 8 * lam / 9:.8f}")

summary = {}
for chan, maker, pname in (("replace", superop_replace, "lam"), ("damp", superop_damp, "gt ")):
    for T, tname in ((0, "0  "), (1, "1  "), (np.inf, "inf")):
        print(f"\n{chan}, T/gap = {tname}")
        print(HEAD)
        for x in (0.01, 0.03, 0.1, 0.2, 0.3, 0.5):
            summary[(chan, tname, x)] = row(f"  {pname} {x:.2f}", maker(x, T))

print("\nB4's temperature scale, unflagged: lam = exp(-gap/T) and tau = thermal at T (replace channel)")
print(HEAD)
for T in [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.44, 1.7, 2.0, 2.5, 3.0]:
    row(f"  T {T:.2f}  ", superop_replace(np.exp(-1 / T), T))

print("\nFor comparison, B4's flagged loss with the best recovery (exact):")
for lam in (0.01, 0.03, 0.1, 0.2, 0.3, 0.5):
    lone = 1 - lam + lam / 9
    code = (1 - lam) ** 3 + 3 * lam * (1 - lam) ** 2 + (3 * lam ** 2 * (1 - lam) + lam ** 3) / 9
    print(f"  lam {lam:.2f}: lone {lone:.4f}  code {code:.4f}")

wins = {k: (v[1] > v[0] + 1e-9, v[3] > v[2] + 1e-9, v[5] > v[4] + 1e-9) for k, v in summary.items()}
print("\nWhere does the code beat one part alone? (F*, Ic, MI), over the 36 (channel, T, strength) cells:")
for j, name in enumerate(("best one-shot recovery F*", "coherent information Ic", "mutual information MI")):
    print(f"  {name}: code ahead in {sum(w[j] for w in wins.values())} of {len(wins)}")
