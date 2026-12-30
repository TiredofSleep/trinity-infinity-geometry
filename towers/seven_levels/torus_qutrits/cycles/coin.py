"""coin.py -- the other face and the edge (Theorem C', 2026-12-30).

Theorem C (theorem_c.py) found the types of n qutrits whose one-line eigenstates all win.  This sorts every type into three
kinds, the coin's two sides and its edge:
    all win    every one-line eigenstate beats the Haar mean: n+, n-, (n-1)+ 1+, (n-1)- 1+   (Theorem C, n >= 7);
    mixed      some win and some lose: for n >= 8 exactly (n-1)+ 1- and (n-1)- 1-, where the states that carry the strange
               qutrit win and the other two thirds lose;
    all lose   every one-line eigenstate loses: every other type, for every n >= 8.
Inputs: block_values.txt (blocks.py), majorant_coefficients.txt (majorant.py), ../minorant_coefficients.txt.
Part 1 counts the three kinds for n = 1 .. 10 from the block values.  Part 2 proves 'all lose' and 'mixed' for every n >= 8.
With s_k = the largest S / sqrt(3^k) over one-line states of a cycle of length k (either face), a type is all lose as soon as
prod s_k < sqrt(2/pi), since H(3^n) > sqrt(2/pi) 3^(n/2) (Wendel).  Exact rationals where a certificate enters; computed block
values enter with a margin of 1e-9 added in the safe direction.
Run from this folder:  python -I -B -X utf8 coin.py      (writes coin_out.txt; below-normal priority)"""
import math, os, sys, time
from fractions import Fraction
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
sys.path.insert(0, TQ); sys.path.insert(0, HERE)
from torus_lib import below_normal, haar_mean, read_minorant, PI_LO
from majorant import read_coefficients, certify_majorant, sqrt_lo, sqrt_hi, PI_HI, Q1
from theorem_c import types, name

KMAX = 10


def up(x):
    """a rational just above the float x (computed block values, in the safe direction)"""
    return Fraction(x).limit_denominator(10 ** 12) + Fraction(1, 10 ** 9)


def main():
    below_normal()
    out = open(os.path.join(HERE, "coin_out.txt"), "w", encoding="utf-8")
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
    ok_all = True

    say("PART 1. The three kinds, counted from the block values (one-line eigenstates only)")
    say(f"{'n':>3} {'types':>6} {'all win':>8} {'mixed':>6} {'all lose':>9}   the mixed types (when few)")
    kinds = {}
    for n in range(1, KMAX + 1):
        H = haar_mean(3 ** n)
        win, mixed, lose = [], [], []
        for cyc in types(n):
            v = np.array([1.0]); w = np.array([1], np.int64)
            for kb in cyc:
                v = (v[:, None] * vals[kb][None, :]).ravel(); w = (w[:, None] * wts[kb][None, :]).ravel()
            r = v / H
            nl, tot = int(w[r <= 1].sum()), int(w.sum())
            row = (name(cyc), nl, tot)
            (win if nl == 0 else lose if nl == tot else mixed).append(row)
        kinds[n] = (win, mixed, lose)
        shown = ", ".join(f"{x[0]} ({x[1]} of {x[2]} lose)" for x in mixed) if len(mixed) <= 6 else ""
        say(f"{n:3d} {len(win) + len(mixed) + len(lose):6d} {len(win):8d} {len(mixed):6d} {len(lose):9d}   {shown}")
        if 0 < len(lose) <= 3:
            say(f"{'':41s}every one-line state loses in: " + ", ".join(x[0] for x in lose))
    norm = lambda names: sorted(" ".join(sorted(x.split())) for x in names)
    agree = True
    for n in range(8, KMAX + 1):
        win, mixed, lose = kinds[n]
        agree &= norm([x[0] for x in win]) == norm([f"{n}+", f"{n}-", f"{n - 1}+ 1+", f"{n - 1}- 1+"])
        agree &= norm([x[0] for x in mixed]) == norm([f"{n - 1}+ 1-", f"{n - 1}- 1-"])
        agree &= all(3 * x[1] == 2 * x[2] for x in mixed)             # exactly two thirds lose
    ok_all &= agree
    say(f"at n = 8 .. {KMAX}: all win = the four, mixed = (n-1)+ 1- and (n-1)- 1- with exactly two thirds losing, "
        f"the rest all lose: {agree}   [{time.time() - t0:.0f} s]")
    say()

    say("PART 2. The proof for every n >= 8")
    s = {k: max(vals[(k, "+")].max(), vals[(k, "-")].max()) / math.sqrt(3 ** k) for k in range(1, KMAX + 1)}
    say("s_k = the largest S / sqrt(3^k) over the one-line states of a cycle of length k, either face (computed):")
    say("    " + ", ".join(f"s_{k} = {s[k]:.6f}" for k in range(1, KMAX + 1)))
    bF = read_coefficients(os.path.join(HERE, "majorant_coefficients.txt"))
    cM = certify_majorant(bF, Q1, sturm=False)
    okM = cM["bern_ok"] and cM["R0"] > 0
    ok_all &= okM
    B11 = cM["lhs"]
    say(f"    k >= 11: the majorant (Bernstein re-check on {cM['pieces']} pieces: {cM['bern_ok']}) gives s_k <= {float(B11):.8f}")
    S = {k: up(s[k]) for k in s}
    s_ge = lambda k0: max([S[k] for k in range(k0, KMAX + 1)] + [B11])
    s4, s6, s7 = s_ge(4), s_ge(6), s_ge(7)
    c2pi = 2 / PI_HI                                                  # (sqrt(2/pi))^2 > 2/PI_HI: compare squares below it
    say(f"    so s_k <= {float(s4):.6f} for every k >= 4, <= {float(s6):.6f} for k >= 6, <= {float(s7):.6f} for k >= 7")
    say(f"A type with prod s_k < sqrt(2/pi) = {math.sqrt(2 / math.pi):.6f} has every one-line state losing, since "
        "H(3^n) > sqrt(2/pi) 3^(n/2).")
    say()
    st1 = (s4 * s4) ** 2 < c2pi
    say(f"(1) Two cycles of length >= 4:  prod <= s_(>=4)^2 = {float(s4) ** 2:.6f}:  below: {st1}")
    # cycles of length <= 3 cost at least the rate r per qutrit:  r = max(s_1, s_2^(1/2), s_3^(1/3))
    say("(2) One cycle of length a >= 4, the rest m >= 3 qutrits in cycles of length <= 3.  Each such cycle has s_k <= r^k with")
    say(f"    r = max(s_1, s_2^(1/2), s_3^(1/3)) = {max(s[1], s[2] ** 0.5, s[3] ** (1 / 3)):.6f}, so the rest gives at most r^3 =")
    say(f"    max(s_1^3, s_2^(3/2), s_3) = {max(s[1] ** 3, s[2] ** 1.5, s[3]):.6f}.")
    st2 = all(x < c2pi for x in ((s4 * S[1] ** 3) ** 2, s4 ** 2 * S[2] ** 3, (s4 * S[3]) ** 2))
    say(f"    prod <= s_(>=4) r^3 = {float(s4) * max(s[1] ** 3, s[2] ** 1.5, s[3]):.6f}:  below: {st2}")
    st3 = (s6 * max(S[2], S[1] ** 2)) ** 2 < c2pi
    say("(3) One cycle of length a >= 4, the rest m <= 2 qutrits: since n >= 8, a >= 6.  m = 0 is n+/-, m = 1 is (n-1)+/- 1+/-")
    say(f"    (step 5 and Theorem C).  m = 2 is one 2-cycle or two 1-cycles: prod <= s_(>=6) max(s_2, s_1^2) = "
        f"{float(s6) * max(s[2], s[1] ** 2):.6f}:  below: {st3}")
    st4 = S[1] ** 16 < c2pi and S[2] ** 8 < c2pi and S[3] ** 16 < c2pi ** 3
    say(f"(4) Every cycle of length <= 3: prod <= r^n <= r^8 = {max(s[1], s[2] ** 0.5, s[3] ** (1 / 3)) ** 8:.6f}:  below: {st4}")
    say("    The case list is complete: two cycles of length >= 4 (1); exactly one, with m >= 3 (2) or m <= 2 (3); none (4).")
    say()
    # (5) the mixed types: (k)+/- 1-, k = n - 1 >= 7
    v1m = np.sort(np.repeat(vals[(1, "-")], wts[(1, "-")]))
    strange = 5 / 3
    small = float(v1m[0])
    st5a = bool(abs(v1m[2] - strange) < 1e-12 and abs(v1m[0] - v1m[1]) < 1e-12 and v1m[1] < strange)
    rho_s = up(small / math.sqrt(3))
    st5b = (s7 * rho_s) ** 2 < c2pi
    aF = read_minorant(os.path.join(TQ, "minorant_coefficients.txt"))
    a0 = aF[0]; C = sum((2 * j + 1) * abs(aF[j]) for j in range(1, len(aF)))
    u1 = 1 / sqrt_lo(Fraction(Q1))
    L = Fraction(Q1 - 1, Q1) * a0 - C * u1
    R = Fraction(3, 5) * sqrt_hi((2 * (3 + Fraction(1, Q1))) / PI_LO)
    st5c = L > R and all((5 / 3) * vals[(k, f)].min() > haar_mean(3 ** (k + 1)) for k in range(7, KMAX + 1) for f in "+-")
    say(f"(5) The mixed types (n-1)+/- 1-, n >= 8.  The 1- cycle's three one-line states have S = 5/3 (the strange state) and")
    say(f"    {small:.8f} twice: {st5a}.  The strange ones win for every state phi of the big cycle (Theorem C, step (b): computed")
    say(f"    at lengths 7 .. 10, the minorant from 11 on, {float(L):.6f} > {float(R):.6f}): {st5c}.  The other two lose for every")
    say(f"    phi: prod <= s_(>=7) x {small / math.sqrt(3):.6f} = {float(s7) * small / math.sqrt(3):.6f}:  below: {st5b}.")
    say("    So exactly one third of these types' one-line states win.")
    ok_all &= st1 and st2 and st3 and st4 and st5a and st5b and st5c
    say()
    say(f"Theorem C' (n >= 8): four types all win, the two (n-1)+/- 1- are mixed, every other type all loses.  "
        f"all steps hold: {ok_all}   [{time.time() - t0:.0f} s]")
    assert ok_all


if __name__ == "__main__":
    main()
