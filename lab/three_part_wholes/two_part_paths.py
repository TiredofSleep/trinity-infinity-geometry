"""T5. Paths to the code built from two-part interactions: how fragile must the middle be?

Setting (as in B3, chat_2026-12-23/scripts/terminal_to_eternal_flow.py): the message (one qutrit,
partner R) starts in part A, with B and C in |0>; a path of operations on A, B, C ends at the
three-qutrit code. The fragility of a moment is the share lost if B alone or C alone is lost:

    fragility = max(I(R:B), I(R:C)) / (2 log 3)      (= 1 - share surviving the loss of B or of C)

Loss of A is not counted: at the start A holds everything, so that loss is fatal by design (the
'terminal' share). B3's straight path has fragility 0.091 at its middle (its 0.909 for loss of B).

1. B3's path, recomputed for both B and C.
2. A circuit of two-part gates (pair B with C; B += A; C += 2A; reflect A; A += B) reaches the code
   exactly. Fragility is zero in every step but the last.
3. Theorem: no path at all, from any interactions, keeps fragility at zero all the way. The set of
   'safe' states (I(R:B) = I(R:C) = 0, R untouched) has, at the code, a tangent space no larger than
   the orbit of the code under local unitaries on R, A, B, C. This is checked exactly, in rational
   arithmetic. So the code's orbit is isolated among safe states. A path from 'message in A' must
   leave the safe set to reach it, and by compactness the fragility of every such path is at least
   some fixed positive number. The argument gives no value for that floor.
4. A numerical search over paths built from two-part interactions (all three pairs coupled at
   once, piecewise constant) for the smallest largest-fragility: an upper estimate of the floor.

Run: python two_part_paths.py   (numpy, scipy, torch; the search in part 4 takes about 40 minutes on 2 threads)
"""
from fractions import Fraction

import numpy as np
import torch
from scipy.linalg import logm, expm, schur

FULL = 2 * np.log2(3)


def ket(i, j, k):
    v = np.zeros(27, dtype=complex)
    v[i * 9 + j * 3 + k] = 1
    return v


CODE = [sum(ket(k, (k + j) % 3, (k + 2 * j) % 3) for k in range(3)) / np.sqrt(3) for j in range(3)]


def entropy(rho):
    ev = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    ev = ev[ev > 1e-13]
    return float(-(ev * np.log2(ev)).sum())


def mi_R(psi, X):
    """I(R:X)/(2 log 3) for psi of shape (3, 27) (rows: R index; columns: A, B, C), X in 'ABC'."""
    T = psi.reshape(3, 3, 3, 3)
    ax = 1 + "ABC".index(X)
    other = [i for i in (1, 2, 3) if i != ax]
    M = np.transpose(T, [0, ax] + other).reshape(9, 9)
    rRX = M @ M.conj().T
    rX = np.einsum("rbrd->bd", rRX.reshape(3, 3, 3, 3))
    return (np.log2(3) + entropy(rX) - entropy(rRX)) / FULL


def fragility(psi):
    return max(mi_R(psi, "B"), mi_R(psi, "C"))


def start_state():
    return np.array([ket(j, 0, 0) for j in range(3)]) / np.sqrt(3)


I3 = np.eye(3)
Xs = np.roll(I3, 1, axis=0)                       # |a> -> |a+1>
F3 = np.array([[np.exp(2j * np.pi * a * b / 3) for b in range(3)] for a in range(3)]) / np.sqrt(3)
REFL = np.zeros((3, 3))
for a in range(3):
    REFL[(-a) % 3, a] = 1


def csum(control, target, power=1):
    """|..a..b..> -> |..a..b + power*a..> on parts (A, B, C) = (0, 1, 2)."""
    U = np.zeros((27, 27))
    for idx in range(27):
        digits = [idx // 9, (idx // 3) % 3, idx % 3]
        out = digits.copy()
        out[target] = (out[target] + power * digits[control]) % 3
        U[out[0] * 9 + out[1] * 3 + out[2], idx] = 1
    return U


def local(op, part):
    ops = [I3, I3, I3]
    ops[part] = op
    return np.kron(np.kron(ops[0], ops[1]), ops[2])


def path_profile(psi0, U, n=201):
    """Fragility along U^t, t in [0, 1] (principal logarithm); returns (max, t at max, end state)."""
    L = logm(U)
    vals = []
    for t in np.linspace(0, 1, n):
        vals.append(fragility(psi0 @ expm(t * L).T))
    vals = np.array(vals)
    return vals.max(), np.linspace(0, 1, n)[vals.argmax()], psi0 @ U.T


print("T5. fragility = max(I(R:B), I(R:C)) / (2 log 3) along paths from 'message in A' to the code\n")

# 1. B3's straight path, rebuilt exactly as terminal_to_eternal_flow.py builds it (same seed)
rng = np.random.default_rng(1)


def complete(cols):
    M = np.column_stack(cols + [rng.normal(size=27) + 1j * rng.normal(size=27) for _ in range(27 - len(cols))])
    Q, _ = np.linalg.qr(M)
    for i in range(len(cols)):
        ph = np.vdot(Q[:, i], cols[i])
        Q[:, i] *= ph / abs(ph)
    return Q


Vin = complete([ket(a, 0, 0) for a in range(3)])
Vout = complete(CODE)
U_b3 = Vout @ Vin.conj().T
T_s, W_s = schur(U_b3, output="complex")
th = np.angle(np.diag(T_s))
grid = np.linspace(0, 1, 201)
fb = [mi_R(start_state() @ (W_s @ np.diag(np.exp(1j * th * t)) @ W_s.conj().T).T, "B") for t in grid]
fc = [mi_R(start_state() @ (W_s @ np.diag(np.exp(1j * th * t)) @ W_s.conj().T).T, "C") for t in grid]
print("1. B3's path (one 27 x 27 unitary, three-part terms included):")
print(f"   largest I(R:B) share {max(fb):.3f} at t = {grid[int(np.argmax(fb))]:.2f};"
      f" largest I(R:C) share {max(fc):.3f} at t = {grid[int(np.argmax(fc))]:.2f}"
      f"  -> fragility {max(max(fb), max(fc)):.3f}")

# 2. the circuit of two-part gates
steps = [("make B a Fourier state (one part)", local(F3, 1)),
         ("pair B with C: C += B", csum(1, 2)),
         ("B += A", csum(0, 1)),
         ("C += 2A", csum(0, 2, 2)),
         ("reflect A: a -> -a (one part)", local(REFL, 0)),
         ("A += B (removes the copy of the message from A)", csum(1, 0))]
psi = start_state()
print("\n2. a circuit of two-part gates, each run continuously along its principal logarithm:")
for name, U in steps:
    fmax, tmax, psi = path_profile(psi, U)
    print(f"   {name:50s} largest fragility {max(fmax, 0.0):.4f}" + (f" at t = {tmax:.2f}" if fmax > 1e-9 else ""))
overlap = min(abs(np.vdot(CODE[j], psi[j] * np.sqrt(3))) for j in range(3))
print(f"   end state = the code exactly? smallest overlap {overlap:.12f};"
      f" single-part shares A, B, C below {max(abs(mi_R(psi, X)) for X in 'ABC'):.0e}")

# the same circuit ending with A += C instead (an AC gate, so loss of B is never at risk)
psi_pre = start_state()
for name, U in steps[:4]:
    psi_pre = psi_pre @ U.T
L_alt = logm(csum(2, 0))
alt = [(mi_R(psi_pre @ expm(t * L_alt).T, "B"), mi_R(psi_pre @ expm(t * L_alt).T, "C")) for t in np.linspace(0, 1, 201)]
end_alt = psi_pre @ csum(2, 0).T
overlap_alt = min(abs(np.vdot(CODE[j], end_alt[j] * np.sqrt(3))) for j in range(3))
print(f"   ending instead with 'A += C' (no reflection needed; reaches the code, overlap {overlap_alt:.12f}):"
      f" loss of B stays at {max(max(b for b, c in alt), 0.0):.4f}, loss of C peaks at {max(c for b, c in alt):.4f}")


# 3. exact rigidity of the code inside the safe set
def lin_constraints(psi_flat, d, parts):
    """Linearised safe-set equations at psi (R, A, B, C flattened): for X in parts,
    d(rho_RX) - I/3 (x) d(rho_X) = 0; also d(rho_R) = 0 and Re<psi, d> = 0."""
    out = []
    T = psi_flat.reshape(3, 3, 3, 3)
    dT = d.reshape(3, 3, 3, 3)
    for X in parts:
        ax = 1 + "ABC".index(X)
        other = [i for i in (1, 2, 3) if i != ax]
        M = np.transpose(T, [0, ax] + other).reshape(9, 9)
        dM = np.transpose(dT, [0, ax] + other).reshape(9, 9)
        dr = dM @ M.conj().T + M @ dM.conj().T
        dX = np.einsum("rbrd->bd", dr.reshape(3, 3, 3, 3))
        c = dr - np.kron(I3 / 3, dX)
        out += [c.real.ravel(), c.imag.ravel()]
    M = T.reshape(3, 27)
    dM = dT.reshape(3, 27)
    dR = dM @ M.conj().T + M @ dM.conj().T
    out += [dR.real.ravel(), dR.imag.ravel(), [np.real(np.vdot(psi_flat, d))]]
    return np.concatenate([np.ravel(o) for o in out])


def exact_rank(rows, scale):
    """Rank over the rationals of a matrix whose entries are integers / scale (checked)."""
    M = []
    for r in rows:
        ints = np.rint(np.asarray(r) * scale)
        assert np.abs(np.asarray(r) * scale - ints).max() < 1e-9, "entries are not multiples of 1/scale"
        M.append([Fraction(int(v)) for v in ints])
    rank, ncol = 0, len(M[0])
    for c in range(ncol):
        piv = next((i for i in range(rank, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][c]
        for i in range(len(M)):
            if i != rank and M[i][c] != 0:
                f = M[i][c] / pv
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        rank += 1
    return rank


def herm_basis():
    B = []
    for a in range(3):
        for b in range(3):
            M = np.zeros((3, 3), dtype=complex)
            if a == b:
                M[a, a] = 1
            elif a < b:
                M[a, b] = M[b, a] = 1
            else:
                M[a, b], M[b, a] = 1j, -1j
            B.append(M)
    return B


def op_on(i, h):
    ops = [I3, I3, I3, I3]
    ops[i] = h
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


psi_code = np.array(CODE).reshape(-1) / np.sqrt(3)          # entries 0 or 1/3
n = psi_code.size
print("\n3. is the code isolated among safe states? (exact rational arithmetic)")
orbit = [1j * op_on(i, h) @ psi_code for i in range(4) for h in herm_basis()]
orbit_rows = [np.concatenate([v.real, v.imag]) for v in orbit]
orbit_dim = exact_rank(orbit_rows, 3)
for parts, label in (("BC", "safe against losing B and against losing C"), ("B", "safe against losing B only")):
    cols = []
    for k in range(2 * n):
        d = np.zeros(n, dtype=complex)
        d[k % n] = 1 if k < n else 1j
        cols.append(lin_constraints(psi_code, d, parts))
    A = np.array(cols).T
    rank = exact_rank(list(A), 9)
    inside = max(np.abs(lin_constraints(psi_code, v, parts)).max() for v in orbit)
    print(f"   {label}: linearised safe directions = {2 * n - rank}, local-unitary orbit = {orbit_dim}"
          f" (orbit directions satisfy the equations to {inside:.0e})"
          + ("  -> ISOLATED" if 2 * n - rank == orbit_dim else
             "  -> larger than the orbit (no conclusion from this count; part 2's 'A += C' path shows it is not isolated)"))


# 4. numerical search over paths built from two-part interactions
torch.set_num_threads(2)
torch.manual_seed(20261223)
perm = np.zeros((27, 27))
for idx in range(27):
    a, b, c = idx // 9, (idx // 3) % 3, idx % 3
    perm[a * 9 + c * 3 + b, idx] = 1                       # swaps B and C
P_BC = torch.tensor(perm, dtype=torch.complex128)
I3t = torch.eye(3, dtype=torch.complex128)


def herm(p):
    A = p[:81].reshape(9, 9)
    B = p[81:].reshape(9, 9)
    return torch.complex((A + A.T) / 2, (B - B.T) / 2)


def generator(params):
    hab, hac, hbc = herm(params[0]), herm(params[1]), herm(params[2])
    return (torch.kron(hab, I3t) + P_BC @ torch.kron(hac, I3t) @ P_BC + torch.kron(I3t, hbc))


def t_entropy(rho):
    ev = torch.linalg.eigvalsh(rho).clamp(min=1e-12)
    return -(ev * torch.log2(ev)).sum()


def t_mi(psi, ax):
    T = psi.reshape(3, 3, 3, 3)
    other = [i for i in (1, 2, 3) if i != ax]
    M = T.permute([0, ax] + other).reshape(9, 9)
    rRX = M @ M.conj().T
    rX = torch.einsum("rbrd->bd", rRX.reshape(3, 3, 3, 3))
    return (np.log2(3) + t_entropy(rX) - t_entropy(rRX)) / FULL


def run_path(params_list, samples):
    psi = torch.tensor(start_state(), dtype=torch.complex128)
    frag = []
    for params in params_list:
        H = generator(params)
        for t in samples:
            ps = psi @ torch.linalg.matrix_exp(-1j * t * H).T
            frag.append(torch.maximum(t_mi(ps, 2), t_mi(ps, 3)))
        psi = psi @ torch.linalg.matrix_exp(-1j * H).T
    end = t_mi(psi, 1) + t_mi(psi, 2) + t_mi(psi, 3)
    return torch.stack(frag), end


def herm_log(U):
    """Hermitian H with exp(-i H) = U, from the Schur form of the unitary U (diagonal up to round-off)."""
    T, Wm = schur(U, output="complex")
    return Wm @ np.diag(-np.angle(np.diag(T))) @ Wm.conj().T


def csum9(power, control_first=True):
    """Two-part gate |a, b> -> |a, b + power a> (control first) or |a + power b, b> (control second)."""
    U = np.zeros((9, 9))
    for a in range(3):
        for b in range(3):
            out = (a, (b + power * a) % 3) if control_first else ((a + power * b) % 3, b)
            U[out[0] * 3 + out[1], a * 3 + b] = 1
    return U


def circuit_params():
    """The circuit of part 2 as six segments, each one two-part generator (pair 0 = AB, 1 = AC, 2 = BC)."""
    gens = [(0, np.kron(I3, herm_log(F3))),        # Fourier on B
            (2, herm_log(csum9(1))),                 # C += B
            (0, herm_log(csum9(1))),                 # B += A
            (1, herm_log(csum9(2))),                 # C += 2A
            (0, np.kron(herm_log(REFL), I3)),        # reflect A
            (0, herm_log(csum9(1, False)))]          # A += B
    out = []
    for (pair, h), (name, U) in zip(gens, steps):
        prm = torch.zeros(3, 162, dtype=torch.float64)
        prm[pair] = torch.cat([torch.tensor(h.real.ravel()), torch.tensor(h.imag.ravel())])
        with torch.no_grad():
            Ut = torch.linalg.matrix_exp(-1j * generator(prm)).numpy()
        assert np.abs(Ut - U).max() < 1e-10, f"segment '{name}' does not reproduce its gate"
        out.append(prm)
    return out


def search(init, iters, samples, beta=300.0, lr=3e-3):
    """Adam on a smooth maximum of the fragility plus a penalty on single-part shares at the end.
    The penalty weight rises from 5 to 50 for the last third, to finish on the code."""
    params = [p.clone().requires_grad_(True) for p in init]
    opt = torch.optim.Adam(params, lr=lr)
    for it in range(iters):
        mu = 5.0 if it < 2 * iters // 3 else 50.0
        opt.zero_grad()
        frag, end = run_path(params, samples)
        loss = torch.logsumexp(beta * frag, 0) / beta + mu * end
        loss.backward()
        opt.step()
    return [p.detach() for p in params]


def evaluate(params, fine=101):
    with torch.no_grad():
        frag, end = run_path(params, torch.linspace(0, 1, fine, dtype=torch.float64))
    return float(frag.max()), float(end)


print("\n4. search for the least fragile path built from two-part interactions"
      " (segments of AB + AC + BC couplings, all at once)")
coarse = torch.linspace(0, 1, 17, dtype=torch.float64)[1:]
init = circuit_params()
f0, e0 = evaluate(init)
print(f"   start from the circuit (6 segments): largest fragility {f0:.4f}, single-part shares at end {e0:.1e}", flush=True)
results = []


def report(name, params):
    f, e = evaluate(params)
    results.append((name, f, e))
    flag = "" if e < 1e-3 else "   (did not reach the code)"
    print(f"   {name:40s} largest fragility {f:.4f}, single-part shares at end {e:.1e}{flag}", flush=True)


report("circuit, then optimised", search(init, 1500, coarse))
for K in (4, 6, 8):
    for r in range(2):
        rnd = [0.3 * torch.randn(3, 162, dtype=torch.float64) for _ in range(K)]
        report(f"random start, {K} segments, run {r + 1}", search(rnd, 1000, coarse))
reached = [f for _, f, e in results if e < 1e-3]
if reached:
    print(f"   smallest largest-fragility among paths that reach the code: {min(reached):.4f}"
          " (an upper estimate of the floor; part 3 proves the floor is above zero)")
