"""theorem_c.py -- which cycle types of n qutrits have every one-line eigenstate beating the Haar mean (2026-12-29).

Inputs: block_values.txt (blocks.py: every one-line eigenstate of one cycle on k = 1 .. 10 qutrits, both faces), the stretch
page's saved minorant ../minorant_coefficients.txt, and majorant_coefficients.txt (majorant.py).
By the product rule (THEOREM_C.md, step 1, checked by structure_check.py), the one-line eigenstates of a type are the
products of one-line states of its cycles, and S = sum|W| multiplies.  So every one-line eigenstate of the type beats the Haar
mean H(3^n) exactly when the product of the cycles' smallest values does:  prod_b m_b > H(3^n).
Part 1 lists every type for n = 1 .. 10 from the block values.  Part 2 is the proof for every n >= 7, step by step.
Part 3 is the corollary for whole eigenspaces.  Each inequality is checked: exactly, with rational bounds, where a certificate
enters; in floating point, with its margin printed, where a computed block value enters.
Run from this folder:  python -I -B -X utf8 theorem_c.py      (writes theorem_c_out.txt; below-normal priority)"""
import math, os, sys, time
from fractions import Fraction
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
sys.path.insert(0, TQ); sys.path.insert(0, HERE)
from torus_lib import below_normal, haar_mean, read_minorant, certify_minorant, PI_LO
from majorant import read_coefficients, certify_majorant, sqrt_lo, sqrt_hi, PI_HI, Q1

KMAX = 10


def partitions(n, maxpart=None):
    maxpart = n if maxpart is None else maxpart
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def types(n):
    for a in range(n, -1, -1):
        for alpha in partitions(a):
            for beta in partitions(n - a):
                yield [(k, "+") for k in alpha] + [(k, "-") for k in beta]


def name(cyc):
    return " ".join(f"{k}{s}" for k, s in cyc)


def main():
    below_normal()
    out = open(os.path.join(HERE, "theorem_c_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    t0 = time.time()
    vals, wts = {}, {}
    for line in open(os.path.join(HERE, "block_values.txt"), encoding="utf-8"):
        if line.startswith("#"):
            continue
        k, f, s, w, S = line.split()
        vals.setdefault((int(k), f), []).append(float(S)); wts.setdefault((int(k), f), []).append(int(w))
    for key in vals:
        vals[key] = np.array(vals[key]); wts[key] = np.array(wts[key], np.int64)
        k, f = key
        assert wts[key].sum() == (3 ** k - 2 if f == "+" else 3 ** k)
    mn = {key: float(v.min()) for key, v in vals.items()}
    rho = {key: mn[key] / math.sqrt(3 ** key[0]) for key in vals}

    say("PART 1. Every signed cycle type of n qutrits, n = 1 .. 10, from the block values (one-line eigenstates only)")
    say("ratio = S / Haar mean.  A type 'wins' when every one of its one-line eigenstates has ratio > 1.")
    winners, allneg = {}, {}
    for n in range(1, KMAX + 1):
        H = haar_mean(3 ** n)
        rows = []
        for cyc in types(n):
            v = np.array([1.0]); w = np.array([1], np.int64)
            for kb in cyc:
                v = (v[:, None] * vals[kb][None, :]).ravel(); w = (w[:, None] * wts[kb][None, :]).ravel()
            r = v / H
            rows.append((name(cyc), int(w.sum()), int(w[r <= 1].sum()), float(r.min()), float(r.max()), len(cyc)))
        win = [x for x in rows if x[2] == 0]
        nonewin = [x for x in rows if x[4] <= 1]
        best = max(rows, key=lambda x: x[4])
        winners[n] = [x[0] for x in win]
        say(f"n = {n:2d}: {len(rows):3d} types; every one-line state wins in {len(win)}: "
            + ", ".join(f"{x[0]} ({x[1]} states, min ratio {x[3]:.4f})" for x in sorted(win, key=lambda x: (x[5], x[0]))))
        mixed = [x for x in rows if x[2] > 0 and x[4] > 1]
        say(f"        every one-line state loses in {len(nonewin)} types;  the best one-line state of any type: "
            f"ratio {best[4]:.4f} ({best[0]})")
        if 4 <= n and len(mixed) <= 8:
            say(f"        winners and losers both in {len(mixed)}: " + ", ".join(f"{x[0]} ({x[2]} of {x[1]} lose)" for x in mixed))
        allneg[n] = [x[0] for x in win if "+" not in x[0]]
        if n <= 3:
            for x in sorted(rows, key=lambda x: (x[5], x[0])):
                say(f"          {x[0]:12s} {x[1]:4d} states, {x[2]:4d} lose, ratio {x[3]:.4f} .. {x[4]:.4f}")
    say(f"   [{time.time() - t0:.0f} s]")
    say()

    say("PART 2. The proof for every n >= 7: exactly four types win, (n,+), (n,-), (n-1,+)(1,+) and (n-1,-)(1,+)")
    say("Notation: rho_b = (smallest S of cycle b) / sqrt(3^k).  Wendel's inequality (stretch page, Theorem 4) gives")
    say("sqrt(2Q/pi) < H(Q) < sqrt(2(Q+1)/pi).  Every pure state has sum|W| <= sqrt(d), so every rho_b <= 1.")
    say()
    ok_all = True
    say("(a) One cycle, (n, +) and (n, -): every oscillator state beats the Haar mean at every odd prime power from 79 on")
    say("    (../threshold/THRESHOLD.md) and every Hecke state from 59 on (../hecke/HECKE_RESULT.md); 3^7 = 2187.  Here, for")
    say("    the sizes computed: " + ", ".join(f"{k}{f} min ratio {mn[(k, f)] / haar_mean(3 ** k):.4f}"
                                          for k in range(7, KMAX + 1) for f in "+-"))
    ok_all &= all(mn[(k, f)] > haar_mean(3 ** k) for k in range(7, KMAX + 1) for f in "+-")
    say()
    say("(b) One cycle of length k = n - 1 beside one strange qutrit, (k, +/-)(1, +).  The strange qutrit is the only one-line")
    say("    eigenstate of (1, +), with S = 5/3, so the type's states are phi x strange with S = (5/3) S(phi).")
    for k in range(6, KMAX + 1):
        for f in "+-":
            r = (5 / 3) * mn[(k, f)] / haar_mean(3 ** (k + 1))
            ok_all &= r > 1
            say(f"    k = {k:2d}, face {f}: (5/3) min S / H(3^{k + 1}) = {r:.6f} > 1: {r > 1}   (computed block values)")
    aF = read_minorant(os.path.join(TQ, "minorant_coefficients.txt"))
    cm = certify_minorant(aF, 10800)                               # the polynomial part, P < |t| on [-2, 2]
    a0 = aF[0]; C = sum((2 * j + 1) * abs(aF[j]) for j in range(1, len(aF)))
    u1 = 1 / sqrt_lo(Fraction(Q1))                                 # >= 1/sqrt(q1)
    L = Fraction(Q1 - 1, Q1) * a0 - C * u1
    R = Fraction(3, 5) * sqrt_hi((2 * (3 + Fraction(1, Q1))) / PI_LO)
    okb = cm["roots_in"] == 0 and cm["Q0"] > 0 and cm["bern_ok"] and L > R
    ok_all &= okb
    say(f"    k >= 11: the stretch page's minorant (P < |t| re-checked: Sturm {cm['roots_in']} roots, Bernstein {cm['bern_ok']})")
    say(f"    bounds every state of either face: rho >= ((q-1)/q) a0 - C/sqrt(q) (both faces obey the rung bound (2j+1) sqrt q).")
    say(f"    It is enough that rho > (3/5) sqrt(2(3 + 1/q)/pi); the left side rises with q and the right side falls, and at")
    say(f"    q1 = 3^11: {float(L):.8f} > {float(R):.8f}: {L > R}   (exact rationals, a0 = {float(a0):.6f}, C = {float(C):.6f})")
    say()
    say("(c) Every other type has a losing one-line state: the product of its cycles' worst states.")
    bF = read_coefficients(os.path.join(HERE, "majorant_coefficients.txt"))
    cM = certify_majorant(bF, Q1, sturm=False)
    okM = cM["bern_ok"] and cM["R0"] > 0 and cM["lhs"] < cM["rhs"]
    ok_all &= okM
    ustar_data = max(rho[(k, f)] for k in range(2, KMAX + 1) for f in "+-")
    karg = max(((k, f) for k in range(2, KMAX + 1) for f in "+-"), key=lambda kf: rho[kf])
    B11 = cM["lhs"]
    ustar = max(Fraction(ustar_data).limit_denominator(10 ** 12) + Fraction(1, 10 ** 9), B11)
    say(f"    u* = the largest rho_b over cycles of length >= 2.  Length 2 .. 10 (computed): {ustar_data:.6f} (at {karg[0]}{karg[1]}).")
    say(f"    Length >= 11: the majorant (Q > |t| re-checked by Bernstein on {cM['pieces']} pieces: {cM['bern_ok']}) bounds every")
    say(f"    state, not only the worst: rho <= b0 + C'/sqrt(q) + 3/q^(3/2) <= {float(B11):.8f} from q1 = 3^11 on.")
    say(f"    So u* <= {float(ustar):.8f}.")
    c1 = Fraction(25, 27) ** 7 < 2 / PI_HI
    c2 = ustar ** 4 < 2 / PI_HI                                     # u*^2 < sqrt(2/pi)
    c3 = ustar * Fraction(25, 27) < Fraction(27, 25) * Fraction(25, 27) * sqrt_lo(2 / PI_HI) and ustar ** 2 * Fraction(625, 729) < 2 / PI_HI
    r1m = rho[(1, "-")]
    c4 = ustar ** 2 * Fraction(149, 100) ** 2 / 3 < 2 / PI_HI and r1m < 1.49 / math.sqrt(3)
    ok_all &= c1 and c2 and c3 and c4
    say(f"    (c1) all n >= 7 cycles of length 1: product <= (5/(3 sqrt 3))^n <= (25/27)^(7/2) = {(25 / 27) ** 3.5:.6f} "
        f"< sqrt(2/pi) = {math.sqrt(2 / math.pi):.6f}: {c1}")
    say(f"    (c2) two cycles of length >= 2: product <= u*^2 = {float(ustar) ** 2:.6f} < sqrt(2/pi): {c2}")
    say(f"    (c3) one cycle of length >= 2 and two or more of length 1 (each rho <= 5/(3 sqrt 3)): product <= u* (25/27) = "
        f"{float(ustar) * 25 / 27:.6f} < sqrt(2/pi): {c3}")
    say(f"    (c4) one cycle of length n - 1 >= 2 and one (1, -): product <= u* rho(1,-) <= u* (1.49/sqrt 3) = "
        f"{float(ustar) * 1.49 / math.sqrt(3):.6f} < sqrt(2/pi): {c4}   (rho(1,-) = {r1m:.6f})")
    say("    In each case the product of the worst states has S <= (bound) 3^(n/2) < sqrt(2/pi) 3^(n/2) < H(3^n).")
    say("    The types left are (n, +/-), one cycle, and (n-1, +/-)(1, +): (a) and (b).")
    say()
    norm = lambda names: sorted(" ".join(sorted(x.split())) for x in names)       # the same type, whatever the order
    agree = all(norm(winners[n]) == norm([f"{n}+", f"{n}-", f"{n - 1}+ 1+", f"{n - 1}- 1+"]) for n in range(7, KMAX + 1))
    ok_all &= agree
    say(f"Part 1 at n = 7 .. {KMAX} finds exactly these four types: {agree}")
    say()
    say("PART 3. Every eigenvector, not only the one-line ones.  A + cycle of length k also has the plane E (EDGE_RESULT.md),")
    say("which holds |0>.  Every eigenspace with an E factor holds a product vector |0> x (vectors of the other cycles), with")
    say("S <= 1 * 3^((n-k)/2) <= 3^((n-1)/2) < sqrt(2/pi) 3^(n/2) < H(3^n), since 1/3 < 2/pi.  So a type has every eigenvector")
    say("beating the Haar mean exactly when it has no + cycle and every one-line state wins.")
    c5 = Fraction(1, 3) < 2 / PI_HI
    ok_all &= c5
    for n in range(1, KMAX + 1):
        say(f"    n = {n:2d}: {allneg[n] if allneg[n] else 'none'}")
    agree3 = all(allneg[n] == [] for n in (1, 2)) and all(allneg[n] == [f"{n}-"] for n in range(3, KMAX + 1))
    ok_all &= agree3
    say(f"    so: from 3 qutrits on, exactly one type, the cyclic torus (n, -) of order 3^n + 1, has every eigenvector beating")
    say(f"    the Haar mean (n <= 10 here; n >= 7 by Part 2, whose four types include only one without a + cycle): {agree3}")
    say()
    say(f"all steps hold: {ok_all}   [{time.time() - t0:.0f} s]")
    assert ok_all


if __name__ == "__main__":
    main()
