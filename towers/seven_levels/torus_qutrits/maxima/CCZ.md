# The qudit CCZ state and the cubic-phase states (2026-12-31)

Exploration on Brayden's request ("yes, no worries on the download... keep going", 2026-12-31). This is not a sealed round.

Theorem P of the no-zeros page ([`NO_ZEROS.md`](NO_ZEROS.md)) rules out Wigner zeros when a state's stabilizer has order prime to p. The cubic-phase states are the magic states of the third level's diagonal gates. Their stabilizers have order divisible by p, so Theorem P says nothing about them. This page proves that the qudit CCZ state is a strict local maximum of mana at every odd prime, and so are its two relatives. It also gives a congruence that rules out Wigner zeros for most cubic-phase states on three qudits. The expectations were written first, in two addenda of [`EXPECTATION.md`](EXPECTATION.md).

## What stands

Notation as on the no-zeros page: n qudits of odd prime size p, D = pⁿ, ω = e^(2πi/p), S = Σ_u |W(u)|, mana = log S and ρ = S/√D.

**Cubic-phase states.** Let f be a polynomial of degree at most 3 on F_pⁿ, with cubic part f₃, and put ψ_f = p^(−n/2) Σ_x ω^f(x) |x⟩. Round 13 of this repository showed that the Wigner values of ψ_f are Φ(b)/p^(2n), each taken pⁿ times ([README](../../README.md) §14, in other notation):

  Φ(b) = Σ_z ω^(2f₃(z) + b·z), with b = 2∇f(x) + m at the phase-space point (x, m).

So S = p^(−n) Σ_b |Φ(b)|, and W has a zero exactly where some Φ(b) is 0. K(t) = Σ_(z≠0) ω^(z + t/z) is the Kloosterman sum, as on the norm-state page ([`NORM_STATE.md`](../../NORM_STATE.md)).

**They are critical.** Let U be the diagonal gate of f.
- The pⁿ operators U X_v U† commute.
- Each is a Clifford operation, because f(x + v) − f(x) is quadratic.
- Their joint eigenspace through ψ_f is one line.

So ψ_f is a Clifford-stabilizer state whose stabilizer has order divisible by p. It is critical, by criticality by symmetry ([`LOCAL_MAXIMA.md`](LOCAL_MAXIMA.md)). By Lemmas 1(b) and 2 there, a zero-free ψ_f with S > √(D/2) is a strict local maximum of mana.

1. **Theorem K (the CCZ state).** Let p be an odd prime, and let ψ be the CCZ state on three qudits, f = x₁x₂x₃. Then:
   - Φ(b) = p·Kl(b₁, −b₂b₃/2) when b₃ ≠ 0, with Kl(a, c) = Σ_(z≠0) ω^(az + c/z), and Φ(b) = p(p[b₁ = 0] + p[b₂ = 0] − 1) when b₃ = 0;
   - W has no zeros;
   - S = p^(−2) [(p − 1)² Σ_(t≠0) |K(t)| + 6(p − 1)² + 2p − 1], and S > √(p³/2);
   - so ψ is a strict local maximum of mana.

   [FORCED: proved below. Checked against the direct Wigner function at p = 3, 5, 7 and 11 (to 2 × 10⁻¹⁶ in units of 1/D), and there by the sign operator's whole spectrum.]
   - At p = 3, S = 41/9 and ρ = 0.876717. Round 13 had found this value, as the sum negativity 16/9.
   - The smallest ρ is 0.761795, at p = 13.
   - ρ tends to 8/(3π) = 0.848826, the Sato–Tate mean of |K(t)|/√p, by Katz's equidistribution of Kloosterman sums [NAMED]. At the primes from 99 000 to 101 000 it stays within 0.00065 of it.
2. **The other two norm states** [FORCED]. Three qudits carry three norm forms, one for each cubic étale algebra over F_p:
   - F_p × F_p × F_p gives x₁x₂x₃, the CCZ state;
   - F_p × F_(p²) gives x₃(x₁² − εx₂²), with ε a non-square. Call this the twisted CCZ state;
   - the field F_(p³) gives round 10's norm state.

   Their values and sizes:
   - **Twisted CCZ.** Φ(b) is p(p + 1), −p·K(t) or p, so there are no zeros, and S = p^(−2) [(p² − 1)(1 + Σ_t |K(t)|) + p²].
   - **Field norm state.** Its Wigner values are −(p + 1)/p⁵ and K(m)/p⁵ ([`NORM_STATE.md`](../../NORM_STATE.md), Theorem 2), so there are no zeros, and S = p^(−2) [(p + 1) + (p² + p + 1) Σ_t |K(t)|].
   - S_field ≥ S_twisted ≥ S_CCZ whenever Σ_t |K(t)| ≥ 2p − 3, and that holds at every odd prime.
   - So all three norm states are strict local maxima of mana at every odd prime.

   [READING] The three algebras match the cycle types 1+1+1, 1+2 and 3 of three points. The cycle tori of the many-qudit torus pages are built the same way.
3. **Theorem H (no zeros on three qudits).** Let f have degree at most 3 on F_p³, with cubic part f₃. Let H(f₃) be the coefficient of (z₁z₂z₃)^(p−1) in f₃^(p−1). Then at every b, Φ(b)/p is an algebraic integer, and Φ(b)/p ≡ −H(f₃) modulo 1 − ω. So if H(f₃) ≢ 0 mod p, the state ψ_f has no Wigner zeros, whatever the lower terms of f are.

   [FORCED: proved below. Checked on 200 random ternary cubics at p = 3 to 13. The count behind it held in 1000 of 1000 cases, and none of the 164 forms with H ≢ 0 has a zero.]
   - H(f₃) ≡ a_p mod p, where a_p = p + 1 − #E(F_p) for the plane curve E: f₃ = 0 (Step 3 below). So for p ≥ 5, every ordinary smooth cubic gives a zero-free state.
   - A rational node gives one too. If f₃ = z₃g(z₁, z₂) + h(z₁, z₂), with g a nondegenerate binary quadratic form, then H(f₃) = η(disc g) = ±1. CCZ is g = z₁z₂, and the twisted CCZ state is g = z₁² − εz₂².
   - The field norm has H = 1, since its curve has no rational points. By the same count, CCZ's triangle of lines has 3p points and the twisted CCZ curve has p + 2, which give H = 1 and −1 again.
4. **Where the zeros are** [FORCED, with computed checks].
   - **Cusps.** A rational cusp, f₃ = z₃z₁² + h(z₁, z₂), gives zeros at every odd prime, whatever h is. So does x²y on two qudits.
   - **p ≡ 2 mod 3.** A smooth cubic has Φ(0) = −p·a_p. So at these primes a smooth cubic gives a zero-free state exactly when its curve is ordinary.
   - **p ≡ 1 mod 3: the converse of Theorem H fails** [computed, with an exact test]. Every supersingular Weierstrass cubic has zeros at 7 and 13. At 19, 27 of the 54 states with j = 7 have none, and so do all 54 with j = 1728. At 31 and 37, none of the 378 supersingular states has zeros.
   - **Two qudits** [computed, 3 ≤ p ≤ 23]. The binary forms with three rational roots or with none are zero-free from 7 on, and have zeros at 3 and 5. The forms with one rational root are zero-free at p ≡ 1 mod 3. At p = 3 and at every p ≡ 2 mod 3 they have a zero at b = 0 (proved below).
5. **Every zero-free state tested is strict** [computed]. The whole spectrum of the sign operator made each of these a strict local maximum, as Erew and Goldstein's conjecture says:
   - 33 states of binary cubic forms on two qudits, 7 ≤ p ≤ 23;
   - 24 nodal states and 124 ordinary Weierstrass states on three qudits, p ≤ 7;
   - at 13, the 22 zero-free Weierstrass states that Lemma 2 cannot decide (ρ down to 0.570035);
   - the three norm states at p = 3, 5, 7 and 11.

   Every zero-free Weierstrass state with 2S² ≤ D found has j = 0: 6 at 7, 22 at 13 and 30 at 19. The Fermat cubic also has j = 0, and in one of its cube classes it has the lowest ρ found: 0.622284 at 7 and 0.570035 at 13, the same as the lowest Weierstrass states.

## The proofs

### Theorem K

**The values.** Φ(b) = Σ_z ω^(2z₁z₂z₃ + b·z). The sum over z₃ is p when 2z₁z₂ = −b₃ and 0 otherwise. So Φ(b) = p Σ ω^(b₁z₁ + b₂z₂), over the points with z₁z₂ = −b₃/2.
- When b₃ ≠ 0, these points are (z, −b₃/(2z)) for z ≠ 0, which gives p·Kl(b₁, −b₂b₃/2).
- When b₃ = 0, they are the two axes, which gives p(p[b₂ = 0] + p[b₁ = 0] − 1).

**No zeros.** Let 𝔓 be the prime above p in Z[ω], so ω ≡ 1 mod 𝔓.
- Kl(a, c) is a sum of p − 1 roots of unity, so Kl(a, c) ≡ −1 mod 𝔓, and it is not 0.
- At b₃ = 0 the values are p times −1, p − 1 or 2p − 1, and none of these is 0.

**S.** For a, c ≠ 0, Kl(a, c) = K(ac), and the edge values are Kl(a, 0) = Kl(0, c) = −1. Also Kl(0, 0) = p − 1. At each b₃ ≠ 0, c = −b₂b₃/2 runs over F_p as b₂ does. So:
- the b with b₃ ≠ 0 give Σ|Φ| = p(p − 1)² [Σ_t |K(t)| + 3];
- the b with b₃ = 0 give Σ|Φ| = p[(2p − 1) + 3(p − 1)²].

Adding the two and dividing by p³ gives the formula.

**The bound.** Write x_t = K(t)/√p, so |x_t| ≤ 2 (Weil). Three moments are known exactly [NAMED]:
- Σ_t x_t² = (p² − p − 1)/p;
- Σ_t x_t⁴ = (2p³ − 3p² − 3p − 1)/p²;
- Σ_t x_t⁶ = (5p⁴ − 10p³ − (b(p) + 9)p² − 5p − 1)/p³, with b(p) the coefficients of (η(τ)η(2τ)η(3τ)η(6τ))² (Hulek, Spandaw, van Geemen and van Straten; checked here at every prime below 400, and in this tower's round 16).

Deligne's bound gives |b(p)| ≤ 2p^(3/2) for p ≥ 5. Let

  q(x) = α + βx² + γx⁴ + δx⁶, with α = −10⁻⁷, β = 1.355933555, γ = −0.447009393, δ = 0.058256501

(exact rationals in `ccz.py`: the linear program's optimum, lowered by 10⁻⁷).
- An exact Sturm count shows that x − q(x) has no root in [0, 2] and is positive at 0. So q(x) ≤ |x| on [−2, 2].
- Hence Σ_t |K(t)| ≥ √p Σ_t q(x_t). The right side is an explicit function of p and b(p).
- Bounding δ·b(p) by Deligne's bound leaves a condition P(√p) > 0. Here P is a polynomial of degree 13 with positive leading coefficient, and its largest real root is 6.3728.
- So S > √(p³/2) at every prime p ≥ 41.
- At the primes below 41, and as a check at every prime below 2 × 10⁵, S is computed directly, with one FFT per prime. All of them pass.

**Why degree 6.** A scratch linear program minimized the mean of |x| over distributions on [−2, 2] with the semicircle's moments up to a given degree.
- Through degree 4, the smallest mean is exactly 1/√2, which is Lemma 2's threshold. It is reached by weights 1/2 at 0 and 1/4 at ±√2. So no argument from the second and fourth moments alone can work, and Hölder's inequality falls just short.
- Through degree 6 the smallest mean is 0.753197. That is the mean of q above.
- Degrees 8 and 10 give 0.788675 and 0.803172, climbing toward 8/(3π).

**Strict.** ψ is critical, has no zeros, and has S > √(D/2). Lemmas 1(b) and 2 of the local-maxima page then make it a strict local maximum. □

### The other two norm states

**Twisted CCZ.** Write N(z′) = z₁² − εz₂², the norm of F_(p²). As before, Φ(b) = p Σ ω^(b′·z′) over the points z′ with N(z′) = −b₃/2.
- When b₃ ≠ 0 these points form a circle of p + 1 points:
  - b′ = 0 gives p(p + 1);
  - b′ ≠ 0 gives −p·K(t). Write v = z₁ + z₂√ε and b′·z′ = Tr(αv), with α ≠ 0. Then the circle-sum lemma of `verify_sixth_moment.py` gives Σ_(N(v)=r) ω^Tr(αv) = −K(rN(α)). Each nonzero t arises p + 1 times.
- When b₃ = 0 only z′ = 0 is left, which gives p.
- Every value of Φ/p is ≡ 1 mod 𝔓, so none is 0.

**The comparison.** Write Σ = Σ_t |K(t)|. Then
- S_twisted − S_CCZ = 2(p − 1)(Σ − 2p + 3)/p²;
- S_field − S_twisted = [(p + 2)Σ − 2p² + p + 2]/p². This is ≥ 0 once Σ ≥ 2p − 3, since (p + 2)(2p − 3) − (2p² − p − 2) = 2p − 4.

The inequality Σ ≥ 2p − 3 holds at every odd prime:
- By Weil, Σ ≥ Σ_t K(t)²/max|K| ≥ (p² − p − 1)/(2√p). This exceeds 2p − 3 at p = 17, and the gap grows from there.
- Below 2 × 10⁵ the inequality is checked directly. It is an equality at p = 3, where S_CCZ = S_twisted = 41/9 and S_field = 43/9, round 13's 17/9.
- So both relatives are strict local maxima wherever the CCZ state is, which is at every odd prime. □

### Theorem H

Let F(z) = 2f₃(z) + b·z, and let N(c) be the number of z in F_p³ with F(z) = c.

**Step 1: N(c) ≡ H(f₃) mod p for every c** [NAMED: this is Chevalley and Warning's count].
- By Fermat's little theorem, 1 − (F(z) − c)^(p−1) is 1 when F(z) = c and 0 otherwise. So N(c) ≡ −Σ_z (F(z) − c)^(p−1) mod p.
- For one variable, Σ_(z∈F_p) z^e is −1 when e > 0 and p − 1 divides e, and 0 otherwise.
- (F − c)^(p−1) has degree at most 3(p − 1). So the only monomial that survives the sum over F_p³ is (z₁z₂z₃)^(p−1), with the factor (−1)³.
- Its coefficient comes from the top-degree part (2f₃)^(p−1) alone, and is 2^(p−1)H(f₃) ≡ H(f₃). So N(c) ≡ H(f₃).

**Step 2: the congruence.** Φ(b) = Σ_c N(c) ω^c = Σ_c (N(c) − H) ω^c, since the ω^c add to 0.
- By Step 1, each N(c) − H is p·m_c for an integer m_c, so Φ(b)/p = Σ_c m_c ω^c lies in Z[ω].
- Modulo 𝔓 it is Σ_c m_c = (p³ − pH)/p = p² − H ≡ −H. □

**Step 3: the two readings.**
- *The Hasse invariant.* At b = 0 and c = 0, Step 1 counts the cone over the curve: 1 + (p − 1)#E(F_p) ≡ 1 − #E ≡ a_p. So H(f₃) ≡ a_p mod p [NAMED: the Hasse invariant of a plane cubic]. For p ≥ 5 and E smooth, |a_p| ≤ 2√p < p, so H ≡ 0 exactly when E is supersingular.
- *A node.* For f₃ = z₃g + h, the power z₃^(p−1) can only come from (z₃g)^(p−1). So H(f₃) is the coefficient of (z₁z₂)^(p−1) in g^(p−1). The same count in two variables gives that coefficient as Σ_(z∈F_p²) g(z)^(p−1) = p² − #{g = 0}. That is p² − 2p + 1 ≡ 1 when g splits, and p² − 1 ≡ −1 when it does not: η(disc g).

### Where the zeros are

- **Cusps.** For f₃ = z₃z₁² + h(z₁, z₂), the sum over z₃ leaves the points with z₁² = −b₃/2, with z₂ free. When −b₃/2 is a non-square there are none, and Φ(b) = 0.
- **x²y on two qudits.** The same argument, with z₂ in place of z₃.
- **Smooth cubics at p ≡ 2 mod 3.** Cubing permutes F_p^×, and scaling z by λ multiplies f₃ by λ³. So at b = 0, N(c) is the same for every c ≠ 0. Then Φ(0) = N(0) − N(1) = p(#E − p − 1) = −p·a_p.
- **Binary cubics at p = 3 and at p ≡ 2 mod 3.** Cubing permutes F_3^× too. So the same count on two qudits gives Φ(0) = p(N(0) − p)/(p − 1), where N(0) = 1 + (p − 1)r and r is the number of rational roots. So Φ(0) is 2p, 0 or −p for three roots, one root or none.

## Expectation, scored

Both addenda of [`EXPECTATION.md`](EXPECTATION.md) were written before their computations.

| # | expectation | confidence | result |
|---|---|---|---|
| 1 | the formula matches direct Wigner functions, 2 and 3 qudits, p = 3, 5, 7 | 95% | **held**, to 3.9 × 10⁻¹⁶. This is round 13's identity, re-checked. |
| 2 | CCZ's Kloosterman form, no zeros and S formula at 3, 5, 7, 11 | 95% | **held** |
| 3 | CCZ strict by its whole spectrum at 3, 5, 7 | 90% | **held**, and at 11 |
| 4 | a degree-6 minorant proves CCZ for all p ≥ p₀ with p₀ ≤ 1000, direct below | 75% | **held**: p₀ = 41 |
| 5 | ρ within 0.005 of 8/(3π) from 99 000 to 101 000 | 80% | **held**: within 0.00065 |
| 6 | two qudits: x²y has zeros at every prime, and the one-root type has Φ(0) = 0 at p ≡ 2 mod 3 | 95% | **held** |
|   | each other type has zeros at some prime ≤ 23 | 50% | **held**: three roots and no root at 3 and 5; one root at every p ≡ 2 mod 3 |
|   | every zero-free one strict | 70% | **held**: 33 of 33 |
| 7 | nodes zero-free at 3, 5, 7, 11 | 95% | **held**: 32 of 32 |
| 8 | cusps have zeros at the same primes | 95% | **held**: 16 of 16 |
| 9 | twisted CCZ: formula, no zeros, strict at 3, 5, 7, 11; Σ_t \|K(t)\| ≥ 2p − 3 below 2 × 10⁵; so strict at every odd prime | 90% | **held** |
| 10 | nodal examples strict at 3, 5, 7 | 60% | **held**: 24 of 24 |
| 11 | Fermat cubic zero-free exactly at 7 and 13 | 95% | **held** |
|    | Φ(0) = −p·a_p at 5 and 11 | 95% | **held** |
|    | at 7 and 13, at least half of the Weierstrass curves zero-free | 50% | **held**: 36 of 42 and 144 of 156 curves. Each curve's three cube classes agree, so 108 of 126 and 432 of 468 states. |

Beyond what was registered, at 5, 7, 11 and 13 a Weierstrass state was zero-free exactly when its curve is ordinary. Theorem H explains the ordinary half. The supersingular half is proved only at p ≡ 2 mod 3, and at 19 it fails (item 4).

## Checks

`ccz.py` runs every check below and writes [`ccz_out.txt`](ccz_out.txt). It uses 4 workers at below-normal priority.
- **Part A, the formula.** 36 random cubic polynomials on two and three qudits at p = 3, 5, 7 match their direct Wigner functions, to 3.9 × 10⁻¹⁶ in units of 1/D.
- **Part B, CCZ.** The Kloosterman form at p = 3, 5, 7 and 11 matches the direct Wigner function to 1.9 × 10⁻¹⁶, with no zeros, and S matches the formula:

  | p | S | ρ |
  |---|---|---|
  | 3 | 4.555556 | 0.876717 |
  | 5 | 8.982167 | 0.803389 |
  | 7 | 15.183696 | 0.819842 |
  | 11 | 28.216759 | 0.773425 |

  The smallest |Φ(b)|/p is 0.1763, at p = 11.
- **Part C, CCZ's spectrum.** At the same primes, S is the sign operator's simple top eigenvalue, with ψ as its eigenvector (overlap 1 to 10⁻¹²). The second eigenvalues are −0.111111, 0.903870, 0.497316 and 0.648282, far below S and below Lemma 2's bound.
- **Part D, every prime.**
  - The four moments match at all 77 primes 3 ≤ p < 400: Σ K = 1, the second, the fourth, and the sixth with b(p) from the η-product.
  - The minorant is certified in exact arithmetic, with semicircle mean 0.753197.
  - P has largest real root 6.3728, so p₀ = 41.
  - Directly, at all 17 983 primes below 2 × 10⁵:

    | primes | CCZ's ρ |
    |---|---|
    | [3, 100) | 0.761795 to 0.876717 |
    | [100, 1000) | 0.826057 to 0.852136 |
    | [1000, 10⁴) | 0.839959 to 0.851408 |
    | [10⁴, 10⁵) | 0.846484 to 0.850200 |
    | [10⁵, 2 × 10⁵) | 0.848162 to 0.849449 |

    The largest |K(t)|/(2√p) found is 1.000000 (Weil: ≤ 1).
  - Σ_t |K(t)| ≥ 2p − 3 at every one of these primes. Over them, the twisted CCZ state's ρ runs from 0.800372 to 0.876717 and the field norm state's from 0.827260 to 0.919484, and field ≥ twisted ≥ CCZ at every prime.
- **Part E, two qudits.** Five types of binary cubic form in each cube class, at every prime 3 ≤ p ≤ 23. The formula matches the direct Wigner function to 4 × 10⁻¹⁶. The zero-free states are 33, and all 33 are strict by their spectra. No value has 10⁻⁹ ≤ |Φ| < 10⁻³, so no zero was misread.
- **Part F, three qudits.**
  - 32 nodal states with random h, at 3, 5, 7 and 11, are zero-free, and the 24 at 3, 5 and 7 are strict.
  - 16 cuspidal states all have zeros.
  - The twisted CCZ state matches its formula and is strict at 3, 5, 7 and 11, with S = 4.555556, 9.133251, 15.993227 and 29.693168.
  - The Fermat cubic is zero-free at 7 and 13, in every cube class, and has zeros at 5 and 11.
  - Every Weierstrass cubic, in each cube class, was checked at 5, 7, 11, 13 and 19:
    - at 5, 7, 11 and 13, zero-free exactly when the curve is ordinary;
    - the ordinary ones at 5 and 7 are strict, 124 of 124;
    - at 19 the rule fails;
    - at 31 and 37 the supersingular ones alone were checked, and all 378 are zero-free;
    - the zero-free ones that Lemma 2 cannot decide all have j = 0: 6 at 7, 22 at 13 and 30 at 19, with ρ down to 0.622284, 0.570035 and 0.586842. At 7 they are among the 108 strict ones, and at 13 the whole spectrum makes all 22 strict.
  - At 19, 31 and 37, every value with |Φ| < 0.05p was tested exactly: Φ(b) = 0 exactly when every value c is taken equally often. The floating-point count agreed every time.
- **Part G, Theorem H and the field norm state.**
  - The count N(c) ≡ H mod p held in 1000 of 1000 cases.
  - None of the 164 random forms with H ≢ 0 has a zero. All 36 with H ≡ 0 happen to have zeros.
  - At 3, 5, 7 and 11 the named forms have H = 1 (CCZ, field norm), −1 (twisted CCZ) and 0 (cusp). The Fermat cubic has H = 0 at 5 and 11 and H = −1 at 7.
  - The field norm state matches NORM_STATE's formula, has no zeros, and is strict at p = 3, 5, 7 and 11:

    | p | S | ρ |
    |---|---|---|
    | 3 | 4.777778 | 0.919484 |
    | 5 | 9.505449 | 0.850193 |
    | 7 | 16.804457 | 0.907355 |
    | 11 | 30.801595 | 0.844275 |

## Dead ends and limits

- **The fourth moment cannot do it.** Hölder with the exact second and fourth moments gives Σ_t |K(t)| ≥ (p^(3/2)/√2)(1 − 3/(4p) + …), just below what Lemma 2 needs. The linear program shows this is no accident: through degree 4 the best possible bound is exactly the threshold. The sixth moment, a modular form's coefficients, was needed.
- **No formula for Φ(0) at p ≡ 1 mod 3.** A scratch probe found Φ(0)/a_p to differ from curve to curve, at 7, 13 and 19. Where the supersingular states' zeros sit at these primes is open. *Later (2027-01-01):* [`LINES.md`](LINES.md) gives Φ(0) in closed form through a cubic character sum, and proves it is never 0 at these primes. It also proves that the zeros never fill a line through the origin, and sorts them by the 27 lines of the fibre surfaces. Why they stop after 19 is still open.
- **The converse of Theorem H fails** at 19, 31 and 37 (item 4). So on three qudits, "zero-free" is not the same as "H ≢ 0".
- **Only three qudits.**
  - On two qudits, (F − c)^(p−1) has degree up to 3(p − 1), more than 2(p − 1). So several monomials survive Step 1's sum, with coefficients that depend on b and c, and there is no uniform congruence. Zeros do occur there.
  - On four or more qudits, Step 1 gives N(c) ≡ 0 mod p, so Φ(b)/p ≡ 0 mod 𝔓 and the argument says nothing.
- **Strictness is proved only for the three norm states.** The other zero-free states above were checked only at small p. Lemma 2 cannot decide those with ρ < 1/√2, which among the Weierstrass states are all j = 0. The spectra settle the 28 of them at 7 and 13. The 30 at 19 were not computed, and nothing here bounds ρ from below for the j = 0 states as p grows.

## Is it new?

- **In this repository.** Round 13 found the Walsh-spectrum identity and the CCZ state's values at 3 and 7 (README §14). Round 10 proved the field norm state's Kloosterman values ([`NORM_STATE.md`](../../NORM_STATE.md)). Both are used here, not claimed.
- **Classical ingredients** [NAMED]:
  - the Kloosterman congruence and the Weil bound;
  - the second, fourth and sixth moments (Hulek, Spandaw, van Geemen and van Straten for the sixth);
  - Deligne's bound;
  - Chevalley and Warning's count;
  - the Hasse invariant of a plane cubic.
- **The literature, searched 2026-12-31.** No source was found that links the qudit CCZ state's Wigner function to Kloosterman sums, gives its mana at every p, or treats the Wigner zeros of cubic-phase states.
  - Meyer, Šupić, Markham and Grosshans (arXiv:2405.14367) turn one half of a Bell state by a one-qudit cube gate. Its Wigner function is a one-variable cubic sum times a Kronecker delta, so it has zeros, and they bound it by Weil's bound. They do not treat the CCZ state or mana.
  - Cervia, Lamm, Liu, Murairi and Zhu (arXiv:2512.21874) distil CCZ states on qudits of size 2^(2m). Its abstract does not treat their Wigner function or mana.
  - Erew and Goldstein (arXiv:2512.19657) checked their conjecture numerically on single qutrits and ququints.
  - Three more papers had no overlap: the stationary-phase method for discrete Wigner functions (arXiv:1810.03622), qutrit and ququint magic states (arXiv:2003.07164), and the noise robustness of many-body magic (arXiv:2410.21215).
  - The openai/math collection has Lean files on Kloosterman sums and cubic theta moments in number theory, and none on Wigner functions or magic.
- **New as far as checked:**
  - the CCZ state's closed form and its zero-freeness at every p;
  - the strict local maximality of all three norm states at every odd prime: cases of Erew and Goldstein's conjecture on three qudits, with stabilizers of order divisible by p, proved at every prime;
  - the use of the Hasse invariant to rule out Wigner zeros;
  - the sorting of zeros by nodes, cusps and supersingular curves.

## Run it

From this folder:

    python -I -B -X utf8 ccz.py        (about 5 minutes; writes ccz_out.txt)
    python -I -B -X utf8 ccz.py D      (one part only: A, B, D, E, F or G; Part C runs with B)

## Sources

- [Meyer, Šupić, Markham and Grosshans, Bell nonlocality from Wigner negativity in qudit stabilizer states, arXiv:2405.14367](https://arxiv.org/html/2405.14367v3)
- [Cervia, Lamm, Liu, Murairi and Zhu, arXiv:2512.21874](https://arxiv.org/abs/2512.21874v1)
- [Erew and Goldstein, arXiv:2512.19657](https://arxiv.org/html/2512.19657v2)
- [Stationary phase method in discrete Wigner functions and classical simulation of quantum circuits, arXiv:1810.03622](https://arxiv.org/pdf/1810.03622)
- [Qutrit and ququint magic states, arXiv:2003.07164](https://arxiv.org/pdf/2003.07164)
- [Noise robustness and threshold of many-body quantum magic, arXiv:2410.21215](https://export.arxiv.org/pdf/2410.21215)
- [openai/math](https://github.com/openai/math)
