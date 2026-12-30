# The split torus's two-line eigenspace: proved (2026-12-29)

Exploration on Brayden's request ("yes, keep going", 2026-12-29). This is not a sealed round. It closes the piece that [`../TORUS_RESULT.md`](../TORUS_RESULT.md) and [`../hecke/HECKE_RESULT.md`](../hecke/HECKE_RESULT.md) left open: each split torus has one eigenspace of dimension 2, and neither page covered it. Every number below comes from the scripts in this folder, re-run before quoting. The outputs are `edge_proof_out.txt` and `edge_survey_out.txt`.

## What stands

Read one qudit of odd prime-power size q = p^k as the field F_q, as on the other two pages. Write S = Σ|W| for the sum of the absolute Wigner values, and "share" for (S − 1)/(√q − 1), the fraction of the ceiling. Write g₀ = 1/(p sin(π/(2p))) for the edge's constant: the shear's cat states (|a⟩ ± |−a⟩)/√2 have S = 1 + g₀ (Hecke page, the coin). g₀ is 2/3 at p = 3 and falls toward 2/π = 0.6366 as p grows.

1. **The eigenspace is the two axes (Theorem E0).** A split torus fixes two lines of phase space, its axes. Each line has a stabilizer state, and those two states span the torus's one two-line eigenspace E. For the diagonal torus they are |0⟩ and |P0⟩ = q^(−1/2) Σ_y |y⟩. So every state of E is a mix α|0⟩ + β|P0⟩: a cat of two crossing stabilizer states.
2. **An exact formula (Theorem E1).** With A = |α|, B = |β| and θ = arg(ᾱβ),

   q S = 1 + (q − 1)(|1 − A²| + |1 − B²|) + (q − 1)(2AB/√q) Σ_{z ∈ F_q^*} |cos(θ − π Tr(z)/p)|.

3. **The best state (Theorem E3).** From 25 on, the best state of E is the Fourier-minus state φ_F = (|0⟩ − |P0⟩)/‖|0⟩ − |P0⟩‖. The Fourier transform swaps the two axes, and φ_F is the state of E it sends to minus itself. Its value is

   S_F = 1 + (√q + 1)(g₀ − 2/q),

   which is 25/9 at 2 qutrits and 601/81 at 4. Among the states with |α|, |β| ≤ 1 it is the best from 9 on (at 9 two other angles tie with it), and at 9 to 23 the survey finds nothing better anywhere in E. Below 9 the best state sits at another angle. At 5 its value is (4 + √(25 + 8√5))/5, the value Mittermeier found there. At 3 it is 5/3, the strange state's value.
4. **The limit (Theorem E4).** The best share tends to g₀: 2/3 on qutrits, near 0.637 for large p. Both are below the Haar share √(2/π) = 0.798. So the edge's constant appears a second time. The shear's cats are cats of two parallel stabilizer states, with S = 1 + g₀. The states of E are cats of two crossing ones, and the best of them has share g₀.
5. **Every size (Theorem E5).** Some state of E beats the Haar-random mean at exactly 23 sizes: every odd prime power up to 67, and 81. At every other size, every state of E loses. Above 161 one inequality proves it; from 71 to 161 the exact best value decides.
6. **The coin, classified (Corollary).** With the two face pages: **at 71, at 79 and at every odd prime-power size from 83 on, a torus eigenstate beats the Haar mean exactly when its eigenspace is one line.** At every other size the statement fails, either because a one-line state loses or because a two-line state wins. On qutrits it holds from 5 qutrits on.

| qutrits | q | stretch: states that lose | turn: states that lose | best two-line state ÷ Haar mean | one line ⇔ beats random? |
|---|---|---|---|---|---|
| 1 | 3 | 0 of 1 | 2 of 3 | 1.1111 | no |
| 2 | 9 | 3 of 7 | 4 of 9 | 1.1287 | no |
| 3 | 27 | 6 of 25 | 0 of 27 | 1.1165 | no |
| 4 | 81 | 0 of 79 | 0 of 81 | **1.0301** | no |
| 5 | 243 | 0 of 241 | 0 of 243 | 0.9576 | **yes** |
| 6 | 729 | 0 of 727 | 0 of 729 | 0.9090 | yes |
| 7 | 2 187 | 0 of 2 185 | 0 of 2 187 | 0.8789 | yes |
| 8 | 6 561 | 0 of 6 559 | 0 of 6 561 | 0.8609 | yes |

At 4 qutrits every one-line torus state wins, and so does the best two-line state. From 5 qutrits on, only the one-line states win.

**Mana.** The logarithm is concave, so E log S ≤ log E S. Every state that beats the Haar mean of S therefore also has more mana than a Haar-random state has on average. That holds for every winner on all three pages.

## The coin, with its edge placed

On one qudit the shares sort into tiers, each with an exact limit.

| | the states | share as q grows |
|---|---|---|
| the two faces | every one-line torus eigenstate: the oscillator states (stretch) and the Hecke states (turn) | 8/(3π) = 0.8488 |
| random | Haar-random states | √(2/π) = 0.7979 |
| the edge, crossing | the best state of the split torus's two-line eigenspace: a cat of two crossing stabilizer states | g₀: 2/3 on qutrits, toward 2/π = 0.6366 |
| the edge, parallel | the shear's cats: cats of two parallel stabilizer states | 0 (S stays at 1 + g₀) |

Small sizes favour the edge: up to 67 the best two-line state beats random, while some one-line states lose. From 83 on it is the other way round, for every state.

## The proof

**Conventions.** As on the other pages, ψ(z) = e^(2πi Tr(z)/p). The shifts are X^x|y⟩ = |y + x⟩ and Z^ξ|y⟩ = ψ(ξy)|y⟩, and the Weyl operators D(x, ξ) are X^x Z^ξ up to phases. For a parity eigenstate, S = q^(−1) Σ_u |⟨φ|D(u)|φ⟩| (Hecke page, conventions). The moduli do not depend on the phases. The Haar mean is E S = 2Γ(q/2 + 1)/(√π Γ(q/2 + 1/2)) (stretch page).

### Theorem E0 (the eigenspace)

Let T = {h_a = diag(a, a^(−1)) : a ∈ F_q^*}. Then the torus's eigenspaces are q − 2 lines, the stretch page's oscillator states, and one plane, E = span{|0⟩, |P0⟩}.

*Proof.* The permutation M_a|y⟩ = |ay⟩ satisfies M_a X^x M_a^(−1) = X^(ax) and M_a Z^ξ M_a^(−1) = Z^(ξ/a). So it implements h_a, and by Schur's lemma the Weil operator of h_a is a scalar multiple of M_a. That leaves the eigenspaces unchanged. M_a fixes |0⟩ and permutes the nonzero points. So its eigenvectors are |0⟩ and the q − 1 sums ψ_χ = (q − 1)^(−1/2) Σ_{y ≠ 0} χ(y)|y⟩, with M_a ψ_χ = χ̄(a) ψ_χ. The q − 2 nontrivial χ give distinct characters of T, one line each: these are the stretch page's oscillator states. The trivial χ and |0⟩ share the trivial character, so E = span{|0⟩, ψ_1} = span{|0⟩, |P0⟩}.

|0⟩ is fixed by every Z^ξ, which are the points (0, ξ). |P0⟩ is fixed by every X^x, the points (x, 0). These are the two lines that h_a fixes. Every split torus is conjugate to T in SL(2, F_q), and conjugation is a Clifford unitary, which leaves S unchanged. The Fourier transform F|y⟩ = q^(−1/2) Σ_x ψ(xy)|x⟩ swaps |0⟩ and |P0⟩, and F M_a F^(−1) = M_(1/a), so F implements an element that swaps the two axes. □

In the Weil representation the scalar is the quadratic character of a. So E is the eigenspace of the quadratic character σ_T, the one character that occurs twice on a split torus and never on a non-split one (Gurevich, Hadani and Sochen). The stretch page's Legendre state is then the torus-fixed one. The theorem says what the doubling is: the two axes' stabilizer states.

### Theorem E1 (the formula)

Let φ = α|0⟩ + β|P0⟩ with αβ ≠ 0, A = |α|, B = |β| and θ = arg(ᾱβ). Since ⟨0|P0⟩ = q^(−1/2), the state is normalized when A² + B² + 2AB cos θ/√q = 1. Then

  q S = 1 + (q − 1)(|1 − A²| + |1 − B²|) + (q − 1)(2AB/√q) I_q(θ),
  I_q(θ) = Σ_{z ∈ F_q^*} |cos(θ − π t(z)/p)| = (q/p) J_p(θ) − |cos θ|,  J_p(θ) = Σ_{t=0}^{p−1} |cos(θ − πt/p)|,

where t(z) ∈ {0, …, p − 1} represents Tr(z). The states |0⟩ and |P0⟩ themselves have S = 1.

*Proof.* The matrix elements are ⟨0|X^x Z^ξ|0⟩ = δ_{x,0}, ⟨P0|X^x Z^ξ|P0⟩ = δ_{ξ,0}, ⟨0|X^x Z^ξ|P0⟩ = q^(−1/2) ψ(−xξ) and ⟨P0|X^x Z^ξ|0⟩ = q^(−1/2). So

  c(x, ξ) = ⟨φ|X^x Z^ξ|φ⟩ = A² δ_{x,0} + B² δ_{ξ,0} + q^(−1/2)(ᾱβ ψ(−xξ) + αβ̄).

- At (0, 0), c = 1.
- On the axis x = 0, ξ ≠ 0, c = A² + 2AB cos θ/√q, which is 1 − B² by the normalization. On ξ = 0, x ≠ 0, c = 1 − A². Each axis has q − 1 such points.
- Off the axes, |c| = q^(−1/2) AB |e^(2iθ) ψ(−xξ) + 1| = (2AB/√q)|cos(θ − π t(xξ)/p)|. As (x, ξ) runs over (F_q^*)², the product xξ takes each value of F_q^* exactly q − 1 times.

P fixes |0⟩ and |P0⟩, so φ is a parity eigenstate and S = q^(−1) Σ |c|, which is the formula. Each trace value is taken by q/p elements of F_q, and 0 by q/p − 1 elements of F_q^*. That gives I_q = (q/p) J_p − |cos θ|. □

So at a prime size, the Wigner function of every state of E is constant on each of the p + 2 orbits of the torus on phase space: the origin, the two punctured axes, and the p − 1 hyperbolas xξ = constant. Mittermeier's appendix uses the same fact.

### Lemma E2 (the fringe sum)

For odd p, J_p has period π/p. On each piece |θ − θ_k| ≤ π/(2p), with θ_k = kπ/p, it equals cos(θ − θ_k)/sin(π/(2p)). So J_p ≤ 1/sin(π/(2p)) = p g₀, with equality exactly at the multiples of π/p, and its least value is cot(π/(2p)).

*Proof.* Adding π/p to θ moves t by one, and |cos| has period π, so J_p has period π/p. A term vanishes where θ is π(p + 2t)/(2p) modulo π. Since p is odd these are the odd multiples of π/(2p), the ends of the pieces. Inside a piece no term changes sign, so J_p is a sinusoid there. It is even about θ_k, since reflecting θ − θ_k permutes the terms. So it is a multiple of cos(θ − θ_k). At θ_k the value is Σ_t |cos(πt/p)| = 1 + 2 Σ_{t=1}^{(p−1)/2} cos(πt/p) = 1/sin(π/(2p)), the Dirichlet kernel at π/p. □

The shear's cat value, 1 + (1/p) Σ_j |cos(2πj/p)|, is the same sum, because the angles 2πj/p and πt/p agree modulo π. So both kinds of cat carry g₀.

### Theorem E3 (the best state)

Put s = √q, c = cos θ and G(θ) = ((q/p) J_p(θ) − 2 max(0, −c))/(s + c).

- (a) For q ≥ 5, among the states of E with A ≤ 1 and B ≤ 1 at angle θ, the largest S is 1 + ((q − 1)/q) G(θ), reached at A = B.
- (b) For q ≥ 9, the largest G is (q g₀ − 2)/(s − 1), at θ = π (at 9 also at 2π/3 and 4π/3). So among those states the largest S is S_F = 1 + (s + 1)(g₀ − 2/q), reached by φ_F.
- (c) For q ≥ 7, every state of E with A > 1 or B > 1 has S < S₂ = 1 + 1/q + 1/s + 4(s + 1)g₀/s.
- (d) For q ≥ 25, S₂ < S_F. So S_F is the largest S on all of E, and φ_F reaches it.

*Proof of (a).* With A, B ≤ 1 the axis terms are 2 − A² − B² = 1 + mc/s, where m = 2AB. So q S = q + (q − 1)(m/s)(c + I_q(θ)), and c + I_q(θ) = (q/p) J_p(θ) − 2 max(0, −c). By the lemma this bracket is at least (q/p) cot(π/(2p)) − 2. That is positive for q ≥ 5: for p = 3 then q ≥ 9, and for p ≥ 5, cot(π/10) > 3. So at fixed θ, S grows with m. From m = 2AB ≤ A² + B² = 1 − mc/s we get m ≤ s/(s + c), with equality only at A = B. There A² = s/(2(s + c)) ≤ 1, because s ≥ 2. □

*Proof of (b).* By the lemma, (q/p) J_p(θ) ≤ q g₀, with equality only at multiples of π/p. So G(θ) ≤ H(c), where H(c) = q g₀/(s + c) for c ≥ 0 and H(c) = (q g₀ − 2κ)/(s − κ) for c = −κ < 0.

- On c ≥ 0, H ≤ q g₀/s.
- On c < 0, dH/dκ = (q g₀ − 2s)/(s − κ)², which is ≥ 0 because s g₀ ≥ 2. At 9, s = 3 and g₀ = 2/3. From 11 on, s ≥ √11 and g₀ > 2/π. So H ≤ (q g₀ − 2)/(s − 1).
- The same inequality gives q g₀/s ≤ (q g₀ − 2)/(s − 1).

Equality needs a multiple of π/p with c = −1, which is θ = π. At 9, where s g₀ = 2, any multiple of π/3 with c < 0 also works. Then S = 1 + ((q − 1)/q)(q g₀ − 2)/(s − 1) = 1 + (s + 1)(g₀ − 2/q). At θ = π and A = B, ᾱβ is negative, so φ ∝ |0⟩ − |P0⟩. □

*Proof of (c).* Take A > 1; B > 1 is the same with the roles swapped.

- Then A² + B² = 1 − mc/s > 1, so c < 0.
- From m ≤ A² + B² = 1 + m|c|/s we get A² + B² ≤ s/(s − 1).
- B² = 1 + m|c|/s − A² < m/s. So B < 2A/s and m < 4A²/s ≤ 4/(s − 1), and B² < 1 for q ≥ 7.
- The axis terms are (A² − 1) + (1 − B²) = A² − B² ≤ s/(s − 1), and I_q ≤ q g₀.

So q S < 1 + (q − 1)s/(s − 1) + (q − 1)(4/(s(s − 1))) q g₀ = 1 + q + s + 4(s + 1)s g₀. □

*Proof of (d).* S_F − S₂ = (s + 1)g₀(1 − 4/s) − 3/s − 3/q. For s > 4 this is at least the same expression with 2/π in place of g₀, which is (2/π)(s − 3 − 4/s) − 3/s − 3/s². That increases with s, and at s = 5 it is 12/(5π) − 3/5 − 3/25 = 0.044 > 0. □

### Theorem E4 (the limit)

From 25 on, every state of E has S ≤ S_F, so its share is at most (s + 1)(g₀ − 2/q)/(s − 1), which tends to g₀. The best state reaches it. Since g₀ ≤ 2/3 < √(2/π), E falls short of the Haar mean by a fixed factor: S_F/E S tends to g₀/√(2/π), which is 0.836 on qutrits and near 0.798 for large p. Here g₀ = (2/π)·x/sin x with x = π/(2p), and x/sin x increases, so g₀ is largest at p = 3. □

### Theorem E5 (every size)

*Above 161, every state of E loses.* By Theorem E3, S ≤ S_F < 1 + (2/3)(√q + 1). This is below √(2q/π) once √q(√(2/π) − 2/3) > 5/3, that is for q > 161.3. And √(2q/π) is below the Haar mean: Wendel's inequality, Γ(x + 1/2)/Γ(x) ≥ x/√(x + 1/2) at x = (q + 1)/2, gives E S ≥ (q + 1)√(2/(π(q + 2))) > √(2q/π).

*From 71 to 161, other than 81, every state of E loses.* φ_F is the best state there by (d), and S_F < E S at each size. The ratio is 0.99837 at 71, 0.99625 at 73, 0.99028 at 79 and at most 0.98659 from 83 on. The survey evaluates S_F and E S to 30 digits near the boundary.

*Up to 67, and at 81, a state of E wins.* From 9 on, φ_F wins: S_F/E S is 1.00283 at 67, 1.01011 at 61, at most 1.12875 (at 9), and 1.03007 at 81. At 3, 5 and 7, the best state has S = 5/3, 2.10979 and 2.43618, against Haar means of 1.5, 1.875 and 2.1875. □

### Corollary (the coin, classified)

A maximal torus of SL(2, F_q) is split or non-split. A split torus has q − 2 one-line eigenspaces (the oscillator states) and the plane E. A non-split torus has q one-line eigenspaces (the Hecke states).

- On the stretch face the last losing one-line state is at 73; there are none at 71. On the turn face the last loss is at 53.
- By Theorem E5, no state of E wins at 71, 73, 79 or anywhere from 83 on.

So at 71, at 79 and at every odd prime-power size from 83 on, a torus eigenstate beats the Haar mean exactly when its eigenspace is one line. `edge_survey.py` combines the three surveys: the statement fails at 24 sizes (every odd prime power up to 67, then 73 and 81) and holds at every other size up to 10 999. Above that, the stretch and turn certificates and Theorem E5 keep it true. □

## Checks (all pass)

- **A. The eigenspace.** At 10 sizes up to 81, M_g implements diag(g, 1/g). The stretch page's q − 2 states are its eigenvectors with distinct eigenvalues other than 1, and its eigenvalue-1 space is span{|0⟩, |P0⟩}. The Fourier transform swaps |0⟩ and |P0⟩ and inverts M_g, and |0⟩ and |P0⟩ have S = 1. Worst error 2.3·10^(−15).
- **B. Theorem E1 against the Wigner function.** 660 states at 12 sizes up to 125, 239 of them with an amplitude above 1, plus φ_F. Worst difference 2.7·10^(−14).
- **C. Lemma E2** at every odd prime up to 199, on 200p angles per turn. Worst relative error 7.3·10^(−16).
- **D. Theorem E3 (a) and (b).** (a) At every odd prime power from 5 to 400, 12 angles each and 4 001 values of u, no state with A, B ≤ 1 exceeds 1 + ((q − 1)/q)G(θ), and A = B reaches it (worst 8.9·10^(−15)). (b) At every odd prime power from 9 to 2 000, the largest G is (q g₀ − 2)/(√q − 1), always at θ = π above 9 (worst 1.1·10^(−14)). The formula at φ_F equals S_F (1.8·10^(−14)).
- **E. Theorem E3 (c) and (d).** Sampled states with an amplitude above 1, at every odd prime power from 7 to 400, reach at most 0.942 of S₂. S₂ < S_F at every odd prime power from 25 to 10⁶. S₂ < √(2q/π) at every odd prime power from 71 to 10⁶.
- **F. Exact values and Mittermeier's numbers.**
  - S_F(9) = 25/9 and S_F(81) = 601/81.
  - At 5 the largest S over E is 2.10978691121874198657459614715, which agrees with Mittermeier's (4 + √(25 + 8√5))/5 to all 30 digits.
  - At 7, 11 and 13 the largest S over E is 2.436177, 2.972570 and 3.230585. That is just under Mittermeier's interval bounds 17.054/7, 32.699/11 and 41.998/13, by 1.1·10^(−4), 6.7·10^(−5) and 3.0·10^(−5).
- **G. The maximum from Wigner functions alone.** A search over E at 3 to 13 that computes every state's Wigner function, with no formula, finds the formula's maxima to 10 digits.
- **The survey.** 1 375 sizes up to 10 999.
  - From 9 on, the case-(a) maximum equals S_F to 4.3·10^(−14).
  - Below 71, a search over all of E agrees with the larger case to 1.8·10^(−15), and case (a) beats case (c) by at least 0.12.
  - Above 161, S < 1 + (2/3)(√q + 1) < √(2q/π) < E S holds at every size.

## Dead ends and limits

- **φ_F is not the best state below 9.** The first look guessed that it is best at every size. At 3, 5 and 7 the best angle is 3π/2, 0.540π and 0.549π (or their mirror images), and at 9 three angles tie.
- **Not every state of an eigenspace can win.** E always contains |0⟩ and |P0⟩, with S = 1. So the strongest statement possible is about one-line eigenspaces versus the plane, as in the corollary.
- **Theorem E3(a) needs q ≥ 5.** At 3 the state with A = B has amplitudes above 1 near θ = π, so the reduction does not apply. q = 3 is settled by a direct search over E instead (check G and the survey).
- **The bound S₂ is too weak below 25.** At 11 to 23 it does not prove that φ_F is the best state. There the survey is the evidence, with case (a) ahead by at least 0.12.
- **The first scan was too slow.** The first look's scratch scan sampled 2 001 × 2p points per size. It was stopped, checked gone by process number, and rewritten to scan only the p + 1 lattice angles in [0, π], since S is even in θ. The slow version produced no results.
- **A draft line of the survey named a factoring call.** It sat behind `if False` and never ran. It was removed, and the survey was re-run with the same output; each field is taken as an explicit p and k.

## Is it new?

It is a small extension of known work: one more sentence for the torus row of CONTRIBUTIONS.md (At the research frontier), not a new entry.

- **Mittermeier** (Zenodo 10.5281/zenodo.25422439) has this eigenspace, spanned by |0⟩ and the uniform state on the nonzero points, at the primes 5, 7, 11 and 13.
  - Proposition 5.9 bounds the mana of every eigenvector of every maximal torus at 7, 11 and 13, "including every vector of the two-dimensional eigenspace of a split torus".
  - Appendix A notes that every vector of E has a Wigner function constant on the p + 2 orbits of the torus. It bounds the largest Σ|W| on E by 17.054/p, 32.699/p and 41.998/p, by interval arithmetic over 2^(p+2) orbit sign patterns.
  - At 5, Appendix A's floating-point audit notes that the threshold μ_r of Corollary 6.5 is also the largest value over E. μ_r/5 = (4 + √(25 + 8√5))/5.
  - The formula here reproduces all four values (Check F). Read from the paper's text on 2026-12-29.
- **Gurevich, Hadani and Sochen** give the multiplicities: the quadratic character occurs twice on a split torus and not at all on a non-split one.

What this adds:
- (a) the exact Σ|W| of every state of the plane, at every odd prime power;
- (b) the best state, φ_F, with its value S_F;
- (c) its limit g₀, the same constant as the shear's cats;
- (d) the comparison with Haar-random states at every size: wins at exactly 23 sizes;
- (e) with the two face pages, the classification: at 71, 79 and from 83 on, a torus eigenstate beats the Haar mean exactly when its eigenspace is one line.

None of these turned up in the literature checked.

## Literature checked (2026-12-29)

- Mittermeier: Proposition 5.9, Table 1, Appendix A, Corollary 6.5 and Theorem 6.4, read from the extracted text.
- The stretch and Hecke pages' lists, unchanged.
- Gurevich, Hadani and Sochen, "The finite harmonic oscillator and its applications to sequences, communication and radar", arXiv:0808.1495, and "The discrete Fourier transform: A canonical basis of eigenfunctions", arXiv:0808.3214; Gurevich and Hadani, arXiv:0808.3281. They give the multiplicities and the Fourier transform's canonical eigenbasis, not the magic of these states.
- Web searches for an exact Wigner negativity or mana of a superposition of two stabilizer states, and of the Fourier transform's eigenstates, on qudits. They found general background only (Veitch and coauthors on negativity as a resource; Wilson and White, arXiv:2011.13937, on the Haar mean).

## Run it

From this folder, with numpy, scipy, sympy and mpmath:

- `python -I -B -X utf8 edge_proof.py` (about 10 seconds)
- `python -I -B -X utf8 edge_survey.py 10999` (about 20 seconds; the classification reads `../threshold/survey_10999_out.txt` and `../hecke/hecke_formula_survey_out.txt`)

Both run at below-normal priority.
