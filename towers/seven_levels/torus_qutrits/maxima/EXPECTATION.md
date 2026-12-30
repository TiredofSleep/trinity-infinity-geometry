# Are the torus states local maxima of magic? The expectation, written before the checks

*30 December 2026, after Theorem D was pushed, on Brayden's "yes, push it and keep going". Exploration, not a sealed round.*

## The question

Every one-line eigenstate of a torus of the Clifford group is a critical point of Σ|W| (and so of mana, its logarithm). That holds by symmetry alone, wherever Σ|W| is smooth. Erew and Goldstein (arXiv:2512.19657) conjecture, from numerical results, that a state stabilized by a finite subgroup of the Clifford group whose Wigner function never vanishes is a local maximum of mana. They check it on single qutrits and ququints. Is it true for every torus state, on any number of qudits of any odd prime size?

## What was already seen before this file was written

- **The sign operator.** Near a state ψ whose Wigner function has no zeros, Σ|W| is exactly the quadratic form ⟨φ|M|φ⟩, with M = (1/D) Σ_u sign(W_ψ(u)) A_u. Wigner functions of orthogonal pure states are orthogonal. So by Cauchy–Schwarz every other eigenvalue of M is at most √(D − S²) in size. A critical point with S > √(D/2) is therefore a strict local maximum. This is Erew and Goldstein's own test (their matrix 𝒲, Section 4.1), with a bound they do not state.
- **Zeros.** A Wigner zero makes Σ|W| rise linearly in some direction. So a state with a zero is never a local maximum.
- **No zeros on the torus.** Each Wigner value of a torus state is a root of unity times a sum that is ≡ ±1 modulo (1 − ζ_p). So it is never zero.
- **The size condition.** The smallest S/√D over all computed blocks is 0.734228 (one qudit of size 7, stretch face), above 1/√2 = 0.707107. The floor of Theorem D gives at least 0.80 from 9500 on.
- **Erew and Goldstein's ququint section** (read from the PDF text): their eigenstates of an order-6 Clifford are our turn-face states at 5, and their Hadamard eigenstates are our stretch-face states at 5. All are smooth local maxima there. Their other ququint eigenstates have Wigner zeros.

So the theorem is expected to hold: **every one-line eigenstate of every maximal torus is a strict local maximum of mana.** The checks below test it directly.

## Expectations for the checks (scored on the results page)

1. **Brute force, small sizes** (every signed cycle type at p = 3 to 5 qutrits, 5 to 3, 7, 11 and 13 to 2): every one-line state is an eigenvector of its own sign operator with eigenvalue S. Every other eigenvalue lies within √(D − S²), the Wigner function has no zeros, and random small moves lower S. Confidence: 95%. A failure would mean an error in the argument.
2. **The size condition at every computed size and the floor at 9500**: holds. Confidence: 99% (already seen).
3. **Exploration: the most magic states found by a monotone search** (iterate "replace ψ by the top eigenvector of its own sign operator" from random starts):
   - at 3 and 5 it finds the known maxima, 5/3 and (3 + √5 + √(15 + 6√5))/5. Confidence: 90%;
   - at 7, 11 and 13 the best state found is a torus state. Confidence: 55%;
   - on two qutrits the best found is 25/9, two strange states. Confidence: 55%;
   - on three qutrits the best found beats every torus state and every product. Confidence: 40%.
4. **Products of local maxima.** A tensor product of two local maxima need not be one in general: if both sign operators have a large negative eigenvalue, their product is a large positive one. Expectation: for torus states it never happens (the bound rules it out); among the qutrit eigenstates Erew and Goldstein list, it does not happen either. Confidence: 80%.
