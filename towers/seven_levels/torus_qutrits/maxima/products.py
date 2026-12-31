"""products.py -- products of torus blocks: the state-by-state reading of Erew and Goldstein's abstract on product
subspaces, with the facts its results page (PRODUCTS.md) uses (2026-12-30).

Their abstract words the conjecture for stabilized subspaces whose Wigner functions never vanish.  Read state by state:
every state of the subspace with no Wigner zeros is a local maximum of mana against changes orthogonal to the subspace.
two_line.py tested that on one block's two-line eigenspace E.  This script tests it on products of blocks: E (x) E and
its relatives (the stabilized subspaces of the blocks' tori), and their symmetric parts (a swap-type map added).

Notation (as in two_line.py).  One block of k qudits of size p, q = p^k.  On the stretch face E = span{|0>, |+>}, and a
state of E is phi = alpha|0> + beta|+>, theta = arg(alpha conj beta).  Its sign pattern is fixed on each part of E: the
pattern m of theta and the signs s_a, s_b of W on the axes x = 0 and m = 0.  So on a part the sign operator M_phi is one
fixed operator.  Its numbers mu on the one-line states are two_line.py's (Lemma B).  On E it is the 2 x 2 block of Lemma E.

Lemma E (the block on E).  In the basis |0>, |+>, whose overlap is g = 1/sqrt q, M_phi has the entries
    <0|M|0> = (1 + (q - 1) s_a)/q,   <+|M|+> = (1 + (q - 1) s_b)/q,
    <0|M|+> = q^-1.5 [1 + (q - 1)(s_a + s_b - sigma(0)) + (q - 1)(q/p) conj C],   C = sum_j sigma(j) e^(2 pi i j/p).
Its eigenvalues lambda_1 >= lambda_2 solve det(H - lambda G) = 0, G the Gram matrix.

The product test.  For a product state the sign operator is the tensor product of the factors' operators (Lemma 4 of
LOCAL_MAXIMA.md), and each factor's operator maps every eigenspace of its block's torus to itself.  If the subspace is
V_1 (x) V_2 (x) ..., each V_i the factor's own eigenspace (E or a line), the eigenvalues on its complement are the
products x_1 x_2 ..., each x_i an eigenvalue of M_i on an eigenspace of block i, not all of them on V_i.  The state passes
iff every such product is below S_1 S_2 ....  On a choice of parts the x_i are fixed and each S_i ranges down to its
part's infimum.  So the choice holds a failing state iff the largest product exceeds the product of the infima.  Two
factors in E of equal blocks that are equal, or related by a one-block Clifford map C, make the state symmetric under
(C^-1 x C) SWAP; its antisymmetric direction joins the complement, with eigenvalue lambda_1 lambda_2 times the rest.

Part A. Lemma Z (no zero-free planes): sum_u W_a(u) W_b(u) = |<a|b>|^2/D, and a state of span{a, b} with a zero, built.
Part B. Lemma E against the brute force, on E and on the whole spectrum (with Lemma B's multiset).  The Fourier element
        maps E to itself, with eigenvectors |0> -+ |+>.  The states of E critical for S on E (the only ones that can have
        a larger stabilizer), each tested inside E; at q = 3, the states of E with a larger stabilizer, found from the
        whole one-qutrit Clifford group.
Part C. The exact product analysis: every factorization into torus blocks with at least one factor in E, on at most
        4 qutrits and on at most 2 qudits for p = 5, 7, 11, each factor a state of E (on its part), a critical state of E
        or a one-line state; and two Clifford-equivalent factors in E.
Part D. Straight from the Wigner function of the whole state, built from Clifford matrices: the failures climb at every
        step size; three qutrits phi (x) phi (x) phi and phi (x) C phi (x) phi', with the exact value 11(2 sqrt 3 - 1)/27
        and an independent check from textbook phase-point operators; random product states against Part C; entangled
        states of the spaces and of their symmetric parts on at most 3 qutrits.
Part E. The Fourier-minus state phi_F of E: a strict local maximum of mana at every q >= 9, every other eigenvalue
        smaller in size than S_F (computed for p < 2000, a bound beyond).  The best states from 3 to 27.  Products of
        these and one-line states, from the brute force.
Part F. Two single qudits at every prime p >= 5: computed below 2000, a bound from 191 on.
Run from this folder:  python -I -B -X utf8 products.py     (writes products_out.txt; below-normal priority; about 80 s)"""
import itertools, math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.linalg
import scipy.optimize
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, os.path.join(TQ, "cycles"), os.path.join(TQ, "primes"), HERE):
    sys.path.insert(0, _d)
import structure_check_p as sc
import sign_operator_check as so
import fieldp
import two_line as tl
from torus_lib import below_normal

TOL = 1e-9
PE = 2000
BSIZES = ((3, 1), (3, 2), (3, 3), (5, 1), (5, 2), (7, 1), (7, 2), (11, 1), (13, 1))
CSIZES = ((3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (5, 1), (5, 2), (5, 3), (7, 1), (7, 2), (7, 3), (11, 1), (11, 2), (11, 3))
PRODS = ((3, 4), (5, 2), (7, 2), (11, 2))
FSPOT = ((3, 2), (3, 3), (3, 4), (5, 2), (5, 3), (7, 2), (11, 1), (11, 2), (13, 1), (13, 2), (17, 1), (19, 1), (23, 1))
STEPS = (1e-4, 1e-3, 1e-2, 0.1, 0.3, 1.0, 3.0)


# ------------------------------------------------------------------------------------------------- small helpers
def herm(M):
    return (M + M.conj().T) / 2


def wig(Q, psi):
    W = so.wigner(Q, psi)
    return W.real, float(np.abs(W.imag).max())


def sign_op(Q, Wr):
    return herm(so.sign_operator(Q, np.sign(Wr)))


def basis_vectors(p, k):
    d = p ** k
    e0 = np.zeros(d, complex); e0[0] = 1
    return e0, np.ones(d, complex) / math.sqrt(d)


def kron_all(vs):
    out = np.array([1.0 + 0j])
    for v in vs:
        out = np.kron(out, v)
    return out


# ------------------------------------------------------------------------------------------------- Lemma E and the parts
def block_E(T, k, m, sa, sb):
    """Lemma E: the sign operator on E for the part (m, s_a, s_b).  Eigenvalues ascending (lambda_2, lambda_1) and
    eigenvectors as coefficients on |0>, |+>."""
    p = T["p"]; q = p ** k
    s0 = float(T["s0"][m])
    h = (1 + (q - 1) * (sa + sb - s0) + (q - 1) * (q / p) * np.conj(T["C"][m])) / q ** 1.5
    H = np.array([[(1 + (q - 1) * sa) / q, h], [np.conj(h), (1 + (q - 1) * sb) / q]], complex)
    g = 1 / math.sqrt(q)
    G = np.array([[1.0, g], [g, 1.0]], complex)
    lam, vec = scipy.linalg.eigh(H, G)
    return lam, vec


def mu_ext(T, k, m, K):
    """the smallest and largest mu (Lemma B) on the one-line states, for pattern m and K"""
    p = T["p"]; q = p ** k
    vals = T["v"][m] + ((-1.0) ** np.arange(p - 1)) * K / q
    if k == 1:
        vals = vals[1:]                       # at k = 1 the trivial character is E itself
    return float(vals.min()), float(vals.max())


def S_end(T, k, th, K):
    """S at the end r = 2|cos theta|/sqrt q of the K = -2 or K = +2 part, at angle theta"""
    p = T["p"]; q = p ** k
    c = abs(math.cos(th))
    tot = float(np.abs(np.cos(th + 2 * np.pi * np.arange(p) / p)).sum())
    if K == -2:
        return 1 + 4 * (q - 1) * c * ((q / p) * tot - 2 * c) / q ** 2
    return (2 - q) / q + 4 * c * (q - 1) * tot / (p * q)


def S_inf(T, k, m, K, ngrid=4001):
    """the infimum of S on the K = -2 or K = +2 part of pattern m (None if the part is empty).  For each theta the
    smallest S is at the part's end r = 2|cos theta|/sqrt q; S is continuous, so the infimum over the open part is the
    minimum over its closure."""
    p = T["p"]; q = p ** k
    lo, hi = float(T["lo"][m]), float(T["hi"][m])
    th = np.linspace(lo, hi, ngrid)
    c2 = np.cos(th) ** 2
    inner = (4 * c2[1:-1] < q) if K == -2 else (4 * c2[1:-1] > q)
    if not inner.any():
        return None
    closed = (4 * c2 <= q * (1 + 1e-12)) if K == -2 else (4 * c2 >= q * (1 - 1e-12))
    cand = list(th[closed])
    if q < 4:                                              # the ends 4 cos^2 theta = q, exactly
        a0 = math.acos(-math.sqrt(q) / 2)
        for b in (a0, 2 * math.pi - a0, a0 + 2 * math.pi, 4 * math.pi - a0):
            if lo <= b <= hi:
                cand.append(b)
    cand = np.array(sorted(cand))
    vals = np.array([S_end(T, k, float(t), K) for t in cand])
    i = int(vals.argmin()); best = float(vals[i])
    if 0 < i < len(cand) - 1:
        res = scipy.optimize.minimize_scalar(lambda t: S_end(T, k, t, K), bounds=(cand[i - 1], cand[i + 1]),
                                             method="bounded", options=dict(xatol=1e-14))
        cc = 4 * math.cos(float(res.x)) ** 2
        if (cc <= q * (1 + 1e-12)) if K == -2 else (cc >= q * (1 - 1e-12)):
            best = min(best, float(res.fun))
    return best


def parts_of(T, k):
    """the nonempty parts of E, each with its infimum of S, Lemma E's two eigenvalues and the range of mu"""
    p = T["p"]
    out = []
    for m in range(2 * p):
        if T["s0"][m] > 0:
            out.append(dict(m=m, sa=1, sb=1, K=0, inf=1.0, touch="|0> and |+>"))
            continue
        out.append(dict(m=m, sa=1, sb=-1, K=0, inf=1.0, touch="|0>"))
        out.append(dict(m=m, sa=-1, sb=1, K=0, inf=1.0, touch="|+>"))
        for K, s in ((-2, 1), (2, -1)):
            Si = S_inf(T, k, m, K)
            if Si is not None:
                out.append(dict(m=m, sa=s, sb=s, K=K, inf=Si, touch="a stabilizer state" if Si < 1 + 1e-9 else "-"))
    for d in out:
        lam, _ = block_E(T, k, d["m"], d["sa"], d["sb"])
        d.update(kind="E", q=p ** k, own=(float(lam[0]), float(lam[1])), oth=mu_ext(T, k, d["m"], d["K"]))
    return out


def critical_points(T, k):
    """the states of E that are critical for S on E: on each part, the eigenvectors of Lemma E's block that lie inside it.
    Only these can have a larger stabilizer (criticality by symmetry, Erew and Goldstein's Theorem 1)."""
    p = T["p"]; q = p ** k
    out = []
    for d in parts_of(T, k):
        lam, vec = block_E(T, k, d["m"], d["sa"], d["sb"])
        for i in (0, 1):
            al, be = complex(vec[0, i]), complex(vec[1, i])
            if abs(al) < 1e-12 or abs(be) < 1e-12:
                continue
            r, th, a, b = tl.coeffs(al, be, q)
            if int(tl.pattern(T, th)) != d["m"] or np.sign(a) != d["sa"] or np.sign(b) != d["sb"]:
                continue
            nrm = math.sqrt(abs(al) ** 2 + abs(be) ** 2 + 2 * (np.conj(al) * be).real / math.sqrt(q))
            al, be = al / nrm, be / nrm
            S = float(tl.S_formula(T, al, be, k))
            mn, mx = mu_ext(T, k, d["m"], d["K"])
            other = float(lam[1 - i])
            out.append(dict(d, kind="F", which="top" if i == 1 else "lower", S=S, lam=float(lam[i]), other=other,
                            mumax=mx, mumin=mn, al=al, be=be, th=float(th), t=abs(be) / abs(al),
                            own=(S, S), oth=(min(other, mn), max(other, mx)), inf=S))
    return out


# ------------------------------------------------------------------------------------------------- the one-line states
def torus_block(p, k, face, rng):
    sc.set_prime(p)
    Q = sc.Qudits(k)
    g, _ = sc.cycle_generator(k, face)
    U, err = Q.clifford(g)
    Z, groups, resid = sc.joint_eigenspaces([U], rng)
    return Q, g, U, Z, groups, max(err, resid)


def line_variants(p, k, face, rng):
    """the one-line torus states of the block, with their sign operators' eigenvalues on every eigenspace of the torus"""
    Q, g, U, Z, groups, err = torus_block(p, k, face, rng)
    rows = []
    chk = dict(err=err, leak=0.0, own=0.0, spec=0.0, zmin=np.inf)
    for gi, gr in enumerate(groups):
        if len(gr) != 1:
            continue
        psi = Z[:, gr[0]]
        Wr, im = wig(Q, psi)
        S = float(np.abs(Wr).sum())
        M = sign_op(Q, Wr)
        oth = []
        for gj, gr2 in enumerate(groups):
            V = Z[:, gr2]
            ev = np.linalg.eigvalsh(herm(V.conj().T @ M @ V))
            chk["leak"] = max(chk["leak"], float(np.abs(M @ V - V @ (V.conj().T @ (M @ V))).max()))
            if gj == gi:
                chk["own"] = max(chk["own"], abs(float(ev[0]) - S))
            else:
                oth.extend(ev.tolist())
        full = np.linalg.eigvalsh(M)
        chk["spec"] = max(chk["spec"], float(np.abs(np.sort(full) - np.sort(np.array([S] + oth))).max()))
        chk["zmin"] = min(chk["zmin"], float(np.abs(Wr).min()) * Q.d ** 2 / S)
        oth = np.array(oth)
        rows.append(dict(kind="L", q=p ** k, face=face, S=S, own=(S, S), oth=(float(oth.min()), float(oth.max())),
                         inf=S, vec=psi))
    uniq = {}
    for d in rows:
        tag = (round(d["S"], 9), round(d["oth"][0], 9), round(d["oth"][1], 9))
        if tag not in uniq:
            uniq[tag] = dict(d, count=0)
        uniq[tag]["count"] += 1
    return list(uniq.values()), chk


# ------------------------------------------------------------------------------------------------- the product test
def best_ratio(factors):
    """the largest (eigenvalue on the complement)/(product of infima) over every choice of variants.  Returns it, the
    choice, and the whole array of ratios."""
    r = len(factors)
    A = [np.array([[v["own"][0], v["own"][1], v["oth"][0], v["oth"][1], v["inf"]] for v in F], float) for F in factors]

    def outer(cols):
        val = A[0][:, cols[0]]
        for i in range(1, r):
            val = np.multiply.outer(val, A[i][:, cols[i]])
        return val

    den = outer([4] * r)
    best = np.full(den.shape, -np.inf)
    for J in range(1, 2 ** r):
        for ch in itertools.product((0, 1), repeat=r):
            best = np.maximum(best, outer([(2 if (J >> i) & 1 else 0) + ch[i] for i in range(r)]))
    R = best / den
    idx = np.unravel_index(int(np.argmax(R)), R.shape)
    return float(R[idx]), tuple(int(i) for i in idx), R


def explain(combo):
    """the largest eigenvalue on the complement for one choice of variants: its value, which factors leave their own
    eigenspace, and the eigenvalues used"""
    r = len(combo)
    best = (-np.inf, None, None)
    for J in range(1, 2 ** r):
        for ch in itertools.product((0, 1), repeat=r):
            xs = [(combo[i]["oth"] if (J >> i) & 1 else combo[i]["own"])[ch[i]] for i in range(r)]
            v = math.prod(xs)
            if v > best[0]:
                best = (v, J, xs)
    return best


def factorizations(n):
    """multisets of blocks (k, face, role) with sum k = n: role E (a generic state of E, stretch face only), F (a
    critical state of E) or L (a one-line state), at least one E or F"""
    seen, out = set(), []
    for part in sc.partitions(n):
        for faces in itertools.product("+-", repeat=len(part)):
            for roles in itertools.product("EFL", repeat=len(part)):
                if not ({"E", "F"} & set(roles)):
                    continue
                if any(rl in "EF" and f == "-" for rl, f in zip(roles, faces)):
                    continue
                fz = tuple(sorted(zip(part, faces, roles)))
                if fz not in seen:
                    seen.add(fz)
                    out.append(fz)
    return out


def label(p, fz):
    return " x ".join((f"{rl}({p ** k})" if rl != "L" else f"L{f}({p ** k})") for k, f, rl in fz)


def describe(v):
    if v["kind"] == "E":
        return (f"E part: pattern {v['m']}, axis signs ({v['sa']:+d}, {v['sb']:+d}), K = {v['K']:+d}, inf S {v['inf']:.6f} "
                f"(S -> 1 near {v['touch']}); lambda_2, lambda_1 = {v['own'][0]:.6f}, {v['own'][1]:.6f}; "
                f"mu in [{v['oth'][0]:.6f}, {v['oth'][1]:.6f}]")
    if v["kind"] == "F":
        return f"critical state of E ({v['which']}): S = {v['S']:.6f}, other eigenvalue on E {v['other']:.6f}, mu up to {v['mumax']:.6f}"
    return f"one-line state ({v['face']} face, {v['count']} alike): S = {v['S']:.6f}, other eigenvalues in [{v['oth'][0]:.6f}, {v['oth'][1]:.6f}]"


# ------------------------------------------------------------------------------------------------- the brute force
def product_space(p, blocks, rng):
    """blocks: (k, face) in order.  The whole space, the blocks' torus generators and their joint eigenspaces."""
    sc.set_prime(p)
    n = sum(k for k, _ in blocks)
    Q = sc.Qudits(n)
    Us, err, start = [], 0.0, 0
    for k, face in blocks:
        g, _ = sc.cycle_generator(k, face)
        U, e = Q.clifford(sc.embed(g, start, k, n))
        Us.append(U); err = max(err, e); start += k
    Z, groups, resid = sc.joint_eigenspaces(Us, rng)
    return Q, Z, groups, max(err, resid)


def complement_test(Q, Phi, V):
    """S, the top eigenvalue of M on the complement of V, and its eigenvector"""
    Wr, im = wig(Q, Phi)
    S = float(np.abs(Wr).sum())
    M = sign_op(Q, Wr)
    Pv = V @ V.conj().T
    Nc = scipy.linalg.null_space(V.conj().T)
    ev, evec = np.linalg.eigh(herm(Nc.conj().T @ M @ Nc))
    return dict(S=S, top=float(ev[-1]), delta=Nc @ evec[:, -1], inV=float(np.linalg.norm(Pv @ Phi)),
                leak=float(np.abs(M @ V - Pv @ (M @ V)).max()), imag=im, zrel=float(np.abs(Wr).min()) * Q.d ** 2 / S)


def climb(Q, Phi, S, delta, top):
    worst, slack = np.inf, np.inf
    for eps in STEPS:
        phi = (Phi + eps * delta) / math.sqrt(1 + eps * eps)
        Sp = float(np.abs(wig(Q, phi)[0]).sum())
        worst = min(worst, Sp - S)
        slack = min(slack, Sp - (S + eps * eps * top) / (1 + eps * eps))
    return worst, slack


def state_in_part(T, k, d, eps=1e-3, f=0.05):
    """(alpha, beta) of a state strictly inside part d with S near the part's infimum, and whether it is inside.
    A K = 0 part: theta at the pattern's middle, |beta/alpha| small (next to |0>) or large (next to |+>).  A K = -2 or
    K = +2 part: theta where S at the part's end is smallest, kept 2% of the pattern's width from its ends, and
    |beta/alpha| a fraction f of the way (in log) from the part's end t1 = 2|cos theta|/sqrt q toward its other end 1/t1."""
    p = T["p"]; q = p ** k; m = d["m"]
    lo, hi = float(T["lo"][m]), float(T["hi"][m]); w = hi - lo

    def ends(th):
        t1 = 2 * abs(math.cos(th)) / math.sqrt(q)
        return t1, (1 / t1 if t1 > 0 else np.inf)

    if d["K"] == 0:
        th = float(T["mid"][m]); t1, t2 = ends(th)
        t = max(t1, t2, 1.0) / eps if d["touch"] == "|+>" else eps * min(t1, t2, 1.0)
    else:
        ths = np.linspace(lo + 0.02 * w, hi - 0.02 * w, 2001)
        c2 = np.cos(ths) ** 2
        ths = ths[(4 * c2 < q) if d["K"] == -2 else (4 * c2 > q)]
        th = float(ths[int(np.argmin([S_end(T, k, float(x), d["K"]) for x in ths]))])
        t1, t2 = ends(th)
        a0, b0 = (t1, t2) if d["K"] == -2 else (t2, t1)
        t = a0 * (b0 / a0) ** f
    al, be = 1.0 + 0j, t * np.exp(-1j * th)
    r, th2, a, b = tl.coeffs(al, be, q)
    inside = int(tl.pattern(T, th2)) == m and np.sign(a) == d["sa"] and np.sign(b) == d["sb"]
    return al, be, bool(inside)


def E_state(p, k, al, be):
    e0, pl = basis_vectors(p, k)
    v = al * e0 + be * pl
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------------------------------------- Part A
def partA(say, rng):
    say("Part A. Lemma Z.  For unit vectors a, b, sum_u W_a(u) W_b(u) = |<a|b>|^2/D.  If a and b are orthogonal, then "
        "W_a W_b <= 0 at some point u, so the form |x|^2 W_a + |y|^2 W_b + 2 Re(conj(x) y X) of W at u is not definite, "
        "and some state x a + y b vanishes at u.  Random pairs; the zero built from the form's two eigenvectors.")
    ok = True
    for p, n in ((3, 1), (3, 2), (3, 3), (5, 1), (5, 2), (7, 1), (7, 2), (11, 1), (13, 1)):
        sc.set_prime(p); Q = sc.Qudits(n); D = Q.d
        wid = wz = 0.0; dmax = -np.inf
        for _ in range(20):
            a = rng.normal(size=D) + 1j * rng.normal(size=D); a /= np.linalg.norm(a)
            b = rng.normal(size=D) + 1j * rng.normal(size=D); b /= np.linalg.norm(b)
            Wa, _ = wig(Q, a); Wb, _ = wig(Q, b)
            wid = max(wid, abs(float((Wa * Wb).sum()) - abs(np.vdot(a, b)) ** 2 / D) * D)
            b = b - np.vdot(a, b) * a; b /= np.linalg.norm(b)
            Wb, _ = wig(Q, b)
            Wp, _ = wig(Q, a + b); Wi, _ = wig(Q, a + 1j * b)
            X = (Wp - Wa - Wb) / 2 - 1j * (Wi - Wa - Wb) / 2
            det = Wa * Wb - np.abs(X) ** 2
            u = np.unravel_index(int(np.argmin(det)), det.shape)
            dmax = max(dmax, float(det[u]) * D * D)
            nu, vv = np.linalg.eigh(np.array([[Wa[u], X[u]], [np.conj(X[u]), Wb[u]]]))
            tt = math.atan(math.sqrt(max(-nu[0], 0.0) / nu[1])) if nu[1] > 0 else math.pi / 2
            c = math.cos(tt) * vv[:, 0] + math.sin(tt) * vv[:, 1]
            psi = c[0] * a + c[1] * b; psi /= np.linalg.norm(psi)
            wz = max(wz, abs(float(wig(Q, psi)[0][u])) * D)
        good = wid < 1e-10 and dmax <= 1e-12 and wz < 1e-10
        ok &= good
        say(f"  D = {D:4d} (p = {p}, {n} qudits): identity misfit (times D) {wid:.1e}; largest min_u (W_a W_b - |X|^2) "
            f"(times D^2) {dmax:.3f} <= 0; the built state's |W| at u (times D) {wz:.1e}  {'ok' if good else 'FAIL'}")
    return ok


# ------------------------------------------------------------------------------------------------- Part B
def partB(say, rng, tables):
    say("")
    say("Part B. Lemma E against the brute force: the eigenvalues of the brute-force M (Clifford matrices) compressed to E, "
        "against Lemma E's, and its whole spectrum against Lemma E's two with Lemma B's multiset, for 40 random states of "
        "E and 20 near |0> or |+> per size.  The Fourier element "
        "[[0, -1], [1, 0]] maps E to itself; its eigenvectors there are |0> - |+> and |0> + |+>.")
    ok = True
    for p, k in BSIZES:
        T = tables[p]; q = p ** k
        Q, E, L, e0, pl, err, inE = tl.block(p, k, rng)
        probes = [tl.ab_of(np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2 * np.pi), q) for _ in range(40)]
        for th in rng.uniform(0, 2 * np.pi, 10):
            probes += [(1.0, 1e-3 * np.exp(-1j * th)), (1.0, 1e3 * np.exp(-1j * th))]
        worst, nst, zmin, wfull, wext = 0.0, 0, np.inf, 0.0, 0.0
        for al, be in probes:
            psi, ab = tl.from_ab(e0, pl, complex(al), complex(be))
            Wr, im = wig(Q, psi)
            S = float(np.abs(Wr).sum())
            z = float(np.abs(Wr).min()) * Q.d ** 2 / S
            if z < 1e-12:
                continue
            zmin = min(zmin, z)
            M = sign_op(Q, Wr)
            ev = np.linalg.eigvalsh(herm(E.conj().T @ M @ E))
            r, th_, a, b = tl.coeffs(ab[0], ab[1], q)
            m_, sa_, sb_ = int(tl.pattern(T, th_)), int(np.sign(a)), int(np.sign(b))
            lam, _ = block_E(T, k, m_, sa_, sb_)
            worst = max(worst, float(np.abs(np.sort(ev) - np.sort(lam)).max()))
            mm = tl.mu_multiset(T, ab[0], ab[1], k)
            pred = np.sort(np.concatenate([lam, mm]))
            wfull = max(wfull, float(np.abs(np.linalg.eigvalsh(M) - pred).max()))
            mn, mx = mu_ext(T, k, m_, int(np.rint(1 - sa_ - sb_ + T["s0"][m_])))
            wext = max(wext, abs(mn - float(mm.min())), abs(mx - float(mm.max())))
            nst += 1
        Kf = sc.SmallField(k); one = Kf.one
        Uw, errw = Q.clifford(sc.block_matrix(Kf, ((0, Kf.neg(one)), (one, 0))))
        Fw = E.conj().T @ Uw @ E
        fres = float(np.abs(Uw @ E - E @ Fw).max())
        eres = 0.0
        for sgn in (-1, 1):
            x = E.conj().T @ (e0 + sgn * pl); x /= np.linalg.norm(x)
            y = Fw @ x
            eres = max(eres, float(np.linalg.norm(y - np.vdot(x, y) * x)))
        good = (worst < 1e-9 and wfull < 1e-9 and wext < 1e-12 and err < 1e-9 and inE < 1e-9 and fres < 1e-9
                and eres < 1e-9 and errw < 1e-9)
        ok &= good
        say(f"  q = {q:4d} (p = {p}, k = {k}): {nst} states; on E misfit {worst:.1e}, whole spectrum (Lemma E with Lemma B's "
            f"multiset) {wfull:.1e}, smallest and largest mu {wext:.1e}; smallest |W|/mean {zmin:.1e}; Fourier maps "
            f"E to E {fres:.1e}, |0> -+ |+> its eigenvectors {eres:.1e}  {'ok' if good else 'FAIL'}")

    say("")
    say("  The states of E critical for S on E (eigenvectors of Lemma E's block inside their part).  A state with a "
        "larger stabilizer has a smaller stabilized subspace, so it must also be a local maximum inside E: a 'top' state "
        "(own eigenvalue lambda_1) passes there, a 'lower' one (own eigenvalue lambda_2) does not.  Against the one-line "
        "states each needs max mu < S.")
    crit = {}
    for p, k in CSIZES:
        T = tables[p]; q = p ** k
        cps = critical_points(T, k)
        crit[(p, k)] = cps
        top = [c for c in cps if c["which"] == "top"]; low = [c for c in cps if c["which"] == "lower"]
        bad = [c for c in cps if not (abs(c["S"] - c["lam"]) < 1e-9 * max(1.0, c["S"]))]
        ok &= not bad
        lowtxt = "; ".join(f"S {c['S']:.6f} at theta {c['th'] / math.pi:.4f} pi, |beta/alpha| {c['t']:.4f}" for c in low[:6])
        mut = max((c["mumax"] - c["S"] for c in cps), default=-np.inf)
        say(f"  q = {q:4d}: {len(top)} top, {len(low)} lower; S = own eigenvalue {not bad}; largest mu - S {mut:+.6f}"
            + (f"; lower: {lowtxt}" if low else ""))
        for c in top:
            if c["other"] >= c["S"] - TOL:
                ok = False
    # q = 3: the states of E with a larger stabilizer, from the whole one-qutrit Clifford group
    say("")
    say("  q = 3: every element D(u) U_g of the one-qutrit Clifford group (g in SL(2, 3), u in F_3^2, 216 elements), and "
        "the states of E it fixes up to phase, other than through a scalar on all of E.")
    p, k = 3, 1
    T = tables[3]
    Q, E, L, e0, pl, err, inE = tl.block(p, k, rng)
    P = E @ E.conj().T
    special = []
    for a_, b_, c_, d_ in itertools.product(range(3), repeat=4):
        if (a_ * d_ - b_ * c_) % 3 != 1:
            continue
        Ug, _ = Q.clifford(np.array([[a_, b_], [c_, d_]], np.int64))
        for u in itertools.product(range(3), repeat=2):
            Y = Q.weyl(np.array(u)) @ Ug
            A = (np.eye(3) - P) @ Y @ E
            sv, vh = np.linalg.svd(A)[1:]
            null = [vh[i].conj() for i in range(2) if (sv[i] if i < len(sv) else 0.0) < 1e-9]
            if len(null) == 2:
                B = E.conj().T @ Y @ E
                if np.abs(B - B[0, 0] * np.eye(2)).max() < 1e-9:
                    continue
                w_, vv = np.linalg.eig(B)
                cands = [vv[:, 0], vv[:, 1]]
            elif len(null) == 1:
                cands = [null[0]]
            else:
                continue
            for cvec in cands:
                psi = E @ cvec; psi /= np.linalg.norm(psi)
                if np.linalg.norm(Y @ psi - np.vdot(psi, Y @ psi) * psi) > 1e-9:
                    continue
                if not any(abs(np.vdot(s, psi)) > 1 - 1e-9 for s in special):
                    special.append(psi)
    rows = []
    for psi in special:
        Wr, im = wig(Q, psi)
        S = float(np.abs(Wr).sum())
        z = float(np.abs(Wr).min()) * 9 / S
        M = sign_op(Q, Wr)
        ev = np.linalg.eigvalsh(herm(E.conj().T @ M @ E))
        mu = float(np.vdot(L[:, 0], M @ L[:, 0]).real)
        resid = float(np.linalg.norm(M @ psi - S * psi))            # critical: an eigenvector of M with eigenvalue S
        other = float(ev.sum() - S)
        rows.append((S, z, resid, other, mu))
    nz = [r for r in rows if r[1] > 1e-9]
    good = all(r[3] < r[0] - TOL and r[4] < r[0] - TOL and r[2] < 1e-9 for r in nz)
    ok &= good
    kinds = sorted(set((round(r[0], 6), round(r[3], 6), round(r[4], 6)) for r in nz))
    say(f"  {len(special)} such states; {len(special) - len(nz)} are stabilizer states (with zeros); the {len(nz)} others, "
        f"as (S, other eigenvalue on E, mu): {kinds}; each is critical with own eigenvalue S and passes inside E and "
        f"against the one-line state: {good}")
    # the picture on E's Bloch sphere, in the orthonormal basis |0>, f of E (f the unit part of |+> orthogonal to |0>)
    f = pl - np.vdot(e0, pl) * e0; f /= np.linalg.norm(f)
    def bl(psi):
        c0, c1 = np.vdot(e0, psi), np.vdot(f, psi)
        z_ = np.conj(c0) * c1
        v = np.array([2 * z_.real, 2 * z_.imag, abs(c0) ** 2 - abs(c1) ** 2])
        return v / np.linalg.norm(v)
    msets = lambda psi: np.sort(wig(Q, psi / np.linalg.norm(psi))[0].ravel())      # the nine values, sorted
    corners = [bl(psi) for psi, r in zip(special, rows) if r[1] <= 1e-9]
    best = [(bl(psi), psi) for psi, r in zip(special, rows) if r[1] > 1e-9 and abs(r[0] - 5 / 3) < 1e-9]
    edge = [(bl(psi), psi) for psi, r in zip(special, rows) if r[1] > 1e-9 and abs(r[0] - (1 / 3 + 2 / math.sqrt(3))) < 1e-9]
    dots = [float(a @ b) for a, b in itertools.combinations(corners, 2)]
    norell = np.array([-1, 2, -1], complex) / math.sqrt(6)
    w3 = np.exp(2j * np.pi / 3)
    Fm = np.array([[w3 ** (j * kk) for kk in range(3)] for j in range(3)]) / math.sqrt(3)
    fev = np.linalg.eigh(Fm + Fm.conj().T)[1][:, -1]                  # the Fourier element's +1 eigenvector
    strange = L[:, 0]
    cliff = []
    for a_, b_, c_, d_ in itertools.product(range(3), repeat=4):
        if (a_ * d_ - b_ * c_) % 3 == 1:
            Ug, _ = Q.clifford(np.array([[a_, b_], [c_, d_]], np.int64))
            cliff += [Q.weyl(np.array(u)) @ Ug for u in itertools.product(range(3), repeat=2)]
    image = lambda src, psi: any(abs(np.vdot(psi, Y @ src)) > 1 - 1e-9 for Y in cliff)
    good = (len(cliff) == 216 and all(image(norell, psi) for _, psi in best) and all(image(fev, psi) for _, psi in edge)
            and not image(norell, strange))
    say(f"  every state with S = 5/3 is the image of the Norell state under one of the {len(cliff)} Clifford elements, every "
        f"state with S = 1/3 + 2/sqrt 3 the image of the Fourier +1 eigenvector, and the strange state is not an image of "
        f"the Norell state: {good}")
    ok &= good
    good = (np.abs(e0 - np.array([1, 0, 0])).max() < 1e-12 and np.abs(pl - np.ones(3) / math.sqrt(3)).max() < 1e-12
            and len(corners) == 4 and len(best) == 4 and len(edge) == 6 and np.abs(np.array(dots) + 1 / 3).max() < 1e-9
            and all(max(float(v @ -c) for c in corners) > 1 - 1e-9 for v, _ in best)
            and all(max(float(v @ ((a + b) / np.linalg.norm(a + b))) for a, b in itertools.combinations(corners, 2)) > 1 - 1e-9
                    for v, _ in edge)
            and all(np.abs(msets(psi) - msets(norell)).max() < 1e-12 for _, psi in best)
            and all(np.abs(msets(psi) - msets(fev)).max() < 1e-12 for _, psi in edge)
            and abs(float(np.abs(wig(Q, strange)[0]).sum()) - 5 / 3) < 1e-12
            and abs(float(np.abs(wig(Q, norell)[0]).sum()) - 5 / 3) < 1e-12
            and np.abs(msets(strange) - np.array([-1 / 3] + [1 / 6] * 8)).max() < 1e-12)
    ok &= good
    say(f"  On E's Bloch sphere: the 4 stabilizer states are the corners of a regular tetrahedron (every pair at Bloch angle "
        f"arccos(-1/3)); the 4 states with S = 5/3 sit at the face centres and have the Wigner values of the Norell state "
        f"(-|0> + 2|1> - |2>)/sqrt 6; the 6 with S = 1/3 + 2/sqrt 3 sit at the edge midpoints and have the Wigner values of the "
        f"Fourier element's +1 eigenvector.  The stretch face's one-line state (|1> - |2>)/sqrt 2 is the strange state "
        f"(W = -1/3 once, 1/6 eight times), S = 5/3.  {good}")
    return ok, crit


# ------------------------------------------------------------------------------------------------- Part C
def partC(say, rng, tables, crit):
    say("")
    say("Part C. The exact product analysis.  For each factorization, the largest ratio of an eigenvalue on the "
        "complement of the stabilized subspace to the product of the factors' infima of S, over every choice of parts "
        "(E), critical states (F) and one-line states (L).  Above 1: some product state with no zeros fails.  Two factors "
        "in E of equal blocks that are equal, or related by a one-block Clifford map C, give the state a swap-type "
        "symmetry, (C^-1 x C) SWAP; its antisymmetric direction joins the complement, with eigenvalue lambda_1 lambda_2 "
        "times the other factors' own eigenvalues.")
    ok = True
    cE, cF, cL = {}, {}, {}
    lchk = dict(err=0.0, leak=0.0, own=0.0, spec=0.0, zmin=np.inf)

    def var(p, k, face, role):
        if role == "E":
            if (p, k) not in cE:
                cE[(p, k)] = parts_of(tables[p], k)
            return cE[(p, k)]
        if role == "F":
            if (p, k) not in cF:
                cps = crit.get((p, k)) or critical_points(tables[p], k)
                uniq = {}
                for c in cps:
                    uniq.setdefault((round(c["S"], 9), round(c["oth"][0], 9), round(c["oth"][1], 9)), c)
                cF[(p, k)] = list(uniq.values())
            return cF[(p, k)]
        if (p, k, face) not in cL:
            rows, chk = line_variants(p, k, face, rng)
            cL[(p, k, face)] = rows
            for nm in ("err", "leak", "own", "spec"):
                lchk[nm] = max(lchk[nm], chk[nm])
            lchk["zmin"] = min(lchk["zmin"], chk["zmin"])
        return cL[(p, k, face)]

    found = {}
    for p, nmax in PRODS:
        for n in range(1, nmax + 1):
            rows = []
            for fz in factorizations(n):
                factors = [var(p, k, f, rl) for k, f, rl in fz]
                if any(len(F) == 0 for F in factors):
                    continue
                R0, idx, R = best_ratio(factors)
                rows.append(dict(fz=fz, R=R0, combo=[factors[i][idx[i]] for i in range(len(fz))],
                                 nfail=int((R > 1 + TOL).sum()), tot=int(R.size)))
            # equal factors in equal blocks: the swap fixes the state, and the antisymmetric part joins the complement
            sym = []
            for fz in factorizations(n):
                es = [i for i, (k, f, rl) in enumerate(fz) if rl == "E"]
                for i, j in itertools.combinations(es, 2):
                    if fz[i] != fz[j]:
                        continue
                    others = [x for x in range(len(fz)) if x not in (i, j)]
                    vi = var(p, fz[i][0], "+", "E")
                    oth = [var(p, fz[x][0], fz[x][1], fz[x][2]) for x in others]
                    best = -np.inf
                    for d in vi:
                        lam1, lam2 = d["own"][1], d["own"][0]
                        for ov in itertools.product(*oth) if oth else [()]:
                            ext = [o["own"] for o in ov]
                            for ch in itertools.product((0, 1), repeat=len(ext)):
                                num = lam1 * lam2 * math.prod(ext[t][ch[t]] for t in range(len(ext)))
                                den = d["inf"] ** 2 * math.prod(o["inf"] for o in ov)
                                best = max(best, num / den)
                    sym.append((fz, best))
                if len(es) >= 3 and len(set(fz[i] for i in es)) == 1 and len(es) == len(fz) == 3:
                    vi = var(p, fz[0][0], "+", "E")
                    best = max(max(d["own"][1] ** 2 * d["own"][0], d["own"][1] * d["own"][0] ** 2) / d["inf"] ** 3 for d in vi)
                    sym.append((fz + ("all three equal",), best))
            fails = [r for r in rows if r["R"] > 1 + TOL]
            sfails = [s for s in sym if s[1] > 1 + TOL]
            found[(p, n)] = (fails, sfails, rows)
            say(f"  p = {p}, {n} {'qudit' if n == 1 else 'qudits'}: {len(rows)} factorizations, {len(fails)} hold failing "
                f"product states; with two Clifford-equivalent factors in E: {len(sym)} cases, {len(sfails)} fail"
                + (f" (largest ratio {max(s[1] for s in sym):.6f})" if sym else ""))
            show = [x for _, _, x in sorted((-x["R"], i, x) for i, x in enumerate(rows))]
            for r in show[:max(len(fails), 0) + 3]:
                v, J, xs = explain(r["combo"])
                leave = [i for i in range(len(r["fz"])) if (J >> i) & 1]
                say(f"    {label(p, r['fz']):36s} ratio {r['R']:.6f}  {'FAILS' if r['R'] > 1 + TOL else 'passes'}"
                    f" ({r['nfail']} of {r['tot']} choices fail); top eigenvalue {v:.6f} = product of {', '.join(f'{x:.6f}' for x in xs)},"
                    f" factor(s) {leave} off their own eigenspace")
                if r["R"] > 1 + TOL and r is show[0]:
                    for i, vv in enumerate(r["combo"]):
                        say(f"        factor {i}: {describe(vv)}")
            if p <= 11 and n == 1:                              # one block, generic states: two_line.py's result
                ok &= not [r for r in fails if all(rl == "E" for _, _, rl in r["fz"])]
    say(f"  one-line states' sign operators (brute force): build {lchk['err']:.1e}, eigenspaces preserved {lchk['leak']:.1e}, "
        f"own eigenvalue = S {lchk['own']:.1e}, spectrum = the blocks' union {lchk['spec']:.1e}, smallest |W|/mean {lchk['zmin']:.1e}")
    ok &= lchk["err"] < 1e-9 and lchk["leak"] < 1e-9 and lchk["own"] < 1e-9 and lchk["spec"] < 1e-9 and lchk["zmin"] > 1e-9
    # the smallest failing size per prime
    for p, nmax in PRODS:
        ng = [n for n in range(1, nmax + 1) if found[(p, n)][0]]
        ns = [n for n in range(1, nmax + 1) if found[(p, n)][1]]
        say(f"  p = {p}: the fewest qudits with a failing product state: {ng[0] if ng else 'none up to ' + str(nmax)} "
            f"(any factors); {ns[0] if ns else 'none up to ' + str(nmax)} (two Clifford-equivalent factors in E)")
        for n in range(1, nmax + 1):
            for fz, R in found[(p, n)][1]:
                if n == (ns[0] if ns else -1):
                    flag = isinstance(fz[-1], str)
                    say(f"    {label(p, fz[:-1] if flag else fz):36s}{' (all three equal)' if flag else ' (a pair equivalent)'} ratio {R:.6f}")
    return ok, found, cE, cL


# ------------------------------------------------------------------------------------------------- Part D
def partD(say, rng, tables, found, cE, cL):
    say("")
    say("Part D. Straight from the Wigner function of the whole state.  The stabilized subspace V is the joint eigenspace "
        "of the blocks' torus generators (Clifford matrices) holding the state; the test is the top eigenvalue of M on "
        "the complement of V; a failure is followed along that eigenvector at every step size.")
    ok = True
    # the failures at the smallest failing size of each prime
    for p, nmax in PRODS:
        n = next((n for n in range(1, nmax + 1) if found[(p, n)][0]), None)
        if n is None or n == 1:
            continue
        T = tables[p]
        for r in [x for _, _, x in sorted((-x["R"], i, x) for i, x in enumerate(found[(p, n)][0]))]:
            if any(rl != "E" for _, _, rl in r["fz"]):
                continue                                             # all-E failures are rebuilt here
            blocks = [(k, f) for k, f, rl in r["fz"]]
            Q, Z, groups, err = product_space(p, blocks, rng)
            vecs, Ss, inside, made = [], [], True, []
            for (k, f, rl), d in zip(r["fz"], r["combo"]):
                al, be, ins = state_in_part(T, k, d)
                inside &= ins
                made.append((k, al, be, ins))
                v = E_state(p, k, al, be)
                vecs.append(v)
                nrm = math.sqrt(abs(al) ** 2 + abs(be) ** 2 + 2 * (np.conj(al) * be).real / math.sqrt(p ** k))
                Ss.append(float(tl.S_formula(T, al / nrm, be / nrm, k)))
            Phi = kron_all(vecs)
            gi = int(np.argmax([np.linalg.norm(Z[:, g].conj().T @ Phi) for g in groups]))
            V = Z[:, groups[gi]]
            Vm = kron_all_mat([np.stack(basis_vectors(p, k), 1) for k, _ in blocks])
            Vm, _ = np.linalg.qr(Vm)
            vdist = float(np.abs(V @ V.conj().T - Vm @ Vm.conj().T).max())
            res = complement_test(Q, Phi, V)
            pred = explain(r["combo"])[0]
            ratio = res["top"] / res["S"]
            cw, sl = climb(Q, Phi, res["S"], res["delta"], res["top"])
            good = (inside and err < 1e-9 and vdist < 1e-9 and res["inV"] > 1 - 1e-9 and res["leak"] < 1e-9
                    and abs(res["S"] - math.prod(Ss)) < 1e-9 and abs(res["top"] - pred) < 1e-9 and ratio > 1 and cw > 0
                    and sl > -1e-12 and res["zrel"] > 1e-12)
            ok &= good
            say(f"  {label(p, r['fz'])} (D = {Q.d}): dim V {len(groups[gi])} (= the tensor product {vdist:.1e}); "
                f"S {res['S']:.9f} (formula {math.prod(Ss):.9f}); top eigenvalue on the complement {res['top']:.9f} "
                f"(formula {pred:.9f}); ratio {ratio:.6f}; S rises by at least {cw:.2e} along the path, slack {sl:.1e}; "
                f"smallest |W|/mean {res['zrel']:.1e}  {'ok' if good else 'FAIL'}")
            for k, al, be, ins in made:
                say(f"      block of {k} qudit(s): alpha|0> + beta|+> with beta/alpha = {abs(be):.3e} e^(-i {(-np.angle(be)) / math.pi % 2:.4f} pi), "
                    f"inside its part: {ins}")
    ok &= partD_sym(say, rng, tables)
    # random product states on at most 3 qutrits (p = 3) and 2 qudits (p = 5): the brute force against Part C
    say("")
    say("  Random product states (each factor in E random on its Bloch sphere or near a stabilizer state; each line "
        "factor any one-line state): the top eigenvalue on the complement against Part C's formula.")
    for p, ns in ((3, (2, 3)), (5, (2,)), (7, (2,))):
        T = tables[p]
        worst, nst, nfail, maxr = 0.0, 0, 0, -np.inf
        for n in ns:
            for fz in factorizations(n):
                if any(rl == "F" for _, _, rl in fz) or len(fz) == 1:
                    continue
                blocks = [(k, f) for k, f, rl in fz]
                Q, Z, groups, err = product_space(p, blocks, rng)
                for trial in range(6):
                    vecs, combo, Ss = [], [], []
                    for k, f, rl in fz:
                        q = p ** k
                        if rl == "E":
                            if trial < 3:
                                al, be = tl.ab_of(np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2 * np.pi), q)
                            else:
                                th = rng.uniform(0, 2 * np.pi); t = 10 ** rng.uniform(-3, -1)
                                al, be = (1.0, t * np.exp(-1j * th)) if trial % 2 else (t, np.exp(-1j * th))
                            al, be = complex(al), complex(be)
                            nrm = math.sqrt(abs(al) ** 2 + abs(be) ** 2 + 2 * (np.conj(al) * be).real / math.sqrt(q))
                            al, be = al / nrm, be / nrm
                            r_, th_, a, b = tl.coeffs(al, be, q)
                            m = int(tl.pattern(T, th_))
                            K = int(np.rint(1 - np.sign(a) - np.sign(b) + T["s0"][m]))
                            lam, _ = block_E(T, k, m, int(np.sign(a)), int(np.sign(b)))
                            combo.append(dict(own=(float(lam[0]), float(lam[1])), oth=mu_ext(T, k, m, K)))
                            vecs.append(E_state(p, k, al, be)); Ss.append(float(tl.S_formula(T, al, be, k)))
                        else:
                            lv = cL.get((p, k, f)) or line_variants(p, k, f, rng)[0]
                            cL[(p, k, f)] = lv
                            d = lv[int(rng.integers(len(lv)))]
                            combo.append(d); vecs.append(d["vec"]); Ss.append(d["S"])
                    Phi = kron_all(vecs)
                    gi = int(np.argmax([np.linalg.norm(Z[:, g].conj().T @ Phi) for g in groups]))
                    res = complement_test(Q, Phi, Z[:, groups[gi]])
                    if res["zrel"] < 1e-12:
                        continue
                    pred = explain(combo)[0]
                    worst = max(worst, abs(res["top"] - pred), abs(res["S"] - math.prod(Ss)))
                    nst += 1
                    maxr = max(maxr, res["top"] / res["S"])
                    nfail += res["top"] > res["S"] * (1 + TOL)
        good = worst < 1e-8
        ok &= good
        say(f"  p = {p}, {'/'.join(map(str, ns))} qudits: {nst} product states, formula misfit {worst:.1e}; largest ratio "
            f"{maxr:.6f}; {nfail} fail  {'ok' if good else 'FAIL'}")
    # entangled states and swap-symmetric products, p = 3, at most 3 qutrits
    say("")
    say("  p = 3, at most 3 qutrits: entangled states of the spaces with two or more factors in E (Haar-random in V, and "
        "near each product of stabilizer states in V), and products of equal states with their swap symmetry (V then "
        "the symmetric part).")
    T = tables[3]
    w3 = np.exp(2j * np.pi / 3)
    stab = {1: [np.array([1, 0, 0], complex), np.ones(3, complex) / math.sqrt(3),
                np.array([1, w3, w3]) / math.sqrt(3), np.array([1, w3 ** 2, w3 ** 2]) / math.sqrt(3)],
            2: [basis_vectors(3, 2)[0], basis_vectors(3, 2)[1]]}
    cases = [((1, "+", "E"), (1, "+", "E")), ((2, "+", "E"), (1, "+", "E")), ((1, "+", "E"),) * 3,
             ((1, "+", "E"), (1, "+", "E"), (1, "+", "L")), ((1, "+", "E"), (1, "+", "E"), (1, "-", "L"))]
    for fz in cases:
        blocks = [(k, f) for k, f, rl in fz]
        Q, Z, groups, err = product_space(3, blocks, rng)
        lines = {}
        for i, (k, f, rl) in enumerate(fz):
            if rl == "L":
                lines[i] = (cL.get((3, k, f)) or line_variants(3, k, f, rng)[0])
        maxr, nst, nfail, nz = -np.inf, 0, 0, 0
        for li in itertools.product(*[range(len(lines[i])) if i in lines else [None] for i in range(len(fz))]):
            fixed = [lines[i][li[i]]["vec"] if i in lines else None for i in range(len(fz))]
            Es = [np.stack(basis_vectors(3, k), 1) if rl == "E" else fixed[i][:, None] for i, (k, f, rl) in enumerate(fz)]
            Vm, _ = np.linalg.qr(kron_all_mat(Es))
            gi = int(np.argmax([np.linalg.norm(Z[:, g].conj().T @ Vm) for g in groups]))
            V = Z[:, groups[gi]]
            states = []
            for _ in range(60):
                c = rng.normal(size=V.shape[1]) + 1j * rng.normal(size=V.shape[1])
                states.append(V @ c)
            bases = [stab[k] if rl == "E" else [fixed[i]] for i, (k, f, rl) in enumerate(fz)]
            for combo in itertools.product(*bases):
                s0 = kron_all(list(combo))
                for eps in (0.3, 0.1, 0.03, 0.01, 1e-3):
                    c = rng.normal(size=V.shape[1]) + 1j * rng.normal(size=V.shape[1])
                    dv = V @ c; dv /= np.linalg.norm(dv)
                    states.append(s0 + eps * dv)
            for Phi in states:
                Phi = Phi / np.linalg.norm(Phi)
                res = complement_test(Q, Phi, V)
                if res["zrel"] < 1e-9:
                    nz += 1
                    continue
                nst += 1
                maxr = max(maxr, res["top"] / res["S"])
                nfail += res["top"] > res["S"] * (1 + TOL)
        say(f"    {label(3, fz):28s} dim V {V.shape[1]}: {nst} states with no zeros ({nz} skipped), largest ratio "
            f"{maxr:.6f}, {nfail} fail")
    # entangled states of the swap-symmetric spaces: Haar-random, and near each symmetric product of stabilizer states
    for nfac in (2, 3):
        Q, Z, groups, err = product_space(3, [(1, "+")] * nfac, rng)
        E1 = np.stack(basis_vectors(3, 1), 1)
        U_, sv, _ = np.linalg.svd(sym_projector(3, nfac, tuple(range(nfac))) @ kron_all_mat([E1] * nfac), full_matrices=False)
        Vs = U_[:, sv > 1e-9]
        states = [Vs @ (rng.normal(size=Vs.shape[1]) + 1j * rng.normal(size=Vs.shape[1])) for _ in range(200)]
        for s1 in stab[1]:
            for eps in (0.1, 0.01, 1e-3, 1e-4):
                for _ in range(15):
                    dv = Vs @ (rng.normal(size=Vs.shape[1]) + 1j * rng.normal(size=Vs.shape[1]))
                    states.append(kron_all([s1] * nfac) + eps * dv / np.linalg.norm(dv))
        maxr, nst, nfail = -np.inf, 0, 0
        for Phi in states:
            Phi = Phi / np.linalg.norm(Phi)
            res = complement_test(Q, Phi, Vs)
            if res["zrel"] < 1e-13 or res["inV"] < 1 - 1e-9:
                continue
            nst += 1
            maxr = max(maxr, res["top"] / res["S"])
            nfail += res["top"] > res["S"] * (1 + TOL)
        say(f"    entangled states of the symmetric part of {nfac} copies of E(3): dim {Vs.shape[1]}, {nst} states, largest ratio "
            f"{maxr:.6f}, {nfail} fail")
    # swap-symmetric products
    for nfac, extra in ((2, None), (3, None), (3, "different")):
        Q, Z, groups, err = product_space(3, [(1, "+")] * nfac, rng)
        maxr, nst, nfail = -np.inf, 0, 0
        E1 = np.stack(basis_vectors(3, 1), 1)
        for trial in range(80):
            if trial < 40:
                al, be = tl.ab_of(np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2 * np.pi), 3)
            else:
                th = rng.uniform(0, 2 * np.pi); t = 10 ** rng.uniform(-3, -0.5)
                al, be = (1.0, t * np.exp(-1j * th)) if trial % 2 else (t, np.exp(-1j * th))
            phi = E_state(3, 1, complex(al), complex(be))
            if extra:
                al2, be2 = tl.ab_of(np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2 * np.pi), 3)
                phi2 = E_state(3, 1, complex(al2), complex(be2))
                Phi = kron_all([phi, phi, phi2])
                Ssym = sym_projector(3, 3, (0, 1))
                Vfull = kron_all_mat([E1, E1, E1])
            else:
                Phi = kron_all([phi] * nfac)
                Ssym = sym_projector(3, nfac, tuple(range(nfac)))
                Vfull = kron_all_mat([E1] * nfac)
            W = Ssym @ Vfull
            U_, sv, _ = np.linalg.svd(W, full_matrices=False)
            V = U_[:, sv > 1e-9]
            res = complement_test(Q, Phi, V)
            if res["zrel"] < 1e-9 or res["inV"] < 1 - 1e-9:
                continue
            nst += 1
            maxr = max(maxr, res["top"] / res["S"])
            nfail += res["top"] > res["S"] * (1 + TOL)
        say(f"    {nfac} equal factors in E(3){' and one other' if extra else ''}: dim V {V.shape[1]}, {nst} states, largest "
            f"ratio {maxr:.6f}, {nfail} fail")
    return ok


def perm_matrix(p, n, perm):
    """the unitary that puts the digit of qudit perm[i] on qudit i"""
    d = p ** n
    digits = np.array(list(itertools.product(range(p), repeat=n)))
    w = p ** np.arange(n - 1, -1, -1)
    P = np.zeros((d, d))
    P[digits[:, list(perm)] @ w, np.arange(d)] = 1.0
    return P


def stabilized(ops, psi):
    """the common eigenspace of the operators that holds psi (they need not commute), and how far psi is from being an
    eigenvector of each"""
    rows, err = [], 0.0
    for U in ops:
        c = np.vdot(psi, U @ psi)
        err = max(err, float(np.linalg.norm(U @ psi - c * psi)))
        rows.append(U - c * np.eye(len(psi)))
    return scipy.linalg.null_space(np.vstack(rows), rcond=1e-9), err


def partD_sym(say, rng, tables):
    """three qutrits: a product with two Clifford-equivalent factors in E fails"""
    T = tables[3]
    r3 = math.sqrt(3)
    lam1, lam2 = 1 / 3 + 2 / r3, 1 / 3 - 2 / r3
    exact = 11 * (2 * r3 - 1) / 27
    say("")
    say("  Three qutrits, two Clifford-equivalent factors.  The part of E around theta = 0 (|beta/alpha| any) holds "
        "phi_F+ = (|0> + |+>)/norm and reaches |0> and |+>.  On it M acts on E with eigenvalues 1/3 +- 2/sqrt 3 "
        "(eigenvectors |0> +- |+>) and on the third line by -1/3.  For psi = phi (x) phi (x) phi the qutrit "
        "permutations fix psi, so the stabilized subspace lies in the symmetric part of E (x) E (x) E, and "
        "(v1 (x) v2 - v2 (x) v1) (x) v2 is orthogonal to it, with eigenvalue lambda_1 lambda_2^2 = 11(2 sqrt 3 - 1)/27 "
        "= 1.003893 > 1.  So psi fails once S(phi)^3 < 11(2 sqrt 3 - 1)/27.")
    ok = True
    d = next(dd for dd in parts_of(T, 1) if dd["m"] == int(tl.pattern(T, 0.0)))
    good = (abs(d["own"][0] - lam2) < 1e-12 and abs(d["own"][1] - lam1) < 1e-12 and abs(d["oth"][0] + 1 / 3) < 1e-12
            and abs(d["oth"][1] + 1 / 3) < 1e-12 and d["inf"] == 1.0 and d["K"] == 0)
    ok &= good
    say(f"  the part: pattern {d['m']}, axis signs ({d['sa']:+d}, {d['sb']:+d}), K = {d['K']}, inf S {d['inf']}; Lemma E's "
        f"eigenvalues {d['own'][0]:.12f}, {d['own'][1]:.12f} (1/3 -+ 2/sqrt 3: {good}); mu {d['oth'][1]:.12f}")
    e0, pl = basis_vectors(3, 1)

    def phi_of(t, th):
        al, be = 1.0 + 0j, t * np.exp(-1j * th)
        nrm = math.sqrt(1 + t * t + 2 * t * math.cos(th) / r3)
        r_, th2, a, b = tl.coeffs(al, be, 3)
        inside = int(tl.pattern(T, th2)) == d["m"] and a > 0 and b > 0
        return (al * e0 + be * pl) / nrm, float(tl.S_formula(T, al / nrm, be / nrm, 1)), inside

    # an independent check, from the textbook qutrit phase-point operators (no shared code)
    w3 = np.exp(2j * np.pi / 3)
    Xs = np.roll(np.eye(3), 1, axis=0); Zc = np.diag([1, w3, w3 * w3]); Par = np.eye(3)[[0, 2, 1]]
    Aop = []
    for x in range(3):
        for mm in range(3):
            Dm = np.linalg.matrix_power(Zc, mm) @ np.linalg.matrix_power(Xs, x)
            Aop.append(Dm @ Par @ Dm.conj().T)
    ph = np.array([1, 0, 0], complex) + 1e-4 * np.ones(3) / r3; ph /= np.linalg.norm(ph)
    Wi = np.array([np.vdot(ph, Ao @ ph).real / 3 for Ao in Aop])
    Mi = sum(np.sign(wv) * Ao for wv, Ao in zip(Wi, Aop)) / 3
    evi = np.linalg.eigvalsh(Mi)
    u1 = np.array([1, 0, 0]) + np.ones(3) / r3; u1 /= np.linalg.norm(u1)
    u2 = np.array([1, 0, 0]) - np.ones(3) / r3; u2 /= np.linalg.norm(u2)
    M3 = np.kron(np.kron(Mi, Mi), Mi)
    dlt = (kron_all([u1, u2, u2]) - kron_all([u2, u1, u2])) / math.sqrt(2)
    Psi = kron_all([ph, ph, ph])
    vals = (float(np.vdot(Psi, M3 @ Psi).real), float(np.vdot(dlt, M3 @ dlt).real), float(np.abs(Wi).sum()))
    good = (np.abs(np.sort(evi) - np.sort([lam2, -1 / 3, lam1])).max() < 1e-12 and abs(vals[0] - vals[2] ** 3) < 1e-12
            and abs(vals[1] - exact) < 1e-12 and np.abs(Mi @ u1 - lam1 * u1).max() < 1e-12 and np.abs(Wi).min() > 0)
    ok &= good
    say(f"  independent check (textbook phase-point operators, |beta/alpha| = 1e-4): spectrum of M_phi "
        f"{', '.join(f'{x:.12f}' for x in evi)} = 1/3 - 2/sqrt 3, -1/3, 1/3 + 2/sqrt 3; <psi|M|psi> = S(phi)^3 = "
        f"{vals[0]:.12f}; the direction's value {vals[1]:.12f}; smallest |W(phi)| {np.abs(Wi).min():.2e}  {'ok' if good else 'FAIL'}")
    # the largest t at theta = 0 for which phi^(x)3 fails
    lo_t, hi_t = 0.0, 0.1
    for _ in range(200):
        mid_t = (lo_t + hi_t) / 2
        if phi_of(mid_t, 0.0)[1] ** 3 < exact:
            lo_t = mid_t
        else:
            hi_t = mid_t
    # the Fourier element swaps |0> and |+>, so at theta = 0 S is unchanged by t -> 1/t; on (0, 1] S increases
    ts = np.geomspace(1e-9, 1e9, 4001)
    Ss = np.array([phi_of(float(t_), 0.0)[1] for t_ in ts])
    Sr = np.array([phi_of(float(1 / t_), 0.0)[1] for t_ in ts])
    half = ts <= 1
    good = (np.abs(Ss - Sr).max() < 1e-12 and bool((np.diff(Ss[half]) > 0).all())
            and np.array_equal(Ss ** 3 < exact, (ts < lo_t) | (ts > 1 / lo_t)))
    ok &= good
    say(f"  at theta = 0, S(phi)^3 < 11(2 sqrt 3 - 1)/27 exactly when |beta/alpha| < {lo_t:.6e} or |beta/alpha| > "
        f"{1 / lo_t:.4f} (S is unchanged by |beta/alpha| -> 1/|beta/alpha|, the Fourier element swapping |0> and |+>, "
        f"and increases up to 1; grid of 4001 points from 1e-9 to 1e9)  {'ok' if good else 'FAIL'}")
    sc.set_prime(3)
    Q1, Q2, Q3 = sc.Qudits(1), sc.Qudits(2), sc.Qudits(3)
    g, _ = sc.cycle_generator(1, "+")
    P3 = [Q3.clifford(sc.embed(g, i, 1, 3))[0] for i in range(3)]
    P2 = [Q2.clifford(sc.embed(g, i, 1, 2))[0] for i in range(2)]
    SW12, SW23, SW2 = perm_matrix(3, 3, (1, 0, 2)), perm_matrix(3, 3, (0, 2, 1)), perm_matrix(3, 2, (1, 0))
    Kf = sc.SmallField(1); one = Kf.one
    Fu, errF = Q1.clifford(sc.block_matrix(Kf, ((0, Kf.neg(one)), (one, 0))))
    X12 = np.kron(np.kron(Fu.conj().T, Fu), np.eye(3)) @ SW12
    v1 = (e0 + pl) / np.linalg.norm(e0 + pl); v2 = (e0 - pl) / np.linalg.norm(e0 - pl)
    phi, Sphi, in1 = phi_of(1e-4, 0.0)
    phi2, Sphi2, in2 = phi_of(2e-4, 0.2)
    cases = [("phi (x) phi (x) phi", Q3, kron_all([phi, phi, phi]), P3 + [SW12, SW23], Sphi ** 3, exact, 4,
              kron_all([v1, v2, v2]) - kron_all([v2, v1, v2])),
             ("phi (x) F phi (x) phi'", Q3, kron_all([phi, Fu @ phi, phi2]), P3 + [X12], Sphi ** 2 * Sphi2, exact, 6,
              kron_all([v1, Fu @ v2, v2]) - kron_all([v2, Fu @ v1, v2])),
             ("phi (x) phi (two qutrits)", Q2, kron_all([phi, phi]), P2 + [SW2], Sphi ** 2, None, 3, None)]
    for name, Q, Psi, ops, Spred, toppred, dimV, d0 in cases:
        V, serr = stabilized(ops, Psi)
        res = complement_test(Q, Psi, V)
        ratio = res["top"] / res["S"]
        line = (f"    {name}: |beta/alpha| 1e-4 (phi' 2e-4 at theta 0.2), inside {in1 and in2}; stabilized by the listed "
                f"maps to {serr:.1e}; dim V {V.shape[1]}; S {res['S']:.12f} (formula {Spred:.12f}); top eigenvalue on the "
                f"complement {res['top']:.12f}")
        good = (in1 and in2 and serr < 1e-9 and V.shape[1] == dimV and res["inV"] > 1 - 1e-9 and res["leak"] < 1e-9
                and abs(res["S"] - Spred) < 1e-12 and res["zrel"] > 0 and errF < 1e-9)
        if toppred is not None:
            d0 = d0 / np.linalg.norm(d0)
            Sm = sign_op(Q, wig(Q, Psi)[0])
            val0 = float(np.vdot(d0, Sm @ d0).real)
            orth = float(np.linalg.norm(V.conj().T @ d0))
            cw, sl = climb(Q, Psi, res["S"], res["delta"], res["top"])
            good &= abs(res["top"] - toppred) < 1e-9 and ratio > 1 and abs(val0 - toppred) < 1e-9 and orth < 1e-9 and cw > 0 and sl > -1e-12
            line += (f" (11(2 sqrt 3 - 1)/27 = {toppred:.12f}); ratio {ratio:.6f}; the explicit direction: value "
                     f"{val0:.12f}, overlap with V {orth:.1e}; S rises by at least {cw:.2e} along the path, slack {sl:.1e}; "
                     f"smallest |W|/mean {res['zrel']:.1e}")
        else:
            good &= ratio < 1
            line += f"; ratio {ratio:.6f}: passes"
        ok &= good
        say(line + f"  {'ok' if good else 'FAIL'}")
    return ok


def kron_all_mat(ms):
    out = np.ones((1, 1), complex)
    for m in ms:
        out = np.kron(out, m)
    return out


def sym_projector(p, n, which):
    """the projector onto states symmetric under every permutation of the single-qudit factors in 'which'"""
    d = p ** n
    digits = np.array(list(itertools.product(range(p), repeat=n)))
    w = p ** np.arange(n - 1, -1, -1)
    P = np.zeros((d, d))
    perms = list(itertools.permutations(which))
    for perm in perms:
        dg = digits.copy()
        dg[:, list(which)] = digits[:, list(perm)]
        P[dg @ w, np.arange(d)] += 1.0 / len(perms)
    return P


# ------------------------------------------------------------------------------------------------- Part E
def v_row(p, m):
    """two_line.table's numbers v[m, kk] for one pattern m, with C, sigma(0) and sum_{c != +-1} |sighat(c)|"""
    lg = fieldp.Field(p, 1).lg
    j = np.arange(p)
    mid = np.pi / 2 + m * np.pi / p + np.pi / (2 * p)
    sig = np.sign(np.cos(mid + 2 * np.pi * j / p))
    cs = np.array([c for c in range(p) if c not in (1, p - 1)], np.int64)
    rc = np.array([(1 + int(c)) * pow(int((1 - c) % p), -1, p) % p for c in cs], np.int64)
    sh = np.fft.fft(sig) / p
    f = np.zeros(p - 1, complex)
    f[lg[rc]] = sh[cs]
    v = (p - 1) * np.fft.ifft(f)
    C = complex((sig * np.exp(2j * np.pi * j / p)).sum())
    return v.real, float(np.abs(v.imag).max()), C, float(np.sign(np.cos(mid))), float(np.abs(sh[cs]).sum())


def best_states(T, k, npts=20000, nstart=40):
    """the states of maximal S on E: S on 20000 points spread evenly over the Bloch sphere of E, Nelder-Mead from the
    best points at least 0.25 rad apart, and every maximizer kept, up to phase"""
    q = T["p"] ** k
    i = np.arange(npts) + 0.5
    z = 1 - 2 * i / npts
    ph = np.mod(i * math.pi * (3 - math.sqrt(5)), 2 * math.pi)
    eta = np.arccos(z)
    a, b = tl.ab_of(eta, ph, q)
    Sg = tl.S_formula(T, a, b, k)
    xyz = np.stack([np.sin(eta) * np.cos(ph), np.sin(eta) * np.sin(ph), z], 1)
    starts = []
    for j in np.argsort(-Sg):
        if all(float(xyz[j] @ s0) < math.cos(0.25) for s0 in starts):
            starts.append(xyz[j])
            if len(starts) >= nstart:
                break

    def at(v):
        v = np.asarray(v, float); n = float(np.linalg.norm(v))
        e = math.acos(max(-1.0, min(1.0, v[2] / n))); f = math.atan2(v[1], v[0])
        al, be = tl.ab_of(np.array(e), np.array(f), q)
        return float(tl.S_formula(T, al, be, k)), complex(al), complex(be)

    found = []
    for s0 in starts:
        res = scipy.optimize.minimize(lambda v: -at(v)[0], s0, method="Nelder-Mead",
                                      options=dict(xatol=1e-12, fatol=1e-15, maxiter=8000))
        found.append(at(res.x))
    Smax = max(f[0] for f in found)
    g = 1 / math.sqrt(q)
    G = np.array([[1, g], [g, 1]])
    out = []
    for S, al, be in found:
        if S < Smax - 1e-9:
            continue
        c = np.array([al, be])
        c /= math.sqrt((np.conj(c) @ G @ c).real)
        if not any(abs(np.conj(c) @ G @ o) > 1 - 1e-6 for _, o in out):
            out.append((S, c))
    return Smax, out


def partE(say, rng, tables):
    say("")
    say("Part E. The Fourier-minus state phi_F = (|0> - |+>)/norm.  It is in the K = -2 part of the pattern holding "
        "theta = pi (q >= 5).  There Lemma E's block is [[1, h], [h, 1]] with h real, so its eigenvectors are |0> -+ |+>, "
        "and lambda_1 = (1 - h)/(1 - g) must equal S_F = 1 + (sqrt q + 1)(g0 - 2/q).  The test: every mu and lambda_2 "
        "smaller in size than S_F.  For k >= 2 the mu are at most max |v| + 2/q, and S_F grows with k.")
    ok = True
    wk1 = (np.inf, None); wk2 = (np.inf, None); sfm = 0.0; vim = 0.0; l1bad = []; hsym = 0.0
    for p in primerange(3, PE):
        m = int(np.floor(np.mod(np.pi - np.pi / 2, 2 * np.pi) / (np.pi / p))) % (2 * p)
        v, vi, C, s0, L1 = v_row(p, m)
        vim = max(vim, vi)
        if L1 > 2 * math.log((p - 1) / 2) + 1 / p + 1e-12:
            l1bad.append(p)
        Tm = dict(p=p, s0={m: s0}, C={m: C})
        g0 = 1 / (p * math.sin(math.pi / (2 * p)))
        for k in (1, 2):
            q = p ** k
            if q < 9:
                continue
            SF = 1 + (math.sqrt(q) + 1) * (g0 - 2 / q)
            lam, vec = block_E(Tm, k, m, 1, 1)
            sfm = max(sfm, abs(lam[1] - SF) / SF)
            c = vec[:, 1]
            hsym = max(hsym, abs(c[0] + c[1]) / abs(c[0]))
            vals = v + ((-1.0) ** np.arange(p - 1)) * (-2) / q
            if k == 1:
                mu_abs = float(np.abs(vals[1:]).max())
            else:
                mu_abs = float(np.abs(v).max()) + 2 / q              # a bound for every k >= 2
            marg = SF - max(mu_abs, abs(float(lam[0])))
            if k == 1 and marg < wk1[0]:
                wk1 = (marg, p)
            if k == 2 and marg < wk2[0]:
                wk2 = (marg, p)
    f = lambda x: 1 + (math.sqrt(x) + 1) * (2 / math.pi - 2 / x) - 2 * math.log((x - 1) / 2) - 3 / x
    xs = np.geomspace(107, 1e12, 200001)
    fv = np.array([f(x) for x in xs])
    good = sfm < 1e-12 and hsym < 1e-9 and wk1[0] > 0 and wk2[0] > 0 and not l1bad and fv.min() > 0 and (np.diff(fv) > 0).all() and vim < 1e-9
    ok &= good
    say(f"  every prime p < {PE}: lambda_1 = S_F to {sfm:.1e} (relative), eigenvector |0> - |+> to {hsym:.1e}; smallest "
        f"margin S_F - max(|mu|, |lambda_2|) at k = 1 (p >= 11) {wk1[0]:.6f} (p = {wk1[1]}), at k = 2 {wk2[0]:.6f} "
        f"(p = {wk2[1]}); imaginary part of v {vim:.1e}")
    say(f"  the bound: sum_(c != +-1) |sighat(c)| <= 2 ln((p - 1)/2) + 1/p at every p < {PE}: {not l1bad}; and "
        f"1 + (sqrt p + 1)(2/pi - 2/p) - 2 ln((p - 1)/2) - 3/p is positive and increasing from 107 to 10^12 (smallest "
        f"{fv.min():.4f} at 107): {fv.min() > 0 and (np.diff(fv) > 0).all()}  {'ok' if good else 'FAIL'}")
    # the best states below 25 from the S formula, against the edge page
    say("")
    say("  The best states of E at q = 3, 5, 7, 9, 11, 13, 17, 19, 23, 25, 27 (all maximizers of the S formula): each must be critical "
        "with own eigenvalue S = lambda_1, and every mu and lambda_2 smaller in size than S.")
    bestS = {}
    for p, k in ((3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (17, 1), (19, 1), (23, 1), (5, 2), (3, 3)):
        T = tables[p]; q = p ** k
        Smax, states = best_states(T, k)
        bestS[q] = Smax
        txt = []
        for S, c in states:
            r, th, a, b = tl.coeffs(c[0], c[1], q)
            m = int(tl.pattern(T, th)); sa, sb = int(np.sign(a)), int(np.sign(b))
            K = int(np.rint(1 - sa - sb + T["s0"][m]))
            lam, vec = block_E(T, k, m, sa, sb)
            mn, mx = mu_ext(T, k, m, K)
            crit_ok = abs(lam[1] - S) < 1e-7 * S
            size = max(abs(mn), abs(mx), abs(lam[0]))
            good = crit_ok and size < S - TOL
            ok &= good
            txt.append(f"theta {th / math.pi:.4f} pi, |beta/alpha| {abs(c[1]) / abs(c[0]):.4f}: lambda_1 - S {lam[1] - S:+.1e}, "
                       f"largest other size {size:.6f}")
        say(f"  q = {q:3d}: S = {Smax:.9f}, {len(states)} maximizer(s): " + "; ".join(txt))
    txt = []
    for p, k in ((3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (3, 3)):
        q = p ** k
        l1 = max(d["own"][1] for d in parts_of(tables[p], k) if "|0>" in d["touch"])
        txt.append(f"{q}: {l1:.9f} against {bestS[q]:.9f}" + (" (equal)" if abs(l1 - bestS[q]) < 1e-8 else ""))
        if q in (3, 5, 7):
            ok &= abs(l1 - bestS[q]) < 1e-8
    say("  The largest lambda_1 over the parts that reach |0>, against the best S (expectation item 2): " + "; ".join(txt))
    # brute force: full spectra of phi_F and of products
    say("")
    say("  Brute force (Clifford matrices): the whole spectrum of M for phi_F and for products of best states and "
        "one-line states.  The state must be the top eigenvector with a simple eigenvalue S, every other eigenvalue "
        "smaller in size: a strict local maximum in every direction.")
    worst = []
    for p, k in FSPOT:
        sc.set_prime(p); Q = sc.Qudits(k)
        e0, pl = basis_vectors(p, k)
        phi = (e0 - pl) / np.linalg.norm(e0 - pl)
        r = spec_check(Q, phi)
        q = p ** k; g0 = 1 / (p * math.sin(math.pi / (2 * p)))
        SF = 1 + (math.sqrt(q) + 1) * (g0 - 2 / q)
        good = abs(r[0] - SF) < 1e-9 and abs(r[1] - r[0]) < 1e-9 and r[2] > 1 - 1e-9 and r[3] < r[0] - TOL and r[4] > 1e-12
        ok &= good
        worst.append(f"{q}: S {r[0]:.6f}, next size {r[3]:.6f}{'' if good else ' FAIL'}")
    say("  phi_F: " + "; ".join(worst))
    best = {}
    for p, k in ((3, 1), (5, 1), (7, 1)):
        Smax, states = best_states(tables[p], k)
        S, c = states[0]
        best[(p, k)] = E_state(p, k, c[0], c[1])
    prods = [("best(3) x best(3)", 3, [best[(3, 1)], best[(3, 1)]]),
             ("best(5) x best(5)", 5, [best[(5, 1)], best[(5, 1)]]),
             ("best(7) x best(7)", 7, [best[(7, 1)], best[(7, 1)]]),
             ("phi_F(9) x best(3)", 3, [phi_F(3, 2), best[(3, 1)]]),
             ("phi_F(9) x phi_F(9)", 3, [phi_F(3, 2), phi_F(3, 2)]),
             ("phi_F(27) x best(3)", 3, [phi_F(3, 3), best[(3, 1)]]),
             ("phi_F(11) x phi_F(11)", 11, [phi_F(11, 1), phi_F(11, 1)])]
    for p, k, face in ((3, 1, "+"), (3, 1, "-"), (5, 1, "+"), (5, 1, "-"), (3, 2, "-")):
        Q0, g, U, Z, groups, err = torus_block(p, k, face, rng)
        lines = [Z[:, gr[0]] for gr in groups if len(gr) == 1]
        ln = lines[int(rng.integers(len(lines)))]
        if p == 3:
            prods.append((f"phi_F(9) x L{face}({p ** k})", 3, [phi_F(3, 2), ln]))
        else:
            prods.append((f"best(5) x L{face}(5)", 5, [best[(5, 1)], ln]))
            prods.append((f"phi_F(25) x L{face}(5)", 5, [phi_F(5, 2), ln]))
    txt = []
    for name, p, vecs in prods:
        sc.set_prime(p)
        n = sum(int(round(math.log(len(v), p))) for v in vecs)
        Q = sc.Qudits(n)
        r = spec_check(Q, kron_all(vecs))
        good = abs(r[1] - r[0]) < 1e-9 and r[2] > 1 - 1e-9 and r[3] < r[0] - TOL and r[4] > 1e-12
        ok &= good
        txt.append(f"{name}: S {r[0]:.6f}, next size {r[3]:.6f}{'' if good else ' FAIL'}")
    say("  products: " + "; ".join(txt))
    return ok


def phi_F(p, k):
    e0, pl = basis_vectors(p, k)
    return (e0 - pl) / np.linalg.norm(e0 - pl)


def spec_check(Q, phi):
    """S, the top eigenvalue, the top eigenvector's overlap with phi, the largest other eigenvalue in size, the smallest
    |W| over its mean"""
    Wr, im = wig(Q, phi)
    S = float(np.abs(Wr).sum())
    M = sign_op(Q, Wr)
    ev, evec = np.linalg.eigh(M)
    return S, float(ev[-1]), float(abs(np.vdot(evec[:, -1], phi))), float(max(abs(ev[0]), abs(ev[-2]))), \
        float(np.abs(Wr).min()) * Q.d ** 2 / S


# ------------------------------------------------------------------------------------------------- Part F
def partF(say):
    say("")
    say("Part F. Two single qudits at every prime p >= 5.  Take phi_1 next to |0> in a part with sigma(0) = +1 (both axes "
        "positive, K = 0) and phi_2 next to |0> in a K = 0 part of any pattern m.  Both have S -> 1.  The change "
        "v_1 (x) psi_chi (v_1 the top eigenvector of M_1 on E, psi_chi a one-line state of qudit 2) is orthogonal to "
        "E (x) E, with eigenvalue lambda_1 v_m(chi).  So E (x) E holds failing states once R_p = (largest lambda_1 over "
        "the sigma(0) = +1 patterns)(near_1) > 1, near_1 the two-line page's largest v over the patterns and the "
        "nontrivial characters.  Below 2000: R_p computed.  From 191 on: lambda_1 >= (1 + |h|)/(1 + 1/sqrt p) with "
        "|h| >= (2(p - 1)/pi - 1)/sqrt p, and, for every pattern, the largest nontrivial v >= |sighat(3)| - 1/p - "
        "2 L(p)/(p - 1), |sighat(3)| = 1/(p sin(3 pi/(2p))) >= 2/(3 pi), L(p) <= 2 ln((p - 1)/2) + 1/p.")
    ok = True
    worst, bad, bnd_bad, rows, t0 = (np.inf, None), [], [], {}, time.time()
    for p in primerange(5, PE):
        T = tl.table(p)
        q = p; g = 1 / math.sqrt(q)
        pos = np.where(T["s0"] > 0)[0]
        h = (q + (q - 1) * (q / p) * np.conj(T["C"][pos])) / q ** 1.5
        Aq = 1 - g * h.real
        lam1 = (Aq + np.sqrt(Aq * Aq - (1 - g * g) * (1 - np.abs(h) ** 2))) / (1 - g * g)
        per = np.maximum(T["even1"], T["odd"])                       # each pattern's largest nontrivial v
        near1 = float(per.max())
        R = float(lam1.max()) * near1
        rows[p] = R
        hb = (2 * (p - 1) / math.pi - 1) / math.sqrt(p)
        Lp = 2 * math.log((p - 1) / 2) + 1 / p
        lbv = 1 / (p * math.sin(3 * math.pi / (2 * p))) - 1 / p - 2 * Lp / (p - 1)
        if not (float(np.abs(h).min()) >= hb - 1e-12 and float(lam1.min()) >= (1 + hb) / (1 + g) - 1e-12
                and float(per.min()) >= lbv - 1e-12):
            bnd_bad.append(p)
        if R <= 1 + TOL:
            bad.append(p)
        if R < worst[0]:
            worst = (R, p)
    good = not bad and not bnd_bad
    ok &= good
    say(f"  every prime 5 <= p < {PE}: R_p > 1 at each: {not bad} (smallest {worst[0]:.6f}, at p = {worst[1]}; "
        f"R_5 = {rows[5]:.6f}, R_7 = {rows[7]:.6f}, R_11 = {rows[11]:.6f}, R_13 = {rows[13]:.6f}); the three bounds hold "
        f"at every one, for every pattern: {not bnd_bad}  [{time.time() - t0:.0f} s]")

    def F(x):
        g1 = (math.sqrt(x) - 1) / (math.sqrt(x) + 1) + 2 * (math.sqrt(x) - 1) / math.pi
        g2 = 2 / (3 * math.pi) - 1 / x - 2 * (2 * math.log((x - 1) / 2) + 1 / x) / (x - 1)
        return g1, g2

    xs = np.geomspace(191, 1e12, 100001)
    G = np.array([F(float(x)) for x in xs])
    Fv = G[:, 0] * G[:, 1]
    good = (G > 0).all() and (np.diff(G[:, 0]) > 0).all() and (np.diff(G[:, 1]) > 0).all() and Fv[0] > 1
    ok &= good
    say(f"  the bound F(p) = [(sqrt p - 1)/(sqrt p + 1) + 2(sqrt p - 1)/pi][2/(3 pi) - 1/p - 2 L(p)/(p - 1)]: both factors "
        f"positive and increasing from 191 to 10^12, F(191) = {Fv[0]:.6f} > 1, F(10^12) = {Fv[-1]:.1f}: {good}")
    return ok


# ------------------------------------------------------------------------------------------------- main
def main():
    below_normal()
    t00 = time.time()
    out = []

    def say(s=""):
        print(s, flush=True)
        out.append(s)

    rng = np.random.default_rng(20261231)
    say("products.py -- products of torus blocks, read state by state; zero-free subspaces; the best state of E (2026-12-30)")
    say("")
    tables = {p: tl.table(p, keep=True) for p in (3, 5, 7, 11, 13, 17, 19, 23)}
    okA = partA(say, rng)
    okB, crit = partB(say, rng, tables)
    okC, found, cE, cL = partC(say, rng, tables, crit)
    okD = partD(say, rng, tables, found, cE, cL)
    okE = partE(say, rng, tables)
    okF = partF(say)
    allok = okA and okB and okC and okD and okE and okF
    say("")
    say(f"Part A {okA}, Part B {okB}, Part C {okC}, Part D {okD}, Part E {okE}, Part F {okF}")
    say(f"all checks hold: {allok}   [{time.time() - t00:.0f} s]")
    with open(os.path.join(HERE, "products_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    assert allok


if __name__ == "__main__":
    main()
