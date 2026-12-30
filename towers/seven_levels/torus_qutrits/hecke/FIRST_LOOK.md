# The Hecke states: first look (2026-12-28)

**Proved since (2026-12-29):** [`HECKE_RESULT.md`](HECKE_RESULT.md) has the exact formula, the bound, the certificate from 10 800 and a survey of every size up to 10 999. The last loss is still 53. This page stays as the record of the first look. Its guess at why the turn wins sooner (the stretch's axes) pointed the wrong way; HECKE_RESULT.md says why.

Exploration on the one item that `../TORUS_RESULT.md` lists as not covered. Nothing here is proved. Every number comes from the scripts in this folder, and the expectation was written first, in `EXPECTATION.md`. The question came from Brayden: "where does this proof lead us next... the rope is this thread".

## What stands (computed, every odd prime power below 1 000)

**The turn face.** Take a non-split torus of SL(2, F_q) and all q of its eigenstates, the Hecke states. At every odd prime-power size below 1 000, every one of them beats the Haar-random mean of Σ|W|, except at these 11 sizes, all of them 53 or less:
- **The losses:** 3, 5, 7, 9, 11, 13, 17, 19, 25, 29 and 53. In all, 30 states lose. They come in mirror pairs: a character and its conjugate give the same Σ|W|.
- **No losses** at 23, 27, 31, 37, 41, 43, 47 or 49, nor at any of the 165 sizes from 59 to 997. The closest call past 53 is 1.0111, at 71.

The stretch face (the split torus, `../threshold/THRESHOLD.md`) loses at 19 sizes, with its last loss at 73. So the turn starts winning sooner.

**The coin on qutrits.** Column by column: the stretch face's states (q − 2 of them), the turn face's states (q of them), and the edge's cat state.

| qutrits | levels | stretch: states that lose | stretch: smallest S / Haar mean | turn: states that lose | turn: smallest S / Haar mean | edge cat S |
|---|---|---|---|---|---|---|
| 1 | 3 | 0 of 1 | 1.1111 | 2 of 3 | 0.9920 | 5/3 |
| 2 | 9 | 3 of 7 | 0.8998 | 4 of 9 | 0.9901 | 5/3 |
| 3 | 27 | 6 of 25 | 0.9920 | 0 of 27 | 1.0069 | 5/3 |
| 4 | 81 | 0 of 79 | 1.0110 | 0 of 81 | 1.0299 | 5/3 |
| 5 | 243 | 0 of 241 | 1.0329 | 0 of 243 | 1.0392 | 5/3 |
| 6 | 729 | 0 of 727 | 1.0444 | 0 of 729 | 1.0513 | 5/3 |

So **4 qutrits is the first qutrit size at which both faces win, with every state**. At 3 qutrits only the turn does. That makes 27 a lucky size for the turn, not its threshold, since the turn loses at both 25 and 29. At one qutrit, the strange state is all three at once: the stretch's one state, one of the turn's three, and the edge's cat.

**The edge.** The joint eigenstates of the shears are |0⟩, a stabilizer state with S = 1, and the cats (|a⟩ ± |−a⟩)/√2. A cat's Wigner function lives on three lines. The lines x = a and x = −a carry 1/(2q) at each point, and x = 0 carries the fringes ±cos(2π Tr(2aξ)/p)/q. So S = 1 + (1/p)·Σ_{j mod p} |cos(2πj/p)| exactly. That is 5/3 on qutrits at every size, one strange state's worth, and it tends to 1 + 2/π for large p. The survey checks it at every size. Against the ceiling √q, the edge's share falls to zero.

**A likely reason the turn wins sooner, not checked here.** Round 11 saw the turn's states reach Sato–Tate faster. On the stretch face, the two axes through the origin carry tiny Wigner values, a correction of order 1/q that the turn's circles do not have.

## The expectation, scored (`EXPECTATION.md`)

1. **Consistent, not proved.** The mean S/√q is 0.8486 at 961 and at 997, against Sato–Tate's 8/(3π) = 0.8488.
2. **Held**, for sizes below 1 000. The last loss is at 53, inside the range from 37 to 150 that I wrote down.
3. **Missed at 3 qutrits.** I expected losses at 27, and there are none: the smallest ratio is 1.0069. The rest held: 4 of 9 lose at 2 qutrits, and none from 4 qutrits on.

## How it was computed, and the checks

- **`score_round11.py`** scores round 11's log (`../../oscillator_states_run.log`, the primes from 5 to 401) against the Haar mean. Its stretch rows agree with the threshold survey at every prime, to within 1.1 × 10⁻⁶.
- **`hecke_survey.py`** builds round 11's chirp over F_q, using `../threshold/fieldp.py`. Each field is given as an explicit pair p:k, so q is never factored. It takes every eigenvector and computes its whole Wigner function. At every size it checks five things:
  - U is unitary.
  - Its q eigenvalues are distinct, so every state is one line.
  - Each W sums to 1, its squares sum to 1/q, and it is real.
  - Each sampled W takes exactly q distinct values: the origin plus the q − 1 circles.
  - The edge cat matches the formula.
- **The match with November.** At all 77 of round 11's primes, the smallest and the mean S/√p agree with the log to 6 decimals.

## What is not done

- **A proof.** It needs three parts:
  - an exact formula for the circle values, a Mellin transform over the norm-one group of order q + 1;
  - the bound on Σ_c U_2j(cos θ_c) from the sheaf's local monodromy;
  - the certificate.

  Until then, nothing here covers sizes above 997.
- **Sizes from 1 000 up to the certificate.** `hecke_survey.py` diagonalizes a q × q matrix, so its cost grows as q³. The exact formula would let a survey run to 11 000, as on the stretch face.

## Run it

From this folder, with numpy, scipy, sympy and mpmath:
- `python -I -B -X utf8 score_round11.py` (seconds)
- `python -I -B -X utf8 hecke_survey.py hecke_survey_out.txt 3:1 5:1 7:1 11:1 13:1 29:1 53:1 3:2 5:2 3:3 7:2 3:4 11:2 5:3 13:2 3:5 17:2 7:3 19:2 23:2 5:4 3:6 29:2 31:2` (about 2 minutes)
- `python -I -B -X utf8 hecke_survey.py hecke_primes_out.txt` followed by `p:1` for every prime p from 17 to 997 (about 30 minutes)

All of them run at below-normal priority.
