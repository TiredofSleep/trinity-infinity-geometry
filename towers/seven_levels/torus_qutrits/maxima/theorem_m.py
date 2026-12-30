"""theorem_m.py -- Theorem M of LOCAL_MAXIMA.md: every one-line eigenstate of every maximal torus is a strict local maximum
of sum|W|, and so of mana (2026-12-30).

The proof is on the page.  This script checks the parts that rest on numbers, and compares with the published matrices:
  Part 1. The size condition: every one-line state of one cycle has S > sqrt(q/2), i.e. 2 S^2 > q.
          Computed blocks: p = 3 from ../cycles/block_values.txt (k = 1 .. 10, one line per orbit of characters), p >= 5
          from ../primes/prime_blocks_summary.txt (the smallest S of each block).  Both files are checked to cover every
          block with q < 9500.  From q = 9500 on, at every p: the floor of Theorem D's step 8
          (../primes/ququint_minorant_coefficients.txt).  Its minorant property is re-proved here by Bernstein
          coefficients, and its value at q = 9500 is computed in exact rationals (it rises with q).
  Part 2. No Wigner zeros, the numbers beside the proof: the smallest |Phi_chi(x)| (x != 0) and |K_lambda(n)| (n != 0)
          over every one-line state at every odd prime power q < 2200, by the face pages' formula code.  Each size's
          smallest value is compared with the rounding scale, and the smallest of each face is recomputed to 40 digits.
  Part 3. Erew and Goldstein's matrices W_ij = sum_u sign(W_psi_i(u)) W_psi_j(u) (arXiv:2512.19657, eqs. (4.16a), (4.16c),
          (4.43), and the one-line block of (4.44)): rebuilt from the eigenstates at one qutrit and one ququint.  Each
          state's whole sign-operator spectrum is checked against Lemma 2's bound sqrt(d - S^2).
  Part 4. The chain of the proof, with the booleans of Parts 1 to 3 and of sign_operator_check_out.txt.
  Part 5. Corollary N, the norm state of ../../NORM_STATE.md on three qudits of size p: rho from that page's exact formula
          (Theorem 2 there: Kloosterman sums) at every odd prime p < 2000, against 1/sqrt 2; and at p = 3, 5 and 7 the state
          itself: its Wigner function, its sign operator, and its value against the formula.
Run from this folder:  python -I -B -X utf8 theorem_m.py     (writes theorem_m_out.txt; about a minute; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import mpmath
import numpy as np
import scipy.fft
import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sign_operator_check as so          # puts ../threshold, ../hecke, .., ../cycles and ../primes on the path
sc = so.sc
TQ = so.TQ
import fieldp
import hecke_formula as hf
import ququint_minorant as qfloor
from torus_lib import below_normal, read_minorant, index_gap

QF = 9500                                 # computed blocks below this size, the floor from it on
QZ = 2200                                 # Part 2's sizes
QN = 2000                                 # Part 5's primes
NORM_TABLE = {3: 17 / 9, 5: 4.252724, 7: 7.902228, 11: 14.900798, 13: 18.887726, 17: 30.679376}   # negativities, NORM_STATE.md

# Erew and Goldstein, arXiv:2512.19657 (v2), rows as printed (row i: the signs of state i against the states j)
EG = [
    ("(4.16a) one qutrit, the Hadamard's eigenstates (strange, H+, H-): the turn face", 3, "-", 1e-3, [
        [1.667, 0.333, 0.333], [-0.333, 1.488, -0.821], [-0.333, -0.821, 1.488]]),
    ("(4.43) one ququint, the eigenstates of B': the turn face", 5, "-", 2e-5, [
        [1.98885, -0.694427, -0.694427, -0.2, -0.2],
        [-0.294427, 2.11335, -0.0189273, 0.651682, 0.148318],
        [-0.294427, -0.0189273, 2.11335, 0.148318, 0.651682],
        [1.09443, -0.498895, 0.00446812, 1.86614, -0.266141],
        [1.09443, 0.00446812, -0.498895, -0.266141, 1.86614]]),
    ("(4.44) one ququint, the Hadamard's eigenstates, the one-line block: the stretch face", 5, "+", 2e-5, [
        [1.83107, -0.631073, -0.6], [-0.631073, 1.83107, -0.6], [0.2, 0.2, 1.8]]),
]
EG_T = ("(4.16c) one qutrit, the T states (no torus): the printed row against the spectrum of the sign operator", 1e-3,
        [1.586, -0.688, 0.102])


def part1(say):
    say("PART 1. The size condition 2 S^2 > q for every one-line state of one cycle")
    worst = (np.inf, None)
    c3 = {}
    for line in open(os.path.join(TQ, "cycles", "block_values.txt"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        k, face, s, w, S = line.split()[:5]
        k = int(k); q = 3 ** k
        n_, w_ = c3.get((k, face), (0, 0)); c3[(k, face)] = (n_ + 1, w_ + int(w))
        r = float(S) / math.sqrt(q)
        if r < worst[0]:
            worst = (r, (3, k, face))
    cover3 = True
    for k in range(1, 11):
        for f in "+-":
            q = 3 ** k
            reps, wts = so.blocks.orbits(q - 1 if f == "+" else q + 1, 3)
            cover3 &= c3.get((k, f), (0, 0)) == (len(reps), q - 2 if f == "+" else q)
    seen = {}
    for line in open(os.path.join(TQ, "primes", "prime_blocks_summary.txt"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.split(); p, k, face, q, nst, minS = int(f[0]), int(f[1]), f[2], int(f[3]), int(f[4]), float(f[5])
        assert (p, k, face) not in seen and q == p ** k
        seen[(p, k, face)] = nst == (q - 2 if face == "+" else q)
        r = minS / math.sqrt(q)
        if r < worst[0]:
            worst = (r, (p, k, face))
    need = [(p, k, f) for p in sympy.primerange(5, QF) for k in range(1, 20) if p ** k < QF for f in "+-"]
    cover5 = all(seen.get(t, False) for t in need)
    rmin, where = worst
    ok_data = cover3 and cover5 and 2 * rmin * rmin > 1 + 1e-9
    say(f"  computed: {sum(v[0] for v in c3.values())} qutrit orbits (k = 1 .. 10; every orbit of every block: {cover3}) and "
        f"{len(seen)} blocks (p, k, face) with p >= 5 (every block with q < {QF}, {len(need)} of them, present with all its "
        f"states: {cover5})")
    say(f"  the smallest S/sqrt(q) is {rmin:.6f}, at (p, k, face) = {where};  1/sqrt 2 = {1 / math.sqrt(2):.6f};  "
        f"2 rho^2 = {2 * rmin * rmin:.6f} > 1: {2 * rmin * rmin > 1 + 1e-9}")
    aQ = read_minorant(qfloor.COEF)
    c = qfloor.certify(aQ, QF, qfloor.best_ququint(), sturm=False)
    L = c["L"]
    ok_floor = c["bern_ok"] and c["Q0"] > 0 and c["a0"] > 0 and L > 0 and 2 * L * L > 1
    say(f"  from q = {QF} on, every p: Theorem D's floor (degree {c['degree']}; t - P(t) > 0 on [0, 2] by Bernstein "
        f"coefficients on {c['pieces']} pieces: {c['bern_ok']}) gives rho >= L({QF}) = {float(L):.6f}, and 2 L^2 > 1 in "
        f"exact rationals: {ok_floor}")
    say(f"  (L(q) = (q-1)/q a0 - |a2| (1 + 1/q)/q - C2/sqrt q, with a0 = {float(c['a0']):.6f}, |a2| = {float(c['A2']):.6f} and "
        f"C2 = {float(c['C2']):.6f}; every term rises with q)")
    say()
    return ok_data and ok_floor, rmin, where


def mp_phi(p, s, a, D):
    """|sum_w chi_s(1-w) conj chi_s(w) e^{-2 pi i a w/p}| at k = 1, to 40 digits (the FFT's column a)"""
    N = p - 1
    with mpmath.workdps(40):
        tot = mpmath.mpc(0)
        for w in range(p):
            if D[w] >= 0:
                tot += mpmath.expjpi(2 * mpmath.mpf((s * int(D[w])) % N) / N - 2 * mpmath.mpf((a * w) % p) / p)
        return abs(tot)


def mp_k(p, s, n, kofr):
    """|sum_r lambda_s(r) e^{2 pi i r n/p}| at k = 1, to 40 digits (circle_abs's column n)"""
    N = p + 1
    with mpmath.workdps(40):
        tot = mpmath.mpc(0)
        for r in range(p):
            tot += mpmath.expjpi(2 * mpmath.mpf((s * int(kofr[r])) % N) / N + 2 * mpmath.mpf((r * n) % p) / p)
        return abs(tot)


def part2(say):
    say(f"PART 2. No Wigner zeros, beside the proof: the smallest |Phi_chi(x)|, x != 0, and |K_lambda(n)|, n != 0, over every "
        f"one-line state at every odd prime power q < {QZ}")
    t0 = time.time()
    sizes = [(p, k) for p in sympy.primerange(3, QZ) for k in range(1, 12) if p ** k < QZ]
    low = {"+": (np.inf, None), "-": (np.inf, None)}
    ratio = (np.inf, None)
    for p, k in sizes:
        q = p ** k
        scale = 1e-13 * q                                   # well above the rounding of a length-q transform of unit entries
        F = fieldp.Field(p, k); N = q - 1
        D = index_gap(F); okm = D >= 0
        reps, _ = so.blocks.orbits(N, p)
        R = np.exp(2j * np.pi * np.arange(N) / N)
        B = max(1, min(512, (1 << 22) // q))
        for i in range(0, len(reps), B):
            ss = reps[i:i + B]
            ph = np.zeros((len(ss), q), complex)
            ph[:, okm] = R[(ss[:, None] * D[okm][None, :]) % N]
            G = np.abs(scipy.fft.fftn(ph.reshape((len(ss),) + (p,) * k), axes=tuple(range(1, k + 1)), workers=3).reshape(len(ss), q))
            G = G[:, 1:]                                    # column 0 is x = 0, where |Phi| = 1
            j = np.unravel_index(np.argmin(G), G.shape); m = float(G[j])
            if m / scale < ratio[0]:
                ratio = (m / scale, (p, k, "+"))
            if m < low["+"][0]:
                low["+"] = (m, (p, k, int(ss[j[0]]), int(j[1]) + 1, D))
        FF = hf.FastField(p, k)
        tau, S0, d, kofr = hf.torus(FF)
        reps2, _ = so.blocks.orbits(q + 1, p)
        B2 = max(1, 4_000_000 // q)
        for i in range(0, len(reps2), B2):
            ss = reps2[i:i + B2]
            Ka = hf.circle_abs(FF, kofr, ss)[:, 1:]        # column 0 is n = 0, where |K| = 1
            j = np.unravel_index(np.argmin(Ka), Ka.shape); m = float(Ka[j])
            if m / scale < ratio[0]:
                ratio = (m / scale, (p, k, "-"))
            if m < low["-"][0]:
                low["-"] = (m, (p, k, int(ss[j[0]]), int(j[1]) + 1, kofr))
    ok = ratio[0] > 100
    say(f"  {len(sizes)} sizes;  the smallest |Phi| is {low['+'][0]:.4e} (p, k = {low['+'][1][:2]}); the smallest |K| is "
        f"{low['-'][0]:.4e} (p, k = {low['-'][1][:2]});  the smallest value over the rounding scale 1e-13 q, at any size: "
        f"{ratio[0]:.0f} (at {ratio[1]}), above 100: {ok}   [{time.time() - t0:.0f} s]")
    for face in "+-":
        m, (p, k, s, col, aux) = low[face]
        if k != 1:
            say(f"  ({face}: the smallest value is at k = {k}; the 40-digit recomputation is written for k = 1 only)")
            ok = False
            continue
        v = mp_phi(p, s, col, aux) if face == "+" else mp_k(p, s, col, aux)
        agree = abs(float(v) - m) < 1e-11
        ok &= agree and v > mpmath.mpf(10) ** -20
        name = "Phi" if face == "+" else "K"
        say(f"  recomputed to 40 digits, face {face}: |{name}| at p = {p}, character {s}, column {col}: "
            f"{mpmath.nstr(v, 20)}, the float value {m:.12e}; they agree to 1e-11: {agree}")
    say()
    return ok


def spectrum_check(Q, psis, d):
    """for each state: S, the row against the given states, the spectrum of its sign operator, and Lemma 2's bound"""
    Ws = [so.wigner(Q, v).real for v in psis]
    out = []
    for i, W in enumerate(Ws):
        S = float(np.abs(W).sum())
        row = np.array([float((np.sign(W) * Wj).sum()) for Wj in Ws])
        M = so.sign_operator(Q, np.sign(W)); M = (M + M.conj().T) / 2
        lam = np.sort(np.linalg.eigvalsh(M))[::-1]
        bound = math.sqrt(d - S * S)
        ok = (abs(lam[0] - S) < 1e-9 and float(np.abs(lam[1:]).max()) <= bound + 1e-12
              and float(np.abs(W).min()) * d * d > 1e-6 and float(np.abs(M @ psis[i] - S * psis[i]).max()) < 1e-9)
        out.append((S, row, lam, bound, ok))
    return out


def match_rows(ours, printed):
    used, worst = set(), 0.0
    for row in printed:
        b = np.sort(np.array(row))
        best = min(((float(np.abs(np.sort(r) - b).max()), i) for i, r in enumerate(ours) if i not in used), default=(np.inf, -1))
        used.add(best[1]); worst = max(worst, best[0])
    return worst


def part3(say, rng):
    say("PART 3. Erew and Goldstein's matrices, rebuilt; every state's whole sign-operator spectrum against Lemma 2's bound")
    allok = True
    for name, p, sign, tol, rows in EG:
        sc.set_prime(p); Q = sc.Qudits(1)
        g, _ = sc.cycle_generator(1, sign)
        U = Q.clifford(g)[0]
        Z, groups, _ = sc.joint_eigenspaces([U], rng)
        psis = [Z[:, gg[0]] for gg in groups if len(gg) == 1]
        res = spectrum_check(Q, psis, p)
        worst = match_rows([r[1] for r in res], rows)
        ok = worst <= tol and all(r[4] for r in res) and len(psis) == len(rows)
        allok &= ok
        say(f"  {name}: {len(psis)} one-line states;  each printed row matches one of the rebuilt rows as a list of entries "
            f"(worst {worst:.1e}, printed to {tol:g}): {worst <= tol};  every state is the top eigenvector of its sign operator, "
            f"has no Wigner zero, and every other eigenvalue is at most sqrt(d - S^2) in size: {all(r[4] for r in res)}")
        for S, row, lam, bound, _ in res:
            say(f"      S = {S:.6f}:  row {np.round(row, 6)};  spectrum {np.round(lam, 6)};  sqrt(d - S^2) = {bound:.6f}")
    name, tol, row = EG_T
    sc.set_prime(3); Q = sc.Qudits(1)
    xi = np.exp(2j * np.pi / 9)
    T = np.array([xi, 1, np.conj(xi)]) / math.sqrt(3)
    (S, _, lam, bound, okT), = spectrum_check(Q, [T], 3)
    worst = float(np.abs(np.sort(lam) - np.sort(row)).max())
    okT = okT and worst <= tol
    allok &= okT
    say(f"  {name}: S = {S:.6f};  spectrum {np.round(lam, 6)} against the printed row {row} (worst {worst:.1e}, printed to "
        f"{tol:g});  sqrt(d - S^2) = {bound:.6f};  Lemma 2's bound holds and T is a strict local maximum: {okT}")
    say()
    return allok


def norm_rho(p):
    """S and rho of the norm state on three qudits of size p, from NORM_STATE.md's Theorem 2:
    S = [(p + 1) + (p^2 + p + 1) sum_m |K(m)|] / p^2, K(m) = sum_a e^{2 pi i (a + m/a)/p} (real), rho = S / p^(3/2)"""
    a = np.arange(1, p, dtype=np.int64)
    inv = np.array([pow(int(x), p - 2, p) for x in a], np.int64)
    C = np.cos(2 * np.pi * np.arange(p) / p)
    tot = 0.0
    for m0 in range(1, p, 256):
        m = np.arange(m0, min(p, m0 + 256), dtype=np.int64)
        K = C[(a[None, :] + m[:, None] * inv[None, :]) % p].sum(axis=1)
        tot += float(np.abs(K).sum())
    S = ((p + 1) + (p * p + p + 1) * tot) / (p * p)
    return S, S / p ** 1.5


def norm_state(p):
    """psi = sum_x w^{N(x)} |x> / sqrt(p^3) on three qudits of size p, N the norm of the field with p^3 elements"""
    F = fieldp.Field(p, 3); q = p ** 3
    x = np.arange(q)
    Nidx = np.where(x == 0, 0, F.ex[(np.maximum(F.lg[x], 0) * (1 + p + p * p)) % (q - 1)])
    Nc = F.coords[Nidx]
    assert (Nc[:, 1:] == 0).all(), "the norm must lie in F_p"
    return np.exp(2j * np.pi * Nc[:, 0] / p) / math.sqrt(q)


def part5(say):
    say(f"PART 5. Corollary N: the norm state on three qudits of size p, at every odd prime p < {QN}")
    t0 = time.time()
    rows = [(p,) + norm_rho(p) for p in sympy.primerange(3, QN)]
    rmin = rows[int(np.argmin([r[2] for r in rows]))]
    table_ok = all(abs((S - 1) / 2 - NORM_TABLE[p]) < 1e-6 for p, S, r in rows if p in NORM_TABLE)
    ok = table_ok and rmin[2] > 1 / math.sqrt(2)
    say(f"  {len(rows)} primes;  the formula's negativity (S - 1)/2 matches NORM_STATE.md's table at 3, 5, 7, 11, 13 and 17: "
        f"{table_ok};  the smallest rho is {rmin[2]:.6f}, at p = {rmin[0]};  at the largest prime, {rows[-1][0]}, rho = "
        f"{rows[-1][2]:.6f} (the limit 8/(3 pi) = {8 / (3 * math.pi):.6f});  every rho > 1/sqrt 2: {rmin[2] > 1 / math.sqrt(2)}"
        f"   [{time.time() - t0:.0f} s]")
    for p in (3, 5, 7):
        sc.set_prime(p); Q = sc.Qudits(3); d = Q.d
        psi = norm_state(p)
        W = so.wigner(Q, psi).real; S = float(np.abs(W).sum())
        M = so.sign_operator(Q, np.sign(W)); M = (M + M.conj().T) / 2
        lam, V = np.linalg.eigh(M)
        Sf = dict((r[0], r[1]) for r in rows)[p]
        okp = (abs(S - Sf) < 1e-9 and float(np.abs(W).min()) * d * d > 1e-6 and float(np.abs(M @ psi - S * psi).max()) < 1e-9
               and abs(lam[-1] - S) < 1e-9 and lam[-2] < S - 1e-6 and max(abs(lam[0]), lam[-2]) <= math.sqrt(d - S * S) + 1e-12)
        ok &= okp
        say(f"  p = {p}, d = {d}: S = {S:.9f} (the formula: {Sf:.9f});  smallest |W| d^2 {np.abs(W).min() * d * d:.4f};  "
            f"|M psi - S psi| {np.abs(M @ psi - S * psi).max():.1e};  top eigenvalue {lam[-1]:.6f}, next {lam[-2]:.6f}, smallest "
            f"{lam[0]:.6f};  sqrt(d - S^2) = {math.sqrt(d - S * S):.6f};  all as the corollary says: {okp}")
    say()
    return ok


def main():
    below_normal()
    out = open(os.path.join(HERE, "theorem_m_out.txt"), "w", encoding="utf-8", newline="\n")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    t0 = time.time()
    rng = np.random.default_rng(20261230)
    ok1, rmin, where = part1(say)
    ok2 = part2(say)
    ok3 = part3(say, rng)
    ok5 = part5(say)
    txt = open(os.path.join(HERE, "sign_operator_check_out.txt"), encoding="utf-8").read()
    ok4 = "all checks passed: True" in txt
    say("PART 4. The chain")
    say("  Lemma 1 (a Wigner zero rules out a local maximum; with no zeros, the simple top eigenvector of the sign operator is a")
    say("  strict local maximum): proved on the page.")
    say(f"  Lemma 2 (every other eigenvalue of the sign operator is at most sqrt(d - S^2) in size): proved on the page; seen on")
    say(f"  every one-line state of sign_operator_check_out.txt ({ok4}) and on every state of Part 3 ({ok3}).")
    say(f"  Lemma 3 (no one-line torus state has a Wigner zero): proved on the page, by a congruence; Part 2's numbers: {ok2}.")
    say(f"  The size condition (every one-line state of one cycle has S > sqrt(q/2)): Part 1: {ok1} (smallest rho {rmin:.6f}, "
        f"at {where}).")
    say("  So every one-line state of one cycle is the top eigenvector of its sign operator, and every other eigenvalue is")
    say("  smaller in size.  A one-line state of a maximal torus is a product over the torus's cycles (at one prime or several),")
    say("  and its sign operator is the product of theirs, so it is again the top eigenvector, with every other eigenvalue")
    say("  smaller in size (Lemma 4).  It has no Wigner zero.  So it is a strict local maximum of sum|W|, and of mana.")
    say(f"  Corollary N (the norm state, every odd prime p < {QN}): Part 5: {ok5}.")
    allok = ok1 and ok2 and ok3 and ok4 and ok5
    say()
    say(f"all steps hold: {allok}   [{time.time() - t0:.0f} s]")
    assert allok


if __name__ == "__main__":
    main()
