# Many qutrits: the cycle types. Expectation, written before the decisive runs (2026-12-29)

**The question.** On n qutrits, the maximal tori of the Clifford group's symplectic part Sp(2n, F_3) come in signed cycle types. A cycle of length k with sign + is the split torus of SL(2, F_{3^k}) on a block of k qutrits (the stretch face). A cycle with sign − is the non-split torus (the turn face). Which types have every one-line eigenstate beating the Haar mean of Σ|W|?

**Already seen, so not a prediction.** A scratch first look took the block values from the two face pages' formulas up to 8 qutrits and multiplied them. It assumed that eigenspaces are tensor products over the cycles and that Σ|W| multiplies; neither had been checked yet. The types where every one-line state wins came out as:

| n | types |
|---|---|
| 1 | 1+ |
| 2 | 1+ 1−, 1+ 1+ |
| 3 | 3−, 1+ 1+ 1+ |
| 4, 5 | n+, n−, (1+)^n |
| 6 | 6+, 6−, 5− 1+ |
| 7, 8 | n+, n−, (n−1)+ 1+, (n−1)− 1+ |

**The claim to prove (Theorem C).** For every n ≥ 7, exactly four types qualify: (n,+), (n,−), (n−1,+)+(1,+) and (n−1,−)+(1,+). That is, one big cycle, alone or beside one strange qutrit.

**What has not been computed yet, with the expectation for each:**

1. **Structure.** At 2 and 3 qutrits, every signed cycle type (5 and 10 types) will be built directly as symplectic matrices over F_3, and each one conjugated by a random symplectic matrix. For each, the Weil representation's eigenspaces will come out with dimensions equal to the products of the blocks' dimensions. Every one-line eigenstate's Σ|W|, from the real n-qutrit Wigner function, will equal the product of its blocks' values to 1e-10. *Expect: holds.*
2. **The turn face at 9 and 10 qutrits** has never been run. Its lowest normalized value ρ = min S/√q is expected at 0.846–0.849 at both sizes. That is above 0.8292, which the type (k,−)+(1,+) needs, and below 0.8617, which the "every other type loses" step needs. *If either minimum falls below 0.8292, Theorem C as stated is false at 10 or 11 qutrits.*
3. **An upper bound.** A polynomial Q(t) ≥ |t| on [−2, 2], with coefficients b_2j on the U_2j(t/2) and C′ = Σ_{j≥1}(2j+1)|b_2j|, gives every block state of size q ≥ q₁ the bound ρ ≤ b_0 + C′/√q + 3/q^{3/2}. A floating-point linear program found 0.86035 at q₁ = 3^11 (degree 80) against the 0.861717 = (27/25)√(2/π) needed. *Expect: an exact certificate passes at q₁ = 3^11, with rational coefficients, Sturm and Bernstein checks. Risk: rounding may need a higher degree or q₁ = 3^12. Then the turn and stretch faces at 11 qutrits would have to be run exhaustively.*
4. **9 and 10 qutrits in full.** With the block values from item 2, the full list of types at n = 9 and n = 10 will be exactly the four. *Expect: holds.*

**What would change the picture.** A failure in item 1 means the product rule is wrong, and the first look's table with it. A failure in item 2 or item 4 breaks the theorem at 9–11 qutrits.

## Addendum, written before coin.py (2026-12-30)

**Already seen, so not a prediction.** Part 1 of `theorem_c.py` shows the following at 8, 9 and 10 qutrits:
- exactly two mixed types, (n−1)+ 1− and (n−1)− 1−, where some one-line states win and some lose;
- every other type outside the four has all of its one-line states losing.

**Expected.** A proof for every n ≥ 8 closes by one case split:
- at most one cycle can have length ≥ 4;
- then at most two qutrits can sit outside it.

The tightest step will be a cycle of length 6 beside a 2-cycle, or beside two 1-cycles, at 8 qutrits: 0.861180 × 25/27 = 0.797389, against √(2/π) = 0.797885. In the two mixed types, exactly the third of the states that carry the strange qutrit win.
