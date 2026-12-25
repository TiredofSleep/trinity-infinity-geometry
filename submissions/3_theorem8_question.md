# Draft: Theorem 8 as one precise question (MathOverflow, or a note to Yun or Chuang)

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** two drafts, unsent. The author posts or sends; Claude never does.

**Read this first: MathOverflow's rule on AI.** Its help page on generative AI (mathoverflow.net/help/gen-ai-policy,
read through a search on 2026-11-16) says AI may help only with presentation: the mathematical content must come
from the poster, undisclosed AI use counts as inauthentic, and repeated AI-generated mathematics can bring a warning
or a suspension. The determinant rule below was found by AI-written computations, and its proof was drafted by an AI.
So, before posting:
- post only what you can state and stand behind yourself, in your own words: the observed formula and the evidence
  for it are fair to ask about; the AI-drafted proof should not be pasted in;
- say plainly that the computations were done with AI assistance;
- or skip MathOverflow and send version B to one named expert. A reply from Yun or Chuang is an outside gate too.

---

## Version A: a MathOverflow question

**Title:** Determinant of the Galois representations attached to the moments of the cubic (Airy) exponential sums

**Body:**

For a prime p let S(a) = Σ_{x ∈ F_p} e((x³ + ax)/p). The moments Σ_a S(a)^k are governed by the symmetric powers of
the rank-2 Airy sheaf, whose Hodge numbers were computed by Sabbah and Yu (arXiv:2112.13405) and whose L-functions
were studied by Haessig (arXiv:math/0608521).

For odd k there is a concrete model. X_k = {x_1 + ⋯ + x_k = 0, x_1³ + ⋯ + x_k³ = 0} ⊂ P^(k−1) is a smooth cubic of
dimension k − 3, and S_k permutes the coordinates. Let V_k be the sign-isotypic part of H^(k−3)_prim(X_k ⊗ Q̄, Q_ℓ).
Its dimension is ⌈k/6⌉ − [3 | k], and its Frobenius traces are the new terms in the decomposition of the k-th
moment by ballot numbers. (Small cases: V_5 is the character (5/p) times a Tate twist; V_7 matches the weight-3 CM
newform 35.3.c.b in the LMFDB at every prime tested.)

**Observation.** For every odd k we computed, the determinant of V_k((k − 3)/2) is the quadratic character

  p ↦ (p / A_k)  (Jacobi symbol),  A_k = ∏_{j odd, j ≤ k} j / 3^[3 | j],

that is, k!! with one factor of 3 removed from each multiple of 3. Equivalently it is (D_k / p), where D_k is the
product of l* = (−1)^((l−1)/2) l over the primes l whose exponent in A_k is odd: D = 5, −35, 105, −1155, −15015,
−3003, −51051, 969969, −138567, 3187041 for k = 5, 7, …, 23.

**Evidence.** The determinants were read from exact point counts of X_k over F_p, F_{p²} and F_{p³}: for k ≤ 27 at
every prime tested, and for k = 29, 31, 33, 35 and 39 they were predicted first and then confirmed at all 24 primes
from 41 to 151. The computations were done with AI assistance, and no one has reviewed them.

**Questions.**
1. Is this determinant known? For the Kloosterman moments Yun proved the analogous formula (p / d!!)
   (Compositio Math. 2015, Theorem 1.2.3, arXiv:1308.3920). Is there a counterpart for the Airy moments?
2. The removed factors of 3 reflect that on x_1 + ⋯ + x_k = 0 one has Σ x_i³ = 3e_3, so X_k has a better model
   e_1 = e_3 = 0 at 3. Is the behaviour of these motives at p = 3 treated anywhere? (Chuang's thesis,
   arXiv:2607.05757, treats the local picture at p ≥ 5.)

---

## Version B: a short note to one expert (Zhiwei Yun, or Ping-Hsun Chuang)

**Subject:** A determinant formula for the Airy moments, analogous to your (p/d!!)

Dear Professor Yun, [or: Dear Dr. Chuang,]

I am an amateur working, with AI assistance, on the moments of the cubic exponential sums S(a) = Σ_x e((x³ + ax)/p).
For odd k, let V_k be the sign part of the primitive middle cohomology of the cubic {Σx_i = Σx_i³ = 0} ⊂ P^(k−1),
which carries the new part of the k-th moment. In every case we computed, det V_k((k − 3)/2) is the Jacobi symbol
(p / A_k), where A_k is k!! with one factor of 3 removed from each multiple of 3. [For Yun: This is the shape of your
Theorem 1.2.3 for the Kloosterman moments, with the cube's factor of 3 taken out.] [For Chuang: Your Theorems 4.21
and 4.22 contain the local input at p ≥ 5; the new part here is the prime 3, where the model e_1 = e_3 = 0 has
ordinary double points at the sign vectors whose sum is divisible by 9.]

The formula was checked from point counts for k ≤ 27, and predicted and then confirmed for k = 29 to 39 at every
prime from 41 to 151. A proof sketch by Picard–Lefschetz, drafted with AI help and not reviewed by anyone, is at
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/towers/seven_levels/DETERMINANTS.md.

Is the formula known, and does the argument look right to you? Even a one-line answer would help me a great deal.

With thanks,
Brayden Ross Sanders
Hot Springs, Arkansas
