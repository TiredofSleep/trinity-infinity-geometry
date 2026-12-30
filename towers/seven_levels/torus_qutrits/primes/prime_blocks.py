"""prime_blocks.py -- one cycle on k qudits of prime size p >= 5: its one-line eigenstates, both faces (2026-12-30).

A cycle of length k is a block of k qudits read as F_q, q = p^k.  Its one-line eigenstates are the q - 2 oscillator states of
the split torus (face +) and the q Hecke states of the non-split torus (face -); S = sum|W| comes from the face pages' own
formulas, by ../cycles/blocks.py (one character per orbit of s -> -s, s -> p s).  Every prime power q = p^k < QC = 9500 with
p >= 5 is done, and the seven larger sizes theorem_d.py needs: 5^6, 5^7, 5^8, 7^5, 7^6, 11^4, 13^4.  Fields come from the explicit
pair (p, k) by ../threshold/fieldp.py; primes come from sympy.primerange; nothing is factored.

Writes prime_blocks_summary.txt, one line per (p, k, face):
    p k face q states minS maxS min_orbit max_orbit max_weight losers
(min_orbit / max_orbit: the character s of an orbit attaining the minimum / maximum; losers: how many states have S at most
the Haar mean H(q)).  Where the face pages' surveys cover q (q <= 10999) the smallest S/H(q) is checked against them to six
decimals.  Resumable: lines already in the summary are kept and skipped.
Run from this folder:  python -I -B -X utf8 prime_blocks.py      (about 50 minutes; below-normal priority)"""
import math, os, sys, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import numpy as np
from sympy import primerange

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TQ, "cycles")); sys.path.insert(0, TQ)
import blocks
from torus_lib import below_normal, haar_mean

QC = 9500
EXTRA = [(5, 6), (5, 7), (5, 8), (7, 5), (7, 6), (11, 4), (13, 4)]


def sizes():
    out = []
    for p in primerange(5, QC):
        k = 1
        while p ** k < QC:
            out.append((p, k)); k += 1
    out += [pk for pk in EXTRA if pk not in out]
    return sorted(out, key=lambda pk: pk[0] ** pk[1])


def main():
    below_normal()
    path = os.path.join(HERE, "prime_blocks_summary.txt")
    done = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if not line.startswith("#") and line.strip():
                f = line.split(); done.add((int(f[0]), int(f[1]), f[2]))
    summ = open(path, "a", encoding="utf-8")
    if not done:
        summ.write("# p k face q states minS maxS min_orbit max_orbit max_weight losers   (face + = oscillator states of the split"
                   " torus, - = Hecke states of the non-split torus; losers = states with S <= H(q))\n")
    log = open(os.path.join(HERE, "prime_blocks_out.txt"), "a", encoding="utf-8")
    def say(s=""):
        print(s, flush=True); log.write(s + "\n"); log.flush()
    st_tab = blocks.read_table(os.path.join(TQ, "threshold", "survey_10999_out.txt"), 0, 5)
    tu_tab = blocks.read_table(os.path.join(TQ, "hecke", "hecke_formula_survey_out.txt"), 0, 5)
    todo = sizes()
    say(f"prime_blocks: {len(todo)} sizes (every p^k < {QC} with p >= 5, plus {EXTRA}); {len(done)} (p, k, face) already done")
    t0 = time.time(); checks = []; n_new = 0
    for i, (p, k) in enumerate(todo):
        q = p ** k; H = haar_mean(q)
        for face, fn in (("+", blocks.stretch), ("-", blocks.turn)):
            if (p, k, face) in done:
                continue
            reps, wts, S, err0 = fn(p, k)
            assert err0 < 1e-7, (p, k, face, err0)
            assert int(wts.sum()) == (q - 2 if face == "+" else q)
            imin, imax = int(np.argmin(S)), int(np.argmax(S))
            losers = int(wts[S <= H].sum())
            tab = st_tab if face == "+" else tu_tab
            if q in tab:
                ok = abs(round(float(S.min() / H), 6) - tab[q]) <= 1.5e-6
                checks.append(ok)
                if not ok:
                    say(f"  DIFFERS from the survey at q = {q} face {face}: {S.min() / H:.7f} vs {tab[q]}")
            summ.write(f"{p} {k} {face} {q} {int(wts.sum())} {S.min():.15g} {S.max():.15g} {int(reps[imin])} {int(reps[imax])}"
                       f" {int(wts[imax])} {losers}\n")
            summ.flush(); n_new += 1
        if i % 100 == 0 or q > QC:
            say(f"  {i + 1:5d}/{len(todo)}  q = {q:7d} = {p}^{k}   [{time.time() - t0:.0f} s]")
    say(f"done: {n_new} new (p, k, face) lines; survey cross-checks {sum(checks)}/{len(checks)} agree   [{time.time() - t0:.0f} s]")
    assert all(checks)


if __name__ == "__main__":
    main()
