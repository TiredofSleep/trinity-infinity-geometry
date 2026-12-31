# One qudit: every Clifford-stabilizer state, sorted by its stabilizer (2026-12-30)

Exploration on Brayden's request ("yes, push it and keep going", 2026-12-30). This is not a sealed round. Erew and Goldstein (arXiv:2512.19657) conjecture that a Clifford-stabilizer state whose Wigner function never vanishes is a local maximum of mana. By Lemma Z of the products page ([`PRODUCTS.md`](PRODUCTS.md)), their wording, read literally, is about such states: single lines that are a whole joint eigenspace of some group of Clifford operations. Theorem M ([`LOCAL_MAXIMA.md`](LOCAL_MAXIMA.md)) covers the lines of the maximal tori. This page sorts every Clifford-stabilizer state of one qudit of prime size p by its stabilizer and tests each kind. The expectation was written first ([`EXPECTATION.md`](EXPECTATION.md), the one-qudit addendum).

## What stands

Notation as on the local-maxima page: W is the Wigner function, S = Σ|W|, mana = log S, ρ = S/√p, and M_ψ is the sign operator. Lemma 1 there: a state with a Wigner zero is never a local maximum, and a zero-free state is a strict one exactly when it is the simple top eigenvector of M_ψ. Lemma 2 there: a zero-free state that spans a one-line stabilized subspace, with S > √(p/2), is a strict local maximum. Write ω = e^(2πi/p). E is the stretch torus's two-line eigenspace, spanned by |0⟩ and |+⟩ = p^(−1/2) Σ_y |y⟩ ([`TWO_LINE.md`](TWO_LINE.md)). The **Fourier states** are φ_± = (|0⟩ ± |+⟩)/‖·‖, the two eigenstates in E of the Fourier transform (φ_− is the products page's φ_F). The **T states** are ψ_a(x) = ω^(ax³)/√p, a ≠ 0, the cubic phase states.

1. **Theorem S (the sorting).** Let p ≥ 5. Take a Clifford-stabilizer state ψ of one qudit, and let G be its full stabilizer among the Clifford operations taken up to phase: the translations of the phase plane F_p² composed with SL(2, p). [FORCED: proved below. The brute force of Part B, over pairs of Clifford operations, finds nothing else at 3 ≤ p ≤ 23.]
   - (a) If G holds a translation, ψ is a stabilizer state, which has zeros.
   - (b) If G holds an element of order p with a fixed point, then up to a Clifford map ψ is |0⟩ or lies in span{|y⟩, |−y⟩}. Its Wigner function vanishes off three of the p columns, so it has zeros.
   - (c) If G holds an element of order p with no fixed point, ψ is a Clifford image of a T state. Only the class of a modulo cubes matters: three classes when p ≡ 1 mod 3, one when p ≡ 2 mod 3.
   - (d) Otherwise |G| is prime to p. After a translation, G is a subgroup of SL(2, p) from Dickson's list, and:
     - if G is cyclic, ψ is a one-line torus eigenstate (Theorem M);
     - if G is dicyclic, ψ is a Fourier state, or ψ lies in the span of the two torus eigenstates whose characters are k and −k, with k of order 3, 4 or 6. Order 6 occurs only on the turn torus;
     - if G is binary tetrahedral, octahedral or icosahedral, then p ≤ 2|G| − 1, so p ≤ 47, 95 or 239. The bound is reached: the tetrahedral group has a line at 47 and the icosahedral group at 239.
2. **Theorem T (the T states).** [FORCED: proved below; checked at every prime below 10⁴.]
   - If p ≡ 2 mod 3, W vanishes at exactly p points. So the T state is not a local maximum: S rises from it (Lemma 1(a)).
   - If p ≡ 1 mod 3, W never vanishes and S ≥ p/√(2p − 1) > √(p/2). So all three T states are strict local maxima of mana, at every such prime.
   - At p = 3 the cube map is the identity of F_3, so the cubic phase gives a stabilizer state. The qutrit's T state, built from ninth roots of unity, is a different state; it passes (item 6).
3. **Theorem F (the Fourier states).** On one block of k qudits of size p, read as F_q with q = pᵏ, both Fourier states are strict local maxima of mana at every q. Every other eigenvalue of their sign operators is smaller in size than S. [FORCED: proved below for q ≥ 5, by a bound from 13 on and exact closed forms below; q = 3 by the brute force.]
   - Lemma 2 cannot give this: ρ → 2/π < 1/√2. The criterion last holds at p = 23 for φ_+ and at p = 467 for φ_−.
   - For φ_− at q ≥ 9 this is the products page's item 6, proved there by another bound. New here: φ_+ at every q, φ_− at 5 and 7, and closed forms for the two eigenvalues on E.
4. **The dicyclic lines of orders 3, 4 and 6** [computed; 5 ≤ p < 1000]. There are 497 lines in five families. None has a zero. The 227 below 400 are strict local maxima by their whole spectra. Every one from 400 to 1000 passes by Lemma 2. Above 1000 they are open. *Update, the same day ([`NO_ZEROS.md`](NO_ZEROS.md)): they have no zeros at any prime (Theorem P there), and every one from 1000 to 3000 passes by Lemma 2.*
5. **The exceptional lines** [computed, for every p]. There are 47 lines: 17 for the binary tetrahedral group (at 9 primes from 11 to 47), 11 for the octahedral group (6 primes, 17 to 79) and 19 for the icosahedral group (13 primes, 41 to 239). None has a zero, and every one is a strict local maximum by its spectrum. Theorem S(d) allows no others, at any prime. One icosahedral line, at p = 149, has ρ = 0.688519, below Lemma 2's reach, and passes by its spectrum.
6. **The qutrit** [brute force over the whole Clifford group]. One qutrit has five classes of Clifford-stabilizer states:
   - the strange state, S = 5/3;
   - the Norell state, S = 5/3;
   - the T state with ninth roots of unity, S = 1.586257;
   - the Fourier states, S = 1/3 + 2/√3 = 1.488034;
   - the stabilizer states, S = 1, with zeros.

   The four zero-free classes are strict local maxima.
7. **So Erew and Goldstein's conjecture, read literally, holds for one qudit at every prime p < 1000.**
   - At every prime p ≥ 1000, every zero-free one-qudit Clifford-stabilizer state is a strict local maximum, except possibly the dicyclic lines of item 4, which are open. [FORCED for the T states, torus lines and Fourier states; for the exceptional lines, by the bound of Theorem S and a finite computation; computed for the dicyclic lines below 1000.]
   - The states with zeros are the stabilizer states, the lines of (b) and the T states at p ≡ 2 mod 3. None of them is a local maximum. The conjecture's hypothesis leaves out exactly these.
   - *Update, the same day ([`NO_ZEROS.md`](NO_ZEROS.md)):* the conjecture, read literally, holds for one qudit at every prime below 3000. Above that, the dicyclic lines have no zeros (Theorem P there), and only their spectra are open.
8. **Products.** Every state that passes in items 2 to 6 also has every other eigenvalue smaller in size than its S, as the torus states of Theorem M do. This follows from Lemma 2's bound √(p − S²) where that lemma applies, from Theorem F, and from the computed spectra, where the smallest gap is 2/3, for the qutrit's Fourier states. So by Lemma 4 of the local-maxima page, every tensor product of such states, on qudits of any odd prime sizes, is a strict local maximum too. It is a Clifford-stabilizer state, since a product of lines is a line. [FORCED: Lemma 4, given items 2 to 6.]

## The proof

**Setting.** For odd p, the Clifford operations of one qudit, taken up to phase, form the affine group of the phase plane F_p². Each is a translation (a Weyl operator) composed with an element of SL(2, p), which acts through the Weil representation μ. For p ≥ 5, μ is a true representation of SL(2, p) with determinant 1. Let ψ span a one-line joint eigenspace of some group H of Clifford operations. Its full stabilizer G contains H, so ψ also spans a whole joint eigenspace of G. It is therefore enough to sort by G. Such a ψ is a critical point of S (Erew and Goldstein's Theorem 1; Lemma A of the two-line page).

**(a)** A Weyl operator other than 1 has p distinct eigenvalues, each on a stabilizer state. A stabilizer state's Wigner function is 1/p on a line of p points and 0 elsewhere.

**(b)** Move the fixed point to the origin by a translation. The element is then a shear in SL(2, p), conjugate to [[1, 0], [c, 1]] with c ≠ 0, which acts as the chirp |x⟩ ↦ ω^(cx²/2)|x⟩. Its eigenspaces are span{|0⟩} and the planes span{|y⟩, |−y⟩}. The value W(x, m) = (1/p) Σ_z conj ψ(x − z) ψ(x + z) ω^(mz) needs both x − z and x + z in {y, −y}. So for a state in such a plane, W vanishes unless x ∈ {0, y, −y}. For p ≥ 5 that leaves zeros. At p = 3 it does not. That is why the strange and Norell states, which lie in such planes up to Clifford maps, have no zeros.

**(c)** By (a), the element is not a translation, so its linear part is a shear, and its translation part lies off the shear's image. Conjugate the shear to [[1, 0], [c, 1]]. A translation along the shear's image, then a dilation diag(t, 1/t), brings the element to the form C_a = diag(ω^(a(3x² − 3x + 1)))·X with X|x⟩ = |x + 1⟩, for some a ≠ 0. Since (x + 1)³ − x³ = 3x² + 3x + 1, we get C_a|x⟩ = ω^(a((x+1)³ − x³))|x + 1⟩. So C_a(ψ_a ω^(bx)) = ω^(−b) ψ_a ω^(bx). That gives p distinct eigenvalues, each on a Weyl image Z^b ψ_a of the T state. The dilation x ↦ tx maps ψ_a to ψ_(at³), so a matters only modulo cubes. Bengtsson, Blanchfield, Campbell and Howard (arXiv:1407.2713) show that the three classes at p ≡ 1 mod 3 are distinct orbits; here their Wigner values differ at every such prime below 1000.

**(d), the reduction.** By (a), G meets the translations only in 1, so G maps one-to-one onto its linear part Ḡ in SL(2, p). Its order is prime to p, so the first cohomology of Ḡ with values in F_p² vanishes, and a translation conjugates G onto Ḡ. The only element of order 2 in SL(2, p) is −1. So a subgroup of SL(2, p) of order prime to p is either cyclic of odd order or the full preimage of a subgroup of PSL(2, p) of order prime to p. By Dickson's list, it is cyclic, dicyclic, or binary tetrahedral (2T, order 24), octahedral (2O, 48) or icosahedral (2I, 120).

**(d), cyclic.** μ(−1) is the parity map up to sign. Its eigenspaces have dimensions (p ± 1)/2, so G ≠ {±1}. A generator h ≠ ±1 has order prime to p, so it lies in one maximal torus T. The eigenspaces of μ(h) are sums of eigenspaces of T. A one-line one is a single character of T with multiplicity one: a torus line.

**(d), dicyclic.** The cyclic subgroup of index 2 has order at least 4 and lies in one maximal torus T = ⟨g⟩ of order N. Its normalizer contains G. So G = ⟨g^m, w g^j⟩ with m | N, N/m even, w g w⁻¹ = g⁻¹ and w² = −1. Here N = p − 1 for the stretch torus and p + 1 for the turn torus.
- Write ψ_k for the eigenvector with μ(g)ψ_k = e^(2πik/N)ψ_k. Since det μ(g) = 1, the stretch torus has the character N/2 twice, on E, and the turn torus lacks it. Every other character is a line.
- A line fixed by G lies in an eigenspace V_e = span{ψ_k : mk ≡ e mod N} of g^m. That eigenspace must be mapped to itself by w g^j, which sends ψ_k to a multiple of ψ_(−k). So 2e ≡ 0.
- (w g^j)² = w² = −1, and μ(−1) = μ(g)^(N/2) acts on ψ_k as (−1)^k. The k in V_e agree modulo N/m, which is even. So (w g^j)² is a scalar on V_e, and w g^j has two eigenvalues ±c there. Write their multiplicities as a and b, so a + b = d = dim V_e and (a − b)c is the trace.
- The trace comes only from characters with k ≡ −k, since the pairs {k, −k} contribute 0. On E, μ(w) swaps |0⟩ and |+⟩ up to phases, and g^j is a scalar there, so the trace on E is 0. On ψ_0 it is ±c. So |a − b| is 1 if ψ_0 lies in V_e, and 0 otherwise.
- A line needs one multiplicity to be 1, so d − 2 ≤ |a − b| ≤ 1, and d ≤ 3. V_e holds the m characters k ≡ e/m mod N/m. Its dimension is one more if E's character is among them, and one fewer if the missing N/2 is. So m ≤ 4, and the cases are these:
  - d = 1: a torus line.
  - d = 2: E alone, giving the Fourier states. Or a single pair {k, −k}, giving two lines: k of order 4 (m = 2, e = N/2), or k of order 6 on the turn torus (m = 3, e = N/2, the character N/2 missing).
  - d = 3, with ψ_0: ψ_0 ⊕ E on the stretch torus (m = 2), giving a Fourier state; or {0, ±N/3} (m = 3), giving a line in the pair of order 3; or {0, ±N/4} on the turn torus (m = 4), giving a line in the pair of order 4. ψ_0 has the double eigenvalue, so the line is orthogonal to it.
  - On the stretch torus, m = 3 with e = N/2 gives {±N/6} ⊕ E, so d = 4: no line. This is why order 6 needs the turn torus.

**(d), exceptional.** For h ≠ 1 in G, the order of h is prime to p, so h − 1 is invertible on F_p². The Weil character then has |Tr μ(h)|² = |ker(h − 1)| = 1. This is a standard property, checked in Part B to 9 × 10⁻¹⁶. A line fixed by G is a whole isotypic component of a one-dimensional character χ of G, so its multiplicity is 1. That multiplicity is (1/|G|) Σ_h conj χ(h) Tr μ(h) ≥ (p − (|G| − 1))/|G|. So p ≤ 2|G| − 1. □

**Theorem T.**
- *The values.* ψ̄_a(x − z) ψ_a(x + z) = ω^(a(6x²z + 2z³))/p. So W(x, m) = K(2a, 6ax² + m)/p², with K(A, B) = Σ_y ω^(Ay³ + By). For each x, B = 6ax² + m runs over F_p as m does, so each value K(2a, B)/p² is taken p times. K is real, by y ↦ −y.
- *Zeros.* Write K(A, B) = Σ_t N(t) ω^t, with N(t) the number of y such that Ay³ + By = t. The only rational relation among 1, ω, …, ω^(p−1) is that their sum is 0. So K = 0 exactly when every N(t) is 1, that is, when y ↦ Ay³ + By permutes F_p.
  - p ≡ 1 mod 3: no polynomial of degree 3 permutes F_p when 3 divides p − 1. This follows from Hermite's criterion (Lidl and Niederreiter, *Finite Fields*, Chapter 7). So there are no zeros.
  - p ≡ 2 mod 3: y³ permutes F_p, so K(2a, 0) = 0. y³ + by with b ≠ 0 never does: by Dickson's table of permutation polynomials of low degree (same chapter), the only normalized one of degree 3 for p ≢ 1 mod 3 is y³. So W vanishes exactly on the p points where 6ax² + m = 0.
- *The size.* By Parseval, Σ_B K² = p², so Σ W² = 1/p. For the fourth power:
  - Σ_B K⁴ = p Σ ω^(A(y₁³ + y₂³ − y₃³ − y₄³)), over y₁ + y₂ = y₃ + y₄.
  - With s = y₁ + y₂, y₁³ + y₂³ = s³ − 3s y₁y₂, so the phase is ω^(−3As(y₁y₂ − y₃y₄)).
  - s = 0 gives p². Each s ≠ 0 gives |Σ_y ω^(−3As y(s − y))|² = p, a squared quadratic Gauss sum. In all, Σ_B K⁴ = p(p² + (p − 1)p) = 2p³ − p², and Σ W⁴ = (2 − 1/p)/p⁴.
  - Hölder gives Σ W² ≤ S^(2/3) (Σ W⁴)^(1/3). So S² ≥ (Σ W²)³/Σ W⁴ = p²/(2p − 1) > p/2.
- *The test.* ψ_a spans a whole eigenspace of C_a, so Lemma 2 applies: a strict local maximum. □

**Theorem F.** Take φ_s = c_s(|0⟩ + s|+⟩) with c_s² = 1/(2(1 + s/√q)), on one block read as F_q.
- *The values.* The two-line page's formula for W on E has |α|² = |β|² = c_s² and θ = 0 or π here. It gives 1/q at the origin and c_s²(1 + 2s/√q)/q on the rest of the two axes, which is positive for q ≥ 5. At each of the (q − 1)(q/p − [j = 0]) other points with Tr(xm) = j, it gives s(2c_s²/q^(3/2)) cos(2πj/p). For odd p no cosine vanishes, so φ_s has no zeros.
- *S and λ.* With Λ_p = Σ_(j∈F_p) |cos(2πj/p)| = 1/sin(π/(2p)):
  - q S_s = 1 + 2(q − 1)c_s²(1 + 2s/√q) + (2c_s²/√q)(q − 1)((q/p)Λ_p − 1);
  - λ_s = ⟨φ_(−s)|M_s|φ_(−s)⟩ is given by the same formula with −s in place of s throughout and the sign of the last term reversed.
- *The spectrum.* W of φ_s is fixed by the torus, which acts on E as a scalar, and by the Fourier transform, of which φ_s is an eigenvector. So M_s commutes with both. On E it is diagonal in the basis φ_+, φ_−, with eigenvalues S_s and λ_s. On each torus line ψ_χ it is the μ_χ of the two-line page's Lemma B. These are all the eigenvalues.
- *λ.* From the closed forms, using c_+² − c_−² = −√q/(q − 1) and c_+² + c_−² = q/(q − 1):
  - S_+ + λ_+ = 2 − 2Λ_p/p, and S_+ − λ_+ = 2√q Λ_p/p;
  - S_− + λ_− = 2 − 4/q + 2Λ_p/p, and S_− − λ_− = (2/√q)((q/p)Λ_p − 2).

  p sin(π/(2p)) rises from 3/2 at p = 3 toward π/2, since sin x/x falls on (0, π/2]. So 2Λ_p/p lies between 4/π and 4/3, and (q/p)Λ_p ≥ 2q/π > 2. All four expressions are positive, so |λ_s| < S_s at every q ≥ 5. For φ_+ the gap S + λ does not depend on k, and rises from 2/3 toward 2 − 4/π = 0.726760.
- *Lower bounds on S.* Since Λ_p ≥ 2p/π, S_+ ≥ (2/π)√q + 1 − 2/π, and S_− ≥ (2/π)√q + 1 + 2/π − 2/√q − 2/q, which exceeds (2/π)√q for q ≥ 5.
- *The μ_χ.* By Lemma B, |μ_χ| ≤ B + |K|/q, where B = Σ |σ̂(c)| over c ∈ F_p, c ≠ ±1, and K = 0 for φ_+ and −2 for φ_−.
  - Both signs give the square wave σ(j) = ± sign cos(2πj/p). Summing its geometric series, with c taken between −(p − 1)/2 and (p − 1)/2, gives |σ̂(0)| = 1/p, |σ̂(c)| = 1/(p sin(π|c|/(2p))) at odd c, and 1/(p cos(π|c|/(2p))) at even c ≠ 0. These are checked to 3 × 10⁻¹⁶ below 400.
  - At odd c, π|c|/(2p) < π/4, where sin x ≥ (2√2/π)x. So each odd term is at most 1/(√2|c|), and the odd c from 3 to (p − 1)/2, with both signs, add to at most ln((p − 1)/2)/√2.
  - The even c add less than 1/√2, c = 0 adds 1/p, and |K|/q ≤ 2/p. In all, B + |K|/q ≤ (1 + ln((p − 1)/2))/√2 + 3/p.
- *Closing.*
  - k = 1, p ≥ 13: g(p) = (2/π)√p − ((1 + ln((p − 1)/2))/√2 + 3/p) is 0.090524 at 13. Its derivative 1/(π√p) − 1/(√2(p − 1)) + 3/p² is positive from 13 on, since (√2/π)(p − 1)/√p > 1 there. So S > |μ_χ| for every χ.
  - k = 1, p = 5, 7, 11: the exact values give S − (B + |K|/p) ≥ 0.705573 (φ_−, p = 5).
  - k ≥ 2: S ≥ (2/π)√q ≥ (2/π)p. This exceeds (1 + ln((p − 1)/2))/√2 + 3/p for every p ≥ 5, since it does at 5 and the difference rises. At p = 3, B = 1/3 and |K|/q ≤ 2/9, far below 6/π.
  - q = 3: Part B.

  With |λ| < S, each Fourier state is the simple top eigenvector of its sign operator, and every other eigenvalue is smaller in size. □

## Expectation, scored

From the one-qudit addendum of [`EXPECTATION.md`](EXPECTATION.md), written before the computation:

1. Nothing outside the families at p = 3, 5 and 7 (75%): **held**. No class at 3, 5 or 7 lies outside them. But the hand argument behind it was wrong: it said index 3 and beyond give no lines (see dead ends).
2. The T states at p ≡ 1 mod 3 have no zeros below 10⁴ (70%): **held**, and proved at every such prime (Theorem T).
3. So they are strict local maxima (95%, given item 2): **held**, proved.
4. The order-4 dicyclic states have no zeros and S > √(p/2) at every prime tested, so they pass by Lemma 2 (50%): **missed, narrowly**. None of the 245 lines has a zero. But one, at p = 29 on the stretch torus, has ρ = 0.669857 < 1/√2. It passes by its computed spectrum.
5. φ_+ passes at every q ≥ 5, by a bound from about 250 on (70%): **held**, with the bound from 13 on (Theorem F).
6. Exceptional lines exist only at small p, and every zero-free one passes (60%): **held**. They exist only at p ≤ 2|G| − 1, the last at 239, and all 47 pass.
7. Every zero-free Clifford-stabilizer state of one qutrit passes (85%): **held**, for all four classes.
8. Overall, the conjecture holds on one qudit at every prime tested (55%): **held**, at every prime below 1000.

Seven of the eight held. The miss and the dead argument both concern the dicyclic lines, the one family left open above 1000.

## Checks

[`one_qudit.py`](one_qudit.py), with its output in [`one_qudit_out.txt`](one_qudit_out.txt):

- **Part A.** At p = 3, 5, 7, 11 and 13, the one-qudit Wigner function, sign operator and Clifford unitaries written there agree with the n-qudit code of the earlier pages to 6.2 × 10⁻¹⁵.
- **Part B, the brute force.** A line is recorded when it is a one-line joint eigenspace of two Clifford operations, the first taken up to conjugacy. A stabilizer with no translation is a copy of a subgroup of SL(2, p), and those have two generators, so pairs suffice. A line whose stabilizer holds a translation is a stabilizer state, which pairs also find. At p = 3, 5 and 7 the whole Clifford group is used. At 11 to 23 only the operations that fix the origin are used, which Theorem S justifies. Each line gets its full stabilizer and its whole spectrum.

  | p | operations | classes of lines | zero-free, all strict | outside the addendum's families |
  |---|---|---|---|---|
  | 3 | 216 | 5 | 4 | 0 |
  | 5 | 3000 | 9 | 5 | 0 |
  | 7 | 16464 | 15 | 12 | 0 |
  | 11 | 1320 | 20 | 17 | 1 (dicyclic, orders 3 and 6) |
  | 13 | 2184 | 21 | 18 | 0 |
  | 17 | 4896 | 30 | 27 | 2 (dicyclic, orders 3 and 6) |
  | 19 | 6840 | 29 | 26 | 1 (dicyclic, order 3) |
  | 23 | 12144 | 32 | 29 | 2 (dicyclic, orders 3 and 6) |

  At every prime, every class with zeros has a translation or an element of order p in its stabilizer, as Theorem S says. At 3, 5 and 7, orbit size times stabilizer order is the group order. The Weil character obeys |Tr μ(h)|² = |ker(h − 1)| to 9 × 10⁻¹⁶. At p = 7 the three T-state classes have S = 2.450304, 2.258804 and 2.258804.
- **Part C, the families at every prime 5 ≤ p < 1000** (whole spectra below 400; "rel. min |W|" is the smallest |W| over its mean):

  | family | lines | smallest ρ | by Lemma 2 | smallest margin | smallest rel. min \|W\| | κ = p⁴ΣW⁴ at p ≥ 500 |
  |---|---|---|---|---|---|---|
  | binary tetrahedral | 17 | 0.790937 (19) | 17 | 2.169401 | 8.7 × 10⁻⁴ | (none above 47) |
  | binary octahedral | 11 | 0.751717 (41) | 11 | 2.507169 | 6.1 × 10⁻³ | (none above 79) |
  | binary icosahedral | 19 | 0.688519 (149) | 18 | 4.031080 | 1.4 × 10⁻³ | (none above 239) |
  | Fourier + | 166 | 0.648128 (997) | 7 | 1.105573 | 2.4 × 10⁻³ | 75 to 142 |
  | Fourier − | 166 | 0.686383 (997) | 89 | 1.105573 | 2.4 × 10⁻³ | 53 to 110 |
  | T states | 240 | 0.829071 (37) | 240 | 1.473952 | 5.5 × 10⁻⁵ | 1.998 to 1.999 |
  | stretch, order 3 | 80 | 0.757460 (31) | 80 | 1.375677 | 2.8 × 10⁻⁵ | 3.68 to 4.19 |
  | stretch, order 4 | 159 | 0.669857 (29) | 158 | 0.897727 | 9.1 × 10⁻⁶ | 3.74 to 4.64 |
  | turn, order 3 | 86 | 0.745038 (17) | 86 | 1.105573 | 5.6 × 10⁻⁵ | 3.62 to 4.08 |
  | turn, order 4 | 86 | 0.759863 (11) | 86 | 1.375677 | 5.0 × 10⁻⁵ | 3.48 to 3.74 |
  | turn, order 6 | 86 | 0.744674 (59) | 86 | 0.897727 | 1.3 × 10⁻⁵ | 3.63 to 4.13 |

  No line has a zero, and every line with a spectrum is a strict local maximum. The only lines that miss Lemma 2 without a spectrum are Fourier states above 400, and Part E decides them. Searching every index m ≤ 12, dicyclic lines occur only for m ≤ 4 and characters of orders 2, 3, 4 and 6, the order-2 ones being the Fourier states. The exceptional groups are built from trace triples, in both SL(2, p) classes, at every prime below 359 (656 groups). Their lines occur only at p ≤ 2|G| − 1.
- **Part D, the T states at every prime 5 ≤ p < 10⁴.** K is real to 2.7 × 10⁻¹⁵, and the second and fourth moments are exact to 2.3 × 10⁻¹⁵. At every p ≡ 2 mod 3, K(2a, B) vanishes at B = 0 and nowhere else. At p ≡ 1 mod 3 there is no zero; the smallest |K|/√p is 4.7 × 10⁻⁷, at p = 8221. S/(p/√(2p − 1)) ≥ 1.149826, at p = 13, and ρ runs from 0.829071 (p = 37) to 0.926128 (p = 7).
- **Part E, the Fourier states.**
  - Below 400 the brute force agrees with the closed forms for S, λ and |σ̂| to 6.6 × 10⁻¹⁴, and every other eigenvalue lies within B + |K|/p, to rounding.
  - At every prime below 10⁶ the closed forms give |λ| < S and S ≥ (2/π)√p from 13 on, and g(p) is positive and increasing. The smallest S − bound is 0.457947, for φ_+ at p = 13.
  - Below 10⁴ the exact margins S − (B + |K|/p) are at least 1.105573 for φ_+ and 0.705573 for φ_−, both at p = 5.
  - For both states at the 74 block sizes q = pᵏ ≤ 10⁷ with k ≥ 2 and p < 60, S agrees with the two-line page's formula to 1.1 × 10⁻¹², and every μ lies within the bound. The smallest margins are 2.666667 for φ_+ and 2.222222 for φ_−, both at q = 9, the second as on the products page.
  - The four identities for S ± λ hold to 1.3 × 10⁻¹⁵ at every prime below 10⁶ (and for k = 2, 3 below 1000), and so do the two lower bounds on S.
  - At p = 999983, ρ is 0.636983 for φ_+ and 0.638254 for φ_−, against 2/π = 0.636620.

## Dead ends and limits

- **The addendum's index-3 argument died.** It said index 3 and beyond give no lines, "since an element squaring to a scalar has only two eigenvalues." The element does have only two eigenvalues. But on a three-dimensional eigenspace of g³ they split 2 + 1, and the single line is a Clifford-stabilizer state. The family first appears on its own at p = 11, with S = 2.579583 and stabilizer the quaternion group of order 8. At 5 and 7 these lines have the same Wigner values as torus or Fourier lines.
- **Hölder does not reach the dicyclic lines.** The plan was to settle every family as the T states are settled, and that needs κ = p⁴ΣW⁴ < 2. The T states have κ = 2 − 1/p exactly. The dicyclic lines have κ from 3.5 to 4.6 at p ≥ 500, and 6.0 at p = 29. So the bound proves nothing for them, although their ρ, 0.77 to 0.82 at p ≥ 500, is well above 1/√2. Their smallest Wigner values also fall to 9 × 10⁻⁶ of the mean (p = 757), so a proof would need a reason for them to have no zeros. *(Theorem P of [`NO_ZEROS.md`](NO_ZEROS.md), the same day, is that reason.)*
- **Errors found and fixed along the way.**
  - Negative zero in the rounded class labels split equal classes. Adding 0.0 fixed it.
  - The first build of the binary tetrahedral group missed its second SL(2, p) class at p = 17. GL(2, p) fuses the two classes, and conjugating by diag(r, 1), with r a non-square, reaches the second.
  - Part C's line counts changed between runs, 164 against 160. Rounding a million Wigner values to 6 decimals had split equal multisets at the rounding edges. Lines are now compared by their sorted values, within 10⁻⁷.
  - A divide-by-zero warning in Part E printed a file path to the terminal, not to any file. The division is now masked.
  - The rise of 2 − 2Λ_p/p failed its first check: past about 2 × 10⁵ the steps are below one rounding unit, and the floating-point values jitter. The rise is proved above. The script now checks it below 10⁴, and the ceiling 2 − 4/π at every prime.
  - The first notes had the exceptional bound as 3|G| − 1. The sharp bound is 2|G| − 1.
- **Limits.**
  - The dicyclic lines of orders 3, 4 and 6 are computed below 1000 only. Above that they are open, and with them the conjecture for one qudit. *Update, the same day: [`NO_ZEROS.md`](NO_ZEROS.md) proves they have no zeros and checks Lemma 2 for all five families to 3000, and for the stretch torus's two to 2 × 10⁵. Their spectra above 3000 stay open.*
  - The exceptional groups are built from trace triples (tr a = 0, tr b = 1, tr ab = t). That this reaches every such group rests on the classical fact that the three traces fix an irreducible pair in SL(2) up to conjugacy. The brute force agrees at 11 to 23.
  - Only one qudit is sorted. Clifford-stabilizer states of several qudits that are not products are not covered, except the torus lines of Theorem M and the Fourier states of one block (Theorem F).
  - Only the literal, one-line reading is tested here. The products page settles the state-by-state reading.

## Is it new?

- **The literature checked (2026-12-30).**
  - Erew and Goldstein ([arXiv:2512.19657](https://arxiv.org/abs/2512.19657)) state the conjecture from numerical results. Their Section 4 gives examples of single-qudit Clifford eigenstates at d = 2, 3 and 5 only. The parts read give no sorting by subgroups of SL(2, p) at general p, no cubic states at general p, no binary polyhedral groups and no fourth moments. Their ququint examples were not compared state by state.
  - Bengtsson, Blanchfield, Campbell and Howard ([arXiv:1407.2713](https://arxiv.org/abs/1407.2713), J. Phys. A 47 (2014) 455302). The Alltop vectors (the T states here) form three Clifford orbits when p ≡ 1 mod 3 and one when p ≡ 2 mod 3. They are eigenvectors of Clifford elements of order p with non-degenerate spectra. Their mana at p = 7, 0.8148 and 0.8962, matches log S here for the classes with S = 2.258804 and 2.450304. Nothing on Wigner zeros, local maxima or fourth moments was found there.
  - Howard and Vala ([arXiv:1206.1598](https://arxiv.org/abs/1206.1598)) and Campbell, Anwar and Browne (2012) give the qudit π/8 gates. Their magic states are, up to Clifford maps, the T states here. Alltop (1980) introduced the cubic phase vectors.
  - Jain and Prakash ([arXiv:2003.07164](https://arxiv.org/abs/2003.07164)) list the Clifford eigenstates of qutrits and ququints, and name the strange and Norell states as the qutrit states of largest mana.
  - Zhu, Mao and Yi (arXiv:2410.13575) study third moments of Clifford orbits.
  - Livné (J. reine angew. Math. 375/376, 1987) studied the distribution of the cubic sums K(A, B); the fourth moment used here is elementary.
  - The openai/math repository has no hits for "Clifford-stabilizer", "qudit", "cubic phase state" or "binary tetrahedral". "Alltop" and "Erew" hit only unrelated identifiers.
  - Web searches found no sorting for general p, no statement of which T states have Wigner zeros, and no proof of the conjecture.
  - The tools are classical: Dickson's list of subgroups of SL(2, p), Hermite's criterion and Dickson's table of permutation polynomials, Gauss sums, and the Weil character.
- **What is claimed.** None of the following turned up in what was checked:
  - (a) Theorem S, the sorting of the one-qudit Clifford-stabilizer states at every prime p ≥ 5, with the dicyclic lines and the bound p ≤ 2|G| − 1;
  - (b) Theorem T: the T states have Wigner zeros exactly when p ≡ 2 mod 3, at exactly p points, and are strict local maxima of mana at every p ≡ 1 mod 3;
  - (c) Theorem F for both Fourier states at every q (φ_− at q ≥ 9 is already the products page's item 6);
  - (d) the computation: the conjecture, read literally, holds for one qudit at every prime below 1000.

  These extend the torus pages: one more sentence for the torus row of CONTRIBUTIONS.md, not a new entry.

## Run it

```
python -I -B -X utf8 one_qudit.py
```

from this folder. It takes about 5 minutes at below-normal priority and writes [`one_qudit_out.txt`](one_qudit_out.txt). It imports the n-qudit checks of the earlier pages and the two-line page's tables (`two_line.py`). `one_qudit.py E` runs a single part without writing the file.
