# The torus states are local maxima of magic. Proved (2026-12-30)

Exploration on Brayden's request ("yes, push it and keep going", 2026-12-30). This is not a sealed round. Erew and Goldstein (arXiv:2512.19657) conjecture, from numerical results, the following. Take a state stabilized by a finite group of Clifford operations, with a Wigner function that never vanishes. Then it is a local maximum of mana against every change orthogonal to its stabilized subspace. When the state spans that subspace by itself, this is an ordinary local maximum. They checked single qutrits and ququints. This page proves the conjecture, in its strict form, for every one-line eigenstate of every maximal torus, on any number of qudits of any odd prime sizes. The expectation was written first: [`EXPECTATION.md`](EXPECTATION.md).

## What stands

Write D for the dimension of a register of qudits of odd prime sizes, W for the Wigner function of a pure state (it sums to 1), S = Σ|W|, and mana = log S. Write ρ = S/√D. The **sign operator** of a state ψ is M_ψ = (1/D) Σ_u sign(W_ψ(u)) A_u, with A_u the phase-point operators, so that ⟨ψ|M_ψ|ψ⟩ = S(ψ). A *strict local maximum* is a state with a neighbourhood in which every other state (other up to phase) has smaller S.

1. **Theorem M.** Every one-line eigenstate of every maximal torus of the Clifford group is a strict local maximum of S, and so of mana. This holds on any register of qudits of odd prime sizes, one prime or several. [FORCED: proved below; the numbers it rests on are checked by [`theorem_m.py`](theorem_m.py).]
   - So Erew and Goldstein's conjecture holds for this infinite family: every torus, every number of qudits, every odd prime.
2. **The criterion (Lemmas 1 and 2).** Take a state whose Wigner function never vanishes.
   - Near it, S is exactly the quadratic form ⟨φ|M_ψ|φ⟩. So it is a strict local maximum exactly when it is the top eigenvector of its own sign operator, with a simple eigenvalue.
   - Every other eigenvalue of M_ψ is at most √(D − S²) in size.
   - So a state that spans a one-line eigenspace of some group of Clifford operations, with no Wigner zeros and S > √(D/2), is a strict local maximum. No matrix has to be computed.
   - A state whose Wigner function vanishes somewhere is never a local maximum.
3. **No zeros (Lemma 3).** No one-line torus state has a Wigner zero, at any size. Every Wigner value is either a nonzero constant or, up to a root of unity and a positive factor, a character sum that is ≡ a root of unity modulo a prime above p. *(Later the same day, Theorem P of [`NO_ZEROS.md`](NO_ZEROS.md) gives this for every Clifford-stabilizer state whose stabilizer has order prime to p, with no character sums.)*
4. **The size condition.** Every one-line state of one cycle has S > √(q/2). The smallest ρ over all sizes is 0.734228, one qudit of size 7 on the stretch face, against 1/√2 = 0.707107. From q = 9500 on, Theorem D's floor gives ρ ≥ 0.802955.
5. **Products (Lemma 4).** The sign operator of a product state is the product of the factors' sign operators. Suppose each factor is the top eigenvector of its own, with every other eigenvalue smaller in size than its S. Then so is the product.
   - This carries the size condition from one cycle to every torus.
   - A product's own ρ can be far below 1/√2: the checked products go down to 0.468016. They are strict local maxima anyway.
6. **Two more families, by the same criterion.**
   - **Erew and Goldstein's own states.** Their qutrit T state is not a torus state, and it passes: S = 1.586257 > √(3/2). Their qutrit and ququint torus states pass too. Every row of the four published matrices checked obeys Lemma 2's bound. Their numerical verdicts for these states now follow from a proof.
   - **Corollary N: the norm state** of [`../../NORM_STATE.md`](../../NORM_STATE.md), on three qudits of size p, is a strict local maximum at every odd prime p < 2000. Round 10 had seen it hold at 7, where all 300 kicks of it climbed back ([`../../README.md`](../../README.md) §12).
7. **A local maximum is not the maximum** [measured; exploration]. The torus states hold the record only at 3, 5 and 9 levels. At 7, 11, 13, 25, 27, 49 and 81 levels, rounds 3, 4 and 9 found higher states. The landscape is rugged: at 7 levels, 300 random climbs ended at 272 different values.
8. **Round 9's best state on four qutrits** [measured]. Its negativity is 98/27 (S = 223/27). README §11 leaves its structure open. The climb found it again, and these facts are new:
   - its Wigner function takes seven rational values: 81·W = n/1840 for n = −224, −77, 154, 217, 301, 517 and 1840, at 1920, 1440, 1440, 960, 720, 80 points and 1 point;
   - its 80 points with 81·W = 517/1840, together with its brightest point (81·W = 1), form a Lagrangian subspace;
   - its sign operator has rational eigenvalues: 223/27 once, 7/27 twenty times, −1/27 forty times, −17/27 nineteen times and −53/27 once;
   - it is a strict local maximum.

   What it is remains open.

## The proof

**Setting.** Phase space is the set of points u of the register. The phase-point operators A_u are Hermitian, with A_u² = 1, tr A_u = 1 and tr(A_u A_v) = D δ_uv. A pure state has W_ψ(u) = ⟨ψ|A_u|ψ⟩/D, so Σ_u W_ψ(u) = 1, Σ_u W_ψ(u)² = 1/D, and Σ_u W_ψ(u)W_φ(u) = |⟨ψ|φ⟩|²/D. A Clifford operation U acts by U A_u U† = A_g(u), for an affine symplectic map g of phase space. So it permutes the Wigner values, and S does not change.

**Lemma 1 (zeros and the quadratic form).**
- (a) If W_ψ(u) = 0 at some point u, ψ is not a local maximum.
- (b) If W_ψ has no zeros, ψ is a strict local maximum exactly when M_ψ ψ = S ψ and S is the simple top eigenvalue of M_ψ.

*Proof of (a).* Let δ = A_u ψ. It is a unit vector orthogonal to ψ, since ⟨ψ|A_u|ψ⟩ = D·W_ψ(u) = 0. Take ψ_ε = (ψ + εδ)/√(1 + ε²) for real ε. Then ⟨ψ|A_u|δ⟩ = ⟨ψ|ψ⟩ = 1 and ⟨δ|A_u|δ⟩ = ⟨A_uψ|ψ⟩ = 0, so D·W_ψε(u) = 2ε/(1 + ε²). At the points where W_ψ ≠ 0 the signs stay fixed for small ε, so their part of S is S(ψ) + gε + O(ε²) for some number g. The other zeros add nothing negative. So S(ψ_ε) ≥ S(ψ) + gε + 2|ε|/D − O(ε²). For the sign of ε that makes gε ≥ 0, S rises. □

Erew and Goldstein's Eq. (3.63) (Section 3.5) has this along any path whose direction moves a zero, for states fixed by Clifford groups. The remark here is that such a direction always exists, A_uψ.

*Proof of (b).* With no zeros, every φ near ψ has the same signs, so S(φ) = Σ_u sign(W_ψ(u)) W_φ(u) = ⟨φ|M_ψ|φ⟩. A local maximum of a quadratic form on the unit sphere is a top eigenvector. Write a nearby state as φ = αψ + βδ, with δ ⊥ ψ a unit vector. If M_ψψ = Sψ, then ⟨φ|M_ψ|φ⟩ = |α|²S + |β|²⟨δ|M_ψ|δ⟩. This is < S for every β ≠ 0 exactly when every other eigenvalue is below S. □

**Criticality by symmetry.** Let ψ span a one-line eigenspace of a group G of Clifford operations. Each U in G fixes ψ up to phase. So W_ψ is invariant under U's map g, and so is its sign. Hence U M_ψ U† = M_ψ. Then M_ψ maps each joint eigenspace of G into itself, and M_ψψ is a multiple of ψ. The multiple is ⟨ψ|M_ψ|ψ⟩ = S. (Erew and Goldstein's Theorem 1 gives first-order extremality in this setting.)

**Lemma 2 (the bound).** If W_ψ has no zeros, then |⟨φ|M_ψ|φ⟩| ≤ √(D − S²) for every unit vector φ orthogonal to ψ.

*Proof.* The signs s_u = sign(W_ψ(u)) form a vector of D² entries ±1, so ‖s‖² = D². Split s = c·W_ψ + r with r orthogonal to W_ψ over phase space. Then c = ⟨s, W_ψ⟩/‖W_ψ‖² = S/(1/D) = DS, and ‖r‖² = D² − D²S²·(1/D) = D(D − S²). For φ ⊥ ψ:

  ⟨φ|M_ψ|φ⟩ = Σ_u s_u W_φ(u) = DS·|⟨ψ|φ⟩|²/D + ⟨r, W_φ⟩ = ⟨r, W_φ⟩.

By Cauchy–Schwarz this is at most ‖r‖·‖W_φ‖ = √(D(D − S²))·√(1/D) = √(D − S²) in size. □

So if ψ is critical, has no zeros, and S > √(D/2), every other eigenvalue of M_ψ is at most √(D − S²) < S in size. Then ψ is the top eigenvector, with a simple eigenvalue, and Lemma 1(b) makes it a strict local maximum. This also bounds the size of the other eigenvalues, which Lemma 4 needs.

**Lemma 3 (no zeros).** Every one-line eigenstate of a cycle torus, on either face and at every odd q, has a Wigner function with no zeros.

*Proof.* Read a block of k qudits of size p as F_q, q = pᵏ, and write e(y) = ω^Tr(y) with ω = e^(2πi/p). The face pages give every Wigner value.
- **The stretch face** (the proof of Theorem 1 of [`../TORUS_RESULT.md`](../TORUS_RESULT.md), steps 2 and 3, with W(x, m) = W(1, xm) for x ≠ 0 by the torus's symmetry), with χ a nontrivial character of F_q^×:
  - W(0, m) is χ(−1)/q at m = 0 and −χ(−1)/(q(q − 1)) otherwise;
  - for x ≠ 0, q(q − 1)·W(x, m) = e(−xm)·Φ_χ(2xm), where Φ_χ(y) = Σ_{w ≠ 0, 1} χ(1 − w) χ̄(w) e(yw).
- **The turn face** (Theorem 1′ of [`../hecke/HECKE_RESULT.md`](../hecke/HECKE_RESULT.md), step 4 of its proof; the states are parity eigenstates), with λ a nontrivial character of the torus T of order q + 1:
  - |W(0)| = 1/q;
  - for v ≠ 0, |W(v)| = |K_λ(N(v))|/(q(q + 1)), where K_λ(n) = Σ_{t ∈ T, t ≠ 1} λ(t) e(r(t)n). The norm form N is anisotropic, so N(v) ≠ 0.

Let 𝔓 be a prime ideal above p in the ring of integers of Q(ω, ζ), with ζ a root of unity of order q ∓ 1. That order is prime to p. Every value of e is a power of ω, which is ≡ 1 mod 𝔓. So:
- Φ_χ(y) ≡ Σ_{w ≠ 0, 1} χ((1 − w)/w). Here u = 1/w − 1 runs over the nonzero u ≠ −1, so the sum is −χ(−1);
- K_λ(n) ≡ Σ_{t ≠ 1} λ(t) = −1.

The residues −χ(−1) and −1 are roots of unity, hence units, so neither sum lies in 𝔓. In particular neither is ever 0. □

The same congruence gives the classical Kloosterman sums K(m) = Σ_a ω^(a + m/a) ≡ p − 1 ≡ −1, which Corollary N uses.

**Lemma 4 (products).** On a product of two registers, A_(u₁,u₂) = A_u₁ ⊗ A_u₂ and W multiplies. The sign of a product is the product of the signs, so M_(ψ₁⊗ψ₂) = M_ψ₁ ⊗ M_ψ₂. Its eigenvalues are the products λᵢμⱼ. Suppose S₁ is the simple top eigenvalue of M_ψ₁ and every other eigenvalue is smaller in size, and the same holds for M_ψ₂. Then S₁S₂ is the simple top eigenvalue of the product, and every other product is smaller in size. A product of states with no zeros has no zeros. □

The condition on size matters. If both factors had a negative eigenvalue larger in size than their S, the product of those two would be a positive eigenvalue above S₁S₂. Lemma 2 rules that out once ρ > 1/√2.

**Proof of Theorem M.**
- A maximal torus of Sp(2n, p) is, up to conjugation, a product of cycle tori on disjoint blocks. Its one-line eigenstates are the products of the cycles' one-line states. This is Theorem C's product rule ([`../cycles/THEOREM_C.md`](../cycles/THEOREM_C.md), step 1), stated for every odd p in step 1 of [`../primes/THEOREM_D.md`](../primes/THEOREM_D.md).
- On a register with qudits of several primes, phase space splits into one part per prime, by the Chinese remainder theorem, and so do the symplectic group and every maximal torus. The one-line eigenstates are products across the primes too.
- Conjugating by a Clifford operation keeps S and the local maxima.
- Take one cycle of size q. Its one-line state is critical (criticality by symmetry). It has no zeros (Lemma 3) and S > √(q/2) (the size condition). By Lemma 2, S is the simple top eigenvalue of its sign operator, and every other eigenvalue is smaller in size.
- By Lemma 4 the same holds for every product, across blocks and across primes, and the product has no zeros.
- By Lemma 1(b) it is a strict local maximum. □

**The size condition** ([`theorem_m.py`](theorem_m.py), Part 1).
- **Computed blocks.**
  - p = 3: every orbit of characters for k = 1 to 10, 9503 orbits, from [`../cycles/block_values.txt`](../cycles/block_values.txt).
  - p ≥ 5: every block with q < 9500, 2414 of them, each with all its states, plus 14 larger, from [`../primes/prime_blocks_summary.txt`](../primes/prime_blocks_summary.txt).
  - The script checks that nothing is missing. The smallest ρ is 0.734228, at q = 7 on the stretch face, so 2ρ² = 1.078181 > 1.
- **From q = 9500 on:** Theorem D's floor (step 8 of [`../primes/THEOREM_D.md`](../primes/THEOREM_D.md)) holds for every one-line state of either face at every odd q:

  ρ ≥ L(q) = ((q − 1)/q)·a0 − |a2|(1 + 1/q)/q − C₂/√q,   a0 = 0.847935, |a2| = 0.510133, C₂ = 4.370199.

  L rises with q. The script proves the minorant property again, by Bernstein coefficients on 17 pieces. It computes L(9500) = 0.802955 in exact rationals and checks 2L² > 1.

**Corollary N (the norm state).** Take ψ_c = Σ_x ω^(c·N(x)) |x⟩/√(p³) on three qudits of size p, with N the norm of the field with p³ elements and c ≠ 0.
- **Critical.** For each a in the field, let D_a be the shift x → x + a followed by the phase ω^(c(N(x) − N(x + a))). The difference N(x + a) − N(x) is quadratic in x, so D_a is a Clifford operation, and D_a ψ_c = ψ_c. A vector fixed by every D_a satisfies f(a) = ω^(c·N(a)) f(0), so ψ_c is the only state they fix. By the symmetry argument it is critical.
- **No zeros.** Theorem 2 of NORM_STATE.md gives the Wigner values: −(p + 1)/p⁵, and K(m)/p⁵ for m ≠ 0. Each K(m) ≡ −1 mod (1 − ω), so it is never 0.
- **The size.** By the same theorem, S = [(p + 1) + (p² + p + 1) Σ_m |K(m)|]/p².
  - At every odd prime p < 2000 this gives ρ > 1/√2. The smallest is 0.827260, at p = 13 (Part 5). The limit is 8/(3π) = 0.848826.
  - At p = 3, 5 and 7 the script also builds the state itself. It checks the value, that there are no zeros, that M_ψψ = Sψ, and the bound.

So for every odd prime p < 2000 and every c, the norm state is a strict local maximum. Beyond 2000 the limit says it should stay one. A proof would need a floor for Kloosterman sums like Theorem D's, and none is attempted here. A strict local maximum need not be the maximum: at p = 5, round 10's climb from a kicked norm-type state found a higher state, with negativity 4.301387 against the norm state's 4.252724.

## Exploration (opened ground; decides nothing)

[`explore_maxima.py`](explore_maxima.py) climbs: it replaces ψ by the top eigenvector of its own sign operator until nothing changes. No step lowers S. A climb with no zeros at its end has stopped at a local maximum (Lemma 1(b)). Rounds 3 and 9 used the same sign ascent. Starts were random states, or eigenvectors of random Clifford operations. In the table, "ends" counts the distinct end values from the random starts. The known records are from rounds 3, 4 and 9 of [`../../README.md`](../../README.md) (§§5, 6, 11), converted from negativity N by S = 1 + 2N.

| levels | register | climbs (random, Clifford) | ends | best of the climbs | best one-line torus state | best known |
|---|---|---|---|---|---|---|
| 3 | 1 qutrit | 100, 100 | 3 | 5/3 | 5/3 (1−) | 5/3 (round 3) |
| 5 | 1 ququint | 200, 200 | 51 | 2.113354 | 2.113354 (1−) | 2.113354 (round 3; Jain and Prakash) |
| 7 | 1 qudit | 300, 300 | 272 | 2.459445 | 2.456524 (1+) | 2.465044 (round 3) |
| 11 | 1 qudit | 300, 300 | 300 | 3.049516 | 3.045312 (1−) | 3.065172 (round 3) |
| 13 | 1 qudit | 300, 300 | 300 | 3.323856 | 3.210457 (1−) | 3.337044 (round 4) |
| 9 | 2 qutrits | 500, 500 | 483 | 25/9 | 25/9 (1− 1−) | 25/9 (round 9) |
| 25 | 2 ququints | 300, 300 | 300 | 4.502167 | 4.502167 (2−) | 4.533874 (round 9) |
| 27 | 3 qutrits | 300, 300 | 296 | 4.773927 | 4.671794 (3−) | 43/9, the norm state (round 9) |
| 49 | 2 qudits of 7 | 150, 150 | 150 | 6.152247 | 6.152247 (2+) | 6.438506 (round 9) |
| 81 | 4 qutrits | 100, 100 | 100 | 223/27 | 7.921976 (4−) | 223/27 (round 9) |

- **The torus states hold the record only at 3, 5 and 9 levels.** Everywhere else a higher state is known. So Theorem M does not make them the maximum.
- **Every end checked was a strict local maximum, with one exception.** The six largest end values at each size were all checked by random moves. The exception was a stabilizer state (S = 1) reached from Clifford starts at one qutrit. It has Wigner zeros, and it fails, as Lemma 1(a) says it must.
- **The climbs alone are weak.** From 11 levels on, nearly every climb ended at a different value. The climbs here reached the known record only at 3, 5, 9 and 81 levels. Clifford starts helped: at 25, 49 and 81 levels the best end came from them.
- **Erew and Goldstein's qutrit states and their products.** The strange, Norrell and T states have sign-operator spectra (1.666667, 0.333333, 0.333333), (1.666667, 0.333333, −0.333333) and (1.586257, 0.101802, −0.688059). All six products of two are strict local maxima, as Lemma 4 says. For T⊗T, S = 2.516211, with next eigenvalue 0.473426 and smallest −1.091439.
- **Round 9's four-qutrit state.** Part 3 found it again from Clifford starts and measured the facts in item 8 of "What stands". Its brightest point has 81·W = 1, so the state is an eigenvector of that point's operator, the even state round 9 reported. Its values are rational to 9·10⁻¹³, and its eigenvalues to 4·10⁻¹³. Its symmetry group was not computed.

## The expectation, scored

1. **Brute force: held.** All 12690 one-line states pass every check. The first two runs failed for reasons in the checking code; see the dead ends.
2. **The size condition: held.** The smallest ρ is 0.734228, and L(9500) = 0.802955.
3. **The climb:**
   - 5/3 at 3 levels and (3 + √5 + √(15 + 6√5))/5 = 2.113354 at 5: **held**;
   - the best at 7, 11 and 13 is a torus state: **died**. It should not have been asked: rounds 3 and 4 had already found higher states at 7, 11 and 13. The expectation was written without re-reading them;
   - two qutrits, 25/9: **held** (round 9 had found it too);
   - three qutrits, the best found beats every torus state and every product: **held**. 4.773927 is above the best torus state, 4.671794, and the best product, 125/27 = 4.629630. Round 9's norm state, 43/9, is higher still.
4. **Products: held**, and now proved (Lemma 4).

## Checks (all pass)

- **A. The brute force** ([`sign_operator_check.py`](sign_operator_check.py), 330 s). It covers every signed cycle type at p = 3 to 5 qutrits, p = 5 to 3 ququints, p = 7, 11, 13 and 17 to 2 qudits, and p = 19 and 23 at one: 12690 one-line states. Each state is built from Clifford matrices over F_p. The checks:
  - its Wigner function comes from the n-qudit definition: real, summing to 1, with Σ W² = 1/d;
  - the sign operator is built from the same kernel, with ⟨φ|M|φ⟩ = Σ sign·W_φ checked on a random φ;
  - no zeros: the smallest |W| over the mean |W| is 2.67·10⁻⁵;
  - Mψ = Sψ, to 4.9·10⁻¹²;
  - ψ is the top eigenvector, with the smallest relative gap 0.222 (p = 7);
  - for every single cycle, the largest other |eigenvalue| sits below √(d − S²) by at least 0.059;
  - random moves: S drops, by exactly the quadratic form's amount, to 7.4·10⁻¹⁵;
  - the values agree with the face pages' formulas, to 2.7·10⁻¹³.
- **B. The size condition** (Part 1): the coverage, the smallest ρ, and the floor proved again.
- **C. No zeros, numerically** (Part 2). Over every one-line state at all 349 odd prime powers q < 2200:
  - the smallest |Φ_χ| is 7.4287·10⁻⁸ (q = 1019), and the smallest |K_λ| is 2.0062·10⁻⁷ (q = 1993);
  - every size's smallest value is at least 729 times the rounding scale;
  - recomputed to 40 digits, both agree with the floating-point values.
- **D. Erew and Goldstein's matrices** (Part 3). Their (4.16a) (qutrit Hadamard eigenstates), (4.43) (ququint eigenstates of B′) and the one-line block of (4.44) (ququint Hadamard eigenstates) were rebuilt from the torus eigenstates here, the turn face at 3 and at 5 and the stretch face at 5.
  - Every printed row matches a rebuilt one: to 3.7·10⁻⁴ where they print 3 digits, and to 4.4·10⁻⁶ where they print 6.
  - Their (4.16c) row for the T state is the spectrum of its sign operator, to 2.6·10⁻⁴.
  - Every state's whole sign-operator spectrum obeys Lemma 2's bound, the eigenvalues on the stretch face's two-line eigenspace included.
- **E. Corollary N** (Part 5): the formula against NORM_STATE.md's table at 3, 5, 7, 11, 13 and 17; ρ at all 302 odd primes below 2000; the state itself at 3, 5 and 7.
- **F. The proof script** ([`theorem_m.py`](theorem_m.py), 24 s): all steps hold.

## Dead ends and limits

- **The first brute-force run printed FAIL on every line.** The Wigner function had been built from structure_check_p's kernel, which computes only |W| and leaves out the phase τ^(−⟨x, m⟩). Its values came out complex, with the wrong sum. With the phase put back, every check passed.
- **The second run flagged 4 of its 168 lines.** The move test compared the change in S with the quadratic form's prediction, relative to ε²S.
  - Where a Wigner function has very small values (smallest |W| over the mean 3·10⁻⁵), ε had been shrunk until no sign changed. The change in S was then near rounding, and the relative misfit reached 2·10⁻⁴.
  - In absolute terms the misfit was at rounding. The test now measures the absolute misfit (below 10⁻¹²), and all 12690 states pass.
- **The proof script's first run stopped on Part 2.** It required the smallest |Φ| and |K| to exceed 10⁻⁶, but they are 7.4·10⁻⁸ and 2.0·10⁻⁷. They are truly nonzero: the 40-digit recomputation confirms it, and Lemma 3 proves that no value is zero. The threshold was wrong. Part 2 now compares each size with the rounding scale.
- **The expectation asked a question the repository had answered.** Rounds 3 and 4 had already found states above the torus states at 7, 11 and 13 levels.
- **Limits.**
  - Only one-line eigenspaces are covered. On the stretch face, the two-line eigenspace spanned by the stabilizer states of the two axes ([`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md)) is not. Its states are critical by symmetry only against changes orthogonal to it. [`TWO_LINE.md`](TWO_LINE.md) tests them there: they are local maxima at p = 3, 5, 7 and 11, and not at the primes from 13 to 1999. Its best state's fraction of the ceiling tends to 1/(p sin(π/(2p))), below 1/√2. On products of blocks that reading fails at every odd prime ([`PRODUCTS.md`](PRODUCTS.md)). Read literally, the abstract asks for subspaces whose every state has no zeros, and by that page's Lemma Z those are single lines, the case Theorem M covers for tori.
  - The other one-line stabilized subspaces of one qudit are sorted by their stabilizers in [`ONE_QUDIT.md`](ONE_QUDIT.md). There the conjecture holds for one qudit at every prime below 1000, and above 1000 it is open only for the dicyclic lines of orders 3, 4 and 6.
  - Theorem M is local. It says nothing about the maximum, and the climbs say the torus states are the maximum only at 3, 5 and 9 levels.
  - Lemma 2 is a sufficient condition. A state with S ≤ √(D/2) is not decided by it.
  - Corollary N is proved for p < 2000 only.
  - The facts about round 9's four-qutrit state are measured on one state found numerically.

## Is it new?

It extends the torus pages: one more sentence for the torus row of CONTRIBUTIONS.md, not a new entry.

Not new:
- criticality of states fixed by Clifford groups (Erew and Goldstein, Theorem 1);
- a zero giving a sharp minimum along a path (their Section 3.5);
- their test for local maxima, the rows of their matrix 𝒲 (Section 4.1). Lemma 1(b) is that test stated as an equivalence;
- their numerical verdicts for one qutrit and one ququint (Sections 4.3 and 4.4, Table 2);
- the Wigner formulas of torus states (the face pages; the structure is Gurevich and Hadani's);
- the congruence modulo a prime above p, a classical device;
- the sign ascent and every record in the table (rounds 3, 4 and 9).

What this adds:
- (a) Theorem M: Erew and Goldstein's conjecture proved for every one-line eigenstate of every maximal torus, on any register of qudits of odd prime sizes;
- (b) the bound √(D − S²) of Lemma 2, and the criterion it gives: no zeros, critical, and S > √(D/2);
- (c) Lemma 4 for products, with the condition on size that makes it work;
- (d) Corollary N for the norm state at every odd prime below 2000;
- (e) the rational values, rational spectrum and Lagrangian of round 9's four-qutrit state.

None of these turned up in the literature checked.

## Literature checked (2026-12-30)

- **Erew and Goldstein**, arXiv:2512.19657 (v2). The abstract and Sections 3.5, 4.1, 4.3 and 4.4 with Table 2 were read from the text of the PDF. No PDF library is installed, so a short text extractor read the saved file. Their mana claim is a conjecture from numerics. Their matrices are rebuilt in Check D.
- **Jain and Prakash**, arXiv:2003.07164: the qutrit and ququint Clifford eigenstates and the most magic ququint state.
- **Web searches** (2026-12-30) found nothing beyond Erew and Goldstein's own paper on:
  - a proof of their conjecture;
  - local maxima of mana through a sign operator, a quadratic form or a Cauchy–Schwarz bound;
  - maximal mana for one qudit of 7, 11 or 13 levels.

  Besides these two papers the searches returned about a dozen others, among them a study of mana in Haar-random states (arXiv:2011.13937) and one of the most magic two-qubit states (arXiv:2502.17550). From what the searches showed of them, none does any of the three.
- **github.com/openai/math**: "mana" and "Wigner" match only unrelated items (journal DOIs, "manageable", Jordan–Wigner coordinates, Wigner matrices).
- **This repository**: README rounds 3, 4, 9 and 10, NORM_STATE.md, the face pages, THEOREM_C.md, THEOREM_D.md and CONTRIBUTIONS.md.

## Run it

From this folder, with numpy, scipy, sympy and mpmath, in this order:

- `python -I -B -X utf8 sign_operator_check.py` (about 6 minutes; writes `sign_operator_check_out.txt`)
- `python -I -B -X utf8 theorem_m.py` (under a minute; reads the check's output; writes `theorem_m_out.txt`)
- `python -I -B -X utf8 explore_maxima.py` (under a minute; writes `explore_maxima_out.txt`)

All run at below-normal priority. Fields are built from an explicit p and k by `../threshold/fieldp.py`, primes come from sympy's `primerange`, and nothing is factored.
