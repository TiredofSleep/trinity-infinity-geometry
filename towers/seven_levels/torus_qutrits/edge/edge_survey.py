"""edge_survey.py -- every odd prime power q <= QMAX: the best state of the split torus's two-line eigenspace E against
the Haar mean, and the coin classified (2026-12-29).

At each size:
  case 1 (A, B <= 1; q >= 5): S1 = 1 + (q - 1)/q max_theta G(theta), maximized on every lattice piece (Theorem E3(a));
  case 2 (A > 1 or B > 1): below 71 a numerical maximum over a grid of such states, refined; from 71 on the bound S2
      (Theorem E3(c)), far below the Haar mean there;
  below 71, a search over all of E at once (both cases) cross-checks the larger of the two; at q = 3 it is the answer
      (the case-1 reduction needs q >= 5).
At the sizes up to 161, S_F and the Haar mean are also evaluated to 30 digits.  Above 161 nothing rests on the survey:
every state of E has S < 1 + (2/3)(sqrt q + 1) < sqrt(2q/pi) < Haar mean (Theorem E5); the survey checks both
inequalities at every size anyway.
The classification reads the two one-line surveys (../threshold/survey_10999_out.txt, the stretch;
../hecke/hecke_formula_survey_out.txt, the turn) and lists the sizes where "a torus eigenstate beats the Haar mean
exactly when its eigenspace is one line" holds.

Run:  python -I -B -X utf8 edge_survey.py 10999   (minutes; writes edge_survey_out.txt)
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
for _d in (TQ, HERE):
    sys.path.insert(0, _d)
from torus_lib import below_normal, haar_mean
import edge_formula as ef

PI = math.pi
LINES = []


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def case1(q, p):
    """max over theta of G, on every lattice piece (J_p from Lemma E2 on the grid), then refined; the value at the
    maximizer is recomputed with J_p from its definition"""
    R = 1 / math.sin(PI / (2 * p))
    off = np.linspace(-PI / (2 * p), PI / (2 * p), 65)
    centres = np.arange(2 * p) * PI / p
    th = centres[:, None] + off[None, :]
    Gv = ef.G(q, p, th, R * np.cos(off)[None, :])
    best = np.argsort(Gv.max(axis=1))[::-1][:3]
    out = (-np.inf, None)
    for kk in best:
        f = lambda t: -float(ef.G(q, p, np.array([t]), ef.J_piece(p, np.array([t])))[0])
        r = minimize_scalar(f, bounds=(centres[kk] - PI / (2 * p), centres[kk] + PI / (2 * p)), method="bounded",
                            options=dict(xatol=1e-13))
        j = int(Gv[kk].argmax())
        for t in (float(r.x), float(centres[kk] + off[j])):
            out = max(out, (float(ef.G(q, p, np.array([t]))[0]), t))
    return out


def case2_numeric(q, p):
    uc = min(2.5 / math.sqrt(q), PI / 4)
    u = np.concatenate([np.linspace(0, uc, 300), np.linspace(PI / 2 - uc, PI / 2, 300)])
    th = np.linspace(PI / 2, 3 * PI / 2, 401)
    A, B = ef.normalized_AB(q, u[:, None], th[None, :])
    S = ef.S_AB(q, p, A, B, th[None, :], ef.I(q, p, th)[None, :])
    S = np.where(np.maximum(A, B) > 1, S, -np.inf)
    i, j = np.unravel_index(int(np.argmax(S)), S.shape)
    if not np.isfinite(S[i, j]):
        return -np.inf
    def f(x):
        a, b = ef.normalized_AB(q, x[0], x[1])
        return -float(ef.S_AB(q, p, a, b, x[1])) if max(a, b) > 1 else 0.0
    r = minimize(f, [u[i], th[j]], method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-15, maxiter=4000))
    return max(float(S[i, j]), -r.fun)


def general(q, p):
    ug = np.linspace(0, PI / 2, 241)
    tg = np.linspace(0, 2 * PI, 721, endpoint=False)
    Sg = ef.S_u(q, p, ug[:, None], tg[None, :])
    i, j = np.unravel_index(int(np.argmax(Sg)), Sg.shape)
    f = lambda x: -float(ef.S_u(q, p, x[0], x[1]))
    r = minimize(f, [ug[i], tg[j]], method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-15, maxiter=5000))
    return max((-r.fun, r.x[1]), (float(Sg[i, j]), float(tg[j])))


def read_survey(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            t = line.split()
            if len(t) >= 9 and t[0].isdigit() and t[1].isdigit() and t[2].isdigit():
                out[int(t[0])] = (int(t[3]), int(t[4]), float(t[5]))     # (states, losers, smallest S / Haar mean)
    return out


def main():
    below_normal()
    QMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10999
    t0 = time.time()
    sizes = sorted((p ** k, p, k) for p in sympy.primerange(3, QMAX + 1) for k in range(1, 64) if p ** k <= QMAX)
    say(f"edge_survey.py -- every odd prime power q <= {QMAX}: {len(sizes)} sizes; the best state of the split torus's "
        f"two-line eigenspace E against the Haar mean")
    say()
    say("     q     p  k      S_max       Haar     ratio  theta/pi  case     share    edge g0      S_F    |S1 - S_F|")
    rows, wins, worst_SF, worst_cross, case2_gap, not_pi, ineq_fail = {}, [], 0.0, 0.0, np.inf, [], []
    for q, p, k in sizes:
        s = math.sqrt(q)
        H = haar_mean(q)
        SF = ef.S_F(q, p) if q >= 9 else float("nan")
        if q == 3:
            Smax, th = general(q, p); where = "all"
            d = float("nan")
        else:
            Gm, th = case1(q, p)
            S1 = 1 + (q - 1) / q * Gm
            d = abs(S1 - SF) if q >= 9 else float("nan")
            if q >= 9:
                worst_SF = max(worst_SF, d)
                if q > 9 and abs(th % (2 * PI) - PI) > 1e-6:
                    not_pi.append(q)
            if q < 71:
                S2 = case2_numeric(q, p)
                gen = general(q, p)[0]
                Smax, where = (S1, "1") if S1 >= S2 else (S2, "2")
                worst_cross = max(worst_cross, abs(gen - Smax))
                case2_gap = min(case2_gap, S1 - S2)
            else:
                Smax, where = S1, "1"
                if not ef.S2_bound(q, p) < S1:
                    ineq_fail.append(("S2 >= S1", q))
        if q > 161:
            lhs = 1 + (2 / 3) * (s + 1)
            if not (Smax < lhs < math.sqrt(2 * q / PI) < H):
                ineq_fail.append(("E5", q))
        ratio = Smax / H
        if ratio > 1:
            wins.append(q)
        rows[q] = (p, k, Smax, H, ratio)
        if q < 200 or k > 1 or q > QMAX - 40:
            say(f"{q:6d} {p:5d} {k:2d} {Smax:10.6f} {H:10.6f} {ratio:9.6f} {(th % (2 * PI)) / PI:9.5f}  {where:>4s}"
                f"  {(Smax - 1) / (s - 1):8.6f}  {ef.g0(p):9.6f}  {SF:9.6f}   {d:9.1e}")
    say()
    say(f"sizes where some state of E beats the Haar mean ({len(wins)}): {wins}")
    say(f"largest: {max(wins)}; every odd prime power up to 67 is among them: "
        f"{all(q in wins for q, p, k in sizes if q <= 67)}")
    say(f"case 1 against S_F (Theorem E3(b)), every size from 9 on: worst |S1 - S_F| = {worst_SF:.1e}; maximizer not at "
        f"theta = pi above 9: {not_pi or 'none'}")
    say(f"below 71: the search over all of E agrees with the larger case to {worst_cross:.1e}; case 1 beats case 2 by at "
        f"least {case2_gap:.4f} (q >= 5)")
    say(f"inequality failures (S2 below S1 from 71 on; Theorem E5 above 161): {ineq_fail or 'none'}")

    mpmath.mp.dps = 30
    say()
    say("near the boundary, to 30 digits (S_F is the best state's value from 9 on; S2 is the bound for A > 1 or B > 1):")
    for q in [61, 67, 71, 73, 79, 81, 83, 89, 97]:
        p = rows[q][0]
        Q = mpmath.mpf(q); sq = mpmath.sqrt(Q)
        g = 1 / (p * mpmath.sin(mpmath.pi / (2 * p)))
        SFm = 1 + (sq + 1) * (g - 2 / Q)
        Hm = 2 * mpmath.gamma(Q / 2 + 1) / (mpmath.sqrt(mpmath.pi) * mpmath.gamma(Q / 2 + mpmath.mpf(1) / 2))
        say(f"  q = {q:3d}:  S_F = {mpmath.nstr(SFm, 20)}   Haar mean = {mpmath.nstr(Hm, 20)}   S_F / Haar = "
            f"{mpmath.nstr(SFm / Hm, 12)}   S2 = {ef.S2_bound(q, p):.4f}")

    # the classification
    st = read_survey(os.path.join(TQ, "threshold", "survey_10999_out.txt"))
    tu = read_survey(os.path.join(TQ, "hecke", "hecke_formula_survey_out.txt"))
    holds, fails = [], []
    for q, p, k in sizes:
        if q not in st or q not in tu:
            continue
        one_line_all_win = st[q][1] == 0 and tu[q][1] == 0
        (holds if one_line_all_win and q not in wins else fails).append(q)
    say()
    say(f"the coin classified (sizes in all three surveys: {len(holds) + len(fails)}):")
    say(f"  'a torus eigenstate beats the Haar mean exactly when its eigenspace is one line' fails at {len(fails)} sizes: "
        f"{fails}")
    say(f"  it holds at every other size: the first are {holds[:6]}, and every size from 83 to {QMAX}: "
        f"{all(q in holds for q, p, k in sizes if q >= 83)}")
    say()
    say("on qutrits:")
    say("  qutrits      q   stretch: lose / states   turn: lose / states   best two-line state / Haar mean   one line <=> wins?")
    for kq in range(1, 20):
        q = 3 ** kq
        if q > QMAX:
            break
        say(f"  {kq:7d} {q:6d}   {st[q][1]:6d} / {st[q][0]:<6d}         {tu[q][1]:6d} / {tu[q][0]:<6d}"
            f"        {rows[q][4]:9.6f}                    {'yes' if q in holds else 'no'}")
    say()
    say(f"[{time.time() - t0:.0f} s]")
    with open(os.path.join(HERE, "edge_survey_out.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
