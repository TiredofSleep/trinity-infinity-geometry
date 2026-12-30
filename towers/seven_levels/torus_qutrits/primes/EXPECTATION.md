# Every odd prime: the expectation (written 2026-12-30, before the decisive runs)

On Brayden's "yes, push it and keep going" (2026-12-30). Theorems C and C′ ([`../cycles/THEOREM_C.md`](../cycles/THEOREM_C.md)) sorted the tori of n qutrits. This page asks the same question for n qudits of any odd prime size p. The types are the same signed cycle types, and the product rule's four ingredients hold for every odd p.

**Already seen (a scratch first look; every one-cycle block with q = p^k ≤ 2200, every one-line state, both faces):**
- A **passenger** is a small block that a big cycle can carry and still win. Since big cycles approach 8/(3π) and the Haar mean approaches √(2/π), a passenger needs ρ = S/√q above √(2/π)/(8/(3π)) = (3/8)√(2π) = 0.9400.
- Among one-qudit torus states, only two clear that bar: the strange qutrit at p = 3 (ρ = 0.9623) and a Hecke state of one ququint at p = 5 (largest ρ 0.945121). From p = 7 on, the largest is 0.92848 (p = 7). For p ≥ 2111 the ceiling certificate already keeps every block below 0.9400.
- The ququint's block also holds weaker states: the smallest ρ there is 0.83456. The largest smallest-ρ of any block with p ≥ 5 is 0.841486 (p = 2087).
- The face pages' surveys give the losing single sizes. Stretch: 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 37, 41, 43, 47, 49, 61 and 73 (among p ≥ 5). Turn: 5, 7, 11, 13, 17, 19, 25, 29 and 53.

**Claim to prove (Theorem D).** For every odd prime p ≥ 5 and every n:
- **(a)** the types with every one-line eigenstate beating the Haar mean are exactly the single cycles n+ with p^n off the stretch list, and n− with p^n off the turn list. No type of two or more cycles qualifies: **only qutrits carry a passenger.**
- **(b)** exactly one torus has every eigenvector beating it, the Coxeter torus n−, when p^n is off the turn list; otherwise none.

**Expected, not yet computed:**
1. **Structure.** At p = 5 (n ≤ 3) and p = 7, 11 and 13 (n ≤ 2), built directly over F_p and also randomly conjugated: eigenspace dimensions equal the products, and one-line values equal the products of block values to 1e-9. *Expect: holds.*
2. **The floor for (a).** Every block with p ≥ 5 and 2200 < q < 9500 has smallest ρ below 0.8932 on each face; the largest of these smallest values stays below 0.85. Beyond 9500 the ceiling certificate gives ≤ 0.8932. Then any two blocks multiply to less than √(2/π). *Expect: holds, with room.*
3. **The edge (mixed types) at p ≥ 7 is finite and ends early.**
   - p = 7: the last mixed type of several cycles is at n = 4, (3±) beside 1+.
   - p = 11: exactly 1− 1− (n = 2) and 2− 1− (n = 3).
   - p = 13: none.
   - The two-qudit edge (1± 1± mixed) occurs only at primes below 100.
   *Risk: s₄(7), s₅(7) and s₆(7) are not computed yet; if any times 0.92848 clears the Haar mean, the p = 7 edge runs longer.*
4. **The edge at p = 5 persists.** From n = 5 on, the mixed types of several cycles are exactly (n−1)± 1−, through n = 8 (computed). The share of winning states rises toward the share of the best ququint state, and reaches it exactly by n = 8. Only that state rides along, and only some of the time.

**What would change the picture.** A failure of 1 breaks the product rule beyond p = 3. A failure of 2 would put a passenger at some p ≥ 5 and break (a). Items 3 and 4 are about where the edge ends, not about (a) or (b).
