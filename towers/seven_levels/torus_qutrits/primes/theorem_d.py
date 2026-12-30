"""theorem_d.py -- every odd prime: which tori of n qudits of prime size p win (Theorem D, 2026-12-30).

Inputs: prime_blocks_summary.txt (prime_blocks.py: the smallest and largest S of every one-cycle block with p >= 5 and
p^k < 9500, both faces, and seven larger sizes); ../cycles/majorant_coefficients.txt (the ceiling, re-checked here by
Bernstein); ququint_minorant_coefficients.txt (the floor for cycles on 9 or more ququints, re-checked here by Bernstein); the
face pages' surveys ../threshold/survey_10999_out.txt and ../hecke/hecke_formula_survey_out.txt (the losing single sizes).

By the product rule a type's best one-line state is the product of its cycles' best states, and its worst is the product
of their worst.  So a type is 'all win' iff prod(min rho) beats h_n = H(p^n)/p^(n/2), 'all lose' iff prod(max rho) does not,
and 'mixed' otherwise; rho = S/sqrt(q) for a block of size q.  Every one-line state of a block of size q obeys
rho <= X(q) = b0 + C'/sqrt(q) + 3/q^(3/2) (the ceiling), and h_n > sqrt(2/pi) (Wendel).
  Part 1  the inputs, and their checks
  Part 2  (a): for p >= 5 no type of two or more cycles has every one-line state winning, at any n
  Part 3  (b): every eigenvector
  Part 4  one-qudit passengers: rho above (3/8) sqrt(2 pi) only at p = 3 and p = 5
  Part 5  the edge (mixed types) at every prime p >= 5 and every n: computed below N_p, argued from N_p on, and at p = 5
          the two lasting types closed by the floor
  Part 6  the three kinds for p = 5, 7, 11 and 13, and the fraction of winners in the ququint edge, for every n
  Part 7  the sorting for every n from 5 on
Computed values enter with a relative margin of 1e-9 in the safe direction; certificate comparisons are exact.
Run from this folder:  python -I -B -X utf8 theorem_d.py      (writes theorem_d_out.txt; a minute or two)"""
import math, os, sys, time
from fractions import Fraction
import numpy as np
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
CYC = os.path.join(TQ, "cycles")
sys.path.insert(0, CYC); sys.path.insert(0, TQ); sys.path.insert(0, HERE)
from torus_lib import below_normal, haar_mean, PI_LO, read_minorant
from majorant import read_coefficients, certify_majorant, sqrt_lo, PI_HI, Q1
from theorem_c import types, name
import blocks
import ququint_minorant as qfloor

QC = 9500
EXTRA = [(5, 6), (5, 7), (5, 8), (7, 5), (7, 6), (11, 4), (13, 4)]
ROOT = math.sqrt(2 / math.pi)
THR = 3 / 8 * math.sqrt(2 * math.pi)
EPS = 1e-9
TIGHT = 1e-12


def read_summary():
    D = {}
    for line in open(os.path.join(HERE, "prime_blocks_summary.txt"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.split()
        D[(int(f[0]), int(f[1]), f[2])] = dict(q=int(f[3]), states=int(f[4]), mn=float(f[5]), mx=float(f[6]),
                                               smin=int(f[7]), smax=int(f[8]), wmax=int(f[9]), losers=int(f[10]))
    return D


def losing_sizes(path):
    """sizes q with at least one losing state, from a face page's survey table (columns q p k states losers ...)"""
    out, qmax = set(), 0
    for line in open(path, encoding="utf-8"):
        f = line.split()
        if len(f) > 5 and f[0].isdigit() and f[1].isdigit() and f[2].isdigit() and f[3].isdigit() and f[4].isdigit():
            qmax = max(qmax, int(f[0]))
            if int(f[4]) > 0:
                out.add(int(f[0]))
    return out, qmax


def main():
    below_normal()
    out = open(os.path.join(HERE, "theorem_d_out.txt"), "w", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); out.write(s + "\n"); out.flush()
    t0 = time.time()
    ok_all = True

    # ---------------------------------------------------------------- Part 1
    say("PART 1. The inputs")
    S = read_summary()
    missing = [(p, k) for p in primerange(5, QC) for k in range(1, 20) if p ** k < QC
               for f in "+-" if (p, k, f) not in S]
    missing += [(p, k) for p, k in EXTRA for f in "+-" if (p, k, f) not in S]
    say(f"prime_blocks_summary.txt: {len(S)} (p, k, face) lines; every p^k < {QC} with p >= 5 and the extra sizes {EXTRA}"
        f" present: {not missing}")
    ok_all &= not missing
    Lp, qp = losing_sizes(os.path.join(TQ, "threshold", "survey_10999_out.txt"))
    Lm, qm = losing_sizes(os.path.join(TQ, "hecke", "hecke_formula_survey_out.txt"))
    say(f"losing single sizes, stretch (survey to {qp}; none from 79 on, ../threshold/THRESHOLD.md): {sorted(Lp)}")
    say(f"losing single sizes, turn (survey to {qm}; none from 59 on, ../hecke/HECKE_RESULT.md):  {sorted(Lm)}")
    ok_all &= max(Lp) == 73 and max(Lm) == 53
    agree = all(((d["losers"] > 0) == (d["q"] in (Lp if f == "+" else Lm))) for (p, k, f), d in S.items() if d["q"] <= 10999)
    say(f"  each summary line's loser count agrees with these lists: {agree}")
    ok_all &= agree
    bF = read_coefficients(os.path.join(CYC, "majorant_coefficients.txt"))
    cM = certify_majorant(bF, Q1, sturm=False)
    b0 = bF[0]; Cp = sum((2 * j + 1) * abs(bF[j]) for j in range(1, len(bF)))
    okM = cM["bern_ok"] and cM["R0"] > 0 and Cp == cM["Cp"] and b0 == cM["b0"]
    ok_all &= okM
    say(f"the ceiling Q(t) >= |t| (degree {2 * (len(bF) - 1)}; Bernstein on {cM['pieces']} pieces: {cM['bern_ok']}):"
        f" b0 = {float(b0):.10f}, C' = {float(Cp):.10f}")
    Xc = {}
    def X(q):                                                       # exact rational ceiling for a block of size q
        if q not in Xc:
            s = sqrt_lo(Fraction(q))
            Xc[q] = b0 + Cp / s + Fraction(3) / (q * s)
        return Xc[q]
    Xf = lambda q: float(X(q)) * (1 + TIGHT)
    hc = {}
    def h(p, n):                                                    # H(p^n) / p^(n/2)
        if (p, n) not in hc:
            hc[(p, n)] = haar_mean(p ** n) / math.sqrt(p ** n)
        return hc[(p, n)]
    rho = lambda d, which: d[which] / math.sqrt(d["q"])
    say()

    # ---------------------------------------------------------------- Part 2
    say("PART 2. (a) For p >= 5, no type of two or more cycles has every one-line eigenstate beating the Haar mean")
    mu = {bk: rho(d, "mn") for bk, d in S.items()}
    kmu = max(mu, key=mu.get)
    XQ = X(QC)
    a1 = XQ ** 4 < 2 / PI_HI                                        # X(QC)^2 < sqrt(2/pi)
    a2 = Fraction(mu[kmu] * (1 + EPS)) < XQ
    say(f"  the largest smallest-rho of any computed block: {mu[kmu]:.6f}  (p = {kmu[0]}, k = {kmu[1]}, face {kmu[2]})")
    say(f"  every block of size >= {QC} has rho <= X({QC}) = {float(XQ):.6f}, and X({QC})^2 = {float(XQ) ** 2:.6f}"
        f" < sqrt(2/pi) = {ROOT:.6f}: {a1}")
    say(f"  so every block's smallest rho is at most {float(XQ):.6f} ({a2}), and the worst states of any two cycles multiply"
        " to less than sqrt(2/pi) < h_n.")
    ok_all &= a1 and a2
    say("  The single cycles: n+ has every one-line state winning iff p^n is off the stretch list, n- iff off the turn list.")
    say()

    # ---------------------------------------------------------------- Part 3
    say("PART 3. (b) Every eigenvector")
    b1 = Fraction(1, 5) < 2 / PI_HI
    say(f"  a + cycle's plane E holds |0>; with any product eigenvector v of the other cycles, S <= p^((n-1)/2) <"
        f" sqrt(2/pi) p^(n/2) since 1/p < 2/pi: {b1}.")
    say("  The cycles' eigenspaces of a type with no + cycle are all lines, so every eigenvector wins iff every one-line"
        " state does: by (a), only n- can, and it does iff p^n is off the turn list.")
    ok_all &= b1
    say()

    # ---------------------------------------------------------------- Part 4
    say(f"PART 4. One-qudit passengers: largest rho of a one-qudit torus state, against (3/8) sqrt(2 pi) = {THR:.6f}")
    s1 = {}
    for p in primerange(5, QC):
        cand = [(rho(S[(p, 1, f)], "mx"), f) for f in "+-"]
        s1[p] = max(cand)
    above = [p for p in s1 if s1[p][0] > THR * (1 - EPS)]
    say("  p = 3: the strange state, 5/(3 sqrt 3) = 0.962250 (both one-qutrit tori; ../cycles/THEOREM_C.md)")
    for p in above:
        d = S[(p, 1, s1[p][1])]
        say(f"  p = {p}: {s1[p][0]:.6f}, face {s1[p][1]}, S = {d['mx']:.12f} (the orbit of s = {d['smax']}, {d['wmax']} state(s))")
    rest = sorted(((s1[p][0], p, s1[p][1]) for p in s1 if p not in above), reverse=True)[:6]
    say("  the next largest: " + ", ".join(f"{v:.6f} (p = {p} {f})" for v, p, f in rest))
    big_ok = max(rho(d, "mx") for (p, k, f), d in S.items() if (p, k, f) != (5, 1, "-")) < THR * (1 - EPS)
    t2 = XQ ** 2 < Fraction(9, 32) * PI_LO                          # X(QC) < (3/8) sqrt(2 pi)
    say(f"  every other computed block (any k) stays below it: {big_ok};  every block of size >= {QC} too"
        f" (X({QC}) < (3/8) sqrt(2 pi), exact): {t2}")
    ok_all &= above == [5] and big_ok and t2
    say()

    # ---------------------------------------------------------------- Part 5
    say("PART 5. The edge: types of two or more cycles with some one-line state winning, every prime p >= 5")
    say(f"  For p >= {QC}: every block has rho <= X({QC}) and X({QC})^2 < sqrt(2/pi), so no such type has a winning state,"
        " at any n.")
    def sigma(p, k, f):
        d = S.get((p, k, f))
        if d is not None:
            r = rho(d, "mx"); return r * (1 + EPS), True, r
        return Xf(p ** k), False, None
    edge_all = {}; undecided = []; ties = []; params = {}; lose_close = (0.0, None)
    for p in primerange(5, QC):
        best = None
        for K in range(1, 40):
            XK = Xf(p ** K)
            if XK * XK >= ROOT * (1 - TIGHT):
                continue
            small = [(k, f) for k in range(1, K) for f in "+-"]
            sg = {c: sigma(p, *c)[0] for c in small}
            E = [c for c in small if XK * sg[c] >= ROOT * (1 - TIGHT)]
            single = max([sg[c] for c in small if c not in E], default=0.0)
            pair = max([sg[a] * sg[b] for a in small for b in small], default=0.0)
            if XK * max(single, pair) >= ROOT * (1 - TIGHT):
                continue
            r = max([sg[c] ** (1 / c[0]) for c in small], default=0.0)
            N = 2 if r == 0 else max(2, math.floor(math.log(ROOT) / math.log(r)) + 1)
            while r > 0 and r ** N >= ROOT * (1 - TIGHT):
                N += 1
            cand = (len(E), K, E, N, r)
            if best is None or len(E) < best[0]:
                best = cand
            if not E:
                break
        assert best is not None, p
        _, K, E, N, r = best
        params[p] = (K, E, N)
        found = []
        for n in range(2, N):
            hn = h(p, n)
            for cyc in types(n):
                if len(cyc) < 2:
                    continue
                up, comp, ex = 1.0, True, 1.0
                for (k, f) in cyc:
                    u, c, e = sigma(p, k, f); up *= u; comp &= c
                    if c:
                        ex *= e
                if up < hn * (1 - TIGHT):
                    if up / hn > lose_close[0]:
                        lose_close = (up / hn, (p, n, name(cyc)))
                    continue                                        # every one-line state loses
                if comp and ex * (1 - 2 * EPS * len(cyc)) > hn * (1 + TIGHT):
                    found.append((n, name(cyc), ex / hn))
                elif comp:
                    ties.append((p, n, name(cyc), ex / hn))
                else:
                    undecided.append((p, n, name(cyc)))
        # the exceptional types (one big cycle beside one exceptional small cycle) where the big block is computed
        for (kc, fc) in E:
            for a in range(K, 40):
                for fa in "+-":
                    if (p, a, fa) in S and a + kc >= N:
                        n = a + kc; hn = h(p, n)
                        ex = sigma(p, a, fa)[2] * sigma(p, kc, fc)[2]
                        if ex * (1 - 4 * EPS) > hn * (1 + TIGHT):
                            found.append((n, f"{a}{fa} {kc}{fc}", ex / hn))
                        elif ex * (1 + 4 * EPS) < hn * (1 - TIGHT):
                            pass
                        else:
                            ties.append((p, n, f"{a}{fa} {kc}{fc}", ex / hn))
        if found:
            edge_all[p] = found
    say(f"  For each p < {QC}: a big cycle has length >= K_p; any two big cycles lose; a big cycle beside anything but one"
        " exceptional small cycle loses; and from n = N_p on, types of small cycles only lose (rate argument).")
    for p in sorted(edge_all)[:12] + [p for p in sorted(edge_all)[12:]]:
        K, E, N = params[p]
        lst = edge_all[p]
        say(f"  p = {p:4d}: K = {K}, N = {N}, exceptional: {[f'{k}{f}' for k, f in E] or 'none'};  mixed: "
            + "; ".join(f"n = {n}: {nm} ({v:.4f})" for n, nm, v in sorted(lst)))
    no_edge = [p for p in primerange(5, QC) if p not in edge_all]
    say(f"  primes below {QC} with no mixed type of two or more cycles at any n: {len(no_edge)} of {len(params)};"
        f" the smallest are {no_edge[:8]}")
    with_E = [p for p in params if params[p][1]]
    say(f"  primes with an exceptional cycle (an edge that can last): {with_E}")
    lastn = max((n for p in edge_all if p != 5 for n, _, _ in edge_all[p]), default=0)
    say(f"  for p >= 7 the edge is finite: the largest n of a mixed type is {lastn}"
        f" (p = {[p for p in edge_all if p != 5 and any(n == lastn for n, _, _ in edge_all[p])]})")
    mixed_close = min((v, p, n, nm) for p in edge_all for n, nm, v in edge_all[p])
    say(f"  closest calls: a mixed type's best state at {mixed_close[0]:.4f} H (p = {mixed_close[1]}, n = {mixed_close[2]},"
        f" {mixed_close[3]}); an all-lose type's bound at {lose_close[0]:.4f} H (p, n, type = {lose_close[1]})")
    say(f"  undecided types: {len(undecided)};  near-ties (within 1e-9): {len(ties)}")
    for t in undecided[:10] + ties[:10]:
        say(f"    {t}")
    ok_all &= not undecided and not ties and with_E == [5]
    top = max([rho(d, "mx") for d in S.values()] + [float(XQ)])
    say(f"  (the argument multiplies bounds below 1: the largest rho of any block is {top:.6f} < 1: {top < 1})")
    ok_all &= top < 1
    # p = 5: the lasting edge.  Its one exceptional cycle is the one-ququint turn torus 1-, so from n = N_5 on the only types
    # left are (n-1)+/- 1-: the computed blocks decide them through n = 9, and the floor (ququint_minorant.py) from n = 10 on.
    K5, E5, N5 = params[5]
    aQ = read_minorant(os.path.join(HERE, "ququint_minorant_coefficients.txt"))
    S1q = qfloor.best_ququint()
    cQ = qfloor.certify(aQ, qfloor.Q1, S1q, sturm=False)
    got = {(n, nm) for n, nm, v in edge_all[5]}
    through9 = all((a + 1, f"{a}{f} 1-") in got for a in range(N5 - 1, 9) for f in "+-")
    say(f"  p = 5 from n = {N5} on: the only types left are (n-1)+ 1- and (n-1)- 1-, a big cycle beside the one-ququint turn torus.")
    say(f"    n = {N5} .. 9 (big blocks computed through 5^8): both mixed: {through9}")
    say(f"    n >= 10: every one-line state of a cycle on k >= 9 ququints has rho >= {float(cQ['L']):.8f} (the floor,"
        f" ququint_minorant_coefficients.txt, Bernstein on {cQ['pieces']} pieces: {cQ['bern_ok']}); times the best ququint state"
        f" it beats the Haar mean: {cQ['ok']}; times any other ququint state it loses (Part 6).  So both are mixed at every n.")
    ok_all &= E5 == [(1, "-")] and through9 and cQ["ok"]
    say()

    # ---------------------------------------------------------------- Part 6
    say("PART 6. The three kinds, counted from the block bounds (all win / mixed / all lose), and the ququint edge")
    NM = {5: 8, 7: 7, 11: 5, 13: 5}; kinds_tab = {}
    for p, nmax in NM.items():
        say(f"  p = {p}:")
        say(f"    {'n':>3} {'types':>6} {'all win':>8} {'mixed':>6} {'all lose':>9}   mixed types of two or more cycles")
        for n in range(1, nmax + 1):
            hn = h(p, n); kinds = [0, 0, 0]; mixed_multi = []
            for cyc in types(n):
                if len(cyc) == 1:
                    k, f = cyc[0]; q = p ** n
                    if (p, k, f) in S:
                        d = S[(p, k, f)]
                        kind = 0 if d["losers"] == 0 else (2 if d["losers"] == d["states"] else 1)
                    else:
                        assert q > 10999; kind = 0                   # the face theorems
                    kinds[kind] += 1; continue
                up = np.prod([sigma(p, k, f)[0] for k, f in cyc])
                dn_min = np.prod([rho(S[(p, k, f)], "mn") * (1 + EPS) if (p, k, f) in S else Xf(p ** k) for k, f in cyc])
                assert dn_min < hn * (1 - TIGHT)                      # (a): never all win
                if up < hn * (1 - TIGHT):
                    kinds[2] += 1
                else:
                    assert all((p, k, f) in S for k, f in cyc)
                    kinds[1] += 1; mixed_multi.append(name(cyc))
            kinds_tab[(p, n)] = kinds
            shown = ", ".join(mixed_multi) if len(mixed_multi) <= 8 else f"{len(mixed_multi)} types"
            say(f"    {n:3d} {sum(kinds):6d} {kinds[0]:8d} {kinds[1]:6d} {kinds[2]:9d}   {shown}")
    # the ququint edge in full: the fraction of winning states in (n-1)+/- 1- at p = 5
    say("  p = 5, the types (n-1)+/- 1-: how many one-line states win (exactly, from the full lists of blocks.py)")
    r1, w1, S1, _ = blocks.turn(5, 1)
    order = np.argsort(S1)
    say("    the one-ququint turn torus: " + ", ".join(f"S = {S1[i]:.10f} (s = {r1[i]}, {w1[i]} state(s))" for i in order))
    ib = int(np.argmax(S1)); wbest = int(w1[ib])
    for kbig in range(1, 8):
        n = kbig + 1; H = haar_mean(5 ** n)
        line = []
        for fa, fn in (("+", blocks.stretch), ("-", blocks.turn)):
            rr, ww, SS, _ = fn(5, kbig)
            prodv = SS[:, None] * S1[None, :]
            wprod = ww[:, None] * w1[None, :]
            win = int(wprod[prodv > H].sum()); tot = int(wprod.sum())
            only_best = bool((prodv[:, ib] > H).all() and not (prodv[:, [i for i in range(len(S1)) if i != ib]] > H).any())
            line.append(f"{kbig}{fa} 1-: {win} of {tot} win ({win / tot:.4f}){' = exactly the best state' if only_best else ''}")
        say(f"    n = {n}: " + ";  ".join(line))
    say(f"    the best ququint state's fraction of the five: {wbest}/5 = {wbest / 5:.4f}")
    S2q = float(np.sort(S1)[-2]) * (1 + EPS)                              # the second-best ququint state, 1/5 + 4/sqrt 5
    for kbig in (6, 7, 8):
        H = haar_mean(5 ** (kbig + 1))
        vals = [S[(5, kbig, fa)]["mn"] * float(S1q) / H for fa in "+-"]
        say(f"    n = {kbig + 1}: smallest big state x best ququint state = {vals[0]:.6f} H ({kbig}+ 1-), {vals[1]:.6f} H ({kbig}- 1-)")
    for fa in "+-":                                                       # n = 9 from the summary's extremes
        d = S[(5, 8, fa)]; H = haar_mean(5 ** 9)
        best_all = d["mn"] * float(S1q) * (1 - EPS) > H * (1 + TIGHT)
        rest_none = d["mx"] * S2q < H * (1 - TIGHT)
        say(f"    n = 9: 8{fa} 1-: smallest big state x best ququint state = {d['mn'] * float(S1q) / H:.6f} H, largest big state x"
            f" second ququint state = {d['mx'] * S2q / H:.6f} H: exactly the best state wins: {best_all and rest_none}")
        ok_all &= best_all and rest_none
    t3 = (XQ * Fraction(S2q)) ** 2 < 5 * 2 / PI_HI                      # X(QC) rho_2 < sqrt(2/pi), exact
    say(f"    n >= 10: the floor makes every state carrying the best ququint state win (Part 5); every block on 6 or more ququints"
        f" has rho <= X({QC}), and X({QC}) x (second ququint state)/sqrt 5 < sqrt(2/pi): {t3}.")
    say("    So from n = 7 on, in both types exactly the states carrying the best ququint state win: two fifths of them.")
    ok_all &= t3
    say()

    # ---------------------------------------------------------------- Part 7
    say("PART 7. The sorting for every n from 5 on")
    T = {n: sum(1 for _ in types(n)) for n in range(5, 13)}
    say(f"  types of n cycles' lengths and signs, n = 5 .. 12: {list(T.values())}")
    single_ok = all(p ** 5 > max(Lp | Lm) for p in (5, 7))
    say(f"  single cycles: p^n >= 5^5 > {max(Lp | Lm)}, the largest losing size, so n+ and n- have every one-line state winning: {single_ok}")
    say("  p = 5, every n >= 5: all win = {n+, n-};  mixed = {(n-1)+ 1-, (n-1)- 1-};  all lose = every other type (T(n) - 4)")
    say("  p >= 7, every n >= 5: all win = {n+, n-};  all lose = every other type (T(n) - 2)")
    say("  (p = 3, n >= 8, Theorem C': all win = {n+, n-, (n-1)+ 1+, (n-1)- 1+};  mixed = {(n-1)+ 1-, (n-1)- 1-})")
    tab_ok = all(kinds_tab[(5, n)] == [2, 2, T[n] - 4] for n in range(5, 9)) and \
        all(kinds_tab[(p, n)] == [2, 0, T[n] - 2] for p, nmax in NM.items() if p != 5 for n in range(5, nmax + 1))
    say(f"  the tables of Part 6 agree from n = 5 on (p = 5 through n = 8, p = 7 through 7, p = 11 and 13 at 5): {tab_ok}")
    ok_all &= single_ok and lastn <= 4 and tab_ok
    say()
    say(f"all steps hold: {ok_all}   [{time.time() - t0:.0f} s]")
    assert ok_all


if __name__ == "__main__":
    main()
