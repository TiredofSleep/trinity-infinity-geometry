# Products of blocks: the state-by-state reading fails at every odd prime (2026-12-30)

Exploration on Brayden's request ("yes, push it and keep going", 2026-12-30). This is not a sealed round. The two-line page ([`TWO_LINE.md`](TWO_LINE.md)) tested the state-by-state reading of Erew and Goldstein's abstract (arXiv:2512.19657) on one block's two-line eigenspace E. The reading: every state of a stabilized subspace whose Wigner function never vanishes is a local maximum of mana against changes orthogonal to the subspace. It holds there at p = 3, 5, 7 and 11. This page tests it on products of blocks. The subspaces are E ⊗ E and its relatives, the stabilized subspaces of the tori of separate blocks, and their symmetric parts, when a map that swaps two blocks is added. The expectation was written first ([`EXPECTATION.md`](EXPECTATION.md), the products addendum).

## What stands

1. **Lemma Z (no zero-free planes).** Every subspace of dimension at least 2 contains a state whose Wigner function vanishes somewhere. [FORCED: proved below, and checked on random pairs at nine sizes.] So the abstract's wording, read literally as asking every state of the subspace to have no zeros, covers only one-line subspaces. Those are the Clifford-stabilizer states of Erew and Goldstein's introduction. Theorem M proves the conjecture for one family of them, the one-line eigenstates of every maximal torus ([`LOCAL_MAXIMA.md`](LOCAL_MAXIMA.md)).
2. **Theorem M3 (products).** Read state by state, the wording is false at every odd prime.
   - (a) **Every prime p ≥ 5, on two single qudits.** E ⊗ E, the stabilized subspace of the two qudits' stretch tori, holds product states with no Wigner zeros that are not local maxima against changes orthogonal to it. [FORCED: computed at every prime below 2000; a bound from 191 on.] The failing states approach a ratio R_p of an eigenvalue on the complement to S: 1.465093 at 5, 1.930317 at 7, 2.728356 at 11 and 3.154666 at 13. At 5, 7 and 11 this is the largest ratio over all parts (Part C). At 5 and 7 it is the best state's S times the two-line page's near₁.
   - (b) **p = 3, on three qutrits.** Take φ = (|0⟩ + t|+⟩)/‖·‖ with 0 < t < 8.426 × 10⁻⁴ or t > 1186.74. Then φ ⊗ φ ⊗ φ fails. Its subspace is the symmetric part of E ⊗ E ⊗ E, stabilized by the three tori and the permutations of the qutrits. On a direction orthogonal to it the sign operator has eigenvalue 11(2√3 − 1)/27 = 1.003893 > S(φ)³. More generally, φ ⊗ Cφ ⊗ φ′ fails, for any one-qutrit Clifford map C and any state φ′ of φ's part, once S(φ)²S(φ′) < 11(2√3 − 1)/27. [FORCED: exact eigenvalues, by hand; the brute force agrees to 12 digits, and so does an independent check built from the textbook phase-point operators.]
   - (c) **p = 3, on four qutrits,** products with no two Clifford-equivalent factors fail too. Write E(q) for the two-line space of a block of size q. E(3)^⊗4 approaches the ratio 125/81, E(3) ⊗ E(27) 1.498924, and a special state of E(3) next to E(27) 1.728126. [FORCED: exact over the parts, confirmed from the Wigner function.]
   - (d) A failure on n qudits gives failures on every larger register. Tensor the failing state ψ with any zero-free state ξ of a stabilized subspace of the added qudits, a one-line torus eigenstate for instance. The direction δ ⊗ ξ fails with the same ratio. [FORCED.]
   - From each failing state S rises along an explicit path at every step size (Lemma A of the two-line page).
3. **Where it still holds (p = 3).** Against the subspaces named here:
   - On two qutrits, every product of torus eigenstates with no zeros passes. This covers E ⊗ E, its symmetric part when the factors are Clifford-equivalent, and the products with lines. The largest ratio is 5/9. [FORCED: exact over the parts.] For equal factors the only new direction is v₁ ⊗ v₂ − v₂ ⊗ v₁, whose eigenvalue λ₁λ₂ is negative.
   - On three qutrits, products with no two Clifford-equivalent factors in E pass, the largest ratio being 25/27. [FORCED.]
   - Entangled states pass in every sample: E(3) ⊗ E(3), E(9) ⊗ E(3), E(3)^⊗3, E(3) ⊗ E(3) ⊗ (a line), and the symmetric parts of two and of three copies of E(3), 1920 states in all, the largest ratio 0.917. [Numerical.]
4. **Lemma E (the block on E).** In the basis |0⟩, |+⟩, the sign operator of a state of E has a 2 × 2 block determined by its part. The entries are given below. [FORCED: derived; it matches the brute force to 6 × 10⁻¹⁵ on 540 states, and with Lemma B's multiset it gives the whole spectrum to the same accuracy.]
5. **The special states of E.** A state of E with a larger stabilizer than its torus has a one-line stabilized subspace. Such a state is a critical point of S on E (Erew and Goldstein's Theorem 1).
   - At every size computed (3ᵏ for k ≤ 5, 5ᵏ, 7ᵏ and 11ᵏ for k ≤ 3) every critical point of S on E is the top eigenvector of its part's block, and every μ lies below its S. So these states are strict local maxima in every direction, as the one-line reading asks. [Computed.]
   - At q = 3 the whole one-qutrit Clifford group finds 14 such states, and they make a tetrahedron on E's Bloch sphere.
     - The 4 stabilizer states are its corners.
     - The 4 states with S = 5/3 sit at the face centres. Each is a Clifford image of the Norell state (−|0⟩ + 2|1⟩ − |2⟩)/√6.
     - The 6 with S = 1/3 + 2/√3 sit at the edge midpoints. Each is a Clifford image of the Fourier element's +1 eigenstate; φ_F+ = (|0⟩ + |+⟩)/‖·‖ is one of them.
     - The symmetry is SL(2, 3) modulo ±1, the rotations of a tetrahedron. At p = 3 the stretch torus is just {±1}, so every Clifford map of SL(2, 3) commutes with it and maps E to itself.
   - Theorem M2 tests every zero-free state of E against changes orthogonal to E. A special state has a smaller stabilized subspace, so the reading asks more of it: to be a local maximum inside E as well. At the sizes computed every special state passes that too, so M2's "holds at 3, 5, 7 and 11" stands for them.
6. **The Fourier-minus state φ_F = (|0⟩ − |+⟩)/‖·‖, at every q ≥ 9.** Its sign operator has S_F as a simple top eigenvalue, and every other eigenvalue is smaller in size. So φ_F is a strict local maximum of mana in every direction. By Lemma 4 of the local-maxima page, so is φ_F ⊗ X for every X with the same size property. [FORCED: computed at every p < 2000 for k = 1, 2, with monotonicity in k; a bound from 107 on.] Theorem F of [`ONE_QUDIT.md`](ONE_QUDIT.md) later proved this for both Fourier states at every q, from closed forms.
   - From 25 on φ_F is E's best state (Theorem E3 of the edge page). The maximization here finds it the only best state at 11, 13, 17, 19 and 23 too, and tied with two others at 9.
   - The best states at 3, 5 and 7 also have the size property, and their products with each other and with one-line states pass.
   - At q = 3 two magic states appear by name. The best states of E are Clifford images of the Norell state, and the stretch face's one-line state (|1⟩ − |2⟩)/√2 is the strange state. Both have S = 5/3. Jain and Prakash name these two as the qutrit states of maximal mana (arXiv:2003.07164).

So the abstract's subspace wording is a coin. Read literally, it is the one-line reading, proved for the one-line eigenstates of every torus (Theorem M). Read state by state, it is false at every odd prime (Theorem M3). Lemma Z is the edge: a subspace of two or more lines always holds a state with a zero.

## The objects

- **Parts of E.** As on the two-line page: 2p sign patterns in θ, each split by the signs s_a, s_b of W on the axes x = 0 and m = 0. K = 1 − s_a − s_b + σ(0).
  - Every K = 0 part reaches |0⟩ or |+⟩, so its infimum of S is 1.
  - The K = −2 parts have their infimum at the part's end, |β/α| = 2|cos θ|/√q.
  - At q = 3 the K = ±2 parts pinch to a point at the stabilizer states (|0⟩ + ω^a(|1⟩ + |2⟩))/√3, where S → 1.
- **Lemma E.** With overlap g = 1/√q between |0⟩ and |+⟩, and C = Σⱼ σ(j)e^(2πij/p):
  - ⟨0|M|0⟩ = (1 + (q − 1)s_a)/q
  - ⟨+|M|+⟩ = (1 + (q − 1)s_b)/q
  - ⟨0|M|+⟩ = q^(−3/2)[1 + (q − 1)(s_a + s_b − σ(0)) + (q − 1)(q/p)C̄]

  The eigenvalues λ₁ ≥ λ₂ solve det(H − λG) = 0, with G = [[1, g], [g, 1]].
- **The product test.** The sign operator of φ₁ ⊗ φ₂ ⊗ ⋯ is M₁ ⊗ M₂ ⊗ ⋯ (Lemma 4 of the local-maxima page). Each Mᵢ maps every eigenspace of its block's torus to itself. So on the complement of V₁ ⊗ V₂ ⊗ ⋯ the eigenvalues are the products x₁x₂⋯, each xᵢ an eigenvalue of Mᵢ on an eigenspace of block i, not all of them on Vᵢ.
  - On a choice of parts the xᵢ are fixed, and S ranges down to the product of the parts' infima. So the choice holds a failing state exactly when the largest product exceeds the product of the infima.
  - Two factors in E of equal blocks may be equal, or related by a one-block Clifford map C. Then the state is fixed by (C⁻¹ ⊗ C)·SWAP. Its antisymmetric direction joins the complement, with eigenvalue λ₁λ₂ times the other factors' eigenvalues.

## Proofs

**Lemma Z.** Take orthonormal a and b in the subspace. Then Σ_u W_a(u)W_b(u) = |⟨a|b⟩|²/D = 0, so W_a(u)W_b(u) ≤ 0 at some point u. At u the Wigner value of xa + yb is a Hermitian form in (x, y) with matrix [[W_a(u), X(u)], [X̄(u), W_b(u)]]. Its determinant is W_aW_b − |X|² ≤ 0. So the form is not definite, and some (x, y) ≠ 0 makes it 0. □

**Lemma E.** W of |0⟩ is [x = 0]/q and W of |+⟩ is [m = 0]/q, which gives the diagonal, since the sign at the origin is +1. The cross term (1/q)⟨0|A_u|+⟩ is e(−Tr(xm)/p)/q^(3/2), with e(x) = e^(2πix). Summed against the signs it gives:
- the origin, 1;
- the two axes, (q − 1)(s_a + s_b);
- the generic points, Σⱼ Nⱼσ(j)e(−j/p) with Nⱼ = (q − 1)(q/p − [j = 0]), which is (q − 1)(q/p)C̄ − (q − 1)σ(0). □

**Proof of (a).** Fix p ≥ 5.
- *The first factor.* Take a pattern m₁ with σ(0) = +1. Its part with both axes positive reaches |0⟩ and |+⟩, and there Lemma E's block is [[1, h], [h̄, 1]] with h = (p + (p − 1)C̄)/p^(3/2). The trial vector (1, h̄/|h|) gives λ₁ ≥ (1 + |h|)/(1 + 1/√p). Every pattern's C has |C| = 1/sin(π/(2p)) ≥ 2p/π. So |h| ≥ (2(p − 1)/π − 1)/√p.
- *The second factor.* Take any pattern m. Its numbers are v(λ) = Σ f(y)λ(y) over y in F_p^×, with f((1 + c)/(1 − c)) = σ̂(c) for c ≠ ±1 and f(−1) = 0.
  - Weight each character by u(λ) = 1 + Re w(λ)/A. Here w(λ) is the conjugate of σ̂(3)λ(r₃) + σ̂(−3)λ(r₋₃), with r_c = (1 + c)/(1 − c) and A = 2|σ̂(3)|. So 0 ≤ u ≤ 2.
  - Orthogonality of the characters gives Σ u = p − 1 and Σ v u = (p − 1)(σ̂(0) + |σ̂(3)|), since r₃ = −2 and r₋₃ = −1/2 are not 1 when p ≥ 5.
  - Leave out the trivial character, whose |v| is at most L(p) = Σ_{c≠±1} |σ̂(c)|. Let V* be the largest nontrivial v. Since 0 ≤ u ≤ 2, (p − 1)(σ̂(0) + |σ̂(3)|) − 2L(p) ≤ V*((p − 1) − u(trivial)). So whenever σ̂(0) + |σ̂(3)| − 2L(p)/(p − 1) is positive, V* is positive and at least that. Here σ̂(0) = ±1/p.
  - The pattern's signs are +1 on an arc of ℓ = (p ± 1)/2 of the p-th roots of unity. So for c ≠ 0, |σ̂(c)| = (2/p)|sin(πcℓ/p)/sin(πc/p)|. That is at most (2/p)/|sin(πc/p)|, and for odd c it is 1/(p|sin(πc/(2p))|). In particular |σ̂(3)| = 1/(p sin(3π/(2p))) ≥ 2/(3π). Summing the bound over c = ±2, …, ±(p − 1)/2 with sin x ≥ 2x/π gives L(p) ≤ 1/p + 2(H_{(p−1)/2} − 1) ≤ 2 ln((p − 1)/2) + 1/p.
- *The bound.* So R_p ≥ F(p) = [(√p − 1)/(√p + 1) + 2(√p − 1)/π][2/(3π) − 1/p − 2L(p)/(p − 1)].
  - Both factors are positive and increasing from 191 on. The second is increasing because ln((p − 1)/2)/(p − 1) falls once (p − 1)/2 > e.
  - F(191) = 1.002367 > 1.
  - Below 2000 every computed R_p exceeds 1, the smallest being R₅ = 1.465093.
- *The failing states.* Take φ₁ = |0⟩ + ε e^(−iθ₁)|+⟩ with θ₁ in pattern m₁, and φ₂ = |0⟩ + ε e^(−iθ₂)|+⟩ with θ₂ in a pattern that reaches near₁, both normalized, with ε > 0 small. Both lie in K = 0 parts, have no Wigner zeros, and S(φ₁)S(φ₂) → 1. The change v₁ ⊗ ψ_χ is orthogonal to E ⊗ E. Here v₁ is the top eigenvector of M₁ on E, and ψ_χ is the one-line state of the character that reaches near₁. Its eigenvalue is λ₁ v(χ) = R_p > S once ε is small. Since ⟨φ₁ ⊗ φ₂|M|v₁ ⊗ ψ_χ⟩ = 0, Lemma A of the two-line page gives the climb. □

**Proof of (b).** At q = 3 the pattern around θ = 0 has signs (+, −, −) on Tr(xm) = 0, 1, 2. So C = 2, and its part with both axes positive is the whole pattern, reaching |0⟩ and |+⟩.
- *One qutrit.* Lemma E gives h = 7/(3√3), so the eigenvalues are (1 ± h)/(1 ± 1/√3) = 1/3 ± 2/√3. The eigenvectors are v₁, v₂ ∝ |0⟩ ± |+⟩. The third line, (|1⟩ − |2⟩)/√2, has μ = σ̂(0) = −1/3.
- *Three copies.* For ψ = φ ⊗ φ ⊗ φ the sign operator is M_φ^⊗3. On E^⊗3 its eigenspace for λ₁λ₂² is spanned by v₁v₂v₂, v₂v₁v₂ and v₂v₂v₁, and only their sum is symmetric. The permutations of the qutrits are Clifford maps that fix ψ. So the stabilized subspace lies in the symmetric part, and (v₁ ⊗ v₂ − v₂ ⊗ v₁) ⊗ v₂ is orthogonal to it. Its eigenvalue is (1/3 + 2/√3)(1/3 − 2/√3)² = (11/9)(2/√3 − 1/3) = 11(2√3 − 1)/27, and 11(2√3 − 1) = 27.105 > 27.
- *The threshold.* S(ψ) = S(φ)³ → 1 as t → 0. So ψ fails once S(φ)³ < 11(2√3 − 1)/27. At θ = 0 that is exactly when t < 8.426416 × 10⁻⁴ or t > 1186.74: the Fourier element swaps |0⟩ and |+⟩, so S is unchanged by t ↦ 1/t, and S increases on (0, 1].
- *Equivalent factors.* The sign operator of Cφ is C M_φ C⁻¹, and φ′ has φ's sign operator. So X = (C⁻¹ ⊗ C)·SWAP ⊗ 1 fixes ψ = φ ⊗ Cφ ⊗ φ′, commutes with M and squares to 1. The direction (v₁ ⊗ Cv₂ − v₂ ⊗ Cv₁) ⊗ v₂ has X = −1, so it is orthogonal to V and to Mψ, with eigenvalue λ₁λ₂².
- *Two qutrits.* For φ ⊗ φ the only new direction is v₁ ⊗ v₂ − v₂ ⊗ v₁, with eigenvalue λ₁λ₂ = −11/9. □

**Proof of item 6.** Let q ≥ 9.
- *φ_F's part.* φ_F lies in the K = −2 part of the pattern around θ = π, since 4cos²π = 4 < q. There C is real and negative, C = −1/sin(π/(2p)). So h = q^(−3/2)[3q − 2 − q(q − 1)g₀] is real and negative, with g₀ = 1/(p sin(π/(2p))) ≥ 2/π.
- *The block on E.* Lemma E's block is [[1, h], [h, 1]]. Its eigenvalues are (1 − h)/(1 − g), which is S_F with eigenvector φ_F, and (1 + h)/(1 + g), which is smaller in size.
- *The one-line states.* Every μ is v ∓ 2/q, so |μ| ≤ L(p) + 2/q.
  - At k = 1, S_F ≥ 1 + (√p + 1)(2/π − 2/p), which exceeds L(p) + 2/p for p ≥ 107. The difference is 0.041 at 107 and increasing from there: its derivative times √p is above 1/π − 1/p − 2√p/(p − 1), which increases and is 0.114 at 107.
  - At k ≥ 2 the trivial character's v joins the list, so every |μ| is at most max|v| + 2/q over all characters. L(p) bounds that maximum too. Below 2000 the computed margins are at least 2.208367 at k = 1 (p ≥ 11) and 2.222222 at k = 2 (all characters).
  - For fixed p, S_F grows with k (since g₀ > 2/q), while max|v| + 2/q falls. So k = 1 at p ≥ 11 and k = 2 at p = 3, 5, 7 cover every q ≥ 9. □

## Expectation, scored

The addendum's nine items, as written:

1. No zero-free planes: **held** (proved).
2. Lemma E matches the brute force, and near |0⟩ its top eigenvalue is the best S at 3, 5 and 7: **held**. The largest λ₁ over the parts that reach |0⟩ equals the best S to 10⁻⁹ at 3, 5 and 7. It is 2.5815 at 9 and 4.0823 at 27, as the hand values said (2.58, 4.08), below the best S there; at 11 it is 2.9312.
3. Qutrits fail at four, on 1 ⊗ 3 qutrits: **held**. The ratio is 1.498924. The hand estimate, 1.36, used only the parts next to |0⟩; a part next to |+⟩ has λ₁ = 4.496771.
4. Qutrits pass at three or fewer: **died.** A product with two Clifford-equivalent factors fails on three qutrits, by up to 11(2√3 − 1)/27. The item missed the swap-type symmetry. Without such a pair the largest ratio is 25/27, the hand value. On two qutrits everything passes.
5. 5, 7 and 11 fail at two qudits: **held**, at 1.465093, 1.930317 and 2.728356 (hand: 1.47, 1.93, 2.73).
6. Entangled states pass in the item-4 spaces: **held** in every sample.
7. The best state of E passes at every q, with a proof: **held**, with a proof from 25 on. The proof covers φ_F from 9 on, and φ_F is the best state from 25 on (Theorem E3). Below 25 the best states are found by maximization, and all pass.
8. Best states and one-line states pass in products: **held** at every size checked.
9. Every failure is confirmed from the full Wigner function, S rising at every step: **held**.

The closing line asked for items 3 and 5. Both held, so with the two-line page the reading failed at every odd prime below 2000. The proof of (a), which was not foreseen, removes that bound.

## What was checked

All in [`products.py`](products.py), output in [`products_out.txt`](products_out.txt). The run ends "all checks hold: True", in about 80 seconds.

- **A. Lemma Z.** At D = 3, 9, 27, 5, 25, 7, 49, 11 and 13: the overlap identity to 10⁻¹⁵, and a state with a zero built from every random pair.
- **B. Lemma E.** Nine sizes, 60 states each, on E and on the whole spectrum. The Fourier element maps E to itself. The critical points of S on E are tested at 14 sizes: every one is a top eigenvector, and every μ lies below its S. The 14 special states at q = 3 come from all 216 one-qutrit Clifford elements.
- **C. Products.** Every factorization with a factor in E: on up to 4 qutrits (85 factorizations at 4), and on 2 qudits for p = 5, 7, 11. Each factor ranges over its parts, its critical states and its one-line states. Clifford-equivalent pairs are counted separately.
  - At p = 3 the largest ratios are 1/3, 5/9, 25/27 and 1.728126 on 1 to 4 qutrits.
  - Pairs first fail on 3 qutrits. On 4 qutrits a pair reaches 55/27.
- **D. The brute force.**
  - Six failures are rebuilt from Clifford matrices, inside their parts: three on 4 qutrits, and E ⊗ E at 5, 7 and 11. The top eigenvalue on the complement and S match the formulas to 10⁻⁹, and S rises at all seven step sizes from 10⁻⁴ to 3.
  - Three qutrits: the symmetric part, of dimension 4, and the twisted one, of dimension 6, each match 11(2√3 − 1)/27 to 12 digits. The two-sided threshold is checked on 4001 values of t from 10⁻⁹ to 10⁹.
  - Random products match the formula to 10⁻¹⁴. Entangled states are sampled as in item 3.
- **E. φ_F and the best states.**
  - Every p < 2000 at k = 1, 2, against the bound.
  - The best states at 3, 5, 7, 9, 11, 13, 17, 19, 23, 25 and 27, found from 40 well-spread starts: 4, 2, 2 and 3 maximizers at 3, 5, 7 and 9, and one, φ_F, from 11 on.
  - The whole spectra of φ_F at 13 sizes and of 14 products.
  - At q = 3, the tetrahedron: corners, face centres and edge midpoints; each face-centre state a Clifford image of the Norell state and each edge state one of the Fourier +1 eigenstate, found among all 216 Clifford elements; S = 5/3 for the strange and Norell states.
- **F. Two qudits.** R_p at every prime 5 ≤ p < 2000. The three bounds of the proof hold at each prime, for every pattern. F is checked to be increasing on a grid up to 10¹².

## Dead ends and limits

- **The first run built its qutrit test states outside their parts.** At q = 3 the K = ±2 parts pinch to a point at the stabilizer states, and a fixed step from the part's end left the part. In all three qutrit rows of the brute force the top eigenvalue then disagreed with the formula: 1.378 against 1.543 twice, and 0.659 against 1.499, where the misbuilt E(3) ⊗ E(27) state passed. Built strictly inside, all three agree to 10⁻⁹ and fail. The exact analysis was not affected.
- **The best-state search started on one pole.** At q = 3 one best state sits at a pole of the grid, so every start landed there, and only one of the four best states was found. Starts spread evenly over the sphere find all four.
- **Item 4 missed a symmetry.** Equal or Clifford-equivalent factors give the product a swap-type symmetry. That shrinks the stabilized subspace and adds the antisymmetric direction, and at q = 3 that direction fails.
- **Limits.**
  - "Passes" is shown against the subspaces named: products of the blocks' torus eigenspaces and their symmetric parts. Other finite subgroups of the Clifford group have other stabilized subspaces, not tested here. For one qudit the one-line ones are sorted in [`ONE_QUDIT.md`](ONE_QUDIT.md).
  - Entangled states are sampled, not proved.
  - The special states of E are checked only at the sizes listed.
  - The failing states lie next to stabilizer states, which have zeros. At p = 3 the margin is 0.39%, and the failing three-qutrit state tested has its smallest Wigner value about 5 × 10⁻¹² of the mean: zero-free, but only just. The proofs do not depend on that size.
  - The one-line reading is untouched: Theorem M stands. Products of special states and one-line states, whose subspaces are lines, pass in every factorization tested.

## Is it new?

- **The literature checked.**
  - Erew and Goldstein ([arXiv:2512.19657](https://arxiv.org/abs/2512.19657)) state the conjecture from numerical results on small registers.
  - Two web searches (2026-12-30) found their paper and others that, from what the searches showed, do not test it on products or on symmetric subspaces.
  - The qutrit states of maximal mana, the strange and Norell states, were named earlier (Jain and Prakash, [arXiv:2003.07164](https://arxiv.org/abs/2003.07164)). The four S = 5/3 states of E are Clifford images of the Norell state. The tetrahedron is the classical fact that SL(2, 3) modulo ±1 is the tetrahedral group, seen on E.
- **What is claimed.** Nothing here is claimed as new beyond what those searches covered. It extends the torus pages: one more sentence for the torus row of CONTRIBUTIONS.md, not a new entry.

## Run it

```
python -I -B -X utf8 products.py
```

from this folder. It writes [`products_out.txt`](products_out.txt) and runs at below-normal priority.
