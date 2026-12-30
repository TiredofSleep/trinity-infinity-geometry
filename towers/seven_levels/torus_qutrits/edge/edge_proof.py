"""edge_proof.py -- checks for EDGE_RESULT.md (2026-12-29): the split torus's two-line eigenspace E = span{|0>, |P0>}.

A. The eigenspace.  At 10 sizes up to 81: the permutation M|y> = |g y> (g the field's generator) carries X^x to X^(g x)
   and Z^xi to Z^(xi/g), so it implements the split-torus element diag(g, 1/g) and is its Weil operator up to a scalar.
   The stretch page's states psi_chi (s = 1 .. q - 2) are eigenvectors of M with distinct eigenvalues other than 1, and
   the eigenvalue-1 space is span{|0>, |P0>}.  The Fourier transform swaps |0> and |P0> and conjugates M to M^-1.
   |0> and |P0> have S = 1.
B. Theorem E1 against the Wigner function, at 12 sizes up to 125: random states, states with A > 1 or B > 1, the
   Fourier-minus state.
C. Lemma E2 at every odd prime p <= 199, on 200 p angles per turn.
D. Theorem E3 (a) at every odd prime power 5 <= q <= 400 (12 angles each, 4001 values of u); (b) at every odd prime
   power 9 <= q <= 2000: the largest G is (q g0 - 2)/(sqrt q - 1), at theta = pi, and S_F is the formula's value there.
E. Theorem E3 (c) on sampled states at 7 <= q <= 400; (d) S2 < S_F at every odd prime power 25 <= q <= 10^6, and
   S2 < sqrt(2q/pi) (below the Haar mean) at every odd prime power 71 <= q <= 10^6.
F. Exact values: S_F(9) = 25/9 and S_F(81) = 601/81; the maximum at q = 5, to 30 digits, against Mittermeier's
   (4 + sqrt(25 + 8 sqrt 5))/5; the maxima at 7, 11 and 13 against Mittermeier's interval bounds 17.054/7, 32.699/11,
   41.998/13.
G. The maximum over E from Wigner functions alone (no formula), at q = 3 to 13, against the formula's maximum.

Run:  python -I -B -X utf8 edge_proof.py   (a few minutes; writes edge_proof_out.txt)
"""
import math, os, sys, time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
from scipy.optimize import minimize, minimize_scalar
import mpmath
import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "hecke"), os.path.join(TQ, "threshold"), TQ, HERE):
    sys.path.insert(0, _d)
import hecke_survey as hs
from torus_lib import below_normal, haar_mean, state as osc_state
import edge_formula as ef

PI = math.pi
LINES = []


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def prime_powers(lo, hi):
    return sorted((p ** k, p, k) for p in sympy.primerange(3, hi + 1) for k in range(1, 64) if lo <= p ** k <= hi)


def wigner_S(A, lidx, vecs):
    W, im = hs.wigner(np.atleast_2d(vecs), A, lidx)
    return np.abs(W).sum(axis=(1, 2)), W, im


def case1_max_G(q, p, per_piece=64, exact_J=True):
    """max over theta of G(theta): dense sampling on every lattice piece, then a bounded refinement of the best pieces"""
    off = np.linspace(-PI / (2 * p), PI / (2 * p), per_piece + 1)
    centres = np.arange(2 * p) * PI / p
    th = (centres[:, None] + off[None, :]).ravel()
    Jv = ef.J(p, th) if exact_J else ef.J_piece(p, th)
    Gv = ef.G(q, p, th, Jv).reshape(2 * p, -1)
    best = np.argsort(Gv.max(axis=1))[::-1][:3]
    out = (-np.inf, None)
    for kk in best:
        f = lambda t: -float(ef.G(q, p, np.array([t]))[0])
        r = minimize_scalar(f, bounds=(centres[kk] - PI / (2 * p), centres[kk] + PI / (2 * p)), method="bounded",
                            options=dict(xatol=1e-13))
        cand = max((-r.fun, r.x), (float(Gv[kk].max()), float(centres[kk] + off[int(Gv[kk].argmax())])))
        out = max(out, cand)
    return out


def general_max(q, p, nu=241, nth=721):
    """max over all of E (both cases) of the closed form, by a grid in (u, theta) and Nelder-Mead"""
    ug = np.linspace(0, PI / 2, nu)
    tg = np.linspace(0, 2 * PI, nth, endpoint=False)
    Sg = ef.S_u(q, p, ug[:, None], tg[None, :])
    i, j = np.unravel_index(int(np.argmax(Sg)), Sg.shape)
    f = lambda x: -float(ef.S_u(q, p, x[0], x[1]))
    r = minimize(f, [ug[i], tg[j]], method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-15, maxiter=5000))
    return max((-r.fun, r.x[0], r.x[1]), (float(Sg[i, j]), float(ug[i]), float(tg[j])))


def main():
    below_normal()
    t0 = time.time()
    ok_all = True
    say("edge_proof.py -- the split torus's two-line eigenspace E = span{|0>, |P0>} (2026-12-29)")
    say()

    # A. the eigenspace
    worstA = 0.0
    okA = True
    for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (5, 2), (3, 3), (7, 2), (3, 4)]:
        A = hs.Arith(p, k); q = A.q; y = np.arange(q)
        assert A.elt(0) == 0
        g = int(A.F.ex[1]); gi = A.inv(g)
        M = np.zeros((q, q)); M[A.mul(g, y), y] = 1
        def X(x):
            m = np.zeros((q, q)); m[A.add[y, x], y] = 1; return m
        def Z(xi):
            return np.diag(np.exp(2j * PI * A.tr[A.mul(xi, y)] / p))
        for x in range(q):
            worstA = max(worstA, float(np.abs(M @ X(x) @ M.T - X(int(A.mul(g, x)))).max()))
            worstA = max(worstA, float(np.abs(M @ Z(x) @ M.T - Z(int(A.mul(x, gi)))).max()))
        basis = [np.eye(q)[0].astype(complex)] + [osc_state(A.F, s) for s in range(q - 1)]
        Bm = np.array(basis).T
        worstA = max(worstA, float(np.abs(Bm.conj().T @ Bm - np.eye(q)).max()))
        worstA = max(worstA, float(np.abs(M @ basis[0] - basis[0]).max()))
        for s in range(q - 1):
            lam = np.exp(-2j * PI * s / (q - 1))
            worstA = max(worstA, float(np.abs(M @ basis[1 + s] - lam * basis[1 + s]).max()))
        P0 = np.ones(q, complex) / math.sqrt(q)
        worstA = max(worstA, float(np.abs(P0 - (basis[0] + math.sqrt(q - 1) * basis[1]) / math.sqrt(q)).max()))
        Fm = np.exp(2j * PI * A.tr[A.mul(y[:, None], y[None, :])] / p) / math.sqrt(q)
        worstA = max(worstA, float(np.abs(Fm @ Fm.conj().T - np.eye(q)).max()))
        worstA = max(worstA, float(np.abs(Fm @ basis[0] - P0).max()), float(np.abs(Fm @ P0 - basis[0]).max()))
        worstA = max(worstA, float(np.abs(Fm @ M @ Fm.conj().T - M.T).max()))
        lidx = hs.wigner_setup(A)
        S2, _, im = wigner_S(A, lidx, np.array([basis[0], P0]))
        okA &= bool(np.allclose(S2, 1, atol=1e-10)) and im < 1e-10
    okA &= worstA < 1e-10
    say(f"A. the eigenspace, 10 sizes up to 81: M implements diag(g, 1/g); the q - 2 stretch states are its eigenvectors "
        f"with distinct eigenvalues != 1; its eigenvalue-1 space is span{{|0>, |P0>}}; the Fourier transform swaps |0> and "
        f"|P0> and inverts M; S(|0>) = S(|P0>) = 1.  worst error {worstA:.1e}  {'ok' if okA else 'FAIL'}")
    ok_all &= okA

    # B. Theorem E1 against the Wigner function
    rng = np.random.default_rng(20261229)
    worstB, n_case2, n_states = 0.0, 0, 0
    for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1), (17, 1), (5, 2), (3, 3), (7, 2), (3, 4), (5, 3)]:
        A = hs.Arith(p, k); q = A.q; lidx = hs.wigner_setup(A)
        pts = [(rng.uniform(0, PI / 2), rng.uniform(0, 2 * PI)) for _ in range(40)]
        pts += [(rng.uniform(0, 1.8 / math.sqrt(q)), rng.uniform(0.8 * PI, 1.2 * PI)) for _ in range(6)]
        pts += [(PI / 2 - rng.uniform(0, 1.8 / math.sqrt(q)), rng.uniform(0.8 * PI, 1.2 * PI)) for _ in range(6)]
        pts += [(PI / 4, PI), (PI / 4, PI / 2), (PI / 4, 0.0)]
        vecs, forms = [], []
        for u, th in pts:
            a, b = ef.normalized_AB(q, u, th)
            n_case2 += int(max(a, b) > 1)
            v = ef.state_vec(q, a, b, th)
            assert abs(np.linalg.norm(v) - 1) < 1e-12
            vecs.append(v); forms.append(float(ef.S_AB(q, p, a, b, th)))
        Sw, W, im = wigner_S(A, lidx, np.array(vecs))
        assert im < 1e-9 and np.allclose(W.sum(axis=(1, 2)), 1, atol=1e-9)
        worstB = max(worstB, float(np.abs(Sw - np.array(forms)).max()))
        n_states += len(pts)
    okB = worstB < 1e-9
    say(f"B. Theorem E1 against the Wigner function: 12 sizes up to 125, {n_states} states ({n_case2} with A > 1 or B > 1): "
        f"worst |difference| = {worstB:.1e}  {'ok' if okB else 'FAIL'}")
    ok_all &= okB

    # C. Lemma E2
    worstC = 0.0
    for p in sympy.primerange(3, 200):
        R = 1 / math.sin(PI / (2 * p))
        th = np.linspace(0, 2 * PI, 200 * p + 1)
        Jd = ef.J(p, th)
        worstC = max(worstC, float((Jd - R).max()) / R, float(np.abs(Jd - ef.J_piece(p, th)).max()) / R)
        worstC = max(worstC, float(np.abs(ef.J(p, np.arange(2 * p) * PI / p) - R).max()) / R)
    okC = worstC < 1e-12
    say(f"C. Lemma E2 at every odd prime p <= 199: J_p <= 1/sin(pi/(2p)), equality at every multiple of pi/p, and "
        f"J_p = cos(theta - theta_k)/sin(pi/(2p)) on each piece; worst relative error {worstC:.1e}  {'ok' if okC else 'FAIL'}")
    ok_all &= okC

    # D. Theorem E3 (a) and (b)
    worstDa, aboveDa = 0.0, 0.0
    ug = np.linspace(0, PI / 2, 4001)
    for q, p, k in prime_powers(5, 400):
        for th in rng.uniform(0, 2 * PI, 12):
            a, b = ef.normalized_AB(q, ug, th)
            Iq = float(ef.I(q, p, np.array([th]))[0])
            S = ef.S_AB(q, p, a, b, th, Iq)
            case1 = (a <= 1) & (b <= 1)
            pred = 1 + (q - 1) / q * float(ef.G(q, p, np.array([th]))[0])
            aboveDa = max(aboveDa, float(S[case1].max()) - pred)
            worstDa = max(worstDa, abs(float(S[2000]) - pred))
    okDa = aboveDa < 1e-12 and worstDa < 1e-12
    say(f"D(a). Theorem E3(a) at every odd prime power 5..400, 12 angles each: no state with A, B <= 1 exceeds "
        f"1 + (q-1)/q G(theta) (worst excess {aboveDa:.1e}), and A = B attains it (worst {worstDa:.1e})  "
        f"{'ok' if okDa else 'FAIL'}")
    ok_all &= okDa
    worstDb, worstSF, off_pi = 0.0, 0.0, []
    for q, p, k in prime_powers(9, 2000):
        s = math.sqrt(q)
        Gmax, th = case1_max_G(q, p, exact_J=(q <= 400))
        bound = (q * ef.g0(p) - 2) / (s - 1)
        worstDb = max(worstDb, Gmax - bound)
        G_pi = float(ef.G(q, p, np.array([PI]))[0])
        worstDb = max(worstDb, abs(G_pi - bound))
        if q > 9 and abs(th % (2 * PI) - PI) > 1e-6:
            off_pi.append(q)
        worstSF = max(worstSF, abs(float(ef.S_u(q, p, PI / 4, PI)) - ef.S_F(q, p)))
    okDb = worstDb < 1e-11 and worstSF < 1e-12 and not off_pi
    say(f"D(b). Theorem E3(b) at every odd prime power 9..2000: max G = (q g0 - 2)/(sqrt q - 1) (worst {worstDb:.1e}), "
        f"attained at theta = pi (other maximizers above 9: {off_pi or 'none'}); the formula at the Fourier-minus state "
        f"equals S_F (worst {worstSF:.1e})  {'ok' if okDb else 'FAIL'}")
    ok_all &= okDb

    # E. Theorem E3 (c) and (d)
    worstE = 0.0
    for q, p, k in prime_powers(7, 400):
        u = np.concatenate([rng.uniform(0, 2.2 / math.sqrt(q), 1500), PI / 2 - rng.uniform(0, 2.2 / math.sqrt(q), 1500)])
        th = rng.uniform(PI / 2, 3 * PI / 2, 3000)
        a, b = ef.normalized_AB(q, u, th)
        sel = np.maximum(a, b) > 1
        if sel.any():
            S = ef.S_AB(q, p, a[sel], b[sel], th[sel])
            worstE = max(worstE, float((S / ef.S2_bound(q, p)).max()))
    viol_d = [q for q, p, k in prime_powers(25, 10 ** 6) if not ef.S2_bound(q, p) < ef.S_F(q, p)]
    viol_h = [q for q, p, k in prime_powers(71, 10 ** 6) if not ef.S2_bound(q, p) < math.sqrt(2 * q / PI)]
    okE = worstE < 1 and not viol_d and not viol_h
    say(f"E. Theorem E3(c): states with A > 1 or B > 1 at every odd prime power 7..400 reach at most {worstE:.3f} of the "
        f"bound S2; (d) S2 < S_F at every odd prime power 25..10^6 (failures: {viol_d or 'none'}); S2 < sqrt(2q/pi) at "
        f"every odd prime power 71..10^6 (failures: {viol_h or 'none'})  {'ok' if okE else 'FAIL'}")
    ok_all &= okE

    # F. exact values and Mittermeier's numbers
    okF = abs(ef.S_F(9, 3) - 25 / 9) < 1e-14 and abs(ef.S_F(81, 3) - 601 / 81) < 1e-13
    mpmath.mp.dps = 40
    s5 = mpmath.sqrt(5)
    Gq5 = lambda t: (mpmath.cos(t - 3 * mpmath.pi / 5) / mpmath.sin(mpmath.pi / 10) + 2 * mpmath.cos(t)) / (s5 + mpmath.cos(t))
    G1, th1 = case1_max_G(5, 5)
    th1 = th1 % (2 * PI)
    th1 = min(th1, 2 * PI - th1)              # the mirror maximizer theta -> -theta
    tstar = mpmath.findroot(lambda t: mpmath.diff(Gq5, t), th1)
    S5 = 1 + mpmath.mpf(4) / 5 * Gq5(tstar)
    mitt5 = (4 + mpmath.sqrt(25 + 8 * s5)) / 5
    gen5 = general_max(5, 5)
    okF &= abs(S5 - mitt5) < mpmath.mpf(10) ** -30 and abs(gen5[0] - float(S5)) < 1e-10
    okF &= 3 * PI / 5 - PI / 10 < float(tstar) < 3 * PI / 5 + PI / 10 and math.cos(float(tstar)) < 0
    say(f"F. S_F(9) = 25/9 and S_F(81) = 601/81 exactly.  At q = 5 the largest S over E is {mpmath.nstr(S5, 30)} at "
        f"theta = {mpmath.nstr(tstar / mpmath.pi, 12)} pi; Mittermeier's (4 + sqrt(25 + 8 sqrt 5))/5 = {mpmath.nstr(mitt5, 30)}; "
        f"|difference| = {mpmath.nstr(abs(S5 - mitt5), 3)}; a search over all of E finds {gen5[0]:.12f}")
    for q, bnd in [(7, 17.054 / 7), (11, 32.699 / 11), (13, 41.998 / 13)]:
        gm = general_max(q, q)
        c1 = 1 + (q - 1) / q * case1_max_G(q, q)[0]
        okF &= gm[0] <= bnd and bnd - gm[0] < 2e-4 and abs(gm[0] - c1) < 1e-9
        say(f"   q = {q:2d}: largest S over E = {gm[0]:.6f} (case A, B <= 1: {c1:.6f}); Mittermeier's interval bound "
            f"{bnd:.6f}; gap {bnd - gm[0]:.1e}")
    say(f"   {'ok' if okF else 'FAIL'}")
    ok_all &= okF

    # G. the maximum from Wigner functions alone
    okG = True
    for p, k in [(3, 1), (5, 1), (7, 1), (3, 2), (11, 1), (13, 1)]:
        A = hs.Arith(p, k); q = A.q; lidx = hs.wigner_setup(A)
        uu, tt = np.meshgrid(np.linspace(0, PI / 2, 61), np.linspace(0, 2 * PI, 120, endpoint=False), indexing="ij")
        vecs = []
        for u, th in zip(uu.ravel(), tt.ravel()):
            a, b = ef.normalized_AB(q, u, th)
            vecs.append(ef.state_vec(q, a, b, th))
        Sw = np.concatenate([wigner_S(A, lidx, np.array(vecs[i:i + 2000]))[0] for i in range(0, len(vecs), 2000)])
        i0 = int(np.argmax(Sw))
        def f(x):
            a, b = ef.normalized_AB(q, x[0], x[1])
            return -float(wigner_S(A, lidx, ef.state_vec(q, a, b, x[1]))[0][0])
        r = minimize(f, [uu.ravel()[i0], tt.ravel()[i0]], method="Nelder-Mead",
                     options=dict(xatol=1e-10, fatol=1e-13, maxiter=3000))
        w_max = max(-r.fun, float(Sw[i0]))
        f_max = general_max(q, p)[0]
        okG &= abs(w_max - f_max) < 1e-8
        say(f"G. q = {q:2d}: largest S over E from Wigner functions alone {w_max:.10f}; from the formula {f_max:.10f}; "
            f"theta = {(r.x[1] % (2 * PI)) / PI:.5f} pi, u = {(r.x[0] % PI) / (PI / 4):.5f} pi/4")
    say(f"   {'ok' if okG else 'FAIL'}")
    ok_all &= okG

    say()
    say(f"all checks passed: {ok_all}   [{time.time() - t0:.0f} s]")
    with open(os.path.join(HERE, "edge_proof_out.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
