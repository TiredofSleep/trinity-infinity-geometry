# The oscillator states on many qutrits: proved (2026-12-27)

Exploration on Brayden's request ("take the torus states to a proof"). This is not a sealed round. Every number below comes from the scripts in this folder, re-run before quoting (outputs: `torus_proof_out.txt`, `verify_minorant_out.txt`, `char3_dimension_out.txt`).

## What stands

Read k qutrits as the field F_q with q = 3^k, and take any nontrivial multiplicative character χ of F_q. The state

  ψ_χ = (q − 1)^(−1/2) Σ_{x ≠ 0} χ(x) |x⟩

is an eigenvector of the split torus of SL(2, F_q), one of Gurevich, Hadani and Sochen's oscillator states. For χ of order 2 it is the torus-fixed state, here called the Legendre state; at one qutrit that is the strange state. Write S = Σ|W| for the sum of the absolute Wigner values, and "share" for (S − 1)/(√q − 1), the fraction of the ceiling.

1. **An exact formula (Theorem 1).** S = (3 + Σ_{x ≠ 0} |Φ_χ(x)|)/q, where Φ_χ(x) = Σ_w χ(1 − w) χ̄(w) ω^Tr(xw) is a finite-field Kummer function. For the Legendre state this is the finite-field form of Kummer's second formula: S = (3 + Σ_{m ≠ 0} |K(1, m²)|)/q, with K the Kloosterman sum, which is a whole number in characteristic 3. At a prime p in place of q this is Mittermeier's Kloosterman form (Theorem 5.4 there).
2. **The limit (Theorem 3).** As the number of qutrits grows, the share tends to 8/(3π) = 0.8488, uniformly over all nontrivial characters. Haar-random states tend to √(2/π) = 0.7979. In mana the gain over random is ln(8/(3√(2π))) = 0.062 nats.
3. **Every size from 4 qutrits (Theorem 4).** For every k ≥ 4, every one of these states is above the Haar-random mean. From 9 qutrits on, an explicit Katz–Deligne bound proves it, together with a polynomial minorant certified in exact arithmetic. From 4 to 8 qutrits it is exhaustive, every character checked; 9 and 10 were checked too. Below 4 it fails for some characters: 3 of 7 at 2 qutrits and 6 of 25 at 3. One of the losers is the Legendre state at 2 qutrits, whose S is 7/3 against the Haar mean 2.4609.
4. **Any odd size.** The bound uses nothing about q but q ≥ 19 683. So for one qudit of any odd size q ≥ 19 683, every prime above it included, every oscillator state beats the Haar mean. Mittermeier states the prime-p limit with an o(1). This gives a size from which it holds, for every character. **Every size (added 2026-12-28):** an exhaustive survey of every odd prime power below 11 000, with the same certificate checked again from 10 800, closes the gap. Every oscillator state beats the Haar mean at every odd prime-power size from 79 on, and the last loss is at 73 ([`threshold/THRESHOLD.md`](threshold/THRESHOLD.md)).
5. **Local maxima (added 2026-12-30).** Every one-line eigenstate of every maximal torus, on any register of qudits of odd prime sizes, is a strict local maximum of mana. This proves Erew and Goldstein's conjecture (arXiv:2512.19657) for this family ([`maxima/LOCAL_MAXIMA.md`](maxima/LOCAL_MAXIMA.md)). Read state by state, the conjecture's broader wording also covers the stretch face's two-line eigenspace. There it holds at p = 3, 5, 7 and 11 and fails at every prime from 13 to 1999 ([`maxima/TWO_LINE.md`](maxima/TWO_LINE.md)). On products of blocks it fails at every odd prime: on two qudits for every p ≥ 5, and on three qutrits at p = 3 ([`maxima/PRODUCTS.md`](maxima/PRODUCTS.md)). Read literally, the abstract asks for subspaces whose every state has no zeros, and those are single lines (Lemma Z there), the case Theorem M covers for tori. Sorting every Clifford-stabilizer state of one qudit by its stabilizer, the conjecture holds for one qudit at every prime below 1000. The qudit T states have Wigner zeros exactly when p ≡ 2 mod 3 and are strict local maxima at every p ≡ 1 mod 3, and the two Fourier states pass at every q ([`maxima/ONE_QUDIT.md`](maxima/ONE_QUDIT.md)). On qudits of any odd prime size p, a Clifford-stabilizer state whose stabilizer has order prime to p has no Wigner zeros: pⁿW is ≡ ±1 modulo a prime above p at every point. With the dicyclic lines' spectra checked to 3000, the conjecture holds for one qudit at every prime below 3000 ([`maxima/NO_ZEROS.md`](maxima/NO_ZEROS.md)). The qudit CCZ state, whose stabilizer has order divisible by p, has no Wigner zeros and is a strict local maximum of mana at every odd prime, and so are the other two norm states of three qudits. On three qudits, a cubic-phase state has no zeros whenever the Hasse invariant of its cubic part is nonzero ([`maxima/CCZ.md`](maxima/CCZ.md)). When the curve is supersingular and p ≡ 1 mod 3, the 27 lines of the fibre surfaces show that the zeros never fill a line through the origin and never sit at the origin ([`maxima/LINES.md`](maxima/LINES.md)).

## Is it new?

It is a small extension of known work: one line for the §13 entry of CONTRIBUTIONS.md, not a new entry.

- **Mittermeier (Zenodo 10.5281/zenodo.25422439, 19 December 2026)** covers one qudit of prime size p and the torus-*fixed* states of both tori. Their Wigner values are Kloosterman sums of the squared self-linking number, and the mana is ½ ln p + ln(8/(3π)) + o(1), against ½ ln p − ½ ln(π/2) for random states, by Katz's theorem. The other torus eigenvectors are bounded only numerically, at 7, 11 and 13. Read from the paper's text on 2026-12-27.
- **Katz (2012, "Rigid local systems and a question of Wootters")** proved the semicircle law for the amplitudes of the MUB-balanced states, the fixed vectors of the non-split torus.
- **Kurlberg and Rudnick** conjectured the random-SU(2) law for matrix elements in torus eigenbases, and proved its second and fourth moments. **Gurevich and Hadani** proved the sharp bound.
- **§13 of this tower** measured the law for every oscillator and Hecke state at the primes from 5 to 401.

What this adds:
- (a) Many qutrits: characteristic 3 fixed, q = 3^k growing. The limit is the same theorem in fixed characteristic, which was expected.
- (b) Every character, not only the fixed vector: one hypergeometric sheaf of type (2, 1) per character, with bounds that do not depend on the character.
- (c) An explicit size from which every state beats random, with the exhaustive check down to 4 qutrits.

(b) and (c) are the parts not found in the literature checked.

## The proof

**Conventions.** Identify k qutrits with F_q through the basis 1, t, …, t^(k−1) of F_3[t]/(c) (`field3.py`). The k-qutrit Weyl–Heisenberg group is then the Heisenberg group of F_q², with additive character ψ(z) = ω^Tr(z), ω = e^(2πi/3), and Tr the trace to F_3. The Wigner function is W(x, m) = q^(−1) Σ_y ψ_χ(x + y) ψ̄_χ(x − y) ψ(−my). Relabelling m by any invertible linear map leaves S unchanged, so the standard conventions give the same S. For an odd prime power q = p^k in general, read ψ(z) = e^(2πi Tr(z)/p); nothing below changes.

### Theorem 1 (exact formula)

For every odd q and every nontrivial χ, S = (3 + S_χ)/q with S_χ = Σ_{x ∈ F_q^*} |Φ_χ(x)|.

1. *Two fibres.* Multiplication by λ ∈ F_q^* is a Clifford operation, (x, m) ↦ (λx, m/λ), and it fixes ψ_χ up to the phase χ̄(λ). So F(x) = Σ_m |W(x, m)| is the same at every x ≠ 0, and S = F(0) + (q − 1)F(1).
2. *The fibre at 0.* For y ≠ 0, ψ_χ(y) ψ̄_χ(−y) = χ(−1)/(q − 1). So W(0, m) = χ(−1)(q δ_{m,0} − 1)/(q(q − 1)), and F(0) = 2/q.
3. *The fibre at 1.* Substitute t = (1 + y)/(1 − y), then w = 1/(t + 1). This gives q(q − 1) W(1, m) = ψ(−m) Φ_χ(2m). At m = 0, Φ_χ(0) = Σ_{t ≠ 0, −1} χ(t) = −χ(−1), of size 1. So (q − 1)F(1) = (1 + S_χ)/q, and with step 2, S = (3 + S_χ)/q.
4. *The Legendre state.* For χ = η of order 2, η(1 + y)η(1 − y) = η(1 − y²). With s = −my, the sum Σ_y η(1 − y²) ψ(−my) becomes η(−1) Σ_s η(s² − m²) ψ(s). Counting the x ≠ 0 with ax + b/x = s gives Σ_s η(s² − 4ab) ψ(s) = K(a, b). So q(q − 1) W(1, m) = η(−1) K(1, m²/4) for m ≠ 0, and S_η = Σ_{m ≠ 0} |K(1, m²)|. In characteristic 3, K is a sum of cube roots of unity, so it lies in Z[ω]. It is also real (x ↦ −x pairs each term with its conjugate), so it is a whole number.

### Theorem 2 (the bound)

For χ ≠ 1, write |Φ_χ(x)| = √q·|2 cos θ_x| for x ∈ F_q^*. Then for every j ≥ 1,

  |Σ_{x ∈ F_q^*} U_2j(cos θ_x)| ≤ (2j + 1)√q,

where U_n(cos θ) = sin((n + 1)θ)/sin θ is the Chebyshev polynomial of the second kind.

1. *The sheaf.* The Mellin transform of Φ_χ at a character Λ is (g(χ)χ(−1)/q)·g(Λ)²·g(ψ̄, χ̄Λ̄), with g the Gauss sums. The cases Λ generic, Λ = 1 and Λ = χ̄ each check by hand. The run also checks the identity pointwise at every element, for every nontrivial character at 1 to 3 qutrits and a sample at 4 (section A2). So Φ_χ = (g(χ)χ(−1)/q)·Hyp(ψ; 1, 1; χ), Katz's hypergeometric sum of type (2, 1). The upstairs characters 1, 1 and the downstairs character χ are disjoint because χ ≠ 1. So Hyp is the trace function of Katz's hypergeometric sheaf H (Katz, *Exponential Sums and Differential Equations*, chapter 8). H has these properties:
   - it is lisse on G_m, of rank 2, pure of weight 2, and geometrically irreducible;
   - at 0 it is tame and unipotent, with one Jordan block, because the upstairs characters are 1, 1;
   - at ∞ it is a tame character plus a wild character of slope 1, with Swan conductor 1.

   Since |g(χ)| = √q, |Φ_χ| = |trace|/√q.
2. *Its monodromy contains SL(2).* H is pure, so its geometric monodromy group G has a semisimple identity component (Deligne, Weil II, 1.3.9). The image of inertia at 0 contains a nontrivial unipotent matrix, which has infinite order. So G is infinite and its identity component is not trivial. The only nontrivial connected semisimple subgroup of GL(2) is SL(2).
3. *The count.* G_j = Sym^2j(H) ⊗ det(H)^(−j) is lisse, pure of weight 0, of rank 2j + 1, with trace U_2j(cos θ_x) at x.
   - Restricted to SL(2) ⊆ G it is irreducible and nontrivial, so H²_c(G_m ⊗ F̄_q, G_j) = 0. On the affine curve, H⁰_c = 0.
   - The Grothendieck–Ogg–Shafarevich formula gives dim H¹_c = Swan_0 + Swan_∞ = 0 + Swan_∞(G_j). This is at most 2j + 1, because every slope at ∞ is at most 1.
   - By Deligne, H¹_c has weights at most 1. By the Lefschetz trace formula, Σ_x U_2j(cos θ_x) = −tr(Frobenius | H¹_c). So the sum is at most (2j + 1)√q in size. □

In characteristic 3 the dimension is exactly 2j − 2⌊j/3⌋. At ∞, H = T ⊕ W (tame, plus wild of slope 1), and det H = TW is wild too. So G_j is the sum of the characters T^(−c)W^c for c = −j, …, j, and W^c is tame exactly when 3 divides c. For the Legendre state this is confirmed exactly (`char3_lfunction_out.txt`). From the exact sums over the fields of size 3 to 3^14, Newton's identities recover Frobenius's eigenvalues on H¹_c for j = 1 to 9. Each time the dimension is 2j − 2⌊j/3⌋, with one eigenvalue of weight −2j, 2⌊j/3⌋ + 1 of weight 0, and the rest of weight 1. So for that state two rungs are nearly as rigid as Pythagoras: at j = 1 the sum is exactly −1 − 1/q, and at j = 3, |Σ U_6| ≤ 3 + q^(−3) at every size. Every computed sum stays below 0.65 of the dimension times √q (`char3_dimension_out.txt`). The proof only needs the weaker 2j + 1. For the Legendre state, H is L_ψ ⊗ [x ↦ x²/16]^* Kl_2. Then the classical facts about Kl_2 give the same bound: Katz, *Gauss Sums, Kloosterman Sums, and Monodromy Groups*, where G = SL(2) in every characteristic.

### Theorem 3 (the limit)

Let M_χ = S_χ/((q − 1)√q), the mean of |2 cos θ_x| over x ≠ 0. Take any even polynomial P(t) = Σ_{j ≤ J} a_2j U_2j(t/2) with P(t) ≤ |t| on [−2, 2]. Then Theorem 2 gives

  M_χ ≥ a_0 − (√q/(q − 1))·Σ_{j ≥ 1} (2j + 1)|a_2j|,

and a polynomial lying above |t| gives the matching upper bound. Here a_0 = ∫P dμ, with μ the semicircle law √(4 − t²) dt/(2π) on [−2, 2], and ∫|t| dμ = 8/(3π). By Weierstrass, both kinds of polynomial exist with a_0 within any ε of 8/(3π). So M_χ → 8/(3π) uniformly in χ. The share, ((3 + (q − 1)√q M_χ)/q − 1)/(√q − 1), has the same limit.

### Theorem 4 (every size from 4 qutrits)

*The Haar side.* For odd D, the Haar mean of S is D!!/(D − 1)!! = 2Γ(D/2 + 1)/(√π Γ(D/2 + ½)). By Wendel's inequality this is below √(2(D + 1)/π). So it is enough to show S > √(2(q + 1)/π), which means M_χ > T_q = (q√(2(q + 1)/π) − 3)/((q − 1)√q). And T_q < T′_q = √(2/π)·√(q(q + 1))/(q − 1), which decreases as q grows.

*The minorant.*
- A linear program at q₁ = 3^9 = 19 683, with J = 16 (degree 32), gives P with a_0 = 0.84188 and C = Σ(2j + 1)|a_2j| = 4.5563, after shifting P down by δ = 1.1·10^(−6).
- P(t) < |t| on [−2, 2] is certified twice in exact rational arithmetic. Sturm's count finds no real root of t − P(t) in [0, 2], and t − P(0) > 0. Bernstein coefficients are positive on 37 subintervals.
- The coefficients are saved in `minorant_coefficients.txt`, and `verify_minorant.py` re-checks them with no linear programming.

*The inequality.* a_0 − C√q₁/(q₁ − 1) = 0.80940, which exceeds T′_{q₁} = 0.79795. This is checked with rational bounds on the square roots and on π. The left side increases with q and the right side decreases, so M_χ > T_q for every q ≥ 19 683 and every χ ≠ 1. □

*Small sizes, all characters.* `torus_proof.py` section C:

| qutrits | characters | share: smallest / mean / largest | Haar | at or below Haar | smallest S / Haar mean |
|---|---|---|---|---|---|
| 1 | 1 | 0.9107 | 0.6830 | 0 | 1.111 |
| 2 | 7 | 0.6071 / 0.7296 / 0.8066 | 0.7305 | 3 (s = 2, 4, 6) | |
| 3 | 25 | 0.7509 / 0.7884 / 0.8297 | 0.7589 | 6 (s = 1, 3, 9, 17, 23, 25: one orbit) | |
| 4 | 79 | 0.7853 / 0.8143 / 0.8582 | 0.7754 | 0 | 1.011 |
| 5 | 241 | 0.8130 / 0.8339 / 0.8512 | 0.7849 | 0 | 1.033 |
| 6 | 727 | 0.8272 / 0.8413 / 0.8558 | 0.7904 | 0 | 1.044 |
| 7 | 2 185 | 0.8359 / 0.8451 / 0.8516 | 0.7936 | 0 | 1.052 |
| 8 | 6 559 | 0.8420 / 0.8467 / 0.8510 | 0.7954 | 0 | 1.058 |
| 9 | 19 681 | 0.8448 / 0.8477 / 0.8501 | 0.7964 | 0 | 1.060 |
| 10 | 59 047 (by orbits) | 0.8465 / 0.8482 / 0.8498 | 0.7971 | 0 | 1.062 |

*The Legendre state in exact integers.* `torus_proof.py` section B:

| qutrits | S as a fraction | share | Haar |
|---|---|---|---|
| 1 | 5/3 | 0.9107 | 0.6830 |
| 2 | 21/9 = 7/3 | 0.6667 | 0.7305 (loses) |
| 3 | 121/27 | 0.8297 | 0.7589 |
| 4 | 609/81 | 0.8148 | 0.7754 |
| 5 | 3125/243 | 0.8130 | 0.7849 |
| 6 | 16701/729 | 0.8427 | 0.7904 |
| 8 | 449445/6561 | 0.8438 | 0.7954 |
| 10 | 12196061/59049 | 0.8493 | 0.7971 |
| 14 | 8878095813/4782969 | 0.8487 | 0.7978 |

One curiosity, with no reading attached: at 5 qutrits the total is 3125/243 = (5/3)^5, exactly five strange states' total. 3 and 7 qutrits do not do this.

## Checks (all pass)

- **A.** The formula agrees with the states' own Wigner functions to 1·10^(−13): every fibre for k ≤ 5, fibres 0 and 1 up to k = 12, several characters each. F(0) = 2/q and |Φ(0)| = 1 hold throughout.
- **A2.** The hypergeometric identity, pointwise at field elements, for 42 characters (largest difference 2.2·10^(−14)). Kummer's identity Φ(2m) = ψ(m)η(−1)K(1, m²/4) for the Legendre state, pointwise at 1 to 4 qutrits (1.5·10^(−14)).
- **B.** The Legendre state in exact integers for k = 1 to 14. Each Kloosterman sum comes from integer convolutions, rounded, and the run checks:
  - Σ K = 1, Σ K² = q² − q − 1 and K² ≤ 4q;
  - Kummer's identity, as sorted values, against the Φ route.
- **C.** Every nontrivial character for k ≤ 9, and k = 10 by the orbits s ↦ 3s and s ↦ −s. The run checks that both maps leave S unchanged.
- **D.** The bound of Theorem 2, tested on every character computed, for j ≤ 24. The largest ratio is 0.434.
- **E.** The minorant certified exactly, and the inequality at q₁ checked with rational bounds. The exhaustive minima at 9 and 10 qutrits (M = 0.84595 and 0.84719) sit above the proved bounds (0.80940 and 0.82313).
- **The dimension count.** For the Legendre state the exact L-functions of G_1 to G_9 over F_3, from the exact sums over 14 field sizes, have the predicted dimensions and weights (`char3_lfunction.py`).
- **The field.** `field3.py` builds F_q by the same rule as `knots.field` and matches it exactly for k ≤ 8. One power table certifies both that the polynomial is irreducible and that the chosen element generates F_q^*. Nothing is factored.

## Dead ends and corrections

- **The Legendre state is not above random at every size.** At 2 qutrits, S = 7/3 against 2.4609. The plan had assumed it was; the run caught it.
- **Some characters lose below 4 qutrits.** At 2 and 3 qutrits, 3 of 7 and 6 of 25 are at or below the Haar mean. From 4 on, none are.
- **Not covered.** The Hecke states (the non-split torus: norm-one characters of F_{q²}) are not covered. A Kloosterman-type sheaf should handle them the same way; this was not done. **Done since (2026-12-29):** [`hecke/HECKE_RESULT.md`](hecke/HECKE_RESULT.md) proves them the same way. Their sheaf is this page's, rescaled and twisted, and every Hecke state beats the Haar mean at every odd prime-power size from 59 on.
- **Also not covered: the split torus's eigenspace of dimension 2.** It is spanned by |0⟩ and the uniform state, so an eigenstate there is not one line. **Done since (2026-12-29):** [`edge/EDGE_RESULT.md`](edge/EDGE_RESULT.md) gives every state in it an exact Σ|W|. Its best state's share tends to 1/(p sin(π/(2p))), below random, and some state in it beats the Haar mean only at the sizes up to 67 and at 81.
- **Also not covered: tori that split the qutrits into several fields.** On n qutrits a torus of the Clifford group can be a product of tori over several fields, one per block of qutrits. **Done since (2026-12-29):** [`cycles/THEOREM_C.md`](cycles/THEOREM_C.md) covers every such torus: its eigenstates and Σ|W| factor over the blocks. For n ≥ 7 exactly four types have every one-line eigenstate beating the Haar mean, one big cycle of either face, alone or beside one strange qutrit. From 3 qutrits on, only the cyclic torus of order 3ⁿ + 1 has every eigenvector beating it. From 8 qutrits on every other type is sorted too (Theorem C′, 2026-12-30): exactly two are mixed, and the rest have every one-line eigenstate losing. Every odd prime is sorted too ([`primes/THEOREM_D.md`](primes/THEOREM_D.md), Theorem D, 2026-12-30). For p ≥ 5, no type of two or more cycles has every one-line eigenstate winning, and the Coxeter torus is again the only torus with every eigenvector winning. From 5 qudits on, only the two single cycles win; the one lasting edge is at p = 5, a big cycle beside the one-ququint turn torus.

## Literature checked (2026-12-27)

- Mittermeier, Zenodo 10.5281/zenodo.25422439 (read from its text: the abstract, the "prior work and what is new" paragraph, and the statements quoted above).
- Katz, *Gauss Sums, Kloosterman Sums, and Monodromy Groups* (1988). Its bound |Σ_a sin((n + 1)θ_a)/sin θ_a| ≤ (n + 1)√q/2 is restated in later papers.
- Katz, *Exponential Sums and Differential Equations* (1990), chapter 8. The local monodromy of hypergeometric sheaves is restated in Katz and Tiep, arXiv:2005.09051.
- Katz (2012), Communications in Number Theory and Physics 6, 223–278.
- Kurlberg and Rudnick, arXiv:math/0302277; Gurevich and Hadani, arXiv:math-ph/0404074.
- Wilson and White, arXiv:2011.13937 (the Haar mean).
- OpenAI's public math release (github.com/openai/math), searched on 2026-12-27 for discrete Wigner functions, Wigner negativity, magic states, Clifford groups, torus eigenstates, qutrits, Kloosterman sums and oscillators. Nothing overlaps: its Kloosterman files are about a cubic moment, and its oscillator files are about the Weil representation over local fields.
- Searches for Wigner negativity of character states over prime powers and many qudits found nothing closer.

## Run it

From this folder, with numpy, scipy, sympy and mpmath:

- `python -I -B -X utf8 torus_proof.py` (about 6 minutes)
- `python -I -B -X utf8 verify_minorant.py`
- `python -I -B -X utf8 char3_dimension.py`
- `python -I -B -X utf8 char3_lfunction.py`

All four run at below-normal priority.
