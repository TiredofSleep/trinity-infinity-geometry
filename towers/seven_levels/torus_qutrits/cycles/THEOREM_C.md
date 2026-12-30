# Many qutrits: which tori win. Proved (2026-12-29; Theorem C′ 2026-12-30)

Exploration on Brayden's request ("yes, keep going", 2026-12-29). Theorem C′ and the section on uses followed on 2026-12-30 ("keep going... are there applications for this?"). This is not a sealed round. The two face pages, [`../TORUS_RESULT.md`](../TORUS_RESULT.md) and [`../hecke/HECKE_RESULT.md`](../hecke/HECKE_RESULT.md), read k qutrits as one field F_{3^k}. This page asks the same question for every torus of n qutrits, including the ones that split the qutrits into several fields. The expectation was written first: [`EXPECTATION.md`](EXPECTATION.md).

## What stands

Write S = Σ|W| for the sum of the absolute Wigner values of a pure state of n qutrits. Write H(3^n) for its Haar-random mean, and "ratio" for S/H(3^n).

1. **The types.** On n qutrits, the maximal tori of the Clifford group's symplectic part Sp(2n, F_3) come in signed cycle types. These are pairs of partitions with |α| + |β| = n: 2, 5, 10, 20, 36, 65, 110, 185, 300 and 481 types for n = 1 to 10.
   - A cycle of length k with sign + (written k+) is the split torus of SL(2, F_{3^k}) on a block of k qutrits, the stretch face.
   - A cycle with sign − (k−) is the non-split torus, the turn face.
   - The torus of a type is the product over its cycles. Its order is Π(3^{α_i} − 1) Π(3^{β_j} + 1).
2. **The product rule (step 1 of the proof).** The torus's eigenspaces are tensor products of its cycles' eigenspaces, and S multiplies. So a one-line eigenspace is a product of one-line states of the cycles, and a type's worst one-line state is the product of its cycles' worst states.
   - The one-line states of a + cycle are its q − 2 oscillator states. The rest is the plane E of [`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md).
   - A − cycle has q one-line Hecke states and nothing else.
   - The 1+ cycle is the torus {±1}: its one line is the strange state (|1⟩ − |2⟩)/√2, with S = 5/3.
   - Checked directly on 1 to 5 qutrits with the real n-qutrit Wigner function: all 73 types, each also conjugated by a random symplectic matrix. All 146 cases agree to 2·10⁻¹³.
3. **Theorem C.** For every n ≥ 7, exactly four types have every one-line eigenstate beating the Haar mean:
   - one cycle, n+ or n−;
   - one cycle of length n − 1 beside one strange qutrit, (n−1)+ 1+ or (n−1)− 1+.

   Every other type has a losing one-line state. One strange qutrit can ride along; two are one too many.
4. **Every n.** Below 7 the list is different, and computed exhaustively (Part 1 of [`theorem_c.py`](theorem_c.py)):

| qutrits | types | every one-line eigenstate wins in | worst ratio in each |
|---|---|---|---|
| 1 | 2 | 1+ | 1.1111 |
| 2 | 5 | 1+ 1+, 1+ 1− | 1.1287, 1.0078 |
| 3 | 10 | 3−, 1+ 1+ 1+ | 1.0069, 1.1064 |
| 4 | 20 | 4+, 4−, (1+)⁴ | 1.0110, 1.0299, 1.0712 |
| 5 | 36 | 5+, 5−, (1+)⁵ | 1.0329, 1.0392, 1.0329 |
| 6 | 65 | 6+, 6−, 5− 1+ | 1.0444, 1.0513, 1.0006 |
| 7 | 110 | 7+, 7−, 6+ 1+, 6− 1+ | 1.0519, 1.0543, 1.0052, 1.0118 |
| 8 | 185 | 8+, 8−, 7+ 1+, 7− 1+ | 1.0577, 1.0582, 1.0123, 1.0146 |
| 9 | 300 | 9+, 9−, 8+ 1+, 8− 1+ | 1.0602, 1.0603, 1.0178, 1.0183 |
| 10 | 481 | 10+, 10−, 9+ 1+, 9− 1+ | 1.0618, 1.0616, 1.0202, 1.0203 |
| n ≥ 7 | | n+, n−, (n−1)+ 1+, (n−1)− 1+ | Theorem C |

   At 5 qutrits, five strange qutrits tie exactly with the worst state of the 5+ cycle: S = (5/3)⁵ = 3125/243 for both. (The stretch page noted that the Legendre state at 5 qutrits has this value.)
5. **Every eigenvector (Corollary).** A + cycle also carries the plane E, which holds |0⟩, and |0⟩ on one block always loses. So **from 3 qutrits on, exactly one torus has every eigenvector beating the Haar mean**: the cyclic torus n− of order 3ⁿ + 1.
   - It is the Coxeter torus, and the only maximal torus that acts irreducibly on phase space. Every other torus preserves a proper subspace: a block, or the two axes of a + cycle.
   - At 1 and 2 qutrits no torus qualifies.
6. **Why one strange qutrit and not two.** Measure each cycle by ρ = S/√(size).
   - A big cycle's states approach 8/(3π) = 0.8488 on both faces, uniformly.
   - The strange qutrit has 5/(3√3) = 0.9623.
   - The Haar mean approaches √(2/π) = 0.7979.
   - One big cycle with one strange qutrit gives 0.8168, above. With two strange qutrits it gives 0.7860, below. Two big cycles give 0.7205.
7. **The other side and the edge (Theorem C′, [`coin.py`](coin.py)).** From 8 qutrits on, the types sort into three kinds, exactly as follows:
   - **all win:** the four types of Theorem C;
   - **mixed (the edge):** exactly (n−1)+ 1− and (n−1)− 1−. The 1− cycle has three one-line states: the strange state, and two others with S = 1.4880. The third of the states that carry the strange qutrit win; the other two thirds lose;
   - **all lose:** every other type. That is 179 of the 185 types at 8 qutrits, and 475 of 481 at 10.

   Below 8 qutrits the edge is wider:

| qutrits | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| all win | 1 | 2 | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 4 |
| mixed | 1 | 3 | 8 | 16 | 19 | 18 | 6 | 2 | 2 | 2 |
| all lose | 0 | 0 | 0 | 1 | 14 | 44 | 100 | 179 | 294 | 475 |

   The first type to lose entirely is 2+ 2+, at 4 qutrits.

## The coin on many qutrits

From 8 qutrits on the coin is classified, both sides and the edge (Theorem C′). Here a big cycle is one of 4 or more qutrits.
- **The winning side** is one big cycle, alone or with one strange qutrit beside it.
- **The losing side** is everything else: two big cycles, or one with two or more qutrits outside it, or only small cycles.
- **The edge** is one big cycle beside a one-qutrit turn cycle. There the passenger decides: the strange state wins, and its two siblings lose.

Both faces, stretch and turn, land on the winning side as one cycle once the field is large: from 3 qutrits on for the turn, from 4 for the stretch.

The plane E is a second edge, for whole eigenspaces. Every + cycle carries it, and it holds a stabilizer state. So only a torus with no + cycle can have every eigenvector win, and only one does: the single turn cycle n−, the irreducible torus. It preserves no smaller piece of phase space, and every one of its eigenstates beats random.

## The proof

**Step 1: the product rule.** Four standard facts. Each is checked in [`structure_check.py`](structure_check.py).

- **(i) The tori.** Up to conjugacy, the maximal tori of Sp(2n, F_q) correspond to the conjugacy classes of its Weyl group, the signed permutations of n letters. These classes are the signed cycle types (standard: Carter, *Finite Groups of Lie Type*, 1985, chapter 3; Carter, Compositio Math. 25, 1972).
  - A representative splits phase space into orthogonal blocks, one per cycle.
  - The block of a cycle of length k is F_{q^k}² with the form Tr(x ξ′ − ξ x′).
  - Its torus is the split torus {diag(a, 1/a)} (sign +) or the non-split torus (sign −) of SL(2, F_{q^k}).
  - The check builds exactly these and confirms every group order.
- **(ii) Conjugation.** For odd size, the Clifford unitary U_g of g in Sp(2n, F_3) carries the phase-point operator A(u) = D(u) P D(u)† to A(gu) (Gross, J. Math. Phys. 47, 122107, 2006). So conjugate tori have the same values of S. The parity P commutes with every U_g: U_g P U_g† is a multiple of P, and both have trace 1.
- **(iii) Splitting.** Over an orthogonal splitting of phase space, the Weyl operators, the parity and hence A(u) factor as tensor products. So the Wigner function of a product state is the product of the Wigner functions, and S multiplies. U_{g₁ ⊕ g₂} is a multiple of U_{g₁} ⊗ U_{g₂}, since both intertwine the Weyl operators the same way (Schur's lemma). So the joint eigenspaces of T₁ × T₂ are the tensor products of the joint eigenspaces.
- **(iv) One block.** The Weil representation of Sp(2k, F_3), restricted to SL(2, F_{3^k}), is the Weil representation of SL(2, F_{3^k}) for the character ψ∘Tr. This is the self-reducibility of Gurevich and Hadani (arXiv:math/0612765, Theorem 0.1).
  - It is the model the face pages use: k qutrits read as F_{3^k}, momenta in the trace-dual basis.
  - In that model the Wigner function is the k-qutrit one.
  - So a block's one-line states and their values S are the face pages' (stretch: Theorem 1; turn: Theorem 1′).

**Step 2: the criterion.** By step 1, every one-line eigenstate of a type beats H(3^n) exactly when Π_b m_b > H(3^n). Here m_b is the smallest S of a one-line state of cycle b. Write ρ_b = m_b/√(3^k) for a cycle of length k.

**Step 3: the inputs.**

- *Wendel's inequality* (stretch page, Theorem 4): √(2Q/π) < H(Q) < √(2(Q + 1)/π).
- *A ceiling.* Every pure state has S ≤ √d: by Cauchy–Schwarz over the d² phase-space points, with Σ W² = 1/d. So every ρ_b ≤ 1.
- *Cycles of length 1 to 10, computed.* [`blocks.py`](blocks.py) computes every one-line state of both faces, by the face pages' own code.

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| ρ, + cycle | 0.962250 | 0.738082 | 0.798826 | 0.809172 | 0.824975 | 0.833604 | 0.839406 | 0.843975 | 0.845905 | 0.847180 |
| ρ, − cycle | 0.859117 | 0.812191 | 0.810888 | 0.824280 | 0.830003 | 0.839073 | 0.841345 | 0.844387 | 0.845993 | 0.847061 |

  The turn face at 9 and 10 qutrits is new. The rest agrees with the face pages' surveys, and the stretch at 9 and 10 with their exhaustive minima.
- *Cycles of length ≥ 11, a floor.* The stretch page's minorant (degree 32, a₀ = 0.841879, C = 4.556263) bounds every one-line state of either face. Both faces obey the rung bound (2j + 1)√q (Theorems 2 and 2′). The bound is ρ ≥ ((q − 1)/q)a₀ − C/√q.
- *Cycles of length ≥ 11, a ceiling (new).* [`majorant.py`](majorant.py) finds a polynomial Q(t) = Σ b_2j U_2j(t/2) ≥ |t| on [−2, 2], of degree 48, by linear programming at q₁ = 3^11. It rounds the coefficients to exact rationals and proves Q(t) − t > 0 on [0, 2] twice: by Bernstein coefficients on 16 subintervals, and by a Sturm count (no roots).
  - The mean of |t_n| is at most the mean of Q(t_n), and the rung bound controls every term but the constant. So every one-line state of either face obeys ρ ≤ b₀ + C′/√q + 3/q^{3/2}, with b₀ = 0.8507297 and C′ = 4.0871846.
  - The right side falls as q grows. At q₁ it is ≤ 0.8604406, with rational bounds. The certificate would already work from about 138 400; the cycles up to 3^10 are computed instead.

**Step 4: the cases, for n ≥ 7.** Let u* be the largest ρ_b over cycles of length ≥ 2: 0.847180 at lengths 2 to 10 (at 10+), and ≤ 0.8604406 from 11 on. So u* ≤ 0.8604406.

- **(a) One cycle, n+ or n−: wins.** Every oscillator state beats the Haar mean at every odd prime power from 79 on ([`../threshold/THRESHOLD.md`](../threshold/THRESHOLD.md)), and every Hecke state from 59 on ([`../hecke/HECKE_RESULT.md`](../hecke/HECKE_RESULT.md)). Here 3^7 = 2187.
- **(b) (n−1)± 1+: wins.** The states are φ ⊗ strange, with S = (5/3) S(φ).
  - At k = n − 1 = 6 to 10 the computed ratios are 1.0052 (6+), 1.0118 (6−), 1.0123, 1.0146, 1.0178, 1.0183, 1.0202, 1.0203, 1.0217 and 1.0216.
  - For k ≥ 11 it is enough that ρ > (3/5)√(2(3 + 1/q)/π). The floor's left side rises with q and the right side falls. At q₁: 0.83104919 > 0.82918674, in exact rationals.
- **(c) Every other type loses.**
  - **(c1)** All cycles have length 1: Π ρ_b ≤ (5/(3√3))ⁿ ≤ (25/27)^{7/2} = 0.763865.
  - **(c2)** Two cycles of length ≥ 2: Π ρ_b ≤ u*² = 0.740358.
  - **(c3)** One cycle of length ≥ 2 and two or more of length 1: Π ρ_b ≤ u* · (25/27) = 0.796704. Each cycle of length 1 has ρ ≤ 5/(3√3).
  - **(c4)** One cycle of length n − 1 and one 1−: Π ρ_b ≤ u* · 0.859117 ≤ 0.740196.

  Each bound is below √(2/π) = 0.797885 (exact rational comparisons). So the product of the worst states has S < √(2/π)·3^{n/2} < H(3^n).

  The case list is complete. Either no cycle has length ≥ 2 (c1), or two do (c2), or exactly one does. With exactly one, the remaining cycles of length 1 number none (a), one 1+ (b), one 1− (c4), or two or more (c3).

**Step 5: n ≤ 10 in full.** Part 1 of `theorem_c.py` multiplies out every type for n = 1 to 10 (the table above). At n = 7 to 10 it finds exactly the four types.

**The corollary.** Take a type with a + cycle b. Pair b's plane E with any eigenspace of the other cycles. That gives an eigenspace holding |0⟩_b ⊗ v for some product vector v, with S ≤ 1·3^{(n−k)/2} ≤ 3^{(n−1)/2} < √(2/π)·3^{n/2}, since 1/3 < 2/π. So a type has every eigenvector beating the Haar mean exactly when it has no + cycle and every one-line state wins. By the table and Theorem C, that leaves only n−, from 3 qutrits on.

**Theorem C′, for n ≥ 8** ([`coin.py`](coin.py)). Let s_k be the largest S/√(3^k) over the one-line states of a cycle of length k, on either face.
- Computed: s₁ = 0.962250, s₂ = 0.925926, s₃ = 0.899087, s₄ = 0.880220, s₅ = 0.867213, s₆ = 0.861180, then from 0.854816 down to 0.850429 at k = 10.
- From 11 on the majorant gives s_k ≤ 0.8604406.
- A type whose product of s_k is below √(2/π) loses entirely, since H(3^n) > √(2/π)·3^{n/2}.

The cases:
- **(1)** Two cycles of length ≥ 4: product ≤ 0.880220² = 0.774786.
- **(2)** Exactly one, with three or more qutrits outside it, all in cycles of length ≤ 3. Each such cycle costs at least the rate r = max(s₁, s₂^{1/2}, s₃^{1/3}) = 0.965163 per qutrit. So the product is ≤ 0.880220 · r³ = 0.791394.
- **(3)** Exactly one, with at most two qutrits outside it. Since n ≥ 8, it has length ≥ 6.
  - No qutrit outside: that is n±.
  - One: that is (n−1)± 1±.
  - Two, as one 2-cycle or two 1-cycles: product ≤ 0.861180 · 25/27 = 0.797389. This is the tightest step.
- **(4)** No cycle of length ≥ 4: product ≤ r⁸ = 0.753017.
- **(5)** The mixed types (n−1)± 1−. The 1− cycle's three states have S = 5/3, 1.4880 and 1.4880. With the strange state every product wins: that is step (b) of Theorem C. With either other state every product loses: ≤ 0.8604406 · 0.859117 = 0.739219.

Every comparison involving a certificate is in exact rationals. Computed values enter with 10⁻⁹ added in the safe direction.

## Checks (all pass)

- **A. [`blocks.py`](blocks.py)** (25 s): both faces, k = 1 to 10.
  - |Φ(0)| = 1 and |K(0)| = 1 to 10⁻⁷.
  - The smallest ratio agrees with the face pages' surveys to 6 decimals for k ≤ 8.
  - The stretch minima at 9 and 10 agree with the stretch page's check E (M = 0.84595 and 0.84719).
  - Output: [`blocks_out.txt`](blocks_out.txt), and every orbit's value in [`block_values.txt`](block_values.txt).
- **B. [`structure_check.py`](structure_check.py)** (27 s): every type on 1 to 5 qutrits, as built and conjugated (146 cases).
  - The Clifford unitaries come from scratch: Y = Σ_u D(gu)|0⟩⟨0|D(u)† is a nonzero multiple of U_g.
  - The joint eigenspaces come from a Schur decomposition, and S comes from the n-qutrit Wigner function.
  - Eigenspace dimensions match the products in every case.
  - Worst errors: |S − predicted| 2.3·10⁻¹³, Clifford relations 4.6·10⁻¹⁵, eigen residual 2.1·10⁻¹³, Σ W² = 1/d to 4.2·10⁻¹⁶.
- **C. [`majorant.py`](majorant.py)** (4 s): the ceiling, in exact arithmetic. Bernstein on 16 pieces; Sturm, no roots in [0, 2]; Q(0) = 0.0618 > 0.
- **D. [`theorem_c.py`](theorem_c.py)** (1 s): Parts 1–3 and every inequality of the proof.
  - It re-checks both polynomials: the minorant by Sturm and Bernstein, the majorant by Bernstein.
  - Output: [`theorem_c_out.txt`](theorem_c_out.txt).
- **E. [`coin.py`](coin.py)** (1 s): the three kinds counted for n ≤ 10, and every step of Theorem C′. Output: [`coin_out.txt`](coin_out.txt).

## The expectation, scored

[`EXPECTATION.md`](EXPECTATION.md) was written before these runs.

1. **Structure: held**, at 4 and 5 qutrits too.
2. **The turn face at 9 and 10 qutrits: the decisive part held.** The minima are ρ = 0.845993 and 0.847061, both between the 0.8292 that (b) needs and the 0.8617 that (c3) needs. The predicted range, 0.846 to 0.849, was missed at 9 qutrits by 7·10⁻⁶.
3. **The ceiling: held**, at degree 48 rather than the 80 the floating-point search had used.
4. **9 and 10 qutrits: held**, exactly the four types.

The scratch first look's table for n ≤ 8 is reproduced exactly.

**The addendum, written before `coin.py`: held.** It was a plan more than a forecast. Its numbers came from block values already computed, and the one-third split was already in Part 1's data at 8 to 10 qutrits. What it risked was that the case split would close for every n ≥ 8. It did, with the tightest step where the plan put it: 0.797389 against 0.797885.

## Dead ends and limits

- **The proof script's first run printed two failures, both in the checking code.**
  - Step (c2) compared u*² with 2/π instead of √(2/π).
  - The last comparison wrote type names in a different order from Part 1.

  Both were fixed, and the mathematics did not change. They are recorded here because a failure printed by a proof script has to be explained, not hidden.
- **The scratch first look's guess was wrong.** It had expected that only (n−1)± 1+ could win among types of several cycles. Five strange qutrits win, and so does 1+ 1− at 2 qutrits. The table now says exactly where.
- **Computed values carry the small cycles.** For k ≤ 10 the proof uses computed block values, in floating point. The closest call there is 6+ 1+ at 7 qutrits, ratio 1.0052. The certificates carry k ≥ 11 exactly. The tightest exact margin is (c3): 0.796704 against 0.797885.
- **Not covered: which vectors of the multi-line eigenspaces win.** Two + cycles give an eigenspace E ⊗ E, which holds entangled vectors. The corollary needs only that each such eigenspace holds one losing product vector.
- **Two coincidences, unexplained.**
  - The best Hecke value equals the best value on the plane E at 3, 9 and 27: 5/3, 25/9 and 4.6718. At 9 that is also (5/3)², two strange qutrits.
  - At 5 qutrits the worst 5+ state equals (5/3)⁵, five strange qutrits.
- **Mixed types: proved from 8 qutrits on (Theorem C′).** The first look only saw them. At 7 qutrits six types are mixed: 6+ 1−, 6− 1−, 5− 2−, 5− 1+ 1+, 5− 1+ 1− and 5− 1− 1−. Below that the edge is wider still.

## What it could be used for

There is no engineering use today, and nothing below is tested here.

The gain over random is modest. On many qutrits a big cycle's states approach 8/(3π), against √(2/π) for the Haar mean. That is about 6.4% more Σ|W|, or log 1.064 ≈ 0.06 more mana (mana is log Σ|W|). On few qutrits the gain is larger: the strange qutrit beats the Haar mean by 11%.

Where it could matter:

- **Exact benchmark states for magic.** This is a family on any number of qutrits whose Σ|W| is known exactly, sitting just above a typical state. Tools that estimate magic from experiments or from samples need references like this.
- **The cost of classical simulation.** A quasiprobability simulator estimates a circuit's outcome probabilities by sampling. The number of samples it needs grows as the square of the circuit's total negativity (Pashayan, Wallman and Bartlett, PRL 115, 070501, 2015). For a Clifford circuit with stabilizer measurements, that total is the product of the inputs' Σ|W|. Theorem C′ says which Clifford-symmetric inputs are reliably costlier than typical states, and which are reliably cheaper.
- **Targets for distillation.** Distillation targets are often eigenstates of a Clifford symmetry; the qubit's T-type state is one (Bravyi and Kitaev, PRA 71, 022316, 2005). Averaging a noisy input over the symmetry makes it commute with the symmetry. When the eigenspaces are lines, that makes it a mixture of the eigenstates.
  - The Coxeter torus has 3ⁿ + 1 elements, and its eigenspaces are all lines. So averaging over it turns any state into a mixture of its eigenstates, and by the corollary every one of them beats random.
  - The qudit protocols found in this page's searches aim at single-qudit states, for example Campbell, Anwar and Browne (PRX 2, 041021, 2012), in every odd prime dimension. None aimed at many-qutrit torus eigenstates turned up.
- **Magic and chaos.** The Coxeter torus is exactly the group of symplectic maps that commute with one cat map, a generator of the torus. So its eigenstates are that map's Hecke eigenstates, the objects of arithmetic quantum chaos: Kurlberg and Rudnick (Duke Math. J. 103, 2000) on one qudit, Gurevich and Hadani on many.
  - Those works ask how the eigenstates spread over phase space; this page asks how magic they are. For the irreducible torus, every eigenstate beats random.
  - That sits beside a wider link between magic and chaos (for example Leone, Oliviero and Hamma, PRL 128, 050402, 2022). It is one exact family, not evidence about chaos in general.

## Is it new?

It is a modest extension, built on the two face pages: one more sentence for the torus row of CONTRIBUTIONS.md (At the research frontier), not a new entry.

- **Gurevich and Hadani** (arXiv:math/0612765, 2006; lecture notes arXiv:0708.0755, 2007) have the structure.
  - They prove the self-reducibility used in step 1(iv), and they decompose a torus over field extensions.
  - For an eigenvector φ of an irreducible torus they bound |⟨φ|π(v)φ⟩| ≤ (2 + o(1))/√(qᴺ). That is the Hecke quantum unique ergodicity of cat maps on the 2N-torus.
  - Their setting is quantum chaos. They have no Σ|W|, no Haar comparison and no classification by type.
- **Mittermeier** (Zenodo concept 24480281: records 24480282, 25372201 and 25422439) treats one qudit of prime size and the tori of SL(2, F_p) only.
- **Jain and Prakash** (arXiv:2003.07164, Phys. Rev. A 102, 042409, 2020) list the Clifford eigenstates of one qutrit and one ququint. **Erew and Goldstein** (arXiv:2512.19657, seen in a search listing only) treat extremal magic of pure states on one qubit, qutrit or ququint and on two qubits.

What this adds:
- (a) the product rule for Σ|W| over every signed cycle type, stated and checked; the ingredients are standard;
- (b) Theorem C;
- (c) the complete list for n ≤ 6;
- (d) the corollary: from 3 qutrits on, the irreducible (Coxeter) torus is the only torus with every eigenvector beating random;
- (e) the turn face at 9 and 10 qutrits, and the ceiling certificate;
- (f) Theorem C′: the three kinds for every n ≥ 8.

None of these turned up in the literature checked.

## Literature checked (2026-12-29 and 2026-12-30)

- Gurevich and Hadani, arXiv:math/0612765 and arXiv:0708.0755: abstracts and introductions read (later sections only in summary).
- Mittermeier's three Zenodo records: the public metadata, one concept record by one author. The text of 25422439 was read for the face pages.
- Web searches on maximal tori of the Clifford group and the magic or mana of their eigenstates on many qudits; on eigenvectors of tori in the Weil representation of Sp(2n, F_p) and Wigner negativity; and on classifications of multi-qutrit Clifford eigenstates. Found: Jain and Prakash; Erew and Goldstein; Veitch and coauthors (arXiv:1307.7171) on negativity as a resource; Mittermeier.
- github.com/openai/math, searched for "Weil representation", "Clifford group", "symplectic group", "qutrit", "magic state", "stabilizer state", "maximal torus" and "finite field Weil". Its Weil-representation files are adelic theta work. No qutrit magic, Clifford group or torus-eigenstate work.
- The face pages' and the edge page's lists, unchanged.
- For the section on uses (2026-12-30): web searches confirming the citations of Pashayan, Wallman and Bartlett; Campbell, Anwar and Browne; Leone, Oliviero and Hamma; Kurlberg and Rudnick; and Bravyi and Kitaev. Only their abstracts and listings were seen.

## Run it

From this folder, with numpy, scipy, sympy and mpmath, in this order:

- `python -I -B -X utf8 blocks.py 10` (about 25 seconds; writes `block_values.txt`)
- `python -I -B -X utf8 structure_check.py 5` (about 30 seconds)
- `python -I -B -X utf8 majorant.py 24` (a few seconds; writes `majorant_coefficients.txt`)
- `python -I -B -X utf8 theorem_c.py` (a second or two)
- `python -I -B -X utf8 coin.py` (a second; Theorem C′)

All run at below-normal priority. Each field is built from an explicit p and k by `../threshold/fieldp.py`, and nothing is factored.
