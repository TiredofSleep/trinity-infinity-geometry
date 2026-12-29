# The 4-qutrit threshold (2026-12-27)

Exploration on Brayden's observation: "it seems there is something magical about 4 qutrits as a threshold". This is not a sealed round. My expectation was written down first, in `EXPECTATION.md`. Every number below comes from the scripts in this folder.

## What stands

**Every odd size, classified.** Take the oscillator states of SL(2, F_q): the states ψ_χ of `../TORUS_RESULT.md`, one for each nontrivial character χ. For every odd prime power q, every one of them beats the Haar-random mean of Σ|W|, except at these sizes, all of them 73 or less:
- **5 to 49:** every odd prime power has at least one losing state: 5, 7, 9, 11, 13, 17, 19, 23, 25, 27, 29, 31, 37, 41, 43, 47 and 49.
- **53 to 73:** the losses thin out. 61 and 73 have losing states; 53, 59, 67 and 71 have none.
- **From 79 on:** no losing state at any size.
- **The one smaller size:** at q = 3 (one qutrit, the strange state) the only state wins.

**How it is proved.** Two parts:
- **The computer:** every odd prime power below 11 000, every nontrivial character (`survey.py`): 1 375 sizes. In all, 95 states lose, at 19 sizes. Floating point is enough here: no state comes within 10^(−9) of the bar, and the closest losing call is 0.99949, at q = 37.
- **The certificate:** the certificate of `../TORUS_RESULT.md`, checked again in exact arithmetic, covers every odd prime power from 10 800 on (`certify_lower.py`).

So **4 qutrits is the first power of three past a threshold that every field size shares**. The threshold is a size, about 75 levels, and primes and prime powers obey it alike. Qutrits climb 3, 9, 27, 81, … levels. Two and three qutrits (9 and 27) sit inside the zone where some state loses. Four qutrits (81) is the first rung past its last loss, at 73.

## Why the threshold sits there

Two curves cross (`survey_10999_out.txt`, columns "min M" and "bar T_q"). Measure each state by M, the mean of |2 cos θ| over the nonzero fibre. Then Σ|W| = (3 + (q − 1)√q·M)/q, and a state beats the Haar mean exactly when M is above the bar T_q = (q·E_Haar(Σ|W|) − 3)/((q − 1)√q).
- **The bar** peaks at 0.815 at q = 19, then falls: 0.814 at 27, 0.807 at 73, 0.806 at 81, and on towards √(2/π) = 0.798. It is high at small sizes for two reasons: the fibre at 0 carries almost no magic (2/q in all), and random states do slightly better there (by about 1/(4q)).
- **The worst state** sits below the semicircle's 8/(3π) = 0.849 by c/√q. The constant c stays between about 0.2 and 0.54 at every size checked. Its mean is 0.37 between 79 and 1 000 and 0.42 from 1 000 to 11 000, and its largest value is 0.538, at q = 3 721 = 61². It creeps up slowly, as the worst of more and more states.

A size is safe when c is below c*(q) = √q·(8/(3π) − T_q), which grows like 0.051√q: 0.27 at 49, 0.36 at 73, 0.38 at 81, 0.44 at 101, 0.50 at 125. Below 1 000 the worst state's c never goes above about 0.5. So the losses could not have outlived about 125 levels, and in fact they stop at 73. The q = 73 loser has c = 0.456, against c* = 0.36.

So 4 qutrits is not magical in itself. Its magic is arithmetic: the ladder 3^k jumps from 27, inside the losing zone, to 81, just past it.

**The proof is far from tight.** On its own, the proof only reaches down to 10 800. The bound it uses, |Σ_x U_2j| ≤ (2j + 1)√q, allows a shortfall about ten times larger than any state shows. The true threshold, 73, needs the computer.

## The expectation, scored (`EXPECTATION.md`)

1. **Held.** Some sizes between 27 and 81 still have losers: 29 to 49, then 61 and 73. The last size with a loser is below 150: it is 73.
2. **Held.** Primes and prime powers behave alike. 25 = 5², 27 = 3³ and 49 = 7² lose; 81 = 3⁴, 121 = 11², 125 = 5³ and 169 = 13² win.

The alternative I named, characteristic 3 doing better than other fields, is not needed: 81 wins, but so do 79 and 83.

## Run it

From this folder, with numpy, scipy, sympy and mpmath:
- `python -I -B -X utf8 survey.py 10999 survey_10999_out.txt` (about 20 minutes)
- `python -I -B -X utf8 certify_lower.py`

Both run at below-normal priority. `fieldp.py` builds F_(p^k) by the same rule as `../field3.py`, and agrees with it at p = 3: the qutrit rows match `../torus_proof_out.txt`.
