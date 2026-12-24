"""T5, a check on the isolation theorem's reach: is every perfect three-qutrit code like this one?

two_part_paths.py proves (part 3) that the code is isolated among the states safe against losing B and
against losing C, so no path reaches it with zero fragility. The proof is for the code and its images
under local unitaries on R, A, B and C. Here, perfect codes are found from random starts (any encoding
of one qutrit into three in which every single part holds nothing), and for each one:

  rigid?      the linearised safe set at that code has the dimension of its local-unitary orbit
              (singular values, numerically). If so, the theorem's argument applies to it directly,
              whether or not it is locally equivalent to the code.
  equivalent? the best overlap |<found, (u_R u_A u_B u_C) code>| over local unitaries.

Run: python perfect_codes.py   (numpy, torch; about 2 minutes)
"""
import numpy as np
import torch

torch.set_num_threads(2)
torch.manual_seed(7)
rng = np.random.default_rng(7)
FULL = 2 * np.log2(3)
I3 = np.eye(3)


def code_state():
    psi = np.zeros((3, 3, 3, 3), dtype=complex)            # R, A, B, C
    for j in range(3):
        for k in range(3):
            psi[j, k, (k + j) % 3, (k + 2 * j) % 3] = 1 / 3
    return psi


def t_entropy(rho):
    ev = torch.linalg.eigvalsh(rho).clamp(min=1e-15)
    return -(ev * torch.log2(ev)).sum()


def t_mi_R(T, ax):
    other = [i for i in (1, 2, 3) if i != ax]
    M = T.permute([0, ax] + other).reshape(9, 9)
    rRX = M @ M.conj().T
    rX = torch.einsum("rbrd->bd", rRX.reshape(3, 3, 3, 3))
    return (np.log2(3) + t_entropy(rX) - t_entropy(rRX)) / FULL


def t_defect(T):
    """sum over X = A, B, C of |rho_RX - I/3 (x) rho_X|^2: zero exactly at perfect codes (a polynomial)."""
    out = 0.0
    for ax in (1, 2, 3):
        other = [i for i in (1, 2, 3) if i != ax]
        M = T.permute([0, ax] + other).reshape(9, 9)
        rRX = M @ M.conj().T
        rX = torch.einsum("rbrd->bd", rRX.reshape(3, 3, 3, 3))
        out = out + (torch.abs(rRX - torch.kron(torch.eye(3, dtype=T.dtype) / 3, rX)) ** 2).sum()
    return out


def find_perfect_code():
    """Minimise the defect over encodings V (a 27 x 3 isometry, from a QR factorisation)."""
    G = torch.tensor(rng.normal(size=(27, 3, 2)), dtype=torch.float64, requires_grad=True)
    opt = torch.optim.LBFGS([G], lr=1, max_iter=500, tolerance_grad=1e-20, tolerance_change=1e-30,
                            history_size=50, line_search_fn="strong_wolfe")

    def state():
        V, _ = torch.linalg.qr(torch.complex(G[..., 0], G[..., 1]))
        return (V.T / np.sqrt(3)).reshape(3, 3, 3, 3)           # row j = V|j> / sqrt 3

    def closure():
        opt.zero_grad()
        loss = t_defect(state())
        loss.backward()
        return loss

    for _ in range(8):
        opt.step(closure)
    with torch.no_grad():
        T = state()
        defect = float(t_defect(T))
        leak = float(t_mi_R(T, 1) + t_mi_R(T, 2) + t_mi_R(T, 3))
    return T.numpy(), defect, leak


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


def apply_on(T, i, op):
    return np.moveaxis(np.tensordot(op, T, axes=([1], [i])), 0, i)


def constraints(T, dT):
    """Linearised safe-set equations (as in two_part_paths.py, part 3) for losing B and for losing C."""
    out = []
    for ax in (2, 3):
        other = [i for i in (1, 2, 3) if i != ax]
        M = np.transpose(T, [0, ax] + other).reshape(9, 9)
        dM = np.transpose(dT, [0, ax] + other).reshape(9, 9)
        dr = dM @ M.conj().T + M @ dM.conj().T
        dX = np.einsum("rbrd->bd", dr.reshape(3, 3, 3, 3))
        c = dr - np.kron(I3 / 3, dX)
        out += [c.real.ravel(), c.imag.ravel()]
    M, dM = T.reshape(3, 27), dT.reshape(3, 27)
    dR = dM @ M.conj().T + M @ dM.conj().T
    out += [dR.real.ravel(), dR.imag.ravel(), [np.real(np.vdot(T.ravel(), dT.ravel()))]]
    return np.concatenate([np.ravel(o) for o in out])


def rigidity(T):
    """(dimension of the linearised safe set, orbit dimension, gap): the safe dimension is read at the
    largest jump among the small singular values, and 'gap' is the size of that jump."""
    cols = []
    for k in range(162):
        d = np.zeros(81, dtype=complex)
        d[k % 81] = 1 if k < 81 else 1j
        cols.append(constraints(T, d.reshape(3, 3, 3, 3)))
    sv = np.sort(np.linalg.svd(np.array(cols).T, compute_uv=False))        # ascending, 162 values
    orb = np.array([np.concatenate([v.real.ravel(), v.imag.ravel()])
                    for v in (1j * apply_on(T, i, h) for i in range(4) for h in herm_basis())])
    so = np.sort(np.linalg.svd(orb, compute_uv=False))[::-1]               # descending, 36 values
    orbit = int((so > 1e-8 * so[0]).sum())
    svf = np.maximum(sv, 1e-14 * sv[-1])                                   # exact zeros and round-off alike
    ratios = svf[1:60] / svf[:59]
    safe = int(np.argmax(ratios)) + 1                                      # count below the largest jump
    return safe, orbit, float(ratios.max()), float(sv[safe - 1]), float(sv[safe])


def best_local_overlap(T, target, starts=6):
    """max over u_R, u_A, u_B, u_C of |<T, (u_R u_A u_B u_C) target>|."""
    Tt = torch.tensor(T, dtype=torch.complex128)
    Gt = torch.tensor(target, dtype=torch.complex128)
    best = 0.0
    for _ in range(starts):
        p = torch.randn(4, 3, 3, 2, dtype=torch.float64, requires_grad=True)
        opt = torch.optim.LBFGS([p], lr=1, max_iter=300, tolerance_grad=1e-14, tolerance_change=1e-16,
                                history_size=50, line_search_fn="strong_wolfe")

        def overlap():
            H = torch.complex(p[..., 0], p[..., 1])
            U = [torch.linalg.matrix_exp(1j * (H[i] + H[i].conj().T) / 2) for i in range(4)]
            V = torch.einsum("ra,bs,ct,du,astu->rbcd", U[0], U[1], U[2], U[3], Gt)
            return torch.abs(torch.vdot(Tt.reshape(-1), V.reshape(-1)))

        def closure():
            opt.zero_grad()
            loss = -overlap()
            loss.backward()
            return loss

        for _ in range(4):
            opt.step(closure)
        with torch.no_grad():
            best = max(best, float(overlap()))
    return best


code = code_state()
s0, o0, g0, lo0, hi0 = rigidity(code)
print("perfect three-qutrit codes: rigid in the safe set? locally equivalent to the code?\n")
print(f"the code itself: safe directions {s0} (singular values up to {lo0:.0e}, then {hi0:.2f}), orbit {o0}"
      f" -> {'rigid' if s0 == o0 else 'NOT rigid'}")
rows = []
for n in range(20):
    T, defect, leak = find_perfect_code()
    if defect > 1e-20:
        print(f"start {n + 1:2d}: no perfect code reached (defect {defect:.1e})", flush=True)
        continue
    s, o, g, lo, hi = rigidity(T)
    ov = best_local_overlap(T, code)
    rows.append((s == o and g > 1e3, ov))
    print(f"start {n + 1:2d}: defect {defect:.0e}, leak {leak:.0e}; safe directions {s} (singular values up to"
          f" {lo:.0e}, then {hi:.2f}), orbit {o} -> {'rigid' if s == o and g > 1e3 else 'NOT rigid'};"
          f" best overlap with the code under local unitaries {ov:.10f}", flush=True)
rig = sum(r for r, _ in rows)
eq = sum(ov > 1 - 1e-8 for _, ov in rows)
print(f"\n{len(rows)} perfect codes found: {rig} rigid, {eq} locally equivalent to the code (overlap > 1 - 1e-8)")
