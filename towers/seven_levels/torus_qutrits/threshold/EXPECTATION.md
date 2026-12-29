# The 4-qutrit threshold: what I expect, written before the survey (2026-12-27)

Brayden's observation: every oscillator state beats random from 4 qutrits on, while some lose at 2 and 3. In their words, "it seems there is something magical about 4 qutrits as a threshold".

This is exploration, not a sealed round. I am writing my guess down first, so the survey can show it wrong.

**My working explanation.** The threshold is a crossing in size. It is not a property of the number 4, or of qutrits. Two curves cross:
- **The bar.** The bar a state must clear, measured on M = the mean of |2 cos θ| over the nonzero fibre, is T_q = (q·E_Haar(S) − 3)/((q − 1)√q). By hand, from Γ-function asymptotics, it is about 0.798 at q = 9 and peaks near 0.815 around q ≈ 20. Then it falls: about 0.814 at 27, 0.806 at 81 and 0.801 at 243, and on towards √(2/π) = 0.798. Two things push it up at small sizes: the fibre at 0 carries little magic (2/q in all), and random states do slightly better at small sizes (by about 1/(4q)).
- **The worst state.** The worst state's M sits below 8/(3π) = 0.849 by about c/√q. From the qutrit runs, c is between 0.2 and 0.45.

These cross near q ≈ 55.

**Predictions:**
1. Over all odd prime powers q, some sizes between 27 and 81 still have losers, and the last size with a loser is below 150.
2. Primes and prime powers of similar size behave alike. The threshold depends on q, not on the characteristic.

If (1) fails, with losers above 150, then 4 qutrits would be special in a real sense: characteristic 3 would be doing better than other fields. That would need its own explanation. One candidate: in characteristic 3 the moment sums are more rigid, because some pieces of the sheaf at infinity are tame there (`../char3_lfunction_out.txt`).
