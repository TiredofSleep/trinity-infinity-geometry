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

## Addendum: the two-line space (written before its computation)

*30 December 2026, after the local-maxima page was pushed (8ad856e), on Brayden's "push it when it passes and keep going". Exploration, not a sealed round.*

### The question

Erew and Goldstein state their conjecture twice. In their introduction and conclusion it is about a *Clifford-stabilizer state*. Their Definition 5 makes that the single state of a one-line stabilized subspace, and Theorem M covers it for tori. Their abstract words it more broadly: stabilized subspaces whose Wigner functions never vanish maximize mana against changes in the orthogonal complement. On that broader reading every state of a larger stabilized subspace counts, if its Wigner function never vanishes. Their tables cover only non-degenerate eigenstates. Of degenerate ones they say only that the states are critical within a constrained subspace.

The first larger case on the tori is the stretch face's two-line eigenspace E of one block of size q, spanned by the two stabilizer states |0⟩ and |+⟩ (see [`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md)). Is every state of E with no Wigner zeros a local maximum of mana against changes orthogonal to E?

### What was already seen before this addendum was written

- **The test.** The sign operator M_ψ of a state ψ in E commutes with the torus, so it maps E and each one-line eigenspace to itself. So against changes orthogonal to E, S changes by ε²(⟨δ|M_ψ|δ⟩ − S)/(1 + ε²). The state passes exactly when every eigenvalue μ of M_ψ on the one-line states is below S.
- **The eigenvalues depend only on signs.** On the one-line states they are μ = Σ_u sign(W_ψ(u)) W_χ(u), so they depend on ψ only through the sign pattern of its Wigner function. S, on the other hand, falls to 1 as ψ approaches a stabilizer state. So the danger is near |0⟩ and |+⟩.
- **Two hand calculations**, from a formula derived but not yet checked. At q = 3 the eigenvalue near |0⟩ is ±1/3, far below S ≥ 1. At q = 5, one sign pattern near |0⟩ gives an eigenvalue of about 1.43, above S ≈ 1.
- **A global inequality.** For every state φ, Σ|W_φ| ≥ Σ_u sign(W_ψ(u)) W_φ(u) = ⟨φ|M_ψ|φ⟩. So if some μ exceeds S, S rises along the whole path toward that one-line state, not only for small steps.

### Expectations for the checks (scored on the results page)

1. **Structure.** For every state of E, the sign operator maps E to itself and acts on each one-line state as a number, which depends only on the sign pattern. Confidence: 95%.
2. **The formula.** The derived closed formula for those numbers, in terms of the Fourier coefficients of the sign pattern over F_p, matches the brute force as multisets. Confidence: 75%.
3. **Qutrits.** At 3, 9, 27 and 81 levels, every state of E with no Wigner zeros passes. Confidence: 80%.
4. **Larger primes.** At every size checked with p ≥ 5, some states of E with no Wigner zeros fail, and they lie near the two stabilizer states. Confidence: 70%.
5. **The best state of E**, its most magic one, passes at every size checked. Confidence: 85%.
6. **The failures are robust.** Each failure is confirmed directly from the Wigner function: S rises at every step size along the path. Confidence: 95%.
7. **A proof for prime powers.** For q = pᵏ with k ≥ 2 and p ≥ 5, the characters that are trivial on F_p give a failure in closed form. Confidence: 70%.
8. **The failing share of E shrinks as q grows.** Away from the stabilizer states S grows like √q, and the eigenvalues do not. Confidence: 65%.

If 3 and 4 hold, the broad reading is false and the narrow reading stands for tori. The edge is then literally the edge space.

### A slip found before computing (same day, still before any run)

Re-deriving the formula in the stretch face page's own convention showed that the hand calculations above used the wrong phase. The kernel there is e(−my), so the Wigner function of a state of E depends on Tr(xm), not on Tr(2xm). In that convention the eigenvalue on the one-line state of χ is

  μ_χ = Σ σ̂(c) χ((1 + c)/(1 − c)) + (χ(−1)/q)(1 − s_a − s_b + σ(0)),

summed over c in F_p with c ≠ ±1. Here σ̂ is the Fourier transform over F_p of the sign pattern σ(j) on the generic points with Tr(xm) = j, and s_a, s_b are the signs on the two axes. So the two largest Fourier coefficients, c = ±1, drop out. Redone by hand, the largest eigenvalue near |0⟩ at q = 5 is about 0.69, not 1.43, and it is below S. Item 7's construction fails too: near |0⟩ the characters trivial on F_p give at most 1 − 2 Re σ̂(1) < 1.

The items above stay as written and will be scored as written. Revised before computing:
- **4′.** Near the stabilizer states, a failure needs several higher harmonics (c = ±3, ±5, ...) to line up. So failures are expected only from some prime on, not at 5. Confidence that some prime below 2000 fails: 60%. Confidence that 5 and 7 pass: 75%.
- **7′.** Withdrawn.
- **3** (qutrits) is unaffected and becomes a proof: for p = 3 only c = 0 survives, so μ ≤ 1/3 + 2/q ≤ 1 < S. Confidence: 90%.

## Addendum: products of blocks (written before its computation)

*30 December 2026, after the two-line page was pushed (8a66e14), on Brayden's "yes, push it and keep going". Exploration, not a sealed round.*

### The question

The two-line page tested the state-by-state reading on one block. It holds at p = 3, 5, 7 and 11 there. Erew and Goldstein's introduction words it for any Clifford-stabilizer state with no Wigner zeros, against changes orthogonal to the stabilized subspace. Does it still hold at 3, 5, 7 and 11 on two or more blocks, where the stabilized subspace is a tensor product such as E ⊗ E?

### What was already seen before this addendum was written

- **Products.** By Lemma 4 of the local-maxima page, the sign operator of φ₁ ⊗ φ₂ is M_φ₁ ⊗ M_φ₂, so its eigenvalues are products.
- **A leak.** Take φ₁ in block 1's E and φ₂ in block 2's E, so that the stabilized subspace is E ⊗ E. A change ψ ⊗ e, with ψ a one-line state of block 1 and e in block 2's E, is orthogonal to E ⊗ E. On it the sign operator acts by μ(φ₁) times the eigenvalues of M_φ₂ on E. Inside one block those eigenvalues did not count, since E-directions are in the subspace. In a product they do.
- **The block on E, by hand** (the formula is derived, not yet checked). Near |0⟩, with σ(0) = +1, the sign operator on E has matrix entries 1, (1 + (q − 1)σ(0))/q and 1/√q + ((q − 1)/(p√q)) C̄, where C = Σⱼ σ(j)e^(2πij/p), against the overlap 1/√q of |0⟩ and |+⟩. Its top eigenvalue grows like √q/(p sin(π/(2p))), while S falls to 1. By hand, the largest over the sign patterns is 5/3, 2.110 and 2.436 at q = 3, 5 and 7. These are the best states' values of S at those sizes. It is 2.58 at 9, 4.08 at 27 and 6.64 at 81.
- **The products near |0⟩ ⊗ |0⟩, by hand.** The largest ratio of an eigenvalue on the complement to S is the largest μ near |0⟩ in block 1 times that top eigenvalue in block 2.
  - At p = 3, μ ≤ 1/3, so the ratio is about 1.36 for 1 ⊗ 3 qutrits, 0.86 for 1 ⊗ 2 and 25/27 for three single qutrits.
  - At p = 5, 7 and 11 the largest μ near |0⟩ is 0.694, 0.792 and 0.931, so two single qudits give about 1.47, 1.93 and 2.73.

### Expectations for the checks (scored on the results page)

1. **No zero-free planes.** Every subspace of dimension at least 2 contains a state whose Wigner function vanishes somewhere. The reason: for orthogonal a and b, Σ_u W_a(u)W_b(u) = |⟨a|b⟩|²/D = 0. So the abstract's wording, read literally, covers only one-line subspaces. Confidence: 95%.
2. **The block on E.** The 2 × 2 formula matches the brute force, and near |0⟩ its top eigenvalue equals the best state's S at 3, 5 and 7. Confidence: 75%.
3. **Qutrits fail at four.** On 1 ⊗ 3 qutrits, some product state of E ⊗ E with no zeros is not a local maximum against changes orthogonal to E ⊗ E. Confidence: 80%.
4. **Qutrits pass at three or fewer.** On at most 3 qutrits, every product state with no zeros in every torus eigenspace of dimension at least 2 passes. The closest case by hand is 25/27. Confidence: 55%.
5. **5, 7 and 11 fail at two qudits**, on E ⊗ E of two single qudits. Confidence: 80%.
6. **Entangled states.** In the spaces of item 4, random states and states near the stabilizer states pass too. Confidence: 50%.
7. **The best state of E passes at every q, with a proof.** Its eigenvalues on the one-line states grow at most like log p, and its S grows like √q. Confidence: 75%.
8. **Best states and one-line states.** Their products pass at every size checked. Confidence: 80%.
9. **Each failure is confirmed straight from the Wigner function** of the whole state, built from Clifford matrices: S rises at every step size along the path. Confidence: 95%.

If 3 and 5 hold, the state-by-state wording fails at every odd prime. If 1 holds, the abstract's wording is the one-line reading, which Theorem M proves for tori.

## Addendum: one qudit, every Clifford-stabilizer state (written before its computation)

*30 December 2026, after the products page was pushed (3a59cfb), on Brayden's "yes, push it and keep going". Exploration, not a sealed round.*

### The question

By Lemma Z of the products page, the abstract's wording, read literally, is about stabilized subspaces of one line: the Clifford-stabilizer states. Theorem M covers the torus ones. Which other Clifford-stabilizer states does one qudit of prime size p have, and is every one with no Wigner zeros a strict local maximum of mana? An outside read of Erew and Goldstein's paper (30 December) found numerical work on one qutrit, one ququint and small qubit registers, and no list of the one-qudit Clifford-stabilizer states in the parts read.

### What was already seen before this addendum was written (by hand, not yet checked)

- **Which groups can fix a zero-free state.** A state fixed by a Weyl element other than 1 is a stabilizer state, which has zeros. So the stabilizer of a zero-free state maps one-to-one into SL(2, p).
  - If its order is divisible by p, it holds an element of order p. If that element has a fixed point on phase space, its eigenspaces are |x₀⟩ and the planes span{|x₀ + y⟩, |x₀ − y⟩}, whose states vanish off three columns: zeros for p ≥ 5. If it has no fixed point (a shear followed by a translation off the shear's image), its p eigenvalues are distinct, and its eigenstates are cubic phase states ψ(x) ∝ ω^(ax³ + bx): the qudit T states.
  - Otherwise, by Dickson's list, the image is cyclic (inside a torus), binary dihedral (inside the normalizer of a torus), or binary tetrahedral, octahedral or icosahedral.
- **The lines of each kind.**
  - Cyclic: the torus lines of Theorem M.
  - Binary dihedral: in E, the two eigenstates φ_F± of the Fourier element. For the torus whose order is divisible by 4 (the stretch torus when p ≡ 1 mod 4, the turn torus when p ≡ 3 mod 4), four states in the span of the two lines of order-4 characters. Index 3 and beyond give no lines, since an element squaring to a scalar has only two eigenvalues.
  - Exceptional: a line needs a one-dimensional character of multiplicity one, so only small p.
- **The T states.** Their Wigner values are cubic sums B(2a, c)/p² over c in F_p, each taken p times.
  - If p ≡ 2 mod 3, cubing is a bijection of F_p, so B(2a, 0) = 0: the T state has zeros.
  - For every p ≥ 5, Σ_c B⁴ = 2p³ − p² (the s = 0 terms give p², and each s ≠ 0 gives a squared quadratic Gauss sum p). By Hölder, S ≥ (Σ W²)^(3/2)/(Σ W⁴)^(1/2) = p/√(2p − 1), which exceeds √(p/2). So by Lemma 2 of the local-maxima page, every zero-free T state is a strict local maximum.

### Expectations for the checks (scored on the results page)

1. **Nothing else.** A brute-force search at p = 3, 5 and 7, through every pair of Clifford elements (one of them from a list of class representatives), finds no Clifford-stabilizer line outside these families. Confidence: 75%.
2. **The T states at p ≡ 1 mod 3 have no zeros** at every such prime below 10⁴. Confidence: 70%.
3. **So they are strict local maxima there.** The fourth moment and the bound p/√(2p − 1) check exactly, and the brute force agrees at small p. Confidence: 95%, given item 2.
4. **The order-4 dihedral states have no zeros, and S > √(p/2)** at every prime tested, so they pass by Lemma 2. Confidence: 50%.
5. **φ_F+ passes at every q ≥ 5**, by a bound like φ_F's from about 250 on, and by computation below. Confidence: 70%.
6. **Exceptional lines** exist only at small p, and every zero-free one passes. Confidence: 60%.
7. **The qutrit.** Every zero-free Clifford-stabilizer state of one qutrit passes. Confidence: 85%.
8. **Overall.** Erew and Goldstein's conjecture, read literally, holds on one qudit at every prime tested. Confidence: 55%.

## Addendum: no zeros when the stabilizer's order is prime to p (written before its computation)

*30 December 2026, after the one-qudit page was pushed (65a22e1), on Brayden's "yes, push it and keep going". Exploration, not a sealed round.*

### The question

The one-qudit page left one family open above p = 1000: the dicyclic lines of orders 3, 4 and 6. There was no proof that their Wigner functions never vanish, and none that S > √(p/2). Their smallest Wigner values fall to 9 × 10⁻⁶ of the mean.

### What was already seen before this addendum was written (by hand, not yet checked)

- Let ψ span a one-line joint eigenspace of a group G of Clifford operations on n qudits of odd prime size p, with |G| prime to p. As on the one-qudit page, a translation moves G into Sp(2n, p). Since μ(−1) is the parity operator up to sign and commutes with μ(G), −1 may be added to G.
- **The projector.** |ψ⟩⟨ψ| = (1/|G|) Σ_(h∈G) conj χ(h) μ(h), where χ is the character of G on ψ. So pⁿ W(u) = (1/|G|) Σ_h conj χ(h) Tr(μ(h) A_u).
- **Each term.** Tr(μ(h) A_u) ≡ Tr(μ(h) A_0) modulo a prime 𝔓 above p. Write A_u = D(u) A_0 D(u)† and A_0 = ±μ(−1). Then Tr(μ(h) A_u) is ±τ^c Tr(D((h − 1)u) μ(−h)) for some integer c.
  - If −h fixes no nonzero vector, this trace is a p-th root of unity times Tr μ(−h), and every p-th root of unity is ≡ 1 mod 𝔓.
  - Otherwise h is semisimple, so the fixed space of −h splits off, and both traces are divisible by p.
- **So pⁿ W(u) ≡ pⁿ W(0) = ±1 mod 𝔓, and W never vanishes.** This covers the dicyclic lines, the exceptional lines, the Fourier states and the torus lines at every prime, on any number of qudits. It contains Lemma 3 of the local-maxima page.
- With no zeros, a dicyclic line is a strict local maximum exactly when it is the simple top eigenvector of its sign operator. S > √(p/2) is enough (Lemma 2).

### Expectations for the checks (scored on the results page)

1. **The projector formula.** For every line of the one-qudit brute force at 5 ≤ p ≤ 23, the sum over its full stabilizer reproduces its Wigner function to 10⁻¹². Confidence: 95%.
2. **The traces.** At 5 ≤ p ≤ 23, Tr μ(h) = ±1 for every h ≠ 1 in SL(2, p) of order prime to p. For h ≠ −1, Tr(μ(h) A_u)/Tr(μ(h) A_0) is a p-th root of unity at every u. Confidence: 90%.
3. **Two qudits.** On two qudits of sizes 3 and 5, every one-line eigenspace of a random symplectic element of order prime to p has no Wigner zeros. The congruence holds term by term, with the terms divisible by p where −h fixes a vector. Confidence: 85%.
4. **The control.** Some one-line eigenspaces of Clifford elements of order divisible by p, on one or two qudits, do have zeros. Confidence: 80%.
5. **The dicyclic lines above 1000.** Every dicyclic line of orders 3, 4 and 6, at every prime 1000 < p < 3000, has S > √(p/2). With the congruence, all of them are strict local maxima. Confidence: 85%.
6. **Exploratory: the stretch families far out.** At primes near 10⁵, ρ of the stretch torus's dicyclic lines lies between 0.76 and 0.83. Confidence: 60%.

If items 1 to 3 hold, the conjecture for one qudit at a prime p comes down to the spectral condition on the dicyclic lines.

## Addendum: the qudit CCZ state and the cubic-phase states (written before its computation)

*31 December 2026, after the no-zeros page was pushed (cf03be7), on Brayden's "yes, no worries on the download... keep going". Exploration, not a sealed round.*

### The question

Theorem P covers stabilizers of order prime to p. On one qudit, the zero-free states it misses are the T states at p ≡ 1 mod 3 (Theorem T). On n qudits the T states have relatives: the cubic-phase states ψ_f = p^(−n/2) Σ_x ω^(f(x)) |x⟩, for f a cubic polynomial on F_p^n. Each is a Clifford-stabilizer state, since the diagonal gate of f turns every shift into a Clifford operation. Their stabilizers have order divisible by p. The best known is the CCZ state, f = x₁x₂x₃ on three qudits. Erew and Goldstein tested single qutrits and ququints. Which cubic-phase states have no zeros, and are those strict local maxima of mana?

### What was already seen before this addendum was written (by hand and in one scratch computation, not yet checked)

- **The Wigner function.** For a cubic polynomial f with cubic part f₃, f(x + z) − f(x − z) = 2∇f(x)·z + 2f₃(z). So W(x, m) = p^(−2n) K(2∇f(x) + m), with K(b) = Σ_z ω^(2f₃(z) + b·z). For each x, the map m ↦ b is one-to-one, so every value K(b) appears exactly pⁿ times, and S = p^(−n) Σ_b |K(b)|.
- **The CCZ state.** Summing over z₃ first gives K(b) = p·Kl(b₁, −b₂b₃/2) when b₃ ≠ 0, with Kl(a, c) = Σ_(z≠0) ω^(az + c/z), and K(b) = p(p[b₁ = 0] + p[b₂ = 0] − 1) when b₃ = 0. So
  S = p^(−2) [(p − 1)² Σ_(t≠0) |K(t)| + 6(p − 1)² + 2p − 1],
  with K(t) = Kl(1, t), the Kloosterman sum. At p = 3 this gives S = 41/9 and ρ = 0.877.
- **No zeros.** Every Kloosterman sum is ≡ p − 1 ≡ −1 modulo a prime above p, since ω^k ≡ 1 there. The values at b₃ = 0 are p times −1, p − 1 or 2p − 1. So K(b)/p ≡ −1 at every b, and the CCZ state has no Wigner zeros at any odd prime, p = 3 included. It is critical (criticality by symmetry, on the local-maxima page), so by Lemma 2 it is a strict local maximum wherever S > √(p³/2).
- **Hölder falls just short.** With the exact moments Σ_t K(t)² = p² − p − 1 and Σ_t K(t)⁴ = 2p³ − 3p² − 3p − 1, Hölder gives Σ_t |K(t)| ≥ (p^(3/2)/√2)(1 − 3/(4p) + ...), just below what Lemma 2 needs. A scratch linear program shows why. Among distributions on [−2, 2] with the semicircle's moments through degree 4, the smallest mean of |x| is exactly 1/√2. Through degree 6 it is 0.753197, and through degree 8 it is 0.788675.
- **The sixth moment is classical.** Σ_t K(t)⁶ = 5p⁴ − 10p³ − (b(p) + 9)p² − 5p − 1, with b(p) the coefficients of (η(τ)η(2τ)η(3τ)η(6τ))² (Hulek, Spandaw, van Geemen and van Straten). This repository checked it at every prime to 199 (`verify_sixth_moment.py`). With Deligne's bound |b(p)| ≤ 2p^(3/2), a degree-6 polynomial minorant of |x| on [−2, 2] should prove S > √(p³/2) for all large p.
- **Two qudits, by hand.** For a binary cubic form f, split F_p² into the lines through 0. Then K(b) = −p + p·#{rational roots v of f with b·v = 0} + Σ C(2f(v), b·v) over the other lines, with C(a, c) = Σ_t ω^(at³ + ct), the one-qudit T-state sum. Hence:
  - f = x²y has zeros at every odd p: K(b) = 0 whenever −b₂/2 is a non-square.
  - At p ≡ 2 mod 3, C(a, 0) = 0, so K(0) = p(r − 1), with r the number of rational roots. The forms with exactly one rational root have a zero at b = 0.
- **Literature (searched 2026-12-31).** No source found that links the CCZ state's Wigner function to Kloosterman sums, or that treats zeros of cubic-phase Wigner functions. Meyer, Šupić, Markham and Grosshans (arXiv:2405.14367) write the Wigner function of a Bell state turned by a one-qudit cubic gate as a one-variable cubic sum.

### Expectations for the checks (scored on the results page)

1. **The formula.** For random cubic polynomials on two and three qudits at p = 3, 5 and 7, W(x, m) = p^(−2n) K(2∇f(x) + m) matches the direct Wigner function to 10⁻¹². Confidence: 95%.
2. **CCZ, closed form.** At p = 3, 5, 7 and 11 the Kloosterman form matches the CCZ state's direct Wigner function to 10⁻¹², there are no zeros, and S matches the formula above. Confidence: 95%.
3. **CCZ, spectrum.** At p = 3, 5 and 7 the CCZ state is the simple top eigenvector of its sign operator, so a strict local maximum of mana by the whole spectrum. Confidence: 90%.
4. **CCZ, every prime.** A degree-6 minorant with the exact moments and Deligne's bound proves S > √(p³/2) for every prime p ≥ p₀ with p₀ ≤ 1000, and direct computation covers 3 ≤ p < p₀. So the CCZ state is a strict local maximum of mana at every odd prime. Confidence: 75%.
5. **CCZ far out.** At the primes from 99 000 to 101 000, ρ of the CCZ state is within 0.005 of 8/(3π) = 0.848826. Confidence: 80%.
6. **Exploratory: two qudits.** Representatives of every type of binary cubic form, at every prime from 3 to 23:
   - x²y has zeros at every prime, and at p ≡ 2 mod 3 the one-root type has a zero at b = 0. Confidence: 95%.
   - Each of the other types has zeros at some prime from 3 to 23. Confidence: 50%.
   - Every zero-free one is a strict local maximum by its whole spectrum, as the conjecture says. Confidence: 70%.

## Addendum: three-qudit cubic forms, nodes and cusps (written before its computation)

*31 December 2026, the same day, after Parts A to C of `ccz.py` ran (CCZ strict by its spectrum at 3, 5, 7 and 11) and while its Part D ran. Nothing below had been computed. Exploration, not a sealed round.*

### What was seen by hand before this addendum

- **Forms linear in one variable.** Suppose the cubic part is f₃(z) = z₃ g(z₁, z₂) + h(z₁, z₂), with g a binary quadratic form and h a binary cubic form. Summing over z₃ gives K(b) = p Σ ω^(2h(z′) + b′·z′), over the points z′ = (z₁, z₂) with g(z′) = −b₃/2. Since ω ≡ 1 modulo a prime above p, K(b)/p is congruent there to the number of those points.
  - *g nondegenerate.* The number is p − 1 or 2p − 1 when −det g is a square, and p + 1 or 1 when it is not. So K(b)/p ≡ −η(−det g) = ±1, and the state has no Wigner zeros at any odd prime, whatever h is. CCZ is g = z₁z₂, h = 0.
  - *g of rank 1,* say g = z₁². The set is empty when −b₃/2 is a non-square, so K(b) = 0 there: zeros at every odd prime, whatever h is.
  - For p ≠ 3, f₃ has this shape in some coordinates exactly when the plane cubic f₃ = 0 has a rational singular point, with tangent cone g = 0. So a rational node gives no zeros and a rational cusp gives zeros.
- **The twisted CCZ state,** g = z₁² − εz₂² with ε a non-square, h = 0. The circle-sum lemma of `verify_sixth_moment.py` gives K(b) ∈ {p(p + 1), −p K(t), p}. Hence S = p^(−2) [(p² − 1)(1 + Σ_t |K(t)|) + p²]. This exceeds the CCZ state's S by 2(p − 1)(Σ_t |K(t)| − 2p + 3)/p², which is ≥ 0 whenever Σ_t |K(t)| ≥ 2p − 3. At p = 3 both are 41/9.
- **Smooth cubics.** At p ≡ 2 mod 3, cubing is one-to-one on F_p, so K(0) = −p a_p, with a_p = p + 1 − #E(F_p) for the curve E: f₃ = 0. A smooth cubic then has a zero at b = 0 exactly when it is supersingular. The Fermat cubic x³ + y³ + z³ gives a product of three one-qudit cubic-phase states. By Theorem T of the one-qudit page, it is zero-free exactly when p ≡ 1 mod 3.

### Expectations (scored on the results page)

7. **Nodes.** For random h, with g = z₁z₂ and with g = z₁² − εz₂², at p = 3, 5, 7 and 11: no zeros. Confidence: 95%.
8. **Cusps.** With g = z₁² and random h, at the same primes: zeros at every prime. Confidence: 95%.
9. **The twisted CCZ state.**
   - Its S formula matches the direct Wigner function at p = 3, 5, 7 and 11, with no zeros, and it is strict by its whole spectrum there.
   - Σ_t |K(t)| ≥ 2p − 3 at every prime 3 ≤ p < 2·10⁵.
   - So, with the CCZ result, it is a strict local maximum at every odd prime.
   Confidence: 90%.
10. **Nodes, strictness.** Every random nodal example at p = 3, 5 and 7 is strict by its whole spectrum, as the conjecture says. Confidence: 60%.
11. **Exploratory: smooth cubics.** Weierstrass cubics y²z − x³ − axz² − bz³ (4a³ + 27b² ≠ 0), each cube class, at p = 5, 7, 11 and 13; and the Fermat cubic.
    - The Fermat cubic is zero-free exactly at 7 and 13. Confidence: 95%.
    - At 5 and 11, K(0) = −p a_p for every curve, so the supersingular ones have zeros. Confidence: 95%.
    - At 7 and 13, at least half of the curves are zero-free. Confidence: 50%.

## Addendum: the 27 lines on the fibre surfaces (written before its computation)

*1 January 2027, after `ccz.py` was pushed (94d4068) and before `lines.py` existed. Exploration on Brayden's "yes, keep going", not a sealed round. Here p ≡ 1 mod 3 unless a line says otherwise.*

### Setting

- The state is a smooth Weierstrass cubic f₃ = m(y²z − x³ − Axz² − Bz³) on three qudits, with m a cube-class multiplier. E is the curve f₃ = 0, and a_p = p + 1 − #E(F_p).
- For b ∈ F_p³ and c ∈ F_p, N_b(c) counts the z ∈ F_p³ with 2f₃(z) + b·z = c. So Φ(b) = Σ_c N_b(c) ω^c.
- The projective closure of that fibre is the cubic surface X_{b,c}: 2f₃(z) + (b·z)w² − cw³ = 0 in P³. Its plane w = 0 cuts out E, so N_b(c) = #X_{b,c}(F_p) − #E(F_p).
- Put T(b,c) = (N_b(c) − p² − a_p)/p. When X_{b,c} is smooth, the point count of a cubic surface makes T(b,c) the trace of Frobenius on the E₆ part of its Picard lattice. That trace is read off the 27 lines.

### What was seen before this addendum

Three scratch scripts ran, at 7 and 13 only.
- **The value at b = 0** matched Φ(0) = −p a_p + 2p Re(χ(2) g(χ̄) t_χ) for every state printed. Here χ is a cubic character, g(χ̄) is its Gauss sum, and t_χ = p⁻¹ Σ χ(f₃(P)) over the projective plane. |t_χ| was 1 on every supersingular curve printed and √3 on the j = 0 curves.
- **Zeros by line type.** The lines L_b: b·z = 0 of the plane were sorted by how they meet E: three rational points, one, none, tangent, or flex tangent. The zeros of the supersingular states never fell on a three-point line or on the flex tangent. They never fell on both halves b and νb of one line (ν a non-square).
- **W(E₆) on the 27 lines** (order 51840). Nineteen pairs (trace on E₆, rational lines) occur. The elements that fix a tritangent trio act on it in one of three ways, with these possible traces:
  - each line fixed: −2, 0, 1, 2, 3, 4, 6;
  - two lines swapped: −2 to 2;
  - a 3-cycle: −3 to 1.

Derived by hand, not yet checked by machine:
- **Integrality.** T(b,c) is always an integer, by the Chevalley–Warning congruence of Theorem H.
- **Zeros.** Φ(b)/p = Σ_c T(b,c) ω^c and Σ_c T(b,c) = −a_p. So, for p ≥ 5, b is a zero exactly when a_p = 0 and T(b,c) = 0 for every c.
- **Singular fibres.** X_{b,c} is singular exactly when c is a critical value of z ↦ 2f₃(z) + b·z. There are at most eight over F̄_p, in pairs ±c. c = 0 is one exactly when L_b is tangent to E.
- **The Eckardt fibre.** For b ≠ 0, the point (0:0:0:1) lies on X_{b,0}. Its tangent plane b·z = 0 cuts out three lines through it: the cone over L_b ∩ E. The map w ↦ −w preserves X_{b,0}, and twisting by it gives X_{νb,0}. Counting points on the lines through the origin gives T(b,0) + T(νb,0) = 2(r_b − 1), with r_b = #(L_b ∩ E)(F_p).
- **The line sum.** For b ≠ 0 and any c, Σ_{μ≠0} T(μb, c) = M_b(c) − p − a_p − T(0,c). Here M_b(c) counts the points z of the plane b·z = 0 with 2f₃(z) = c.
- **No full lines.** Suppose Φ(μb) = 0 for every μ ≠ 0. Then the line sum at c = 0 forces r_b = 1 and a_p = 0. At c ≠ 0 it forces τ_b = t_χ, where τ_b = Σ χ(f₃) over the rational points of L_b.
  - On a flex tangent the count M_b(c) is 0 or 3p, which is too far from p.
  - Otherwise |τ_b|² = p, while every T(0,c) ≥ −3 gives |t_χ| ≤ 3.
  - At p = 7, |t_χ|² = 7 would make the three values T(0,c) either {1, 4, −5} or {−1, −4, 5}. No element of W(E₆) has trace −4 or ±5.
  - So at no p ≡ 1 mod 3 does a line through the origin (0 removed) lie in the zero set.
- **Which Frobenius.** The cubic surfaces with E as a hyperplane section correspond to homomorphisms from the E₆ weight lattice to E. Those with Frobenius w number det(p − a_p w + w²) on E₆. So, over all such surfaces, the Frobenius is not uniform on W(E₆): it is weighted by that determinant.

### Expectations (scored on the results page)

12. **The dictionary**, at 7 and 13, every b and c. It covers the supersingular states and nine ordinary ones at each prime: y² = x³ + 1, y² = x³ + ν and one more curve, each with its three cube classes.
    - T(b,c) is an integer, Σ_c T(b,c) ω^c equals Φ(b)/p, and every zero has T(b,·) = 0. Confidence: 99%.
    - The singular fibres sit exactly at the rational critical values. c = 0 is among them exactly when L_b is tangent. Confidence: 95%.
    - Every smooth fibre's pair (T, rational lines) is one of the 19 pairs of W(E₆). Confidence: 95%.
13. **The Eckardt fibre**, at 7, 13 and 19, every b ≠ 0.
    - T(b,0) + T(νb,0) = 2(r_b − 1). Confidence: 99%.
    - For L_b not tangent, T(b,0) lies in the trace set above for the way Frobenius acts on the three lines. Confidence: 90%.
14. **The line sum** holds for every b ≠ 0 and every c at 7, 13 and 19. Confidence: 99%.
15. **No full lines.** The proof survives checking, and no state tested at any prime of this addendum has a line of zeros. Confidence: 90%.
16. **Nineteen, by line type.** The zeros at 19 have not yet been sorted this way.
    - No zero of a supersingular state at 19 falls on a three-point line or on a flex tangent. Confidence: 60%.
    - If a zero b does fall on a three-point line, then T(νb,0) = 4 and X_{νb,0} has exactly 15 rational lines. This is forced by item 13 and the trace table. Confidence: 95%.
17. **Larger primes.** Supersingular states at 43, 61, 67, 73, 79 and 97:
    - no zeros at all. Confidence: 80%.
    - |t_χ| = 1 on every supersingular state tested, so b = 0 is never a zero. Confidence: 75%.
18. **Exploratory: which Frobenius classes.** Pool the smooth fibres of the supersingular states, at 7 and separately at 13. The distribution of T there is closer, in total variation, to W(E₆) weighted by det(p − a_p w + w²) than to the uniform W(E₆). Confidence: 40%.
