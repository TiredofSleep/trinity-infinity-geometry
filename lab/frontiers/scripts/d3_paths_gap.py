"""Direction 3, extend 2: the Markov gap and the GHZ-forbidding inequality along the T5 paths to the three-qutrit code.

The paths are those of lab/three_part_wholes/two_part_paths.py (T5), rebuilt here from the same code:
  B3's straight path (one 27 x 27 unitary, seed 1), the plain circuit of two-part gates (six steps, each run along its
  principal logarithm), the same circuit ending with 'A += C', and the least fragile path found by T5's search
  (re-run here from the circuit with the same settings; T5 found 0.0137).
Fragility (T5): max(I(R:B), I(R:C)) / (2 log 3), with R the partner of the message.
Markov gap h(X:Y) = S_R(X:Y) - I(X:Y) in bits, for the pure state of A, B, C that a given message produces
(scripts/d3_markov_gap.py). Three orientations: h(A:B) (C traced out), h(B:C), h(A:C).
Messages: the 12 of the four mutually unbiased bases, and 64 Haar-random messages (seed 20261224).

GHZ-forbidding inequality (Balasubramanian, Kang, Cummings, Murdia and Ross, Phys. Rev. Lett. 136, 031602 (2026),
arXiv:2509.03621): (1/2) h(X:Y) >= GM, GM = S^(3)(A:B:C) - (S_A + S_B + S_C)/2, with S^(3) the n -> 1 multi-entropy.
The left side is computed exactly here. The right side is known exactly only where h = 0: there the state is a sum of
triangle states (Zou et al. 2021), its replica moments are Z_n = sum_j p_j^(n^2) prod_pairs (Tr rho^n)^n, and
GM = H(p)/2 (p = weights of the GHZ blocks). For stabilizer states p is uniform on 3^g blocks, and g is read off
exactly from the n = 3 moment: g = log_3 Z_3 + 3 (S_A + S_B + S_C) (entropies in units of log 3). Off h = 0 the n -> 1
multi-entropy has no general method, and integer-n moments can vanish or go negative (Tasuki, arXiv:2611.34715).
Run: python d3_paths_gap.py   (numpy, scipy, torch; about 15 minutes on 2 threads, most of it the path search)
"""
import itertools
import sys
import time

import numpy as np
import torch
from scipy.linalg import expm, logm, schur
from scipy.optimize import minimize
from scipy.stats import pearsonr, spearmanr

t0 = time.time()
FULL = 2 * np.log2(3)
LOG3 = np.log2(3)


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


def gap(v, order):
    """Markov gap h(X:Y) in bits of the pure 3-qutrit state v (A, B, C); order = (X, Y, traced) as axes."""
    T = v.reshape(3, 3, 3).transpose(order)
    rXY = np.einsum("abc,xyc->abxy", T, T.conj()).reshape(9, 9)
    rX = np.einsum("abc,xbc->ax", T, T.conj())
    rY = np.einsum("abc,ayc->by", T, T.conj())
    I = entropy(rX) + entropy(rY) - entropy(rXY)
    w, V = np.linalg.eigh((rXY + rXY.conj().T) / 2)
    w = np.clip(w, 0, None)
    M = ((V * np.sqrt(w)) @ V.conj().T).reshape(3, 3, 3, 3)
    return entropy(np.einsum("abxy,cbzy->axcz", M, M.conj()).reshape(9, 9)) - I


ORDERS = {"A:B": (0, 1, 2), "B:C": (1, 2, 0), "A:C": (0, 2, 1)}


def Z3(v):
    """n = 3 multi-entropy moment (row transfer matrix on the 3 x 3 torus of copies; checked in d3 work)."""
    T3 = v.reshape(3, 3, 3)
    sig = np.einsum("abc,ayz->cbzy", T3, T3.conj())
    T = np.zeros((27, 27), complex)
    for ci in itertools.product(range(3), repeat=3):
        for cj in itertools.product(range(3), repeat=3):
            M = sig[ci[0], :, cj[0], :] @ sig[ci[1], :, cj[1], :] @ sig[ci[2], :, cj[2], :]
            T[np.ravel_multi_index(ci, (3,) * 3), np.ravel_multi_index(cj, (3,) * 3)] = np.trace(M)
    return float(np.trace(np.linalg.matrix_power(T, 3)).real)


def single_entropies(v):
    T = v.reshape(3, 3, 3)
    return [entropy(np.einsum(s, T, T.conj())) for s in ("abc,xbc->ax", "abc,ayc->by", "abc,abz->cz")]


rng = np.random.default_rng(20261224)
MUB = [np.eye(3, dtype=complex)[i] for i in range(3)] + \
      [np.array([1, np.exp(2j * np.pi * a / 3), np.exp(2j * np.pi * b / 3)]) / np.sqrt(3) for a in range(3) for b in range(3)]
RND = []
for _ in range(8 if '--quick' in sys.argv else 64):
    c = rng.normal(size=3) + 1j * rng.normal(size=3)
    RND.append(c / np.linalg.norm(c))


def message_states(psiR, msgs):
    """psiR: rows = R index (3 x 27), as in T5; the A,B,C state for message c is sqrt(3) * c @ psiR."""
    return [np.sqrt(3) * (c @ psiR) for c in msgs]


def profile(psiR):
    """fragility, and per-orientation gaps for the 12 and the random messages, at one moment."""
    f = fragility(psiR)
    g12 = np.array([[gap(v, ORDERS[o]) for o in ORDERS] for v in message_states(psiR, MUB)])
    gr = np.array([[gap(v, ORDERS[o]) for o in ORDERS] for v in message_states(psiR, RND)])
    return f, g12, gr


# ---- the paths -------------------------------------------------------------------------------------------------
I3 = np.eye(3)
F3 = np.array([[np.exp(2j * np.pi * a * b / 3) for b in range(3)] for a in range(3)]) / np.sqrt(3)
REFL = np.zeros((3, 3))
for a in range(3):
    REFL[(-a) % 3, a] = 1


def csum(control, target, power=1):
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


steps = [("make B a Fourier state", local(F3, 1)), ("pair B with C: C += B", csum(1, 2)), ("B += A", csum(0, 1)),
         ("C += 2A", csum(0, 2, 2)), ("reflect A", local(REFL, 0)), ("A += B", csum(1, 0))]

paths = {}                                   # name -> list of (segment label, t, psiR)
NT = 101
rng1 = np.random.default_rng(1)


def complete(cols):
    M = np.column_stack(cols + [rng1.normal(size=27) + 1j * rng1.normal(size=27) for _ in range(27 - len(cols))])
    Q, _ = np.linalg.qr(M)
    for i in range(len(cols)):
        ph = np.vdot(Q[:, i], cols[i])
        Q[:, i] *= ph / abs(ph)
    return Q


Vin = complete([ket(a, 0, 0) for a in range(3)])
Vout = complete(CODE)
T_s, W_s = schur(Vout @ Vin.conj().T, output="complex")
th = np.angle(np.diag(T_s))
paths["B3 straight path"] = [("one unitary", t, start_state() @ (W_s @ np.diag(np.exp(1j * th * t)) @ W_s.conj().T).T)
                             for t in np.linspace(0, 1, 2 * NT - 1)]

pts, psi = [], start_state()
for name, U in steps:
    Lg = logm(U)
    pts += [(name, t, psi @ expm(t * Lg).T) for t in np.linspace(0, 1, NT)]
    psi = psi @ U.T
paths["plain circuit"] = pts

pts, psi = [], start_state()
for name, U in steps[:4] + [("A += C", csum(2, 0))]:
    Lg = logm(U)
    pts += [(name, t, psi @ expm(t * Lg).T) for t in np.linspace(0, 1, NT)]
    psi = psi @ U.T
paths["circuit ending 'A += C'"] = pts

# T5's search, re-run from the circuit with T5's settings (torch, 2 threads)
torch.set_num_threads(2)
torch.manual_seed(20261223)
perm = np.zeros((27, 27))
for idx in range(27):
    a, b, c = idx // 9, (idx // 3) % 3, idx % 3
    perm[a * 9 + c * 3 + b, idx] = 1
P_BC = torch.tensor(perm, dtype=torch.complex128)
I3t = torch.eye(3, dtype=torch.complex128)


def herm(p):
    A = p[:81].reshape(9, 9)
    B = p[81:].reshape(9, 9)
    return torch.complex((A + A.T) / 2, (B - B.T) / 2)


def generator(params):
    hab, hac, hbc = herm(params[0]), herm(params[1]), herm(params[2])
    return torch.kron(hab, I3t) + P_BC @ torch.kron(hac, I3t) @ P_BC + torch.kron(I3t, hbc)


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
    T, Wm = schur(U, output="complex")
    return Wm @ np.diag(-np.angle(np.diag(T))) @ Wm.conj().T


def csum9(power, control_first=True):
    U = np.zeros((9, 9))
    for a in range(3):
        for b in range(3):
            out = (a, (b + power * a) % 3) if control_first else ((a + power * b) % 3, b)
            U[out[0] * 3 + out[1], a * 3 + b] = 1
    return U


def circuit_params():
    gens = [(0, np.kron(I3, herm_log(F3))), (2, herm_log(csum9(1))), (0, herm_log(csum9(1))),
            (1, herm_log(csum9(2))), (0, np.kron(herm_log(REFL), I3)), (0, herm_log(csum9(1, False)))]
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


coarse = torch.linspace(0, 1, 17, dtype=torch.float64)[1:]
QUICK = '--quick' in sys.argv            # pipeline test only: 5 search steps, 8 random messages
best = search(circuit_params(), 5 if QUICK else 1500, coarse)
with torch.no_grad():
    fb, eb = run_path(best, torch.linspace(0, 1, NT, dtype=torch.float64))
print(f"T5 search re-run from the circuit: largest fragility {float(fb.max()):.4f} (T5: 0.0137),"
      f" single-part shares at end {float(eb):.1e}  [{time.time() - t0:.0f}s]", flush=True)
pts, psi = [], start_state()
for k, prm in enumerate(best):
    with torch.no_grad():
        H = generator(prm).numpy()
    pts += [(f"segment {k + 1}", t, psi @ expm(-1j * t * H).T) for t in np.linspace(0, 1, NT)]
    psi = psi @ expm(-1j * H).T
paths["least fragile path found"] = pts

# ---- measure ---------------------------------------------------------------------------------------------------
print("\nPer path: fragility, and the Markov gap h (bits; max over the three orientations) for the 12 messages of the\n"
      "unbiased bases and for 64 random messages. 'leaves 0' = first moment where the random-message mean exceeds 1e-6.\n")
summary = {}
for pname, pts in paths.items():
    F, G12, GR, lab = [], [], [], []
    for (seg, t, psiR) in pts:
        f, g12, gr = profile(psiR)
        F.append(f); G12.append(g12); GR.append(gr); lab.append((seg, t))
    F = np.clip(np.array(F), 0, None); G12 = np.array(G12); GR = np.array(GR)              # shapes (T,), (T, 12, 3), (T, 64, 3)
    hmax_r = GR.max(axis=2)                                               # per moment, per message: worst orientation
    mean_r = hmax_r.mean(axis=1)
    k0 = int(np.argmax(mean_r > 1e-6)) if (mean_r > 1e-6).any() else None
    rho = float(spearmanr(F, mean_r).correlation)                       # average ranks: fragility has long runs of 0
    r_p = float(pearsonr(F, mean_r)[0])
    calm = int(((F < 1e-6) & (mean_r > 0.1)).sum())
    end12 = G12[-1].max()
    print(f"{pname}  [{time.time() - t0:.0f}s]")
    print(f"  fragility: largest {F.max():.4f} ({lab[int(F.argmax())][0]}, t = {lab[int(F.argmax())][1]:.2f})")
    print(f"  random messages: mean gap at the end {mean_r[-1]:.4f}; largest mean gap on the way {mean_r.max():.4f}"
          f" ({lab[int(mean_r.argmax())][0]}, t = {lab[int(mean_r.argmax())][1]:.2f}); smallest gap of any random"
          f" message at the end {hmax_r[-1].min():.4f}")
    if k0 is not None:
        print(f"  leaves gap 0 at: {lab[k0][0]}, t = {lab[k0][1]:.2f} (fragility there {F[k0]:.4f})")
    print(f"  the 12 unbiased-basis messages: largest gap anywhere on the path {G12.max():.2e}"
          f" (at {lab[int(G12.max(axis=(1, 2)).argmax())][0]}, t = {lab[int(G12.max(axis=(1, 2)).argmax())][1]:.2f});"
          f" at the end {end12:.1e}")
    print(f"  fragility against the mean gap along the path: Spearman {rho:+.3f}, Pearson {r_p:+.3f};"
          f" moments with fragility below 1e-6 but mean gap above 0.1 bits: {calm} of {len(F)}")
    segs = []
    for s in dict.fromkeys(l[0] for l in lab):
        idx = [i for i, l in enumerate(lab) if l[0] == s]
        segs.append(f"{s}: frag {F[idx].max():.4f}, mean gap {mean_r[idx].max():.4f}")
    if len(segs) > 1:
        print("  by segment (largest values): " + " | ".join(segs))
    summary[pname] = (F, mean_r, G12, GR, lab)
    print()

# ---- the least fragile path ends on the code only up to local changes, which may rotate the message ---------------
psi_end = paths["least fragile path found"][-1][2]
def gap_of(x):
    c = np.array([x[0] + 1j * x[1], x[2] + 1j * x[3], 1.0])
    v = np.sqrt(3) * ((c / np.linalg.norm(c)) @ psi_end)
    return max(gap(v, ORDERS[o]) for o in ORDERS)
rs = np.random.default_rng(5)
found = sorted(minimize(gap_of, rs.normal(size=4), method="Nelder-Mead",
                        options=dict(xatol=1e-10, fatol=1e-12, maxiter=4000)).fun for _ in range(12))
print(f"least fragile path, end state: smallest gap over messages found by 12 local searches {found[0]:.1e}"
      f" (median of the 12 searches {np.median(found):.1e}): "
      + ("a message with gap ~0 exists, as for the code up to local changes on R, A, B, C (which can rotate the message)\n"
         if found[0] < 1e-4 else "no zero-gap message found\n"))

# ---- the inequality where its right side is exact ------------------------------------------------------------------
print("GHZ-forbidding inequality at the circuit's step boundaries (Clifford gates, so the 12 messages give stabilizer\n"
      "states there; h = 0 is checked, then g = number of GHZ blocks from the n = 3 moment, GM = (g/2) log2 3 bits):")
psi = start_state()
bounds = [("start (message in A)", psi)]
for name, U in steps:
    psi = psi @ U.T
    bounds.append((f"after '{name}'", psi))
for name, psiR in bounds:
    gs, hs = [], []
    for v in message_states(psiR, MUB):
        S = single_entropies(v)
        g = np.log(max(Z3(v), 1e-300)) / np.log(3) + 3 * sum(S) / LOG3
        gs.append(g); hs.append(max(gap(v, ORDERS[o]) for o in ORDERS))
    gs = np.array(gs)
    gr = sorted(set(float(x) for x in np.round(gs, 6)))
    viol = int((np.round(gs) >= 1).sum())
    print(f"  {name:32s} largest h over the 12: {max(hs):.1e}; g values {gr}; inequality (0 >= g/2 log2 3)"
          f" fails for {viol} of 12")
print(f"\ntotal {time.time() - t0:.0f}s")
