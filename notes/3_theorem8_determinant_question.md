# Theorem 8 as one question: the determinant of the Galois representations attached to the Airy moments

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. The determinant
rule was found by AI-written computations, and its proof sketch was drafted by an AI. It began on 2026-11-16 as two
drafts, a forum question and a short letter, neither sent. On 2026-12-24 it became this plain note, with no
addressee.*

For a prime p let S(a) = Σ_{x ∈ F_p} e((x³ + ax)/p). The moments Σ_a S(a)^k are governed by the symmetric powers of
the rank-2 Airy sheaf:
- its Hodge numbers were computed by Sabbah and Yu (arXiv:2112.13405);
- its L-functions were studied by Haessig (arXiv:math/0608521).

**The model.** For odd k there is a concrete model.
- X_k = {x_1 + ⋯ + x_k = 0, x_1³ + ⋯ + x_k³ = 0} ⊂ P^(k−1) is a smooth cubic of dimension k − 3, and S_k permutes
  the coordinates.
- Let V_k be the sign-isotypic part of H^(k−3)_prim(X_k ⊗ Q̄, Q_ℓ). Its dimension is ⌈k/6⌉ − [3 | k].
- Its Frobenius traces are the new terms in the decomposition of the k-th moment by ballot numbers.
- Small cases:
  - V_5 is the character (5/p) times a Tate twist;
  - V_7 matches the weight-3 CM newform 35.3.c.b in the LMFDB at every prime tested.

**Observation.** For every odd k computed, the determinant of V_k((k − 3)/2) is the quadratic character

  p ↦ (p / A_k)  (Jacobi symbol),  A_k = ∏_{j odd, j ≤ k} j / 3^[3 | j],

that is, k!! with one factor of 3 removed from each multiple of 3.
- Equivalently it is (D_k / p), where D_k is the product of l* = (−1)^((l−1)/2) l over the primes l whose exponent in
  A_k is odd.
- D = 5, −35, 105, −1155, −15015, −3003, −51051, 969969, −138567, 3187041 for k = 5, 7, …, 23.

**Evidence.** The determinants were read from exact point counts of X_k over F_p, F_{p²} and F_{p³}.
- For k ≤ 27 they hold at every prime tested.
- For k = 29, 31, 33, 35 and 39 they were predicted first, then confirmed at all 24 primes from 41 to 151.

The computations were done with AI assistance, and no one has reviewed them.

**Open questions.**
1. Is this determinant known? For the Kloosterman moments Yun proved the analogous formula (p / d!!) (Compositio
   Math. 2015, Theorem 1.2.3, arXiv:1308.3920). Is there a counterpart for the Airy moments?
2. Is the behaviour of these motives at p = 3 treated anywhere?
   - The removed factors of 3 reflect that on x_1 + ⋯ + x_k = 0 one has Σ x_i³ = 3e_3. So X_k has a better model
     e_1 = e_3 = 0 at 3, with ordinary double points at the sign vectors whose sum is divisible by 9.
   - Chuang's thesis (arXiv:2607.05757, Theorems 4.21 and 4.22) contains the local input at p ≥ 5. The new part here
     is the prime 3.

**The proof sketch.** It is by Picard–Lefschetz, drafted with AI help and not reviewed by anyone:
[`DETERMINANTS.md`](../towers/seven_levels/DETERMINANTS.md).
