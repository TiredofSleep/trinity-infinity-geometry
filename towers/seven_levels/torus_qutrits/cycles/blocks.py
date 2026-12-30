"""blocks.py -- the one-line eigenstates of one cycle, on k = 1 .. KMAX qutrits (2026-12-29).

A cycle of length k is a block of k qutrits read as F_q, q = 3^k.  Sign +: the split torus of SL(2, F_q), whose one-line
eigenstates are the q - 2 oscillator states psi_chi, chi a nontrivial character of F_q^*, with
    S = sum|W| = (3 + sum_{x != 0} |Phi_chi(x)|)/q                     (../TORUS_RESULT.md, Theorem 1).
Sign -: the non-split torus, whose q eigenspaces are all one line, the Hecke states, with
    S = (1 + sum_{n != 0} |K_lambda(n)|)/q                              (../hecke/HECKE_RESULT.md, Theorem 1').
The code is the two face pages' own: the stretch core of ../threshold/survey.py and ../hecke/hecke_formula.py.  One character
per orbit of s -> -s and s -> 3s (both leave S unchanged), with the orbit's size as its weight.  Fields are built from the
explicit pair (3, k) by ../threshold/fieldp.py; q is never factored.

Writes block_values.txt (every orbit: k, face, s, weight, S) and blocks_out.txt (the summary and the checks).
Run from this folder:  python -I -B -X utf8 blocks.py [KMAX]      (KMAX = 10 by default; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
import scipy.fft

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
for _d in (os.path.join(TQ, "threshold"), os.path.join(TQ, "hecke"), TQ):
    sys.path.insert(0, _d)
import fieldp
import hecke_formula as hf
from torus_lib import below_normal, haar_mean

P = 3


def orbits(N, p):
    """representatives and sizes of the orbits of s -> -s, s -> p s on 1 .. N-1 (mod N)"""
    seen = np.zeros(N, bool); reps, wts = [], []
    for s in range(1, N):
        if not seen[s]:
            orb, t = set(), s
            while t not in orb:
                orb.add(t); orb.add((-t) % N); t = p * t % N
            for t in orb:
                seen[t] = True
            reps.append(s); wts.append(len(orb))
    return np.array(reps, np.int64), np.array(wts, np.int64)


def stretch(p, k):
    """S of every oscillator state (one per orbit), the core loop of ../threshold/survey.py"""
    F = fieldp.Field(p, k); q = p ** k; N = q - 1
    D = np.full(q, -1, np.int64); w = np.arange(q); ok = (w != 0) & (w != F.one)
    D[ok] = (F.lg[F.one_minus[ok]] - F.lg[ok]) % N
    reps, wts = orbits(N, p)
    assert wts.sum() == q - 2
    R = np.exp(2j * np.pi * np.arange(N) / N); Dok = D[ok]
    B = max(1, min(512, (1 << 22) // q)); S = np.zeros(len(reps)); worst0 = 0.0
    for i in range(0, len(reps), B):
        ss = reps[i:i + B]
        ph = np.zeros((len(ss), q), complex)
        ph[:, ok] = R[(ss[:, None] * Dok[None, :]) % N]
        G = np.abs(scipy.fft.fftn(ph.reshape((len(ss),) + (p,) * k), axes=tuple(range(1, k + 1)), workers=3).reshape(len(ss), q))
        worst0 = max(worst0, float(np.abs(G[:, 0] - 1).max()))          # |Phi(0)| = 1 exactly
        S[i:i + B] = G[:, 1:].sum(axis=1)
    return reps, wts, (3 + S) / q, worst0


def turn(p, k):
    """S of every Hecke state (one per orbit), by ../hecke/hecke_formula.py"""
    FF = hf.FastField(p, k)
    tau, S0, d, kofr = hf.torus(FF)
    q = p ** k
    reps, wts = orbits(q + 1, p)
    assert wts.sum() == q
    S, K0 = hf.s_values(FF, kofr, reps)
    return reps, wts, np.asarray(S, float), float(np.abs(K0 - 1).max())   # |K(0)| = 1 exactly


def read_table(path, col_q, col_val):
    """{q: value} from a survey output table (rows that start with q)"""
    out = {}
    for line in open(path, encoding="utf-8"):
        f = line.split()
        if len(f) > max(col_q, col_val) and f[0].isdigit():
            try:
                out[int(f[col_q])] = float(f[col_val])
            except ValueError:
                pass
    return out


def main():
    below_normal()
    KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    out = open(os.path.join(HERE, "blocks_out.txt"), "w", encoding="utf-8")
    vals = open(os.path.join(HERE, "block_values.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    vals.write("# k face s weight S   (face + = oscillator state of the split torus, - = Hecke state of the non-split torus;"
               " one character s per orbit of s -> -s, s -> 3s; weight = orbit size)\n")
    # the face pages' own surveys, for the cross-checks (columns: q p k states losers min_ratio ...)
    st_tab = read_table(os.path.join(TQ, "threshold", "survey_10999_out.txt"), 0, 5)
    tu_tab = read_table(os.path.join(TQ, "hecke", "hecke_formula_survey_out.txt"), 0, 5)
    t0 = time.time()
    say(f"one cycle on k qutrits, q = 3^k, k = 1 .. {KMAX}: every one-line eigenstate of the split torus (+) and the non-split"
        " torus (-)")
    say("rho = S / sqrt(q);  ratio = S / Haar mean;  the Haar mean is 2 Gamma(q/2 + 1)/(sqrt(pi) Gamma(q/2 + 1/2))")
    say(f"{'k':>2} {'q':>6} {'face':>4} {'states':>6} {'orbits':>6}  {'min S':>12} {'max S':>12}  {'min rho':>9} {'max rho':>9}"
        f"  {'min ratio':>9} {'losers':>6}  {'check':>8}")
    checks = []
    for k in range(1, KMAX + 1):
        q = P ** k; H = haar_mean(q)
        for face, fn in (("+", stretch), ("-", turn)):
            reps, wts, S, err0 = fn(P, k)
            for s, w, v in zip(reps, wts, S):
                vals.write(f"{k} {face} {int(s)} {int(w)} {v:.15g}\n")
            vals.flush()
            r = S / H; lose = int(wts[r <= 1].sum())
            tab = st_tab if face == "+" else tu_tab
            if q in tab:
                ok = abs(round(float(r.min()), 6) - tab[q]) <= 1.5e-6
                chk = f"{'agrees' if ok else 'DIFFERS'}"
                checks.append(ok)
            else:
                chk = "new"
            checks.append(err0 < 1e-7)
            say(f"{k:2d} {q:6d} {face:>4} {int(wts.sum()):6d} {len(reps):6d}  {S.min():12.8f} {S.max():12.8f}  "
                f"{S.min() / math.sqrt(q):9.6f} {S.max() / math.sqrt(q):9.6f}  {r.min():9.6f} {lose:6d}  {chk:>8}"
                f"   [{time.time() - t0:.0f} s]")
            if face == "+" and k in (9, 10):
                Mmin = (q * S.min() - 3) / ((q - 1) * math.sqrt(q))
                want = {9: 0.84595, 10: 0.84719}[k]
                ok = abs(round(Mmin, 5) - want) < 1e-9
                checks.append(ok)
                say(f"      the stretch's exhaustive minimum M = (q S - 3)/((q - 1) sqrt q) = {Mmin:.6f};  "
                    f"../TORUS_RESULT.md check E has {want}: {'agrees' if ok else 'DIFFERS'}")
    say()
    say("checks: |Phi(0)| = 1 and |K(0)| = 1 to 1e-7 at every size; min S/Haar agrees with the face pages' surveys to 6 decimals"
        " where they cover the size (k <= 8); the stretch minima at 9 and 10 agree with TORUS_RESULT.md")
    say(f"all checks passed: {all(checks)}   [{time.time() - t0:.0f} s]")
    assert all(checks)


if __name__ == "__main__":
    main()
