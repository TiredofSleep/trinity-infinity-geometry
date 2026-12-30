"""two_line.py -- the two-line eigenspace of one stretch cycle: which of its states are local maxima of sum|W| against
changes orthogonal to it (2026-12-30).

On one block of k qudits of size p (q = p^k) the stretch face's torus has one two-line eigenspace E, spanned by |0> and
|+>, and q - 2 one-line ones.  Write a state of E as psi = alpha|0> + beta|+>, with r = |alpha||beta| and
theta = arg(alpha conj(beta)).  In the stretch page's convention (kernel e(-my)) its Wigner function is

    q W(x, m) = |alpha|^2 [x = 0] + |beta|^2 [m = 0] + (2r/sqrt q) cos(theta + 2 pi Tr(xm)/p).

Its sign operator M commutes with the torus, so it maps E and each one-line state to itself, with the numbers

    mu_chi = sum_u sign(W_psi(u)) W_chi(u) = sum_{c in F_p, c != +-1} sighat(c) chi((1 + c)/(1 - c)) + chi(-1) K/q,

sighat the Fourier transform over F_p of the sign pattern sigma(j) = sign cos(theta + 2 pi j/p), and
K = 1 - s_a - s_b + sigma(0), with s_a, s_b the signs of W on the two axes.  Against changes orthogonal to E, psi is a
strict local maximum iff every mu_chi < S.  If some mu_chi > S, S rises along the whole path toward that one-line state,
because S(phi) >= <phi|M|phi> for every phi.

Part 1. Brute force (the n-qudit definition, as in sign_operator_check.py).  E and the one-line states come from Clifford
        matrices over F_p.  The states tested are Haar-random states of E, and probes near |0> and |+> and in the region
        K = -2.  For each state:
          - no zeros;
          - M maps E to itself and is diagonal on the one-line states;
          - S and the multiset of mu match the formulas;
          - the verdict matches the formulas' verdict;
          - a failing state climbs along the path at every step size, straight from W;
          - a passing state falls under small random moves orthogonal to E, by the quadratic form's amount.
Part 2. The region analysis, from the formulas, for one block of every size q = p^k with p < 2000.  On each sign region
        of E it compares the largest mu with the smallest S.  The sign regions are: sign pattern m, K = 0 (reaching both
        stabilizer states, where S -> 1), K = -2, and K = +2 (q = 3 only).
        A failure at k = 1 is a failure at every k (the characters only grow in number).  For the primes that pass, a
        bound settles the large powers: S > 1, and every mu is at most near_2 + 2/q, near_2 the largest mu near a
        stabilizer state at k >= 2.
Part 3. Failures rebuilt at larger primes and checked straight from the Wigner function.
Part 4. The most magic state of E (against the edge page, EDGE_RESULT.md, Theorem E3), whether it passes, the share of E
        that fails (Monte Carlo) and the largest S of a failing state.
Run from this folder:  python -I -B -X utf8 two_line.py     (writes two_line_out.txt; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.optimize
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ, os.path.join(TQ, "cycles"), os.path.join(TQ, "primes"), HERE):
    sys.path.insert(0, _d)
import structure_check_p as sc
import sign_operator_check as so
import fieldp
from torus_lib import below_normal

PMAX = 2000
BRUTE = ((3, 1), (3, 2), (3, 3), (3, 4), (5, 1), (5, 2), (5, 3), (7, 1), (7, 2), (11, 1), (11, 2), (13, 1), (13, 2),
         (17, 1), (19, 1), (23, 1))
NRAND = 150
REBUILD = (29, 101, 499)
SHARES = ((3, 1), (5, 1), (7, 1), (11, 1), (13, 1), (17, 1), (19, 1), (23, 1), (29, 1), (31, 1), (37, 1), (53, 1), (101, 1),
          (251, 1), (499, 1), (997, 1), (1999, 1), (3, 2), (5, 2), (7, 2), (11, 2), (13, 2), (3, 4), (17, 2))
NMC = 10 ** 6
TOL = 1e-9


# ------------------------------------------------------------------------------------------------- the formulas
def table(p, keep=False):
    """the 2p sign patterns of E (pattern m: theta in (pi/2 + m pi/p, pi/2 + (m + 1) pi/p)) and, for the characters
    lambda_k(g^i) = exp(2 pi i k i/(p - 1)) of F_p^x (g the generator of fieldp), the numbers
    v[m, k] = sum_{c != +-1} sighat_m(c) lambda_k((1 + c)/(1 - c)).  lambda_k(-1) = (-1)^k."""
    lg = fieldp.Field(p, 1).lg
    m = np.arange(2 * p)
    lo = np.pi / 2 + m * np.pi / p
    mid = lo + np.pi / (2 * p)
    j = np.arange(p)
    cs = np.array([c for c in range(p) if c not in (1, p - 1)], np.int64)
    rc = np.array([(1 + int(c)) * pow(int((1 - c) % p), -1, p) % p for c in cs], np.int64)
    tgt = lg[rc]
    assert (tgt >= 0).all() and len(set(tgt.tolist())) == len(cs) and int(lg[p - 1]) == (p - 1) // 2
    T = dict(p=p, lo=lo, hi=lo + np.pi / p, mid=mid, s0=np.sign(np.cos(mid)), C=np.zeros(2 * p, complex),
             even1=np.full(2 * p, -np.inf), odd=np.full(2 * p, -np.inf), triv=np.zeros(2 * p), vimag=0.0,
             k_even1=np.zeros(2 * p, np.int64), k_odd=np.zeros(2 * p, np.int64))
    vs = []
    for a in range(0, 2 * p, 256):
        th = mid[a:a + 256]
        sig = np.sign(np.cos(th[:, None] + 2 * np.pi * j[None, :] / p))
        assert (sig != 0).all()
        T["C"][a:a + 256] = (sig * np.exp(2j * np.pi * j / p)[None, :]).sum(1)
        sh = np.fft.fft(sig, axis=1) / p
        f = np.zeros((len(th), p - 1), complex)
        f[:, tgt] = sh[:, cs]
        v = (p - 1) * np.fft.ifft(f, axis=1)
        T["vimag"] = max(T["vimag"], float(np.abs(v.imag).max()))
        v = v.real
        T["triv"][a:a + 256] = v[:, 0]
        if p > 3:
            T["even1"][a:a + 256] = v[:, 2::2].max(1); T["k_even1"][a:a + 256] = 2 + 2 * v[:, 2::2].argmax(1)
        T["odd"][a:a + 256] = v[:, 1::2].max(1); T["k_odd"][a:a + 256] = 1 + 2 * v[:, 1::2].argmax(1)
        if keep:
            vs.append(v)
    if keep:
        T["v"] = np.concatenate(vs)
    return T


def pattern(T, theta):
    p = T["p"]
    return (np.floor(np.mod(theta - np.pi / 2, 2 * np.pi) / (np.pi / p))).astype(np.int64) % (2 * p)


def coeffs(alpha, beta, q):
    r = np.abs(alpha) * np.abs(beta)
    th = np.angle(alpha * np.conj(beta))
    a = np.abs(alpha) ** 2 + 2 * r / math.sqrt(q) * np.cos(th)
    b = np.abs(beta) ** 2 + 2 * r / math.sqrt(q) * np.cos(th)
    return r, th, a, b


def S_formula(T, alpha, beta, k):
    """S = 1/q + ((q - 1)/q)(|a| + |b|) + (2r(q - 1)/q^1.5) sum_j (q/p - [j = 0]) |cos(theta + 2 pi j/p)|"""
    p = T["p"]; q = p ** k
    r, th, a, b = coeffs(alpha, beta, q)
    m = pattern(T, th)
    gen = (q / p) * np.real(np.exp(1j * th) * T["C"][m]) - np.abs(np.cos(th))
    return 1 / q + (q - 1) / q * (np.abs(a) + np.abs(b)) + 2 * r * (q - 1) / q ** 1.5 * gen


def region(T, alpha, beta, k):
    q = T["p"] ** k
    r, th, a, b = coeffs(alpha, beta, q)
    m = pattern(T, th)
    return m, np.rint(1 - np.sign(a) - np.sign(b) + T["s0"][m]).astype(np.int64)


def even_odd(T, k):
    Ve = np.maximum(T["even1"], T["triv"]) if k >= 2 else T["even1"]          # k = 1: the trivial character is E itself
    return Ve, T["odd"]


def mu_max(T, alpha, beta, k):
    q = T["p"] ** k
    m, K = region(T, alpha, beta, k)
    Ve, Vo = even_odd(T, k)
    return np.maximum(Ve[m] + K / q, Vo[m] - K / q)


def mu_multiset(T, alpha, beta, k):
    p = T["p"]; q = p ** k
    m, K = region(T, alpha, beta, k)
    vals = T["v"][int(m)] + ((-1.0) ** np.arange(p - 1)) * int(K) / q
    allv = np.repeat(vals, (q - 1) // (p - 1))
    return np.sort(np.delete(allv, 0))                                          # one copy of the trivial character is E


def S_inf_K2(T, k, m, ngrid=2001):
    """the smallest S on the states of pattern m with K = -2 (sigma(0) = -1, both axes positive).  There
    S = 1 + (2r(q - 1)/q^1.5) G(theta), G = (q/p) sum_j |cos(theta + 2 pi j/p)| - 2|cos theta|, and the region is
    r > 2|cos theta|/sqrt q (it needs 4 cos^2 theta < q).  None if the region is empty."""
    p = T["p"]; q = p ** k
    th = np.linspace(T["lo"][m], T["hi"][m], ngrid)
    c = np.abs(np.cos(th))
    ok = 4 * c * c < q * (1 - 1e-9)                                            # strict: the region's edge is not in it
    if not ok.any():
        return None
    th, c = th[ok], c[ok]
    tot = np.abs(np.cos(th[:, None] + 2 * np.pi * np.arange(p)[None, :] / p)).sum(1)
    G = (q / p) * tot - 2 * c
    assert (G > -1e-12).all()
    return float((1 + 4 * (q - 1) * c * G / q ** 2).min())


def classify(T, k, interior=True):
    """the largest mu against the smallest S on every sign region.  Regions that reach a stabilizer state have S -> 1
    there (not attained: states with no zeros have S > 1).  Returns the worst margin (smallest S minus largest mu)."""
    p = T["p"]; q = p ** k
    Ve, Vo = even_odd(T, k)
    R0 = np.maximum(Ve, Vo)
    res = dict(q=q, near=float(R0.max()), m_near=int(R0.argmax()))
    neg = [m for m in range(2 * p) if T["s0"][m] < 0]
    adj = [m for m in neg if m in (0, p - 1)]
    res["adj"] = max(max(Ve[m] - 2 / q, Vo[m] + 2 / q) for m in adj)          # these K = -2 regions reach S -> 1
    worst, where = 1 - max(res["near"], res["adj"]), "near a stabilizer state"
    if interior and worst >= -TOL:                                              # a failure is already decided otherwise
        for m in neg:
            Sinf = None if m in adj else S_inf_K2(T, k, m)
            if Sinf is not None and Sinf - max(Ve[m] - 2 / q, Vo[m] + 2 / q) < worst:
                worst, where = Sinf - max(Ve[m] - 2 / q, Vo[m] + 2 / q), f"the K = -2 region of pattern {m}"
            if q < 4:                                                           # K = +2 needs 4 cos^2 theta > q
                th = np.linspace(T["lo"][m], T["hi"][m], 2001)
                if (4 * np.cos(th) ** 2 > q * (1 + 1e-9)).any() and 1 - max(Ve[m] + 2 / q, Vo[m] - 2 / q) < worst:
                    worst, where = 1 - max(Ve[m] + 2 / q, Vo[m] - 2 / q), f"the K = +2 region of pattern {m}"
    res["worst"], res["where"], res["fails"] = worst, where, worst < -TOL
    return res


# ------------------------------------------------------------------------------------------------- the brute force
def block(p, k, rng):
    sc.set_prime(p)
    Q = sc.Qudits(k); d = Q.d
    g, _ = sc.cycle_generator(k, "+")
    U, err = Q.clifford(g)
    Z, groups, resid = sc.joint_eigenspaces([U], rng)
    two = [gr for gr in groups if len(gr) == 2]
    one = [gr[0] for gr in groups if len(gr) == 1]
    assert len(two) == 1 and len(one) == d - 2 and len(groups) == d - 1
    E, L = Z[:, two[0]], Z[:, one]
    e0 = np.zeros(d, complex); e0[0] = 1
    pl = np.ones(d, complex) / math.sqrt(d)
    inE = max(float(np.linalg.norm(v - E @ (E.conj().T @ v))) for v in (e0, pl))
    return Q, E, L, e0, pl, max(err, resid), inE


def from_ab(e0, pl, alpha, beta):
    psi = alpha * e0 + beta * pl
    n = float(np.linalg.norm(psi))
    return psi / n, np.array([alpha / n, beta / n])


def examine(Q, E, L, psi, ab, T, k, rng, moves):
    d = Q.d
    W = so.wigner(Q, psi)
    Wr = W.real
    S = float(np.abs(Wr).sum())
    s = np.sign(Wr)
    M = so.sign_operator(Q, s)
    M = (M + M.conj().T) / 2
    B = L.conj().T @ (M @ L)
    mu = np.real(np.diag(B)).copy()
    Sf = float(S_formula(T, ab[0], ab[1], k))
    muf = mu_multiset(T, ab[0], ab[1], k)
    r = dict(imag=float(np.abs(W.imag).max()), zrel=float(np.abs(Wr).min()) * d * d / S,
             leak=float(np.abs(M @ E - E @ (E.conj().T @ (M @ E))).max()), off=float(np.abs(B - np.diag(np.diag(B))).max()),
             dS=abs(S - Sf), dmu=float(np.abs(np.sort(mu) - muf).max()), S=S)
    top = int(np.argmax(mu))
    r["margin"] = S - float(mu[top])
    r["fail"] = r["margin"] < -TOL
    r["fail_formula"] = float(muf.max()) > Sf + TOL
    r["climb"] = r["ineq"] = np.inf
    r["up"], r["fit"] = -np.inf, 0.0
    if r["fail"]:
        delta = L[:, top]
        for eps in (1e-4, 1e-3, 1e-2, 0.1, 0.3, 1.0, 3.0):
            phi = (psi + eps * delta) / math.sqrt(1 + eps * eps)
            Sp = float(np.abs(so.wigner(Q, phi).real).sum())
            r["climb"] = min(r["climb"], Sp - S)
            r["ineq"] = min(r["ineq"], Sp - (S + eps * eps * float(mu[top])) / (1 + eps * eps))
    elif moves:
        for _ in range(2):
            delta = L @ (rng.normal(size=L.shape[1]) + 1j * rng.normal(size=L.shape[1]))
            delta /= np.linalg.norm(delta)
            eps = 1e-3
            while True:
                phi = (psi + eps * delta) / math.sqrt(1 + eps * eps)
                Wp = so.wigner(Q, phi).real
                if (np.sign(Wp) == s).all():
                    break
                eps /= 4
            dS = float(np.abs(Wp).sum()) - S
            pred = eps * eps / (1 + eps * eps) * (float(np.vdot(delta, M @ delta).real) - S)
            r["up"] = max(r["up"], dS / (eps * eps))
            r["fit"] = max(r["fit"], abs(dS - pred))
    return r


def part1(say, rng, tables):
    say("Part 1. Brute force: one stretch cycle of k qudits of size p, its two-line eigenspace E.  Per size: the build "
        "(Clifford error; |0> and |+> in E);")
    say("  states (Haar-random, then probes: near |0>, near |+>, K = -2 next to cos theta = 0, K = -2 at |alpha| = |beta|); "
        "worst misfits (imaginary part of W, M leaking out of E, M off the diagonal on the one-line states, S and the "
        "multiset of mu against the formulas); smallest |W| over the mean;")
    say("  passes / fails; verdicts that disagree with the formulas; for failures the smallest rise of S along the path "
        "(at eps = 1e-4 ... 3) and the global inequality's slack; for passing states the largest dS/eps^2 under small "
        "moves orthogonal to E and the misfit against the quadratic form.")
    ok = True
    for p, k in BRUTE:
        t0 = time.time()
        T = tables[p]
        Q, E, L, e0, pl, err, inE = block(p, k, rng)
        q = p ** k
        states = []
        for _ in range(NRAND):
            c2 = rng.normal(size=2) + 1j * rng.normal(size=2)
            psi = E @ c2; psi /= np.linalg.norm(psi)
            ab = np.linalg.lstsq(np.stack([e0, pl], 1), psi, rcond=None)[0]
            states.append(("haar", psi, ab))
        b = 1e-3 / math.sqrt(q)
        for m in range(2 * p):
            th = T["mid"][m]
            states.append(("near0",) + from_ab(e0, pl, 1.0, b * np.exp(-1j * th)))
            states.append(("near+",) + from_ab(e0, pl, b * np.exp(1j * th), 1.0))
            if T["s0"][m] < 0 and q > 3:
                if m in (0, p - 1):
                    th2 = T["lo"][m] + 0.01 * np.pi / p if m == 0 else T["hi"][m] - 0.01 * np.pi / p
                    states.append(("adjK2",) + from_ab(e0, pl, 1.0, 3 * abs(math.cos(th2)) / math.sqrt(q) * np.exp(-1j * th2)))
                else:
                    states.append(("K2",) + from_ab(e0, pl, 1.0, np.exp(-1j * th)))
        w = dict(imag=0.0, leak=0.0, off=0.0, dS=0.0, dmu=0.0, zrel=np.inf, climb=np.inf, ineq=np.inf, up=-np.inf, fit=0.0)
        npass = nfail = ndis = 0
        kinds_fail = {}
        for kind, psi, ab in states:
            r = examine(Q, E, L, psi, ab, T, k, rng, moves=(kind in ("haar", "K2")))
            for nm in ("imag", "leak", "off", "dS", "dmu", "up", "fit"):
                w[nm] = max(w[nm], r[nm])
            for nm in ("zrel", "climb", "ineq"):
                w[nm] = min(w[nm], r[nm])
            if r["fail"]:
                nfail += 1; kinds_fail[kind] = kinds_fail.get(kind, 0) + 1
            else:
                npass += 1
            ndis += int(r["fail"] != r["fail_formula"])
        good = (err < 1e-10 and inE < 1e-12 and w["imag"] < 1e-12 and w["leak"] < 1e-10 and w["off"] < 1e-10
                and w["dS"] < 1e-10 and w["dmu"] < 1e-10 and w["zrel"] > 1e-9 and ndis == 0
                and (nfail == 0 or (w["climb"] > 0 and w["ineq"] > -1e-12)) and w["up"] < 0 and w["fit"] < 1e-12)
        ok &= good
        fl = ", ".join(f"{kk} {vv}" for kk, vv in sorted(kinds_fail.items())) or "none"
        say(f"  p = {p:2d} k = {k} q = {q:3d}: build {err:.1e}, {inE:.1e};  {len(states)} states;  misfits {w['imag']:.1e} "
            f"{w['leak']:.1e} {w['off']:.1e} {w['dS']:.1e} {w['dmu']:.1e};  min|W|/mean {w['zrel']:.1e};  pass {npass} "
            f"fail {nfail} ({fl});  disagree {ndis};  climb {w['climb']:.2e}, slack {w['ineq']:.1e};  moves {w['up']:.3f}, "
            f"{w['fit']:.1e}  {'ok' if good else 'FAIL'}  [{time.time() - t0:.0f} s]")
    return ok


# ------------------------------------------------------------------------------------------------- the regions
def part2(say, tables):
    say("")
    say("Part 2. The region analysis from the formulas.  On every sign region of E, the smallest S against the largest mu.")
    ok = True
    # the K = -2 edge formula against S_formula at a state just inside the region
    worst_edge = 0.0
    for p in (5, 7, 11, 13):
        T = tables[p]
        for k in (1, 2):
            q = p ** k
            for m in range(2 * p):
                if T["s0"][m] > 0:
                    continue
                th = T["mid"][m]; c = abs(math.cos(th))
                beta = 2 * c / math.sqrt(q) * (1 + 1e-12) * np.exp(-1j * th)
                n = math.sqrt(1 + abs(beta) ** 2 + 2 * abs(beta) * math.cos(th) / math.sqrt(q))
                Sf = float(S_formula(T, 1 / n, beta / n, k))
                tot = float(np.abs(np.cos(th + 2 * np.pi * np.arange(p) / p)).sum())
                pred = 1 + 4 * (q - 1) * c * ((q / p) * tot - 2 * c) / q ** 2
                worst_edge = max(worst_edge, abs(Sf - pred))
    ok &= worst_edge < 1e-9
    say(f"  the smallest S on a K = -2 region, 1 + 4(q - 1)|cos theta| G(theta)/q^2, against the S formula just inside "
        f"its edge (p = 5, 7, 11, 13; k = 1, 2): worst misfit {worst_edge:.1e}")
    T = tables[3]
    say(f"  qutrits: only c = 0 survives c != +-1 in F_3, so mu = sighat(0) + lambda(-1) K/q, |sighat(0)| = 1/3:  largest "
        f"v over patterns and characters {max(T['odd'].max(), T['triv'].max()):.6f}")
    rows, fails1, fails2, passes = [], [], [], []
    vim = 0.0
    for p in primerange(3, PMAX):
        T = tables[p]
        vim = max(vim, T["vimag"])
        r1 = classify(T, 1, interior=True)
        r2 = classify(T, 2)
        rows.append((p, r1, r2))
        (fails1 if r1["fails"] else passes).append(p)
        if r2["fails"]:
            fails2.append(p)
    ok &= vim < 1e-9
    say(f"  {len(rows)} primes 3 <= p < {PMAX}; largest imaginary part of any v: {vim:.1e}")
    say("  per prime, k = 1: the largest mu near a stabilizer state (K = 0 | K = -2 next to cos theta = 0), the worst margin "
        "over all regions and where; k = 2 the same.  Shown up to 60, then every prime is summarised.")
    for p, r1, r2 in rows:
        if p < 60:
            say(f"    p = {p:2d}: k = 1: near {r1['near']:.6f} | {r1['adj']:.6f}, worst {r1['worst']:+.6f} ({r1['where']}) "
                f"{'FAILS' if r1['fails'] else 'passes'};   k = 2: near {r2['near']:.6f} | {r2['adj']:.6f}, worst "
                f"{r2['worst']:+.6f} {'FAILS' if r2['fails'] else 'passes'}")
    say(f"  k = 1 passes at exactly: {passes}")
    say(f"  k = 1 fails at {len(fails1)} primes, the first {fails1[:6]}; every prime from 13 to {PMAX - 1} fails: "
        f"{fails1 == [p for p in primerange(13, PMAX)]}")
    fr = [(r1["near"], p) for p, r1, r2 in rows if r1["fails"]]
    rmin_near, pmin = min(fr)
    rmax_near, pmax = max(fr)
    say(f"  k = 2 fails at exactly the same primes: {fails2 == fails1};  the near-mu of the failing primes runs from "
        f"{rmin_near:.6f} (p = {pmin}) to {rmax_near:.6f} (p = {pmax})")
    b1 = max((r1["near"] + 2 / p, p) for p, r1, r2 in rows)
    b2 = max((r2["near"] + 2 / p ** 2, p) for p, r1, r2 in rows)
    say(f"  a failing state has S below its largest mu, so below near + 2/q:  at most {b1[0]:.6f} (p = {b1[1]}) at k = 1 and "
        f"{b2[0]:.6f} (p = {b2[1]}) at k = 2, over all primes below {PMAX}")
    tmax = max((float(tables[p]["triv"].max()), p) for p in primerange(5, PMAX))
    ok &= tmax[0] < 1
    say(f"  the characters trivial on F_p^x (expectation item 7): next to a stabilizer state their mu is "
        f"sigma(0) - 2 Re sighat(1), at most {tmax[0]:.6f} (p = {tmax[1]}) over 5 <= p < {PMAX}: below 1, so they never fail")
    for p in (13, 29, 101, 499):
        T = tables[p]; v = T["v"]
        w1 = 2 * np.abs(T["C"] / p) ** 2
        pars = float(np.abs((v ** 2).mean(1) - (1 - w1)).max())
        ok &= pars < 1e-10
        say(f"  p = {p:3d}: Parseval over the characters, mean of v^2 = 1 - 2|sighat(1)|^2, worst misfit {pars:.1e};  the "
            f"weight of c = +-1 is {w1.min():.4f} to {w1.max():.4f} (8/pi^2 = {8 / np.pi ** 2:.4f});  root-mean-square of v "
            f"{float(np.sqrt((v ** 2).mean())):.4f};  largest v over the nontrivial characters {float(v[:, 1:].max()):.4f}")
    say("  the passing primes at every power: for k >= 2 the largest mu near a stabilizer state, near_2, does not depend "
        "on k; every state has S > 1 and every mu <= near_2 + 2/q, so from the first k with near_2 + 2/q <= 1 on, every "
        "state of E passes.  Below that k the region analysis decides; it is also run on to q < 10^7.")
    for p in passes:
        n2 = classify(tables[p], 2)["near"]
        k0 = 2
        while n2 + 2 / p ** k0 > 1:
            k0 += 1
        ms, k, wk = [], 1, []
        while k < k0 or p ** k < 10 ** 7:
            rr = classify(tables[p], k)
            ms.append(f"{k}: {rr['worst']:.6f}" if k <= 4 else None)
            wk.append((rr["worst"], rr["fails"], rr["where"], k))
            k += 1
        good = not any(f for _, f, _, _ in wk)
        ok &= good
        worst = min(wk)
        say(f"    p = {p:2d}: near_2 = {n2:.6f}; the bound settles k >= {k0}; margins (k: smallest S minus largest mu) "
            f"{', '.join(x for x in ms if x)}; smallest over k = 1 ... {k - 1}: {worst[0]:.6f} at k = {worst[3]} "
            f"({worst[2]});  every state passes: {good}")
    return ok, rows, passes, fails1


# ------------------------------------------------------------------------------------------------- rebuilt failures
def part3(say, rng, tables):
    say("")
    say("Part 3. Failures rebuilt at larger primes (k = 1): the near-|0> state of the pattern with the largest mu, checked "
        "straight from the Wigner function.")
    ok = True
    for p in REBUILD:
        t0 = time.time()
        T = tables[p]
        Ve, Vo = even_odd(T, 1)
        R0 = np.maximum(Ve, Vo)
        m = int(R0.argmax())
        Q, E, L, e0, pl, err, inE = block(p, 1, rng)
        psi, ab = from_ab(e0, pl, 1.0, 1e-3 / math.sqrt(p) * np.exp(-1j * T["mid"][m]))
        r = examine(Q, E, L, psi, ab, T, 1, rng, moves=False)
        mutop = r["S"] - r["margin"]
        good = r["fail"] and r["climb"] > 0 and r["ineq"] > -1e-12 and abs(mutop - R0[m]) < 1e-9 and r["zrel"] > 1e-9 and r["dmu"] < 1e-9
        ok &= good
        say(f"  p = {p:3d}: pattern {m}: S = {r['S']:.6f}, largest mu = {mutop:.6f} (formula {R0[m]:.6f}); min|W|/mean "
            f"{r['zrel']:.1e}; S rises along the path by at least {r['climb']:.2e}; slack {r['ineq']:.1e}; mu misfit "
            f"{r['dmu']:.1e}  {'ok' if good else 'FAIL'}  [{time.time() - t0:.0f} s]")
    return ok


# ------------------------------------------------------------------------------------------------- best state, shares
def ab_of(eta, phi, q):
    """psi = cos(eta/2)|0> + e^{i phi} sin(eta/2) e2, e2 = (|+> - |0>/sqrt q)/sqrt(1 - 1/q): the Bloch sphere of E"""
    alpha = np.cos(eta / 2) - np.exp(1j * phi) * np.sin(eta / 2) / math.sqrt(q - 1)
    beta = np.exp(1j * phi) * np.sin(eta / 2) * math.sqrt(q / (q - 1))
    return alpha, beta


def part4(say, rng, tables):
    say("")
    say("Part 4. The most magic state of E (the S formula maximised over E: grid, then Nelder-Mead), against the edge "
        "page's maximum (Theorem E3: S_F = 1 + (sqrt q + 1)(g0 - 2/q) from 9 on, g0 = 1/(p sin(pi/(2p))); 5/3 at 3; "
        "2.10978691 at 5; 2.436177 at 7); its largest mu; and, over "
        f"{NMC} Haar-random states of E per size, the share that fails and the largest S of a failing state.  "
        "share = (S - 1)/(sqrt q - 1).")
    known = {3: 5 / 3, 5: 2.10978691121874, 7: 2.436177}
    ok = True
    for p, k in SHARES:
        T = tables[p]; q = p ** k
        eta, phi = np.meshgrid(np.linspace(0.0, np.pi, 241), np.linspace(0.0, 2 * np.pi, 480, endpoint=False), indexing="ij")
        a, b = ab_of(eta.ravel(), phi.ravel(), q)
        Sg = S_formula(T, a, b, k)
        best = None
        for i in np.argsort(Sg)[-6:]:
            x0 = np.array([eta.ravel()[i], phi.ravel()[i]])
            fun = lambda x: -float(S_formula(T, *ab_of(np.array(x[0]), np.array(x[1]), q), k))
            res = scipy.optimize.minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-14, maxiter=4000))
            if best is None or -res.fun > best[0]:
                best = (-res.fun, res.x)
        Sb = best[0]
        ab0 = ab_of(np.array(best[1][0]), np.array(best[1][1]), q)
        mub = float(mu_max(T, *ab0, k))
        u = rng.uniform(-1.0, 1.0, NMC); ph = rng.uniform(0.0, 2 * np.pi, NMC)
        a, b = ab_of(np.arccos(u), ph, q)
        Ss = S_formula(T, a, b, k)
        ms = mu_max(T, a, b, k)
        fail = ms > Ss + TOL
        share = float(fail.mean())
        Sfail = f"{float(Ss[fail].max()):.6f}" if fail.any() else "-"
        g0 = 1 / (p * math.sin(math.pi / (2 * p)))
        ref = 1 + (math.sqrt(q) + 1) * (g0 - 2 / q) if q >= 9 else known[q]
        tol = 1e-6 if q == 7 else 1e-9
        good = Sb - mub > 0 and abs(Sb - ref) < tol
        ok &= good
        say(f"  q = {q:4d} (p = {p}, k = {k}): best S = {Sb:.9f} (edge page {ref:.9f}), share {(Sb - 1) / (math.sqrt(q) - 1):.6f} "
            f"(g0 {g0:.6f}); its largest mu {mub:.6f}: passes {Sb - mub > 0};  failing share {share:.2e} "
            f"({int(fail.sum())} of {NMC}), largest failing S {Sfail}  {'ok' if good else 'FAIL'}")
    return ok


def main():
    below_normal()
    t00 = time.time()
    out = []

    def say(s=""):
        print(s, flush=True)
        out.append(s)

    rng = np.random.default_rng(20261230)
    say("two_line.py -- the stretch face's two-line eigenspace: local maxima against changes orthogonal to it (2026-12-30)")
    say("")
    tables = {}
    for p in primerange(3, PMAX):
        tables[p] = table(p, keep=(p <= 23 or p in REBUILD))
    say(f"tables of v for the {len(tables)} odd primes below {PMAX}  [{time.time() - t00:.0f} s]")
    say("")
    ok1 = part1(say, rng, tables)
    ok2, rows, passes, fails1 = part2(say, tables)
    ok3 = part3(say, rng, tables)
    ok4 = part4(say, rng, tables)
    allok = ok1 and ok2 and ok3 and ok4
    say("")
    say(f"Part 1 {ok1}, Part 2 {ok2}, Part 3 {ok3}, Part 4 {ok4}")
    say(f"all checks hold: {allok}   [{time.time() - t00:.0f} s]")
    with open(os.path.join(HERE, "two_line_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    assert allok


if __name__ == "__main__":
    main()
