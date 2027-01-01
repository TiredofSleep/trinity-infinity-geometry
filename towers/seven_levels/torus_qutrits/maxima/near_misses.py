"""near_misses.py -- how close the supersingular cubic-phase states come to a Wigner zero, prime by prime (2027-01-01)

LINES.md, "Dead ends and limits", on Brayden's question whether the primes below 19 have something the later ones lack.
For each supersingular curve y^2 = x^3 + Ax + B over F_p with p = 1 mod 3 (one per orbit {(u^4 A, u^6 B)}, in the cube
class m = 1, since the other two classes give the same numbers) and every b in F_p^3, let

    D(b) = sum_c T(b,c)^2,

a nonnegative integer that is 0 exactly at the zeros.  By Parseval its mean over b is exactly p - 1.  It is computed as
D(b) = p^-3 sum_(k != 0) |Phi_k(b)|^2, with Phi_k(b) = sum_z w^(k(2 f3(z) + b.z)) = p sum_c T(b,c) w^(kc).

Checks: D is an integer at every b; its mean is p - 1; D(0) = 2(p - 1), as Lemma 5(i) gives when chi(2) t_chi is a
cube root of unity; the zero counts are those of lines.py; at each nearest miss, T is recounted directly.  Also: every
residue of 7, 13 and 19 mod 4, 5, 8 and 9 recurs among the later primes.

Run from this folder:  python -I -B -X utf8 near_misses.py   (writes near_misses_out.txt; below-normal priority, one
process; about 3 minutes)
"""
import os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as Ln
from torus_lib import below_normal
from ccz import grid, index, poly_eval

PRIMES = (7, 13, 19, 31, 37, 43, 61, 67, 73, 79, 97)
ZEROS = {(7, 1, 0): 48, (7, 3, 0): 54, (13, 1, 4): 30, (13, 4, 6): 36, (19, 2, 16): 18}   # from lines.py; all others 0


def D_table(F, X, p):
    """D(b) for every b in C order; F = 2 f3 on the grid"""
    Fg = F.reshape(p, p, p)
    D = np.zeros(p ** 3)
    for k in range(1, p):
        G = np.fft.fftn(np.exp(2j * np.pi * (k * Fg % p) / p)).ravel()   # G[xi] = sum_z w^(k F(z)) w^(-xi.z)
        D += np.abs(G[index(-k * X, p)]) ** 2                             # Phi_k(b) = G[-k b]
    return D / p ** 3


def T_row(F, X, b, p):
    """T(b, c) for every c, from a direct count (a_p = 0)"""
    N = np.bincount((F + X @ b) % p, minlength=p)
    T = (N - p * p) / p
    assert np.allclose(T, np.round(T))
    return np.round(T).astype(int)


def main():
    below_normal()
    t00 = time.time()
    out = []

    def say(s=""):
        print(s, flush=True)
        out.append(s)

    say("near_misses.py -- how close the supersingular cubic-phase states come to a Wigner zero (2027-01-01)")
    say("D(b) = sum_c T(b,c)^2 >= 0, with equality exactly at the zeros; over b its mean is p - 1")
    say("")
    ok = True
    summary = []
    for p in PRIMES:
        t0 = time.time()
        X = grid(p, 3)
        reps = Ln.orbit_reps(p, lambda A, B: Ln.ap_of(A, B, p) == 0)
        say(f"p = {p}: {len(reps)} supersingular curves up to (u^4 A, u^6 B)")
        mins, sds, dips, with_zeros = [], [], [], 0
        for A, B in reps:
            F = 2 * poly_eval(Ln.weier(A, B, 1), X, p) % p
            D = D_table(F, X, p)
            Dr = np.round(D)
            good = np.abs(D - Dr).max() < 1e-6 and abs(D.mean() - (p - 1)) < 1e-6 and int(Dr[0]) == 2 * (p - 1)
            rest = Dr[1:]                                                 # b != 0; index 0 is b = 0
            zeros = int((rest == 0).sum())
            good &= zeros == ZEROS.get((p, A, B), 0)
            i = 1 + int(np.argmin(np.where(rest > 0, rest, np.inf)))
            Tm = T_row(F, X, X[i], p)
            good &= int((Tm ** 2).sum()) == int(Dr[i])
            ok &= bool(good)
            sd = float(D.std())
            mins.append(int(Dr[i])); sds.append(sd / np.sqrt(p)); dips.append((p - 1) / sd); with_zeros += zeros > 0
            say(f"    A={A:2d} B={B:2d} j={Ln.jinv(A, B, p):2d}: zeros {zeros:3d}; nearest miss D = {int(Dr[i]):2d} "
                f"= {Dr[i] / (p - 1):.3f} (p - 1), with {int((Tm != 0).sum())} of the {p} slices off trace 0; "
                f"sd {sd / np.sqrt(p):.3f} sqrt p; zero is {(p - 1) / sd:.2f} sd below the mean; checks {bool(good)}")
        say(f"    [{time.time() - t0:.0f} s]")
        summary.append((p, with_zeros, len(reps), min(mins), max(mins), min(sds), max(sds), min(dips), max(dips)))
    say("")
    say("Summary: p, curves with zeros, nearest miss D (over the curves), sd / sqrt p, (p - 1) / sd")
    for p, wz, n, m0, m1, s0, s1, d0, d1 in summary:
        say(f"  p = {p:2d}: zeros on {wz} of {n}; nearest miss {m0}" + (f" to {m1}" if m1 > m0 else "")
            + f"; sd {s0:.2f} to {s1:.2f} sqrt p; a zero is {d0:.2f} to {d1:.2f} sd below the mean")
    early, later = (7, 13, 19), PRIMES[3:]
    rec = all({q % m for q in early} <= {q % m for q in later} for m in (4, 5, 8, 9))
    say(f"every residue of 7, 13 and 19 mod 4, 5, 8 and 9 recurs among {later[0]} to {later[-1]}: {rec}")
    ok &= rec
    say(f"all checks hold: {ok}   [{time.time() - t00:.0f} s]")
    if not sys.argv[1:]:
        with open(os.path.join(HERE, "near_misses_out.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
