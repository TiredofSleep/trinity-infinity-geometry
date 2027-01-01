# No Wigner zeros when the stabilizer's order is prime to p (2026-12-30)

Exploration on Brayden's request ("yes, push it and keep going", 2026-12-30). This is not a sealed round. The one-qudit page ([`ONE_QUDIT.md`](ONE_QUDIT.md)) left one family open above p = 1000: the dicyclic lines of orders 3, 4 and 6. Two things were missing there: a reason for these lines to have no Wigner zeros, and a bound that makes them strict local maxima. This page gives the first at every prime, on any number of qudits, and checks the second up to 3000. The expectation was written first ([`EXPECTATION.md`](EXPECTATION.md), the no-zeros addendum).

## What stands

Notation as on the one-qudit page. On n qudits of odd prime size p, write D = pⁿ and ω = e^(2πi/p). The phase space is F_p^(2n). D(v) is the Weyl operator of a point v, and A_u = D(u) A_0 D(u)† is the phase-point operator at u, with A_0 the parity |x⟩ ↦ |−x⟩. The Wigner function is W(u) = ⟨ψ|A_u|ψ⟩/D. μ is the Weil representation of Sp(2n, p). A Clifford-stabilizer state is a line that is a whole joint eigenspace of some group of Clifford operations. Its stabilizer is the group of all Clifford operations, taken up to phase, that fix the line.

1. **Theorem P (no zeros).** Let ψ span a whole joint eigenspace of a group H of Clifford operations, taken up to phase, on n qudits of odd prime size p. Suppose |H| is prime to p. Then W(u) ≠ 0 at every point u. More precisely, take any prime 𝔓 above p in a cyclotomic field that holds all the values. Then D·W(u) ≡ ε mod 𝔓 at every u, where ε = ±1 is the parity of ψ. [FORCED: proved below. Checked on 343 lines of one qudit at 3 ≤ p ≤ 23, to 2 × 10⁻¹⁴, and on 768 lines of two qudits (p = 3, 5, 7) and three qutrits, to 10⁻¹².]
   - In particular, every Clifford-stabilizer state whose stabilizer has order prime to p has no zeros.
   - The torus lines are the case H = a maximal torus. So Lemma 3 of the local-maxima page ([`LOCAL_MAXIMA.md`](LOCAL_MAXIMA.md)) follows, with no character sums.
2. **One qudit: where the zeros are.** Let p ≥ 5. By Theorem P together with Theorems S and T of the one-qudit page, a Clifford-stabilizer state of one qudit has no Wigner zeros exactly when its stabilizer has order prime to p, or when it is a T state, up to Clifford maps, with p ≡ 1 mod 3. The ones with zeros are, up to Clifford maps, the stabilizer states, the lines of a shear with a fixed point, and the T states at p ≡ 2 mod 3. [FORCED.]
   - So the Fourier states, the torus lines, the dicyclic lines and the exceptional lines have no zeros at any prime.
   - The converse of Theorem P fails: the T states at p ≡ 1 mod 3 have stabilizers of order divisible by p and no zeros. At p = 3 the strange state, the Norell state and the T state built from ninth roots of unity are also zero-free, with stabilizers of order divisible by 3.
3. **The dicyclic lines from 1000 to 3000** [computed]. The five families have 790 classes at the primes 1000 < p < 3000. A class is the set of a family's lines at one prime with one value of S. Below 1000 these classes number 497, as on the one-qudit page, which compared all Wigner values. Every one of the 790 has S > √(p/2). The smallest ρ is 0.773687 (stretch torus, order 4, p = 1741). With item 2 and Lemma 2 of the local-maxima page, each line is a strict local maximum of mana.
4. **So Erew and Goldstein's conjecture, read literally, holds for one qudit at every prime p < 3000.** At larger p every zero-free one-qudit Clifford-stabilizer state is a strict local maximum, except possibly the dicyclic lines. These now have no zeros, so only their spectra are open. For the stretch torus's two families, the closed form below gives S > √(p/2) at every prime from 1000 to 2 × 10⁵, and at four primes just above 10⁶. There ρ settles near 0.802 for the order-3 family and near 0.790 for the order-4 family, well above 1/√2 = 0.7071. [FORCED for the no-zero part; computed for the spectra.]
5. **Several qudits.** On any register of qudits of one odd prime size, a Clifford-stabilizer state whose stabilizer has order prime to p has no zeros (item 1). The controls show what happens without the hypothesis. Lines of Clifford elements of order divisible by p mostly have zeros: 557 of 605, and every one at p = 5 and 7. The zero-free ones found are all on qutrits. [computed] *Update, 2026-12-31 ([`CCZ.md`](CCZ.md)):* those controls were eigenlines of single elements. The cubic-phase states are joint eigenlines of abelian groups of Clifford elements of order p, and at every odd prime some of them have no zeros. On three qudits the qudit CCZ state and the other two norm states have none at any odd prime, and are strict local maxima there. A nonzero Hasse invariant of the cubic part rules out zeros for every cubic-phase state on three qudits, and on two qudits the binary cubics with three rational roots or none are zero-free at every prime from 7 to 23.

## The proof

**Setting.** For odd p the Clifford operations, taken up to phase, form the affine symplectic group: a Weyl operator composed with μ(h), h ∈ Sp(2n, p). For odd p, μ is a true representation, and μ(h) D(v) μ(h)† = D(hv). Weyl operators multiply up to p-th roots of unity: D(v) D(v′) = τ^c D(v + v′), with τ = ω^((p+1)/2) and c an integer. μ(−1) is the parity up to a sign, so it commutes with every μ(h).

**Step 1: into Sp(2n, p), with −1.** The translations form a p-group, so H meets them only in 1, and H maps one-to-one onto its linear part H̄. Since |H̄| is prime to p, the first cohomology of H̄ with values in F_p^(2n) vanishes, so a translation conjugates H onto H̄. A translation moves W along the phase space, so assume H ⊂ Sp(2n, p). μ(−1) commutes with μ(H), so it maps the line to itself, and ψ has a parity ε = ±1. Put G = H ∪ (−H). Its order divides 2|H|, which is still prime to p. The line is still a whole joint eigenspace of G.

**Step 2: the projector.** χ(h) = ⟨ψ|μ(h)|ψ⟩ is a character of G, with roots of unity as values. The line is the whole χ-eigenspace, so |ψ⟩⟨ψ| = (1/|G|) Σ_(h∈G) conj χ(h) μ(h). Therefore

  D·W(u) = (1/|G|) Σ_(h∈G) conj χ(h) T_h(u), with T_h(u) = Tr(μ(h) A_u).

**Step 3: each term.** From μ(h)† D(u) μ(h) = D(h⁻¹u) we get D(u)† μ(h) D(u) = c·μ(h) D(u − h⁻¹u), with c a p-th root of unity. Put v = (1 − h⁻¹)u and k = −h. Using A_0 = ±μ(−1) and the cyclic property of the trace, T_h(u) = ±c·Tr(D(v) μ(k)).
- **(i) k fixes no nonzero vector.** Then k⁻¹ − 1 is invertible. Choose a with (k⁻¹ − 1)a = k⁻¹v. Then D(v) μ(k) = c′·D(a) μ(k) D(a)†, with c′ a p-th root of unity, so Tr(D(v) μ(k)) = c′ Tr μ(k). So T_h(u) = ζ·T_h(0) with ζ a p-th root of unity, and |T_h(0)| = 1.
- **(ii) k fixes a nonzero vector.** The order of k divides 2·ord(h), which is prime to p, so k is semisimple. So F_p^(2n) = K ⊕ K^⊥, with K = ker(k − 1) non-degenerate of dimension 2e ≥ 2, and k fixes no nonzero vector of K^⊥. The Weil representation splits as a tensor product over K and K^⊥, and so do D(v) and μ(k), up to a root of unity. The trace over K is Tr D(v_K), which is p^e if v_K = 0 and 0 otherwise. So T_h(u) is p^e times an algebraic integer, at every u. The case h = −1 is k = 1 with e = n: T_(−1)(u) = ±pⁿ at u = 0 and 0 elsewhere.

**Step 4: the congruence.** All the values lie in the ring O of integers of a cyclotomic field. Let 𝔓 be a prime of O above p. Then 1 − ζ ∈ 𝔓 for every p-th root of unity ζ, and p ∈ 𝔓. So T_h(u) ≡ T_h(0) mod 𝔓 for every h and u: in case (i) because T_h(u) − T_h(0) = (ζ − 1)T_h(0), and in case (ii) because both lie in pO. The conj χ(h) are roots of unity, and |G| is prime to p, so it is a unit at 𝔓. Therefore D·W(u) ≡ D·W(0) mod 𝔓. Finally D·W(0) = ⟨ψ|A_0|ψ⟩ = ε. Since ε = ±1 is not in 𝔓, D·W(u) ≠ 0. □

- The hypothesis is used three times: for the translation in Step 1, for the splitting in Step 3(ii), and for dividing by |G| in Step 4. Without it the proof breaks, as the states with zeros show. A stabilizer state's group holds translations (Step 1). A shear's fixed line has no invariant complement (Step 3(ii)). The T states' groups have order divisible by p (Steps 1 and 4).
- Lemma 3 of the local-maxima page found the same congruence by evaluating character sums: Φ_χ ≡ −χ(−1) and K_λ ≡ −1. Theorem P explains it. The congruence holds for every term of the projector separately.

**Item 2.** Theorem S of the one-qudit page sorts the stabilizers. In cases (a) and (b) the state has zeros, and in case (c) it is a T state, which Theorem T settles. In case (d) the stabilizer has order prime to p, and Theorem P applies.

## The closed form for the stretch torus's dicyclic lines

Let χ be a character of F_p^× of order r = 4 or 6, with χ(z) = e^(2πi/r) for the smallest z of order p − 1. Let G(χ) = Σ_x χ(x) ω^x be its Gauss sum, f_χ = χ/√(p − 1) off 0, and ε_χ = 1 or i as χ(−1) = 1 or −1. The lines are φ = (f_χ + κ f_χ̄)/√2 with κ = s·G(χ) χ̄(z)^j/(ε_χ √p).
- r = 4 (the order-4 family): j = 0 and 1 give the two classes, and s = ±1 are images of each other under the torus.
- r = 6 (the order-3 family): span{f_χ, f_χ̄} holds two eigenvectors of w g^j, and the line is the one whose eigenvalue differs from that of the Legendre symbol's line f_σ. That picks s = −(−1)^j, found by computation and checked below 100. All three lines form one class.

With n = xm, for x ≠ 0:

  2p(p − 1)·W(x, m) = P(n) + 2 Re(conj κ · χ(x)² · B(n)),

with P(n) = Σ_(t ≠ ±1) 2 Re χ((1 + t)/(1 − t)) ω^(nt) and B(n) = Σ_t χ(1 − t²) ω^(nt). On the axis x = 0, W(0, 0) = χ(−1)/p and 2p(p − 1)·W(0, m) = −2χ(−1) + 2 Re(conj κ · χ(−1) · χ̄(m)² · G(χ²)) for m ≠ 0. So S costs one Fourier transform. At the 17 primes below 100 that have such a family, the formula agrees with the direct Wigner function of all 77 lines to 1.4 × 10⁻¹⁶, and each of these lines is one of the one-qudit page's dicyclic lines. Its classes agree with the one-qudit page's dense computation at every prime below 400.

## Expectation, scored

From the no-zeros addendum of [`EXPECTATION.md`](EXPECTATION.md), written before the computation:

1. The projector formula reproduces every line's Wigner function from its full stabilizer at 5 ≤ p ≤ 23, to 10⁻¹² (95%): **held**. The one-qudit families have 373 lines at 5 ≤ p ≤ 23, and the brute force there showed that they hold every class. Each was summed over its full stabilizer in the Clifford group, translations included. The sum is |ψ⟩⟨ψ| to 1.7 × 10⁻¹⁴, and the Wigner function it gives matches to 5.1 × 10⁻¹⁵. This includes the T states and the controls, whose stabilizers have order divisible by p. For the 339 lines whose stabilizers have order prime to p, the full stabilizer is the one in SL(2, p).
2. Tr μ(h) = ±1 for every h ≠ 1 of order prime to p, and Tr(μ(h)A_u)/Tr(μ(h)A_0) is a p-th root of unity for h ≠ −1, at 5 ≤ p ≤ 23 (90%): **held**. The first holds for all 24 761 such elements, and both signs occur. The second holds for every one of them except −1, to 8.9 × 10⁻¹⁵.
3. On two qudits of sizes 3 and 5, no zeros, and the congruence term by term (85%): **held**, and also at p = 7 and on three qutrits. 768 lines have no zeros. The 176 terms where −h fixes a vector have |Tr| = 0 or p^e, and each nonzero term is p^e times a root of unity.
4. The control: some lines with stabilizer order divisible by p have zeros (80%): **held**. They include the stabilizer states at every p, and 557 of 605 lines on several qudits.
5. Every dicyclic line at every prime 1000 < p < 3000 has S > √(p/2) (85%): **held**, for all 790 classes.
6. Exploratory: ρ of the stretch torus's dicyclic lines near 10⁵ lies between 0.76 and 0.83 (60%): **held**. At the primes from 99 000 to 101 000, ρ runs from 0.800558 to 0.804064 for the order-3 family and from 0.787955 to 0.791883 for the order-4 family.

All six held. Items 1 to 3 held, so, as the addendum said, the conjecture for one qudit at a prime p comes down to the spectra of the dicyclic lines. Items 5 and 6 check those spectra: all five families to 3000, and the stretch torus's two to 2 × 10⁵.

## Checks

[`no_zeros.py`](no_zeros.py), with its output in [`no_zeros_out.txt`](no_zeros_out.txt):

- **Part A, one qudit, 3 ≤ p ≤ 23.** Every line of the one-qudit families, with its stabilizer in SL(2, p) and its full stabilizer in the Clifford group.
  - The trace of the projector sum gives the dimension of the joint eigenspace. The T states, and at p = 3 the Norell state, are not one-line for their stabilizer in SL(2, p), so their full stabilizers leave SL(2, p), as Theorem S(c) says. They are left out of the term tests.
  - Over each line's full stabilizer in the Clifford group, translations included (found by `one_qudit.stab_of`), the projector sum is |ψ⟩⟨ψ| for all 384 lines, to 1.7 × 10⁻¹⁴. So every line is a whole joint eigenspace of its full stabilizer. Only the stabilizer states and the T states (at p = 3 also the Norell state) have stabilizer elements that move the origin.
  - For the 343 one-line lines with stabilizer order prime to p: the projector sum is exact to 1.7 × 10⁻¹⁴, and the Wigner function it gives to 5.1 × 10⁻¹⁵. Each term has the predicted residue: |T_h(0)| = 1, and T_h(u)/T_h(0) is a p-th root of unity, to 8 × 10⁻¹⁵. T_(−1) is ±p at the origin and 0 elsewhere, and |p·W(0)| = 1 to 2.2 × 10⁻¹⁵. No line has a zero.
  - Over all of SL(2, p) at 5 ≤ p ≤ 23, the det-1 trace Tr μ(h) is ±1, within the test's tolerance of 10⁻⁹, for every h ≠ 1 of order prime to p (24 761 elements). The term test holds for every h ≠ ±1 of order prime to p, not only for those in a stabilizer.
  - Control: the stabilizer state and the two-point states have stabilizer order divisible by p and zeros, at every p ≥ 5. At p = 3 the strange state has the whole of SL(2, 3) as stabilizer and no zeros.
- **Part B, several qudits.** Random symplectic elements h; when the order of h is prime to p, G = ⟨h, −1⟩ and every one-line eigenspace is tested.

  | qudits | elements | lines | zeros | terms divisible by p | worst error | control lines | with zeros |
  |---|---|---|---|---|---|---|---|
  | 2 of size 3 | 31 | 177 | 0 | 31 | 7.1 × 10⁻¹⁵ | 210 | 172 |
  | 2 of size 5 | 22 | 238 | 0 | 70 | 1.1 × 10⁻¹³ | 161 | 161 |
  | 2 of size 7 | 10 | 250 | 0 | 22 | 8.5 × 10⁻¹³ | 153 | 153 |
  | 3 of size 3 | 9 | 103 | 0 | 53 | 6.0 × 10⁻¹³ | 81 | 71 |

  The worst error covers the projector, the Wigner function it gives, the unit and root tests of case (i), and the size and root-of-unity tests of case (ii). Roots of unity are tested against the order 4p|G|.
- **Part C, the dicyclic lines of orders 3, 4 and 6 at every prime 5 ≤ p < 3000.** The stretch torus's lines come from the closed form above. The turn torus's lines come from its generator, applied through the Fourier transform as a chirp, a transform and a chirp. Its det-1 scalar is exact: U^N = λ_N, and λ_N^p = det(U)^N is a fourth root of unity, so λ_N is a (4p)-th root of unity. The eigenvectors then satisfy their equations to 1.3 × 10⁻¹². Below 400 the classes agree with the one-qudit page's dense eigenvectors in all 191 (prime, family) pairs, and below 100 the closed form is checked point by point (see above). "rel. min |W|" is the smallest |W| over its mean.

  | family | primes | classes | smallest ρ | Lemma 2 | smallest ρ, p > 1000 | Lemma 2, p > 1000 | smallest rel. min \|W\| |
  |---|---|---|---|---|---|---|---|
  | stretch, order 3 | 207 | 207 | 0.757460 (31) | 207 | 0.789642 (1009) | 127 of 127 | 2.0 × 10⁻⁶ (1399) |
  | stretch, order 4 | 211 | 421 | 0.669857 (29) | 420 | 0.773687 (1741) | 262 of 262 | 1.8 × 10⁻⁶ (2089) |
  | turn, order 3 | 221 | 221 | 0.745038 (17) | 221 | 0.794197 (1823) | 135 of 135 | 7.7 × 10⁻⁷ (2357) |
  | turn, order 4 | 217 | 217 | 0.759863 (11) | 217 | 0.800017 (2131) | 131 of 131 | 1.3 × 10⁻⁶ (1847) |
  | turn, order 6 | 221 | 221 | 0.744674 (59) | 221 | 0.791196 (2381) | 135 of 135 | 3.2 × 10⁻⁶ (2957) |

  Below 1000 the counts are the one-qudit page's 497. The one class that misses Lemma 2 there, at p = 29, passes by its spectrum. Σ W = 1 and p Σ W² = 1 hold to 2.2 × 10⁻¹⁵.
- **Part D, the stretch torus's dicyclic lines far out.** The closed form runs at every prime p < 2 × 10⁵ with p ≡ 1 mod 3 or p ≡ 1 mod 4, and at the four primes 1 000 033, 1 000 081, 1 000 117 and 1 000 213. That makes 8 992 classes of order 3 and 17 962 of order 4. Every one has S > √(p/2) except the class at p = 29.

  | primes | order 3: classes | ρ | order 4: classes | ρ |
  |---|---|---|---|---|
  | 5 to 1000 | 80 | 0.757460 to 0.840983 | 160 | 0.669857 to 0.884939 |
  | 1000 to 10⁴ | 531 | 0.789642 to 0.813841 | 1 058 | 0.773687 to 0.804018 |
  | 10⁴ to 10⁵ | 4 173 | 0.797860 to 0.807871 | 8 348 | 0.783501 to 0.796353 |
  | 10⁵ to 2 × 10⁵ | 4 204 | 0.800326 to 0.804064 | 8 388 | 0.787554 to 0.792468 |
  | just above 10⁶ | 4 | 0.801680 to 0.802121 | 8 | 0.789952 to 0.790274 |

  The smallest |W| over its mean falls to 7.2 × 10⁻¹⁰ (order 3, p = 160 357) and 4.2 × 10⁻⁹ (order 4, p = 179 749), but never to 0, as Theorem P says. Σ W = 1 and p Σ W² = 1 hold to 3.3 × 10⁻¹⁵.

## Dead ends and limits

- **Dephasing is too weak.** The torus moves κ around a circle of roots of unity. S is the same along that orbit and convex in the state, so S(φ) is at least S of the orbit's average, the dephased mixture of f_χ and f_χ̄. But the dephased ρ settles at 0.5764 (0.576419 at p = 200017), far below 1/√2. That is E|X + Y|/2 = 0.576405 for two independent semicircle variables X and Y of variance 1, as if the two torus lines' sums were independent. So convexity cannot give S > √(p/2). The cross term with κ is what lifts ρ to about 0.79.
- **Hölder does not reach them either** (the one-qudit page). The fourth-moment ratio p⁴ΣW⁴ is 3.5 to 4.6 for the dicyclic lines, but the bound needs it below 2.
- **Errors found and fixed along the way.**
  - In Part A's first run, the T states sat among the lines with stabilizer order prime to p. Their stabilizers in SL(2, p) have order prime to p, but those stabilizers do not pin the line down. The projector sum's trace now sorts them out first.
  - The turn torus's eigenvectors first carried errors up to 1.8 × 10⁻⁹ below 300. The det-1 scalar came from a numerical λ_N raised to a large power, and its phase error grew across N steps. Snapping λ_N to a (4p)-th root of unity, with every power taken exactly, brings the error to 10⁻¹².
  - Expectation 1 asks for every line's full stabilizer. The first runs summed only over stabilizers in SL(2, p), and only for the lines whose stabilizers have order prime to p. The full stabilizers, translations included, were added for every line before the final run.
  - The first full run stopped in Part C. A determinant built as a floating-point product of powers of i had a real part of 5 × 10⁻¹⁵, and an exact table lookup failed. Determinants are now kept as integer exponents of i.
  - The order-4 family on the turn torus was first built inside the three-line eigenspace of g⁴ at every prime p ≡ 3 mod 4. Theorem S needs N/m even, and at p ≡ 3 mod 8, N/4 is odd. There (w g^j)² = −1 = g^(N/2) puts g² into the group, and the torus line ψ_0 came out as an extra class. The family is now built inside the two-line eigenspace of g², which every such prime has. Part C's comparison shows it gives the one-qudit page's lines at every prime below 400.
- **Limits.**
  - Above 3000 the dicyclic lines' spectra are not settled. The stretch torus's two families are computed to 2 × 10⁵, the turn torus's three only to 3000, and none is proved for every p. A proof of S > √(p/2) at every p would need the joint distribution of P(n) and B(n), which neither convexity nor Hölder captures.
  - Theorem P says nothing about stabilizers of order divisible by p, where zeros are common but not universal.
  - On several qudits, Theorem P settles the zeros only. Strictness there is proved only for the families of the earlier pages.

## Is it new?

- **The literature checked (2026-12-30).**
  - Erew and Goldstein ([arXiv:2512.19657](https://arxiv.org/abs/2512.19657), v2 of 26 February 2026) state the conjecture for Clifford-stabilizer states whose Wigner function never vanishes. In the parts read (the abstract, the introduction, and Sections 1 to 4.3), zeros are noted case by case, for instance that every non-degenerate qutrit Clifford eigenstate is zero-free. No criterion by group order, divisibility by p or congruences turned up. Their Appendix C, cited for the qutrit claim, and their Sections 4.4 to 9 could not be read.
  - Gross ([arXiv:quant-ph/0602001](https://arxiv.org/abs/quant-ph/0602001)) proves the discrete Hudson theorem: a pure state's Wigner function is non-negative everywhere exactly when it is a stabilizer state. That concerns signs, not zeros.
  - The size of the Weil character, |Tr μ(h)|² = |ker(h − 1)|, is Howe's; Prasad ([arXiv:0903.1486](https://arxiv.org/abs/0903.1486)) gives a short proof and a generalization.
  - Jain and Prakash ([arXiv:2003.07164](https://arxiv.org/abs/2003.07164)) list the Clifford eigenstates of qutrits and ququints, with their Wigner functions.
  - Web searches for Wigner zeros or non-vanishing of Clifford eigenstates, and for congruences of the Weil character modulo a prime above p, found nothing like Theorem P.
  - The openai/math repository has no hits for "Wigner function". "Weil representation" and "symplectic group" hit only theta correspondences and automorphic forms, and "phase point" and "stabilizer state" only unrelated files.
  - The tools are classical: the projector onto an isotypic component, the Weil representation's covariance, coprime cohomology, and the fact that 1 − ζ lies in every prime above p.
- **What is claimed.** None of the following turned up in what was checked:
  - (a) Theorem P;
  - (b) the one-qudit criterion of item 2: a Clifford-stabilizer state at p ≥ 5 is zero-free exactly when its stabilizer has order prime to p, or it is a T state, up to Clifford maps, with p ≡ 1 mod 3;
  - (c) the computation: the conjecture, read literally, holds for one qudit at every prime below 3000.

  These extend the torus pages: one more sentence for the torus row of CONTRIBUTIONS.md, not a new entry.

## Run it

```
python -I -B -X utf8 no_zeros.py
```

from this folder. It takes about 8 minutes at below-normal priority, with 4 workers, and writes [`no_zeros_out.txt`](no_zeros_out.txt). It imports the one-qudit page's code (`one_qudit.py`) and the n-qudit checks of the earlier pages. `no_zeros.py C` runs a single part without writing the file.
