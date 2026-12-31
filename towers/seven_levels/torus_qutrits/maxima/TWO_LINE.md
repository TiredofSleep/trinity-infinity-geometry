# The two-line space: the broader reading holds at 3, 5, 7 and 11 and fails from 13 to 1999 (2026-12-30)

Exploration on Brayden's request ("push it when it passes and keep going", 2026-12-30). This is not a sealed round. Erew and Goldstein (arXiv:2512.19657) state their conjecture in two ways. In their introduction and conclusion it is about a Clifford-stabilizer state. Their Definition 5 makes that the single state of a one-line stabilized subspace, and Theorem M ([`LOCAL_MAXIMA.md`](LOCAL_MAXIMA.md)) proves that version for every maximal torus. Their abstract words it for stabilized subspaces: those whose Wigner functions never vanish maximize mana against changes in the orthogonal complement. For a subspace of two or more lines this can be read state by state: every state of the subspace whose Wigner function never vanishes is a local maximum of mana against changes orthogonal to the subspace. This page tests that reading on the first larger case the tori offer, the stretch face's two-line eigenspace (the edge page's split-torus eigenspace). The expectation was written first ([`EXPECTATION.md`](EXPECTATION.md), the addendum).

## What stands

Take one block of k qudits of odd prime size p, read as the field F_q with q = pᵏ. On the stretch face the torus has one two-line eigenspace E, spanned by the stabilizer states |0⟩ and |+⟩ = q^(−1/2) Σ_y |y⟩ ([`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md), where |+⟩ is written |P0⟩). Its other eigenspaces are single lines, spanned by the states ψ_χ(x) = χ(x)/√(q − 1) on x ≠ 0, one for each character χ ≠ 1 of the nonzero elements. Write a state of E as ψ = α|0⟩ + β|+⟩, with r = |α||β| and θ = arg(αβ̄) (the edge page uses arg(ᾱβ) = −θ). As on the local-maxima page, S = Σ|W| and M_ψ is the sign operator. Say that ψ **passes** when it is a strict local maximum of S against changes orthogonal to E.

1. **Theorem M2 (the two-line space).** Take a state ψ of E whose Wigner function never vanishes.
   - (a) If p = 3, at any k, ψ passes. [FORCED: proved below.]
   - (b) If p = 5, 7 or 11, at any k, ψ passes. [FORCED: for k ≥ 2 by a bound on three computed numbers; for k = 1 by a finite computation of explicit numbers, with margins of at least 0.069.]
   - (c) If 13 ≤ p < 2000, at any k, some such states fail. They lie next to |0⟩ and next to |+⟩. From each of them S rises along the whole path toward a one-line state ψ_χ, at every step size. [FORCED from computed numbers: next to the stabilizer states the largest eigenvalue exceeds 1 at every prime from 13 to 1999. The smallest excess is 0.006239, at 13.]
   - So the state-by-state reading of the abstract is false on this space from 13 on. The one-line reading stands for tori (Theorem M). E contains |0⟩ and |+⟩, whose Wigner functions vanish, so a reading that asks every state of the subspace to have no zeros does not apply to E.
2. **Criticality.** Every state of E with no Wigner zeros is a critical point of S against changes in its own line and orthogonal to E, by symmetry. This is Erew and Goldstein's Theorem 1. It fits their remark that degenerate eigenstates are still extremal within constrained subspaces. Theorem M2 is about the second order.
3. **The eigenvalues (Lemma B).** The sign operator of ψ acts on ψ_χ as the number

   μ_χ = Σ σ̂(c) χ((1 + c)/(1 − c)) + (χ(−1)/q) K,

   summed over c in F_p with c ≠ ±1. Here σ̂ is the Fourier transform over F_p of the sign pattern σ(j) = sign cos(θ + 2πj/p), K = 1 − s_a − s_b + σ(0), and s_a, s_b are the signs of W on the two axes. So μ_χ depends only on the signs of W_ψ, and on χ only through its values on F_p. [FORCED: proved below. It matches the brute force to 4.5·10⁻¹².]
4. **The failures are rare and weak** [measured].
   - A failing state has S below its largest μ_χ. Below 2000 that is at most 1.751991 (at p = 1733).
   - The most magic state of E passes at all 24 sizes checked, and its largest μ_χ is at most 1.200432. At the failing sizes its S runs from 3.23 (at 13) to 30.05 (at 1999).
   - Of 10⁶ Haar-random states of E, the fraction that fails is 10⁻⁶ at 13, between 5.6·10⁻⁵ and 1.45·10⁻⁴ at the primes sampled from 17 to 997, and 4.0·10⁻⁵ at 1999.
   - Two qudits fail less: none of 10⁶ at 13², and 2 at 17².
5. **Why the failures start at 13** [measured; not proved]. Next to a stabilizer state K = 0, so μ_χ = v(λ), with v defined in the proof. Over all the characters λ of F_p's nonzero elements, v has mean square 1 − 2|σ̂(1)|², by Parseval. The two dropped harmonics c = ±1 carry 81.45% of the weight at 13, falling to 8/π² = 81.06% for large p. So the values have a root-mean-square between 0.43 and 0.44. Their largest grows slowly with p: 1.006 at 13, 1.145 at 29, 1.275 at 101 and 1.497 at 499. Nothing here proves that every prime from 2000 on fails.

## The proof

**The Wigner function of E.** In the stretch face page's convention, W(x, m) = (1/q) Σ_y ψ(x + y) ψ̄(x − y) e(−my) with e(t) = ω^(Tr t). For a state of E,

  q·W(x, m) = |α|²[x = 0] + |β|²[m = 0] + (2r/√q) cos(θ + 2π Tr(xm)/p).

So W is 1/q at the origin. It is a/q on the axis x = 0 and b/q on the axis m = 0, with a = |α|² + (2r/√q) cos θ and b = |β|² + (2r/√q) cos θ. On the other N_j = (q − 1)(q/p − [j = 0]) points with Tr(xm) = j it is (2r/q^(3/2)) cos(θ + 2πj/p). The norm is |α|² + |β|² + (2r/√q) cos θ = 1. Hence

  S = 1/q + ((q − 1)/q)(|a| + |b|) + (2r/q^(3/2)) Σ_j N_j |cos(θ + 2πj/p)|,

which is the edge page's Theorem E1.

**Lemma A (the test).** The torus maps (x, m) to (tx, m/t). That fixes both axes and Tr(xm), so it fixes W_ψ for ψ in E. Hence M_ψ commutes with the torus and maps E and each line ψ_χ into itself: M_ψψ_χ = μ_χψ_χ, with μ_χ = Σ_u sign(W_ψ(u)) W_χ(u). Suppose W_ψ has no zeros. Near ψ no sign changes, so S(φ) = ⟨φ|M_ψ|φ⟩ (the local-maxima page, Lemma 1). For a unit vector δ orthogonal to E, ⟨ψ|M_ψ|δ⟩ = 0, and φ = (ψ + εδ)/√(1 + ε²) gives

  S(φ) − S(ψ) = ε² (⟨δ|M_ψ|δ⟩ − S)/(1 + ε²).

So ψ passes exactly when every μ_χ < S. If instead some μ_χ > S, use the inequality Σ|W_φ| ≥ Σ_u sign(W_ψ(u)) W_φ(u) = ⟨φ|M_ψ|φ⟩, which holds for every φ. Along the path toward ψ_χ it gives S(φ) ≥ (S + ε²μ_χ)/(1 + ε²) > S, for every ε ≠ 0. □

**Lemma B (the eigenvalues).** Write the signs of W_ψ as σ(Tr(xm)) everywhere, plus corrections on the two axes and at the origin. Two marginals settle the corrections: Σ_m W_χ(0, m) = |ψ_χ(0)|² = 0, and Σ_x W_χ(x, 0) = |Σ_x ψ_χ(x)|²/q = 0. With W_χ(0, 0) = χ(−1)/q they give the term χ(−1)K/q. For the main term write σ(j) = Σ_c σ̂(c) ω^(cj). For c in F_p, Σ_m e(cxm) W_χ(x, m) = ψ_χ((1 + c)x) ψ̄_χ((1 − c)x). Summed over x, this is χ((1 + c)/(1 − c)) when c ≠ ±1. When c = ±1 it is 0, because ψ_χ(0) = 0. □

**The parts of E.** The pattern σ changes only where θ crosses π/2 + ℓπ/p. So there are 2p patterns, each an open interval of θ of length π/p. Within a pattern, μ_χ depends only on K, which takes three values.
- **K = 0** when cos θ > 0. Also when cos θ < 0 and exactly one axis is negative. Here b < 0 exactly when |β| < 2|α||cos θ|/√q, next to |0⟩, and a < 0 exactly when |α| < 2|β||cos θ|/√q, next to |+⟩. Every K = 0 part reaches |0⟩ or |+⟩.
- **K = −2** when cos θ < 0 and both axes are positive.
- **K = +2** when both axes are negative. That needs 4cos²θ > q, so it happens only at q = 3.

**Lemma C (S on the parts).** S ≥ 1, with equality only at stabilizer states (the discrete Hudson theorem). So a state with no zeros has S > 1.
- On a K = 0 part, S comes as close to 1 as we like, next to the stabilizer state.
- On a K = −2 part, S = 1 + (2r(q − 1)/q^(3/2)) G(θ), with G(θ) = (q/p) Σ_j |cos(θ + 2πj/p)| − 2|cos θ|. The part is 2|cos θ|/√q < |β|/|α| < √q/(2|cos θ|). The smallest r there is 2|cos θ|/√q, at its edge. So the infimum of S is the least value of 1 + 4(q − 1)|cos θ| G(θ)/q² over the pattern. On the two patterns next to cos θ = 0 it is 1.

A part contains failing states exactly when its largest μ_χ exceeds its infimum of S. The characters that occur are the restrictions λ of the χ to F_p. At k = 1 these are the nontrivial λ. At k ≥ 2 they are all λ, the trivial one included. Write v(λ) = Σ σ̂(c) λ((1 + c)/(1 − c)) over c ≠ ±1. Write near_k for the largest v over the patterns and the λ that occur.

**Proof of (a).** In F_3 only c = 0 survives, and (1 + 0)/(1 − 0) = 1. So v(λ) = σ̂(0) = (σ(0) + σ(1) + σ(2))/3. The three cosines sum to 0, so their signs are not all equal, and v = ±1/3. Since |K| ≤ 2, μ_χ ≤ 1/3 + 2/q ≤ 1 < S. □ At q = 3 the computation finds every μ_χ at most 1/3: the one part where 1/3 + 2/3 could occur is empty.

**Proof of (b).** Take k ≥ 2 first. K = −2 adds −2/q to v(λ) when λ(−1) = 1 and +2/q when λ(−1) = −1, so every μ_χ is at most near₂ + 2/q. At 5, 7 and 11, near₂ is 0.694427, 0.792355 and 0.930810, the same as near₁. Adding 2/p² keeps each below 1. So every μ_χ < 1 < S. Now take k = 1. There are 2p patterns, each with at most three values of K. On every part the computed largest μ is below the computed infimum of S. The smallest margins are 0.305573, 0.207645 and 0.069190, all next to a stabilizer state ([`two_line.py`](two_line.py), Part 2). □

**Proof of (c).** At each prime 13 ≤ p < 2000 the computed near₁ exceeds 1. Pick a pattern and a nontrivial λ that reach it. Take ψ = |0⟩ + b e^(−iθ)|+⟩, normalized, with θ inside that pattern and b > 0 small. Then no Wigner value of ψ is zero, ψ lies in a K = 0 part, and S(ψ) → 1 as b → 0. Once S(ψ) < near₁, every χ that restricts to λ has μ_χ = near₁ > S. Each such χ is nontrivial, and Lemma A gives the climb. The same λ occurs at every k ≥ 2. The mirror construction next to |+⟩ fails too. □

## The expectation, scored

The addendum to [`EXPECTATION.md`](EXPECTATION.md) was written before any run. Its items stay as written, together with the revisions recorded before computing.

1. **Structure: held.** At 16 sizes, M_ψ leaks out of E by at most 1.1·10⁻¹³ and is off the diagonal on the one-line states by at most 8.2·10⁻¹⁴.
2. **The formula: held.** The multisets match to 1.2·10⁻¹⁴ at the 16 brute-force sizes and to 4.5·10⁻¹² at 499.
3. **Qutrits: held, and proved** by (a). At 3, 9, 27 and 81 every state checked passes.
4. **Larger primes** (failures at every size with p ≥ 5): **died.** At 5, 7 and 11 every state passes, at every power.
   - 4′, revised before computing: some prime below 2000 fails: **held**, every prime from 13 to 1999. 5 and 7 pass: **held**, and 11 passes too.
5. **The best state of E passes: held**, at all 24 sizes.
6. **The failures are robust: held.** At 13, 13², 17, 19, 23, 29, 101 and 499, every failing state checked climbs at every step size from 10⁻⁴ to 3.
7. **A proof for prime powers from the characters trivial on F_p: died**, as the slip note had already said. Next to a stabilizer state those characters give at most 0.998999 (at 1999), below 1, at every prime from 5 to 1999.
8. **The failing fraction shrinks as q grows: did not hold as worded.** Across primes at k = 1 it rises from 10⁻⁶ at 13 to 1.45·10⁻⁴ at 31 and then falls only slowly, to 4.0·10⁻⁵ at 1999. Across the powers of one prime it does shrink: at 13 from 10⁻⁶ to none of 10⁶, and at 17 from 5.6·10⁻⁵ to 2·10⁻⁶.

The addendum's closing line asked for items 3 and 4. Item 3 held and item 4 died, but 4′ held. The state-by-state reading is false from 13 on, not from 5.

## Checks (all pass)

- **A. Brute force** ([`two_line.py`](two_line.py), Part 1). The sizes are 3, 9, 27, 81, 5, 25, 125, 7, 49, 11, 121, 13, 169, 17, 19 and 23. E and the one-line states come from Clifford matrices over F_p. Each size has 150 Haar-random states of E plus probes: next to |0⟩, next to |+⟩, and in K = −2 parts. That makes 3137 states. The checks:
  - |0⟩ and |+⟩ lie in E, to 9.0·10⁻¹⁴;
  - no zeros: the smallest |W| over the mean |W| is 5.6·10⁻⁶;
  - S and the multiset of μ match the formulas, to 3.0·10⁻¹⁴ and 1.2·10⁻¹⁴;
  - the brute-force verdict agrees with the formulas' verdict for every state;
  - 38 states fail, at 13, 13², 17, 19 and 23, all of them probes next to a stabilizer state. Each climbs at every step size, by at least 3.79·10⁻⁵, and the inequality of Lemma A holds along the path;
  - each passing random state and K = −2 probe falls under random moves orthogonal to E, by exactly the quadratic form's amount (to 3.7·10⁻¹⁵).
- **B. The parts of E** (Part 2), at all 302 odd primes below 2000, for k = 1 and k = 2:
  - Lemma C's infimum matches the S formula just inside each K = −2 part, at 5, 7, 11 and 13, to 2.4·10⁻¹²;
  - the passing primes are exactly 3, 5, 7 and 11, at k = 1 and at k = 2;
  - for those four primes the parts are checked again at every power up to q < 10⁷;
  - Parseval over the characters holds to 8.9·10⁻¹⁶ at 13, 29, 101 and 499.
- **C. Failures rebuilt at larger primes** (Part 3). At 29, 101 and 499 the near-|0⟩ state of the strongest pattern is built from Clifford matrices. Its largest μ matches the formula (1.144968, 1.274771 and 1.497136), against S between 1.00123 and 1.00127. S climbs along the path by at least 9.4·10⁻⁵, 3.5·10⁻⁴ and 1.7·10⁻³.
- **D. The best state** (Part 4). Maximizing the S formula over E reproduces the edge page's maximum at all 24 sizes: to 10⁻⁹, and to the edge page's six digits at 7. These are 5/3 at 3, 2.109786911 at 5, 2.436177 at 7, and Theorem E3's S_F from 9 on (25/9 at 9).

## Dead ends and limits

- **A slip in the hand calculations, caught before any run.** They used Tr(2xm) where the convention gives Tr(xm). With the wrong phase, 5 seemed to fail at about 1.43. It passes, with margin 0.31. The slip and the revised items are recorded in the addendum.
- **The first run printed a margin of 0 at p = 3, k = 1.** The K = −2 part of the pattern around θ = π is empty at q = 3, since it needs 4cos²θ < 3. Rounding put the pattern's two end points, where 4cos²θ = 3, inside. With the edge made strict, the margin is 2/3, as the proof says. No verdict changed.
- **Limits.**
  - (c) is computed at primes below 2000 only. Item 5 suggests that every larger prime fails too, but that is not proved.
  - (b) at k = 1 rests on floating-point numbers. Its margins are at least 0.069, against rounding near 10⁻¹².
  - Only one block on the stretch face is covered. The turn face has no two-line eigenspace on one block. Products of blocks are tested in [`PRODUCTS.md`](PRODUCTS.md): there the reading fails at every odd prime, on two qudits from 5 on and on three qutrits at 3. Other stabilized subspaces are not tested here. The one-line ones of one qudit are sorted in [`ONE_QUDIT.md`](ONE_QUDIT.md).
  - Each state of E is tested against changes orthogonal to E. A special state of E, with a larger stabilizer than the torus, has a smaller stabilized subspace, so the reading also asks it to be a local maximum inside E. [`PRODUCTS.md`](PRODUCTS.md) checks that at the sizes it computes, and every special state passes.
  - The reading that asks every state of the subspace to have no zeros is not tested: E contains states with zeros. By Lemma Z of [`PRODUCTS.md`](PRODUCTS.md), so does every subspace of two or more lines.
  - The failing states all lie next to a stabilizer state and have S below 1.76. The space's magic states, its best state among them, pass.

## Is it new?

It extends the torus pages: one more sentence for the torus row of CONTRIBUTIONS.md, not a new entry.

Not new:
- criticality against changes in the state's own line and orthogonal to the stabilized subspace (Erew and Goldstein, Theorem 1);
- the test by the quadratic form (their Section 4.1; Lemma 1 of the local-maxima page);
- E itself, its Wigner function and its best state (the edge page). Mittermeier (Zenodo 10.5281/zenodo.25422439) treats E at 5, 7, 11 and 13 and bounds its largest S;
- the q = 3 case of E, the even states of one qutrit's parity operation. Jain and Prakash (arXiv:2003.07164) treat this family in their Section 3.2.5;
- the discrete Hudson theorem.

What this adds:
- (a) the eigenvalue formula, Lemma B;
- (b) Theorem M2: on E, the state-by-state reading of Erew and Goldstein's abstract holds at p = 3, 5, 7 and 11 and fails at every prime from 13 to 1999, at every power;
- (c) Lemma C, the reduction to finitely many parts that makes (b) a finite computation.

None of these turned up in the literature checked.

## Literature checked (2026-12-30)

- **Erew and Goldstein**, arXiv:2512.19657 (v2), from the text of the PDF: the abstract (the subspace wording), Definition 5, Theorem 1, and the sentence on degenerate eigenstates. Their tables cover non-degenerate eigenstates only.
- **Jain and Prakash**, arXiv:2003.07164: the abstract and the headings of Sections 3.2.5 and 3.2.6, from the ar5iv text. The rest of the paper, the appendix included, was not read.
- **Web searches** (2026-12-30), two of them, for a test of the conjecture on degenerate eigenspaces or on stabilized subspaces of more than one line. They returned these two papers and others that, from what the searches showed, do not test it.
- **github.com/openai/math**, checked the same day for "mana" and "Wigner" (the local-maxima page): only unrelated items.
- **This repository**: the local-maxima page, the edge page and the face pages.

## Run it

From this folder, with numpy, scipy and sympy: `python -I -B -X utf8 two_line.py`. It takes under two minutes, runs at below-normal priority and writes `two_line_out.txt`. Fields are built from an explicit p and k by `../threshold/fieldp.py`, primes come from sympy's `primerange`, and nothing is factored.
