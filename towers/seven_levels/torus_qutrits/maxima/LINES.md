# The 27 lines and where the zeros fall (2027-01-01)

Exploration on Brayden's request ("yes, keep going", 2027-01-01). This is not a sealed round.

Theorem H of the CCZ page ([`CCZ.md`](CCZ.md)) rules out Wigner zeros for a smooth cubic-phase state on three qudits whenever its curve is ordinary. At p ≡ 1 mod 3 the supersingular states were left open: they have zeros at 7 and 13, some have zeros at 19, and none were found at 31 and 37. This page writes each Wigner value as a sum over p cubic surfaces, and asks whether their 27 lines explain where the zeros fall. They explain a good part of it:
- which lines through the origin can hold zeros (never a whole line);
- why the origin never holds one;
- what a zero on a line through three rational points of the curve forces.

They do not explain why the zeros stop after 19. The expectations were written first, in the addendum "the 27 lines on the fibre surfaces" of [`EXPECTATION.md`](EXPECTATION.md).

## What stands

Notation as on the CCZ page: three qudits of odd prime size p, ω = e^(2πi/p), and Φ(b) = Σ_z ω^(2f₃(z) + b·z) for a cubic form f₃ on F_p³. The Wigner function has a zero exactly where some Φ(b) is 0. Φ(b) is 0 exactly when every value c of 2f₃(z) + b·z is taken equally often.

Here f₃ is a smooth ternary cubic form, E is its curve f₃ = 0 in the plane, and a_p = p + 1 − #E(F_p). Unless a line says otherwise, p ≡ 1 mod 3. χ is a cubic character of F_p, with χ(0) = 0; ζ = e^(2πi/3); ν is a non-square; λ is the quadratic character.
- **Lines of the plane.** For b ≠ 0, L_b is the line b·z = 0 of the plane. It meets E in three points over F̄_p, and r_b counts the distinct rational ones. L_b is a *three-point*, *one-point* or *no-point* line when the three points are distinct and 3, 1 or 0 of them are rational. Otherwise it is a *tangent* (r_b = 2) or a *flex tangent* (r_b = 1).
- **Two plane sums.** t_χ = p⁻¹ Σ_P χ(f₃(P)), over the points P of the plane, and τ_b = Σ_P χ(f₃(P)), over the rational points of L_b.
- **The fibre surfaces.** N_b(c) counts the z ∈ F_p³ with 2f₃(z) + b·z = c. The closure of that fibre is the cubic surface

  X_(b,c): 2f₃(z) + (b·z)w² − cw³ = 0 in P³,

  whose plane w = 0 cuts out E. Put T(b,c) = (N_b(c) − p² − a_p)/p.

1. **The dictionary** [FORCED, with computed checks]. T(b,c) is always an integer. When X_(b,c) is smooth, it is the trace of Frobenius on the E₆ lattice of the surface's 27 lines. Also Φ(b)/p = Σ_c T(b,c) ω^c, and Σ_c T(b,c) = −a_p. So for p ≥ 5:
   - b is a zero exactly when E is supersingular (a_p = 0) and all p fibres X_(b,c) have T = 0;
   - the zeros come in half-lines {s·b : s a nonzero square}.

   [Checked at 7 and 13 on 30 states, at every b and c. The rational lines of every fibre, counted by a formula and by brute force, agree. The pair (T, rational lines) of every smooth fibre is one of the 19 pairs that occur in W(E₆).]
2. **Theorem O (the origin and the flexes)** [FORCED].
   - Φ(0) = −p·a_p + 2p·Re(χ(2) g(χ̄) t_χ), where g(χ̄) = Σ_c χ̄(c) ω^c is a Gauss sum.
   - |t_χ|² is the number of rational flexes of E: 0, 1, 3 or 9.
   - At p ≡ 1 mod 3 a supersingular E has exactly one rational flex, so |t_χ| = 1 and Φ(0) ≠ 0. For the Weierstrass form m(y²z − x³ − Axz² − Bz³) of such a curve, t_χ = χ(m).
   - With Theorem H: **at p ≡ 1 mod 3, no smooth cubic-phase state on three qudits has a Wigner zero at b = 0.** At p ≡ 2 mod 3 every supersingular one does (CCZ.md, item 4).

   [Checked on 1200 random smooth ternary cubics at 7, 13, 19 and 31, and on every smooth Weierstrass curve at 7, 13, 19, 31, 37 and 43, where the count is #E(F_p)[3].]
3. **Theorem L (no full lines)** [FORCED]. Let p ≡ 1 mod 3 and let f₃ be any smooth ternary cubic form. Then for every b ≠ 0, some Φ(μb) with μ ≠ 0 is not 0. So no line through the origin of F_p³, less the origin, lies in the zero set. Since the zeros come in half-lines, the two halves {s·b} and {s·νb} of a line are never both zero.
   - [computed] No state tested at 7, 13, 19 or 31 to 97 has a full line.
   - At p ≡ 2 mod 3 the argument fails, and full lines of zeros occur [computed, after the run]. They lie on every j = 0 curve at 5, 11, 17 and 23, and each is on a line L_b that meets E in one rational point.
4. **Where the zeros fall** [computed, with an exact test]. Each curve is y² = x³ + Ax + B, one per class under (A, B) ↦ (u⁴A, u⁶B). Each of its three cube classes gives the same row. An entry "2 of 14" means 2 of the 14 half-lines of that type are zeros.

   | p | A, B | j | zeros | three-point | one-point | no-point | tangent | flex tangent |
   |---|---|---|---|---|---|---|---|---|
   | 7 | 1, 0 | 1728 | 48 | 0 of 14 | 8 of 56 | 4 of 28 | 4 of 14 | 0 of 2 |
   | 7 | 3, 0 | 1728 | 54 | 0 of 14 | 10 of 56 | 6 of 28 | 2 of 14 | 0 of 2 |
   | 13 | 1, 4 | 5 | 30 | 0 of 52 | 3 of 182 | 0 of 104 | 2 of 26 | 0 of 2 |
   | 13 | 4, 6 | 5 | 36 | 0 of 52 | 6 of 182 | 0 of 104 | 0 of 26 | 0 of 2 |
   | 19 | 2, 16 | 7 | 18 | 2 of 114 | 0 of 380 | 0 of 228 | 0 of 38 | 0 of 2 |

   The other supersingular curves at 19 have no zeros. Those are A = 1 and A = 2 with B = 0 (j = 1728), and A = 2, B = 3 (j = 7), the quadratic twist of the last row's curve.
   - **A zero on a three-point line** [FORCED]. If b is a zero and L_b is a three-point line, then X_(νb,0) has Frobenius trace 4. So its Frobenius is a reflection of W(E₆), and the surface has exactly 15 rational lines. This is what happens at 19 [computed].
   - **The other two types** [FORCED]. On a no-point line, a zero b has T(νb,0) = −2, so νb is not a zero. On a one-point line, T(b,0) and T(νb,0) vanish together.
   - **The zeros stop.** No supersingular state at 31, 37, 43, 61, 67, 73, 79 or 97 has a zero [computed]. That is 120 states, and every value with |Φ(b)| < 0.05p was tested exactly. Why they stop is open, but the nearest misses move steadily away from zero as p grows (Dead ends, below).
5. **Which Frobenius classes** [computed, exploratory]. Pool the smooth fibres of the supersingular states. The distribution of T is closer, in total variation, to W(E₆) weighted by det(p − a_p w + w²) than to the uniform W(E₆): 0.0640 against 0.0700 at 7, and 0.0373 against 0.0412 at 13. The ordinary states show the same more strongly: 0.0522 against 0.1171 at 7, and 0.0471 against 0.0776 at 13. Neither model fits closely.

## The proofs

### Lemma 1: the dictionary

- **Integrality.** Step 1 of Theorem H gives N_b(c) ≡ H(f₃) mod p, and Step 3 gives H(f₃) ≡ a_p. So p divides N_b(c) − p² − a_p.
- **Smooth fibres** [NAMED: Weil's point count of a smooth cubic surface, in Manin's form]. For a smooth cubic surface X, #X(F_p) = p² + p·tr(F | Pic X̄) + 1. Frobenius fixes the canonical class, so tr(F | Pic) = 1 + tr(F | E₆). The plane w = 0 adds #E(F_p) = p + 1 − a_p points, so #X_(b,c)(F_p) = N_b(c) + p + 1 − a_p. Comparing the two gives T(b,c) = tr(F | E₆). Frobenius permutes the 27 lines as an element of W(E₆), and the lines it fixes are the rational ones.
- **The sums.** The ω^c add to 0, so Φ(b) = Σ_c (N_b(c) − p² − a_p) ω^c = p Σ_c T(b,c) ω^c. And Σ_c N_b(c) = p³ gives Σ_c T(b,c) = −a_p.
- **Zeros.** Φ(b) = 0 exactly when T(b,·) is constant, and then the constant is −a_p/p. T is an integer and |a_p| ≤ 2√p < p for p ≥ 5, so a_p = 0 and T(b,·) = 0.
- **Half-lines.** Putting z = κz′ gives N_(κ²b)(κ³c) = N_b(c). So Φ(κ²b) is Φ(b) with ω replaced by ω^(κ³), and one is 0 exactly when the other is. □

### Lemma 2: the singular fibres

- On the plane w = 0 the partial derivatives of X_(b,c) reduce to 2∇f₃(z). E is smooth, so no fibre is singular there.
- So X_(b,c) is singular exactly when c is a critical value of φ_b(z) = 2f₃(z) + b·z. A critical point solves 2∇f₃(z) = −b. There are 8 solutions over F̄_p, counted with multiplicity, in pairs ±z. By Euler's identity, b·z = −6f₃(z) at a solution, so the critical value is φ_b(z) = −4f₃(z).
- So c = 0 is a critical value exactly when f₃(z) = 0 at a solution. Then [z] ∈ E and b is proportional to ∇f₃(z), so L_b is the tangent to E at [z]. Conversely, a tangent at [z₀] has b = κ∇f₃(z₀), and z = s·z₀ with s² = −κ/2 is a solution.
- So when L_b is not tangent, X_(b,0) and X_(νb,0) are smooth. □

### Proposition 3: the Eckardt fibre

For b ≠ 0, T(b,0) + T(νb,0) = 2(r_b − 1).

**Proof.** Count on the lines through the origin. Write z = t·v, with v a fixed nonzero vector on a line and t ∈ F_p. Then 2f₃(z) + b·z = t(2t²f₃(v) + b·v). Besides z = 0, the solutions on that line are:
- all p − 1 nonzero t, if b·v = 0 and f₃(v) = 0, that is, when [v] ∈ L_b ∩ E;
- none, if exactly one of b·v and f₃(v) is 0;
- the t ≠ 0 with t² = −b·v/(2f₃(v)), if neither is 0. There are 1 + λ(−2(b·v)f₃(v)) of them.

Replacing b by νb flips the sign of each λ term and changes nothing else. There are p² − p − 1 + a_p + r_b points off L_b ∪ E. So, adding the two counts:

  N_b(0) + N_(νb)(0) = 2 + 2(p − 1)r_b + 2(p² − p − 1 + a_p + r_b) = 2p² + 2p(r_b − 1) + 2a_p.

Subtracting 2(p² + a_p) and dividing by p gives the claim. □

[READING] The point (0:0:0:1) lies on X_(b,0). Its tangent plane there is b·z = 0, which cuts the surface in the cone over L_b ∩ E: three lines through one point, an Eckardt point.
- The map ι: w ↦ −w preserves X_(b,0). X_(νb,0) is its twist by ι, so its Frobenius is F·ι.
- ι fixes the trio of lines, and it has trace −2 on E₆ (Part A). So it is +1 on the rank-2 part spanned by the trio and −1 on the D₄ lattice orthogonal to it. Frobenius commutes with ι.
- So tr F + tr Fι is twice the trace of F on the trio part, which is r_b − 1.

The count above is the proof. The reading also says which traces T(b,0) can take when L_b is not tangent. Frobenius then fixes the trio, and acts on its three lines as on the three points of L_b ∩ E:
- each line fixed, on a three-point line;
- a swap, on a one-point line;
- a 3-cycle, on a no-point line.

Part A lists the traces of each kind.

### Proposition 4: the line sum

For b ≠ 0 and every c, Σ_(μ≠0) T(μb, c) = M_b(c) − p − a_p − T(0,c). Here M_b(c) counts the z with b·z = 0 and 2f₃(z) = c.

**Proof.** Σ_(μ∈F_p) N_(μb)(c) counts pairs (z, μ) with 2f₃(z) + μ b·z = c.
- A z with b·z ≠ 0 pairs with exactly one μ.
- A z with b·z = 0 pairs with all p values when 2f₃(z) = c, and with none otherwise.

So the sum is pM_b(c) + p³ − p². Take away N_0(c) = p² + a_p + pT(0,c) and the (p − 1)(p² + a_p) of the definition of T, then divide by p. □

### Lemma 5: the two plane sums

(i) T(0,0) = −a_p, and for c ≠ 0, T(0,c) = 2 Re(χ̄(c)χ(2) t_χ).

(ii) For b ≠ 0 and c ≠ 0, M_b(c) = p + 1 − r_b + 2 Re(χ̄(c)χ(2) τ_b).

(iii) On a flex tangent, |τ_b| = p. On a one-point line, |τ_b|² = p. On a tangent, τ_b = 0.

**Proof.**
- **(i)** The z ≠ 0 are t·v, with [v] a point of the plane and t ≠ 0. Then 2f₃(z) = c reads t³ = u, with u = c/(2f₃(v)). It has 1 + χ(u) + χ̄(u) solutions when f₃(v) ≠ 0, and none otherwise. Summing over the p² + p + 1 − #E points off E:

  N_0(c) = p² + a_p + 2p·Re(χ̄(c)χ(2) t_χ).

  At c = 0, N_0(0) = 1 + (p − 1)#E = p² − (p − 1)a_p, so T(0,0) = −a_p.
- **(ii)** The same count inside the plane b·z = 0, whose lines through the origin are the points of L_b.
- **(iii)** Use coordinates (s, t) on the plane b·z = 0.
  - On a flex tangent, f₃ = κ·l³ there, for a linear form l. So τ_b = χ(κ)·p, from the p points where l ≠ 0.
  - On a tangent, f₃ = κ·s²t. So τ_b = χ(κ) Σ_s χ(s)² = 0.
  - On a one-point line, choose the coordinates so that the rational point of E is at t = 0. Then f₃ = t·q(s, t), with q an irreducible quadratic form. Completing the square, q(s, 1) = α(u² − δ) with δ a non-square, so τ_b = χ(α) Σ_u χ(u² − δ).
  - Counting each y by its 1 + λ(y) square roots gives Σ_u χ(u² − δ) = Σ_y λ(y)χ(y − δ) = λ(δ)χ(δ) J(λ, χ). Here J(λ, χ) = Σ_v λ(v)χ(1 − v) is a Jacobi sum, and |J|² = p [NAMED]. □

### Theorem O

**Φ(0).** By Lemma 5(i), Φ(0)/p = Σ_c T(0,c) ω^c = −a_p + χ(2)t_χ g(χ̄) + conj(χ(2)t_χ) g(χ). Since χ(−1) = 1, the conjugate of g(χ̄) is g(χ). So Φ(0)/p = −a_p + 2 Re(χ(2) g(χ̄) t_χ).

**The surfaces S_κ.** For κ ≠ 0, let S_κ be the cubic surface w³ = κf₃(x, y, z). It is smooth, because E is.
- Counting the cube roots of κf₃(P) over the points P of the plane gives #S_κ(F_p) = p² + p + 1 + 2p·Re(χ(κ) t_χ). So the trace of its Frobenius on E₆ is v(κ) = 2 Re(χ(κ) t_χ).
- As κ runs over the three cube classes, χ(κ) runs over 1, ζ and ζ². So the three values of v add to 0, and their squares add to 6|t_χ|².
- **A congruence.** The map w ↦ ζw is defined over F_p. It fixes only the points with w = 0, and those form a copy of E. So #S_κ(F_p) ≡ #E(F_p) mod 3. Since p ≡ 1 mod 3, this says v(κ) ≡ #E(F_p) mod 3.
- **The lines** [NAMED: classical]. Let P be a flex of E, with flex tangent ℓ. On ℓ, f₃ = c_P·l³ for a linear form l that vanishes at P. The plane over ℓ through (0:0:0:1) meets S_κ in three lines, w = η·l with η³ = κc_P. The nine flexes give all 27 lines.
  - Such a line is rational exactly when P is rational and κc_P is a cube. The line meets w = 0 at P, and η = w/l at its rational points.
  - So S_κ has 3k rational lines, where k counts the rational flexes with κc_P a cube.
  - Part B checks this on every fibre over b = 0 at 7 and 13.
- **The rational flexes.** Fix a rational point O of E; Hasse's bound gives one. A point P is a flex exactly when 3P is a line section. In the group E(F_p) with origin O, that reads 3P = Q for one rational point Q. So the rational flexes, if any, form a coset of E(F_p)[3]. There are 0, 1, 3 or 9 of them, and exactly one when 3 does not divide #E(F_p).
- **They lie in one cube class.** Suppose E has a rational flex. A linear change of variables over F_p then puts f₃ in the Weierstrass form m(y²z − x³ − Axz² − Bz³) [NAMED], and it changes no c_P's cube class. The rational flexes are now (0:1:0) and the rational points of order 3.
  - At (0:1:0) the tangent is z = 0, where f₃ = −m x³.
  - At a rational point (x₀, y₀) of order 3, the tangent y = λ(x − x₀) + y₀ meets E only there. So on it y² − x³ − Ax − B = −(x − x₀)³, and f₃ = −m(x − x₀)³.

  So every c_P is −m times a cube. With n rational flexes, one cube class of κ gives S_κ exactly 3n rational lines, and the other two give none.

**The traces** (Part A). In W(E₆), an element
- with no fixed line has trace −3, −2, −1, 0 or 1;
- with exactly 3 fixed lines has trace −2, 0, 1 or 2;
- with exactly 9 fixed lines has trace 3;
- with all 27 lines fixed is the identity, of trace 6.

**No rational flex.** Then 3 divides #E(F_p), so each v(κ) ≡ 0 mod 3. No S_κ has a rational line, so each v(κ) is −3 or 0. Three such values that add to 0 are all 0. So |t_χ|² = 0.

**One rational flex.** Then 3 does not divide #E(F_p). One cube class gives 3 rational lines, and the other two give none.
- If #E(F_p) ≡ 2 mod 3, the 3-line class has v = 2, and the others have v = −1.
- If #E(F_p) ≡ 1 mod 3, every v is −2 or 1. Adding to 0 forces one −2 and two 1s.

Either way the squares add to 6, so |t_χ| = 1.

**Three or nine rational flexes.** Then 3 divides #E(F_p), so every v(κ) ≡ 0 mod 3.
- The two classes without rational lines have v = −3 or 0.
- The third class has 9 or 27 rational lines, so v = 3 or 6.
- The three values add to 0, so they are 3, 0 and −3, or 6, −3 and −3.

The squares add to 18 or 54, so |t_χ|² = 3 or 9. In every case, then, |t_χ|² is the number of rational flexes.

**Supersingular curves.** #E(F_p) = p + 1 ≡ 2 mod 3, so there is exactly one rational flex, and |t_χ| = 1. Take the Weierstrass form f₃ = m(y²z − x³ − Axz² − Bz³). Its flex (0:1:0) has tangent z = 0, where f₃ = −m x³. So the 3-line class is the one with χ(κ) = χ̄(m), and there Re(χ̄(m) t_χ) = 1. With |t_χ| = 1 this gives t_χ = χ(m).

**Φ(0) ≠ 0.** Let a_p = 0 and x = χ(2)t_χ. Then x is a nonzero element of Q(ζ), and Φ(0) = 2p·Re(x·g(χ̄)). Suppose this real part were 0.
- Then x·g(χ̄) = −x̄·g(χ). Since g(χ)g(χ̄) = p, this gives g(χ̄)² = −p·x̄/x, which lies in Q(ζ).
- But the automorphism ω ↦ ω^a of Q(ζ, ω), fixing ζ, multiplies g(χ̄) by χ(a), and so g(χ̄)² by χ(a)². For a non-cube a, χ(a)² ≠ 1, so g(χ̄)² is not in Q(ζ).

This contradiction shows Φ(0) ≠ 0. □

### Theorem L

Suppose b ≠ 0 and Φ(μb) = 0 for every μ ≠ 0. By Lemma 1, a_p = 0 and T(μb, c) = 0 for every μ ≠ 0 and every c.
1. Proposition 3 gives 0 = 2(r_b − 1). So r_b = 1, and L_b is a one-point line or a flex tangent.
2. Take c ≠ 0 in Proposition 4: M_b(c) = p + T(0,c). By Lemma 5(i) and (ii), with r_b = 1, this says Re(χ̄(c)χ(2)(τ_b − t_χ)) = 0. As χ̄(c) runs over 1, ζ and ζ², this forces τ_b = t_χ.
3. E is supersingular, so |t_χ| = 1 by Theorem O. But |τ_b| is p on a flex tangent and √p on a one-point line. Neither is 1. □

**A second proof, without Theorem O.**
- The fibres X_(0,c) with c ≠ 0 are smooth, so each T(0,c) ≥ −3, the smallest trace in W(E₆). Their three values are 2 Re(ζ^k x) with |x| = |t_χ|, and the smallest of the three is at most −|t_χ|. So |t_χ| ≤ 3.
- That rules out flex tangents at every p ≥ 7, and one-point lines from 13 on.
- At 7, |t_χ|² = 7 would make the three values add to 0, with squares adding to 42. The only integer solutions are {1, 4, −5} and {−1, −4, 5}. W(E₆) has no trace −5, −4 or 5.

### Corollary 6: three-point lines

Let b be a zero on a three-point line. Then T(b,0) = 0 and r_b = 3, so T(νb,0) = 4 by Proposition 3. L_b is not tangent, so X_(νb,0) is smooth (Lemma 2), and its Frobenius has trace 4 on E₆. In W(E₆) the elements of trace 4 are the 36 reflections, and each fixes exactly 15 lines (Part A).

On a no-point line, Proposition 3 gives T(νb,0) = −2 − T(b,0) = −2. On a one-point line, it gives T(νb,0) = −T(b,0). □

## Expectation, scored

The addendum of [`EXPECTATION.md`](EXPECTATION.md) was written before `lines.py` existed.

| # | expectation | confidence | result |
|---|---|---|---|
| 12 | the dictionary at 7 and 13: T integral, Σ_c T ω^c = Φ/p, zeros have T = 0 | 99% | **held** |
|    | singular fibres exactly at the rational critical values; c = 0 among them exactly for tangent L_b | 95% | **held** |
|    | every smooth fibre's (T, rational lines) one of W(E₆)'s 19 pairs | 95% | **held** |
| 13 | T(b,0) + T(νb,0) = 2(r_b − 1) at 7, 13 and 19 | 99% | **held** |
|    | off tangent lines, T(b,0) in the trace set of the trio action | 90% | **held** |
| 14 | the line sum at 7, 13 and 19 | 99% | **held** |
| 15 | the no-full-lines proof survives, and no state tested has a full line | 90% | **held**. The proof was also shortened by Theorem O. |
| 16 | no zero at 19 on a three-point line or a flex tangent | 60% | **failed**: the 18 zeros of y² = x³ + 2x + 16 lie on two three-point half-lines, in each cube class |
|    | a three-point zero forces T(νb,0) = 4 and 15 rational lines | 95% | **held**, at each of those zeros |
| 17 | no zeros at 43, 61, 67, 73, 79 and 97 | 80% | **held**, and none at 31 and 37 either |
|    | \|t_χ\| = 1 on every supersingular state tested, so b = 0 is never a zero | 75% | **held**, and now proved for every p ≡ 1 mod 3 (Theorem O) |
| 18 | exploratory: the pooled T distribution closer to the weighted W(E₆) than to the uniform one, at 7 and at 13 | 40% | **held**, but neither is close (item 5 above) |

Eleven of twelve held. The failure is the bet on where the zeros at 19 would sit.

## Checks

`lines.py` runs every check below but the last, and writes [`lines_out.txt`](lines_out.txt). It is one process at below-normal priority, and takes about 15 minutes.
- **Part A, W(E₆).** The group was generated from six simple reflections on Z⁷ with the form diag(1, −1⁶). It has order 51840 and 25 characteristic polynomials on E₆. There are 19 pairs (trace, fixed lines) and 45 tritangent trios. The Eckardt involution has trace −2 and fixes 3 lines.
  - The pairs used in the proof of Theorem O: no fixed line goes with traces −3 to 1, and 3 fixed lines with −2, 0, 1 and 2. The 240 elements with 9 fixed lines all have trace 3, and only the identity fixes all 27.
  - The elements fixing a trio number 192 (each line fixed), 576 (a swap) and 384 (a 3-cycle).
  - Trace 0 occurs for 12, 288 and 128 of them. tr F + tr Fι is always 4, 0 and −2.
  - The uniform trace distribution is −3: 0.0015, −2: 0.0668, −1: 0.2250, 0: 0.4016, +1: 0.2528, +2: 0.0469, +3: 0.0046, +4: 0.0007.
- **Part B, the dictionary**, at 7 and 13. Each prime has 15 states: two supersingular curves and three ordinary ones (y² = x³ + 1, y² = x³ + ν and one more), each in three cube classes. At every b and c:
  - T is an integer, and Φ/p = Σ T ω^c to 9 × 10⁻¹⁵. Every zero has T = 0.
  - The critical values come from the Jacobian algebra of φ_b. The characteristic polynomial mod p used there was checked on 20 random 8 × 8 matrices at each prime. Every rational critical point was found, the total multiplicity is at most 8, and c = 0 is critical exactly on tangent lines.
  - The rational lines, by formula and by brute force, agree. No smooth fibre has a pair (T, lines) outside W(E₆).
  - The singular fibres number exactly p³ in 24 of the 30 states. The other 6, two ordinary curves at 13, have 2161 and 2233.
  - Singular fibres need not follow the table: T = 5 occurs on them. So every trace bound above is used only on smooth fibres.
  - [after the run] The sum of T² over all p⁴ fibres is exactly (p − 1)p³ + p²a_p², by Parseval.
  - [after the run] The rational lines over b = 0 are exactly the three over each rational flex of the right cube class.
- **Parts C and D**, at 7, 13 and 19: all 24 supersingular states.
  - Proposition 3, the trio traces, Proposition 4 and the half-lines hold at every b.
  - No full line occurs.
  - |τ_b|² = p on three-point, one-point and no-point lines, |τ_b| = p on flex tangents, and τ_b = 0 on tangents.
  - t_χ is 1, ζ or ζ² as m is 1, 2 or 4. The formula for Φ(0) holds, and b = 0 is never a zero.
  - At 19, every three-point zero has T(νb,0) = 4 and 15 rational lines.
- **Part E**, at 31, 37, 43, 61, 67, 73, 79 and 97. These are the supersingular curves up to (u⁴A, u⁶B), each in three cube classes: 120 states.
  - There are no zeros. Every value with |Φ(b)| < 0.05p was tested exactly, and the floating-point test agreed every time.
  - The smallest |Φ(b)|/p is 2.3·10⁻⁵ at 31, 1.5·10⁻⁵ at 37, 1.7·10⁻⁵ at 43, 2.7·10⁻⁶ at 61, 1.4·10⁻⁵ at 67, 2.9·10⁻⁶ at 73, 7.9·10⁻⁶ at 79 and 1.2·10⁻⁵ at 97. These values come close to 0, but the exact test shows they are not 0.
  - |t_χ| = 1 on every state.
- **Part F** [after the run], at p ≡ 2 mod 3: the supersingular curves at 5, 11, 17 and 23.
  - Every j = 0 curve has full lines of zeros: 6 and 15 at 5, 12 and 33 at 11, 18 and 51 at 17, 24 and 69 at 23. Three of them are flex tangents; the rest are one-point lines.
  - The other supersingular curves have none: j = 1728 at 11 and 23, j = 8 at 17 and j = 19 at 23.
  - Proposition 3 holds, and b = 0 is always a zero.
- **Part G** [after the run], t_χ against the flexes.
  - Every smooth Weierstrass curve at 7, 13, 19, 31, 37 and 43: |t_χ|² = #E(F_p)[3], with no exception among the 4 608 curves. 2 Re t_χ ≡ #E(F_p) mod 3, and t_χ = 1 on all 264 supersingular curves.
  - 300 random smooth ternary cubics at each of 7, 13, 19 and 31, with seed 20270102: |t_χ|² equals the number of rational flexes, which was 0 for 334 of them, 1 for 743, 3 for 118 and 9 for 5. In all 866 with a rational flex, the values c_P lie in one cube class, as the proof of Theorem O says.
- **Near misses** ([`near_misses.py`](near_misses.py), writing [`near_misses_out.txt`](near_misses_out.txt); about 3 minutes). These are the 48 supersingular curves at 7, 13, 19 and 31 to 97, one per (u⁴A, u⁶B) orbit.
  - D(b) is a whole number at every b, and its mean is p − 1.
  - D(0) = 2(p − 1), as Lemma 5(i) gives.
  - The zero counts are those of Parts B to E. At each nearest miss, T was recounted directly.

## Dead ends and limits

- **Item 16's first bet failed.** At 19 the only zeros sit on three-point lines. By the trio counts that is the least likely home: trace 0 is 12 of 192 there, against 288 of 576 on one-point lines. So those counts do not predict where the zeros fall.
- **Why the zeros stop after 19 is open.** The lines give constraints, not a count. A zero needs all p fibres of one b to have trace 0 at once. But Propositions 3 and 4 tie the fibres together, so no independence estimate applies. Nothing here predicts the 48 zeros at 7 or their absence at 31.
  - **The near misses** [computed, [`near_misses.py`](near_misses.py)]. Brayden asked whether it is "something that primes below 19 have that primes above 19 don't" (2027-01-01).
  - Let D(b) = Σ_c T(b,c)². It is a whole number, and 0 exactly at a zero. Over b its mean is exactly p − 1 (Parseval). Its standard deviation stays between 1.75√p and 2.02√p at all eleven primes from 7 to 97.
  - So a zero lies 1.3 standard deviations below the mean at 7, 2.1 to 2.3 at 19, 2.7 to 2.8 at 31 and 4.8 to 5.0 at 97.
  - The nearest misses move away from 0 as p grows. The smallest nonzero D is 4 at 7, 13 and 19, and 4 again on one curve at 31, y² = x³ + 3x + 22. It is 8 to 12 at 37, 12 to 16 at 43, 16 to 24 at 61, 20 to 28 at 67, 24 to 28 at 73, 24 to 32 at 79 and 40 to 44 at 97.
  - The zeros fade rather than stop. Every curve has them at 7 and 13, one of four at 19, and none of six at 31.
  - Every residue of 7, 13 and 19 mod 4, 5, 8 and 9 recurs among the later primes, so no congruence of that kind singles them out.
  - So the stop reads as a size effect. The family is fixed (at most 8 singular fibres, 27 lines, the group W(E₆)) while p grows. A proof would need a bound on the spread of D that holds at every prime.
- **The lines do not say which curves have zeros.** At 19, y² = x³ + 2x + 3 and y² = x³ + 2x + 16 are quadratic twists of each other, with j = 7 and a_p = 0. The second has 18 zeros in each cube class and the first has none.
- **The weighted model is only a little better.** Item 18 held, but for the supersingular states the weighted model is still 0.037 to 0.064 away, against 0.041 to 0.070 for the uniform one. So neither model describes the fibres closely.
- **Only three qudits, and only p ≡ 1 mod 3**, for Theorems L and O. At p ≡ 2 mod 3, full lines exist (Part F), and b = 0 is always a zero of a supersingular state.

## Is it new?

- **In this repository.** Theorem H and the value Φ(0) = −p·a_p at p ≡ 2 mod 3 are on the CCZ page ([`CCZ.md`](CCZ.md)). Round 13's identity for the Wigner values is in README §14. Both are used here, not claimed.
- **Classical ingredients** [NAMED]:
  - Weil's point count of a smooth cubic surface through its 27 lines, and Manin's account of it;
  - W(E₆), its 25 classes and their traces (Frame; Swinnerton-Dyer, 1967);
  - Eckardt points and their involutions;
  - the lines of the cyclic cubic surface w³ = f₃ over the flexes of E;
  - the rational flexes as a coset of E(F_p)[3];
  - cubic Gauss and Jacobi sums;
  - Chevalley and Warning's count.
- **The literature, searched 2027-01-01.**
  - Cubic and del Pezzo surfaces over finite fields and their Frobenius classes: Banwait, Fité and Loughran (arXiv:1606.00300). Rybakov and Trepalin (arXiv:1611.02475) study the cyclic cubic surfaces f + t³ = 0. Also Bergvall (arXiv:2211.12855, degree 2) and Blache and Hallouin (arXiv:2301.13582, singular surfaces).
  - Jouve relates the third moment of exponential sums to the geometry of a cubic surface. That is related in spirit.
  - None of them treats Wigner functions or qudit states.
  - Two searches for the identity |t_χ|² = number of rational flexes, proved here, found nothing. It is probably classical in substance, since it is the point count of w³ = f₃ through its lines, and it is not claimed.
  - The openai/math collection has "cubic surface" in two files, an L-function preprint and a bibliography, and "27 lines" and "Eckardt" in none. No overlap.
- **New as far as checked:**
  - the reading of a cubic-phase state's Wigner zeros as fibre surfaces whose Frobenius has trace 0 on the 27 lines;
  - Theorem L: at p ≡ 1 mod 3 no line through the origin is made of zeros;
  - from Theorem O: at p ≡ 1 mod 3 the origin is never a zero;
  - Corollary 6: a zero on a three-point line forces a reflection on the twisted Eckardt fibre.

## Run it

From this folder:

    python -I -B -X utf8 lines.py        (about 15 minutes; writes lines_out.txt)
    python -I -B -X utf8 lines.py E      (Part A and the parts named: B, C (with D), E, F or G)
    python -I -B -X utf8 near_misses.py  (about 3 minutes; writes near_misses_out.txt)

## Sources

- [Banwait, Fité and Loughran, Del Pezzo surfaces over finite fields and their Frobenius traces, arXiv:1606.00300](https://arxiv.org/abs/1606.00300)
- [Rybakov and Trepalin, Minimal cubic surfaces over finite fields, arXiv:1611.02475](https://arxiv.org/abs/1611.02475)
- [Bergvall, Frobenius actions on Del Pezzo surfaces of degree 2, arXiv:2211.12855](https://arxiv.org/abs/2211.12855)
- [Blache and Hallouin, Classification of singular del Pezzo surfaces over finite fields, arXiv:2301.13582](https://arxiv.org/abs/2301.13582)
- [Jouve, The geometry of the third moment of exponential sums, J. Théor. Nombres Bordeaux](https://doi.org/10.5802/jtnb.648)
- [openai/math](https://github.com/openai/math)
