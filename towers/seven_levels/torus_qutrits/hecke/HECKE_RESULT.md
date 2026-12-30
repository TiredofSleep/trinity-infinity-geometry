# The Hecke states on many qutrits: proved (2026-12-29)

Exploration on Brayden's request ("go"), after asking where the torus proof leads: "the rope is this thread". This is not a sealed round. It is the other face of [`../TORUS_RESULT.md`](../TORUS_RESULT.md), which proved the split torus's states and listed these as not covered. Every number below comes from the scripts in this folder, re-run before quoting. The outputs are `hecke_proof_out.txt`, `turn_lfunction_out.txt`, `certify_turn_out.txt` and `hecke_formula_survey_out.txt`, plus the first look's eigenvector surveys, `hecke_survey_out.txt` and `hecke_primes_out.txt` ([`FIRST_LOOK.md`](FIRST_LOOK.md)).

## What stands

Read one qudit of odd prime-power size q = p^k as the field F_q, as on the stretch page; k qutrits is p = 3. A non-split torus T of SL(2, F_q) is a cyclic group of order q + 1 that fixes no line of F_q². In the Weil representation, every character of T occurs once except its quadratic character σ_T, which is missing (Gurevich, Hadani and Sochen). So T has q eigenstates, one line each: the Hecke states. They are Kurlberg and Rudnick's Hecke eigenstates of a quantum cat map, at the sizes where the map's torus is non-split. Write S = Σ|W| for the sum of the absolute Wigner values, and "share" for (S − 1)/(√q − 1), the fraction of the ceiling, as on the stretch page.

1. **An exact formula (Theorem 1′).** For the state with character η, put λ = η̄σ_T, a nontrivial character of T. Then

   S = (1 + Σ_{n ∈ F_q^*} |K_λ(n)|)/q,   K_λ(n) = Σ_{t ∈ T, t ≠ 1} λ(t) ψ(r(t) n),

   where r(t) is t's Cayley parameter (below). For the torus-fixed state, η = 1, K is a Kloosterman sum, ±K(1, n²/(4d)). At primes that is Mittermeier's form. The stretch page's formula has 3 where this one has 1.
2. **The limit (Theorem 3′).** The share tends to 8/(3π) = 0.8488 as q grows, uniformly over all Hecke states. Haar-random states tend to √(2/π) = 0.7979.
3. **Every size from 59 (Theorem 4′).** Every Hecke state beats the Haar-random mean at every odd prime-power size except 11: 3, 5, 7, 9, 11, 13, 17, 19, 25, 29 and 53, where 30 states lose in all. From 10 800 on, a certificate proves it: the stretch page's polynomial, checked again in exact arithmetic. Below that, a survey of every state at every size up to 10 999, using the formula, covers the rest. Below 1 000 it matches the eigenvector surveys at all 184 sizes.
4. **On qutrits, from 3 qutrits on.** At 1 qutrit 2 of the 3 Hecke states lose, and at 2 qutrits 4 of the 9. From 3 qutrits on, every one wins. The stretch face needs 4 qutrits.

**Both faces together.** All split tori are conjugate in SL(2, F_q), all non-split tori are too, and Clifford conjugation leaves S unchanged. So with the stretch page, **every one-line eigenstate of every torus of SL(2, F_q) beats the Haar mean on 4 or more qutrits, and on one qudit of every odd prime-power size from 79 on.** The last losses are at 73 on the stretch face and at 53 on the turn. Each split torus also has one eigenspace of dimension 2, which neither page covers. **Done since (2026-12-29):** [`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md) covers it. Some state in it beats the Haar mean only at the sizes up to 67 and at 81, so at 71, 79 and every size from 83 on, a torus eigenstate beats the Haar mean exactly when its eigenspace is one line.

## The coin

The elements of SL(2, F_q) other than ±1 fall into three kinds, by the Legendre symbol of t² − 4, where t is the trace.

| t² − 4 | the element | its centralizer | the one-line eigenstates | S = Σ\|W\| |
|---|---|---|---|---|
| a nonzero square | a stretch | a split torus, of order q − 1 | the oscillator states, q − 2 of them | (3 + Σ_x \|Φ_χ(x)\|)/q |
| a nonsquare | a turn | a non-split torus, of order q + 1 | the Hecke states, q of them | (1 + Σ_n \|K_λ(n)\|)/q |
| zero | a shear: the edge | ±1 times the shears, of order 2q | \|0⟩ and the cats (\|a⟩ ± \|−a⟩)/√2 | 1, and 1 + (1/p) Σ_{j mod p} \|cos(2πj/p)\| |

The two faces differ in exact ways, all checked (`hecke_proof_out.txt`, `../torus_proof_out.txt`):

- **Rung 1.** Σ_{n ≠ 0} U_2(cos θ_n) is 1 − 1/q on the turn and −1 − 1/q on the stretch. Both are Moyal's Σ W² = 1/q, the quantum Pythagoras that every pure state obeys. The faces split it differently between the origin and the circles. For a typical state this is the turn's head start. Under the semicircle law, the U_2 coefficient of |t| is 8/(5π) = 0.509, so rung 1 alone puts the turn's mean |2 cos θ| above the stretch's by 2·0.509/(q − 1). The measured gap between the two faces' mean values is 0.91 to 1.22 times that, at 8 primes from 19 to 2 003 (`rung1_gap.py`). The turn's bar is higher too, but only by 2/((q − 1)√q), about √q/2 times less. The worst state at each size also depends on the higher rungs, which this does not address.
- **The fixed states split the Kloosterman sums.** (q S_Legendre − 3) + (q S_fixed − 1) = 2 Σ_{b ≠ 0} |K(1, b)|. The stretch's torus-fixed state takes the b that are squares, and the turn's takes the b that are not.
- **One sheaf, turned.** Over F_{q²}, the turn's sheaf is the stretch's hypergeometric sheaf, rescaled and twisted (Theorem 2′, step 2). So both faces have the same cohomology dimension, 2j − 2⌊j/p⌋, at every rung j. Over F_3, the two fixed states' exact L-functions have the same dimensions and weights, but some eigenvalues change sign. At rung 1 they are 1 and 1/3 on the stretch, and −1 and 1/3 on the turn (`turn_lfunction_out.txt`, `../char3_lfunction_out.txt`).
- **The edge loses.** A cat's S is 1 + (1/p) Σ_{j mod p} |cos(2πj/p)| = 1 + 1/(p sin(π/(2p))). Since x/sin x grows on (0, π/2), this falls with p, from 5/3 at 3 toward 1 + 2/π = 1.6366. And |0⟩ is a stabilizer state with S = 1. The Haar mean grows like √(2q/π), so the edge's share of the ceiling falls to zero. On qutrits a cat has S = 5/3 at every size, one strange state's worth.

## The proof

**Conventions.** As on the stretch page, ψ(z) = e^(2πi Tr(z)/p). The Weyl operators satisfy D(u)D(v) = ψ(½ω(u, v)) D(u + v), and ρ(g)D(u)ρ(g)^(−1) = D(gu). The phase-point operators are A(v) = D(2v)P, with P the parity, and W(v) = q^(−1)⟨φ|A(v)|φ⟩. For a parity eigenstate, Pφ = εφ, so W(v) = (ε/q)⟨φ|D(2v)|φ⟩ and S = q^(−1) Σ_u |⟨φ|D(u)|φ⟩|. Relabelling v leaves S unchanged.

**The torus.** `hecke_formula.py` takes the first τ, in index order, for which S0 = [[τ/2, 1], [d, τ/2]], with d = τ²/4 − 1, has order q + 1. This is the same τ as the first look's chirp, checked at 17 sizes. Then d is a nonsquare, J = S0 − (τ/2)I = [[0, 1], [d, 0]] has J² = d, and T = {aI + bJ : a² − db² = 1}. Through aI + bJ ↦ a + bδ, with δ² = d, T is the group of norm-one elements of E = F_q(δ) = F_{q²}.

### Theorem 1′ (exact formula)

For every odd q and every nontrivial character λ of T, the Hecke state with η = λ̄σ_T has S = (1 + Σ_{n ∈ F_q^*} |K_λ(n)|)/q.

1. *The projector.* Every character of T except σ_T occurs once in ρ restricted to T (Gurevich, Hadani and Sochen). The run confirms this: the chirp's q eigenvalues are c·ζ^j, with ζ = e^(2πi/(q+1)), for every j but one, and the formula matches every state when the missing j is σ_T's. So |φ_η⟩⟨φ_η| = (q + 1)^(−1) Σ_{t ∈ T} η̄(t) ρ(t), and tr ρ(t) = −σ_T(t) for t ≠ 1. Since −1 ∈ T, every φ_η is a parity eigenstate.
2. *The Cayley parameter.* For t = aI + bJ ≠ I, κ(t) = (t + I)(t − I)^(−1) = r(t) J with r(t) = b/(a − 1). This holds because ((a + 1)I + bJ)((a − 1)I − bJ) = −2bJ and (a − 1)² − db² = 2(1 − a). The map r is one to one from T ∖ {1} onto F_q, with r(−1) = 0, and t = −(1 + δr)/(1 − δr). The run builds r and checks, at every size, that κ(t) = rJ and that r is one to one.
3. *The twisted trace.* Let f(u) = tr(D(u)ρ(t)) for t ≠ 1. Move D(w) around the trace and use ρ(t)D(w)^(−1) = D(tw)^(−1)ρ(t). This gives f(u) = ψ(½ω(w, u) − ½ω(w + u, tw)) · f(u + (1 − t)w). Take w = (t − 1)^(−1)u, so that u + (1 − t)w = 0 and tw = w + u. Then f(u) = ψ(½ω(w, u)) f(0) = ψ(¼ω(κ(t)u, u)) tr ρ(t). With κ(t) = r(t)J this is −σ_T(t) ψ(¼ r(t) N(u)), where N(u) = ω(Ju, u) is E's norm form. N is anisotropic and takes each value in F_q^* at q + 1 vectors u.
4. *Assemble.* For u ≠ 0 the term t = 1 vanishes, since tr D(u) = 0. So ⟨φ_η|D(u)|φ_η⟩ = −(q + 1)^(−1) Σ_{t ≠ 1} η̄(t)σ_T(t) ψ(¼ r(t) N(u)) = −K_λ(N(u)/4)/(q + 1). At u = 0 the value is 1. Each n ≠ 0 is N(u)/4 for q + 1 vectors u, so S = q^(−1)(1 + Σ_{n ≠ 0} |K_λ(n)|). □
5. *The second form, and the fixed state.* 1 − δr is the conjugate of 1 + δr, so t = −(1 + δr)^(1−q). Hence λ(t) = λ(−1)Λ(1 + δr), with Λ = λ∘(z ↦ z^(1−q)) a character of E^* that is trivial on F_q^*, and K_λ(n) = λ(−1) Σ_{r ∈ F_q} Λ(1 + δr) ψ(rn). For the fixed state, λ = σ_T and Λ is E's quadratic character, so Λ(1 + δr) = σ(1 − dr²), with σ the quadratic character of F_q. Put s = nr. Then Σ_r σ(1 − dr²) ψ(nr) = σ(−d) Σ_s σ(s² − n²/d) ψ(s) = σ(−d) K(1, n²/(4d)), by the count in the stretch page's Theorem 1, step 4. As n runs over F_q^*, n²/(4d) runs twice over the nonsquares. The stretch's Legendre state has n²/4, which runs twice over the nonzero squares.

### Theorem 2′ (the bound)

For λ ≠ 1, write |K_λ(n)| = √q·|2 cos θ_n| for n ∈ F_q^*. Then for every j ≥ 1,

  |Σ_{n ∈ F_q^*} U_2j(cos θ_n)| ≤ (2j − 2⌊j/p⌋)√q ≤ (2j + 1)√q,

and at j = 1 the sum is exactly 1 − 1/q.

1. *Rung 1 is Pythagoras.* By Parseval over F_q, Σ_{n ∈ F_q} |K_λ(n)|² = q·#(T ∖ {1}) = q². And K_λ(0) = Σ_{t ≠ 1} λ(t) = −1. So Σ_{n ≠ 0} |K_λ(n)|² = q² − 1. Since U_2(cos θ) = |K|²/q − 1, the rung-1 sum is (q² − 1)/q − (q − 1) = 1 − 1/q. It is the same count as Moyal's Σ W² = 1/q.
2. *The sheaf.* Over F_q, let F be the pullback of L_λ along the map r ↦ t(r) = −(1 + δr)/(1 − δr), on the r-line, extended by zero. Here L_λ is the Kummer sheaf of λ on the torus T. F has rank 1, and its trace at r ∈ F_q is λ(t(r)). It is lisse at ∞, since t(∞) = 1. It is tamely ramified at the two conjugate points r = ±1/δ, with inverse local characters. Its Fourier transform G = FT_ψ(F) has trace −K_λ(n) at n ∈ F_q. Laumon's local Fourier transform (Katz, *ESDE*, chapter 7) gives G's shape:
   - G is lisse on G_m, of rank 2 (one for each tame point), pure of weight 1, and geometrically irreducible;
   - at ∞ it is L_ψ(n/δ) ⊗ (tame) ⊕ L_ψ(−n/δ) ⊗ (tame), so both slopes are 1 and det G is tame there;
   - at 0 it is tame.

   Over F_{q²}, the substitution y = δr turns F into the stretch page's Kummer sheaf of (1 + y)/(1 − y), for the character Λ. So, geometrically, G is the stretch page's hypergeometric sheaf of type (2, 1), with upstairs characters 1, 1. It is pulled back by a scaling of n and twisted by L_ψ(±n/δ), which is lisse on A¹. Hence at 0, G has a single unipotent Jordan block, as the stretch's sheaf does (Katz, *ESDE*, 8.4.2).
3. *Its monodromy contains SL(2).* This is as on the stretch page. G is pure, so the identity component of its geometric monodromy group is semisimple (Deligne, Weil II, 1.3.9). The unipotent block at 0 has infinite order, so that identity component is SL(2). A functional equation follows too. det G is lisse on G_m and trivial on the inertia at 0 and at ∞, so it is geometrically constant. Hence K_λ(n)/conj K_λ(n) is the same at every n with K ≠ 0 (checked, section B).
4. *The count.* G_j = Sym^2j(G) ⊗ det(G)^(−j) is lisse on G_m, pure of weight 0, of rank 2j + 1, with trace U_2j(cos θ_n) at n.
   - Under SL(2) it is irreducible and nontrivial, so H²_c = 0. On the affine curve, H⁰_c = 0.
   - By the Grothendieck–Ogg–Shafarevich formula, dim H¹_c = Swan_0 + Swan_∞ = Swan_∞(G_j). At ∞, G_j is the sum over i = −j, …, j of L_ψ(2in/δ) ⊗ (tame). L_ψ(2in/δ) is wild exactly when p does not divide i. That leaves 2j + 1 − (2⌊j/p⌋ + 1) = 2j − 2⌊j/p⌋ pieces, each with Swan conductor 1.
   - By Deligne, H¹_c has weights at most 1. By the Lefschetz trace formula, Σ_n U_2j(cos θ_n) = −tr(Frobenius | H¹_c). □

The same count holds on the stretch face, in every characteristic (its Theorem 2). The run checks Theorem 2′ in two ways:
- the bound itself, at 23 sizes up to 10 007, for every character and j ≤ 16. The worst ratio to (2j − 2⌊j/p⌋)√q is 0.571.
- the exact L-functions of the turn's fixed state over F_3, for j = 1 to 9, from the exact sums over 14 field sizes. Each has dimension exactly 2j − 2⌊j/3⌋. One eigenvalue has weight −2j (the unipotent block), 2⌊j/3⌋ + 1 have weight 0 (the tame pieces at ∞), and the rest have weight 1.

### Theorem 3′ (the limit)

Let M_λ = Σ_{n ≠ 0} |K_λ(n)|/((q − 1)√q), the mean of |2 cos θ_n|. Theorem 2′ bounds every rung just as the stretch page's Theorem 2 does, so the stretch page's Theorem 3 applies word for word: M_λ → 8/(3π), uniformly in λ. The share, ((1 + (q − 1)√q M_λ)/q − 1)/(√q − 1), has the same limit.

### Theorem 4′ (every size from 59)

*The bar.* A Hecke state beats the Haar mean when M_λ > T′_q = (q·E S − 1)/((q − 1)√q). By Wendel's inequality (stretch page, Theorem 4), E S < √(2(q + 1)/π). So T′_q < √(2/π)·√(q(q + 1))/(q − 1), which is the quantity the stretch page's certificate beats. The turn's bar is a little higher than the stretch's, since it subtracts 1 rather than 3. At 10 800 the bars are 0.79797603 and 0.79797424, and both are below 0.79799539, the bound there.

*The certificate.* The stretch page's minorant P has degree 32, a_0 = 0.84187929 and C = Σ(2j + 1)|a_2j| = 4.55626286. It gives M_λ ≥ a_0 − C√q/(q − 1). At q₁ = 10 800, `certify_turn.py` checks again, in exact rationals, that P < |t| on [−2, 2] and that a_0 − C√q₁/(q₁ − 1) = 0.79803257 > 0.79799539. The left side grows with q and the right side falls. So every Hecke state beats the Haar mean at every odd q ≥ 10 800. □

*Below 10 800: the survey.* `hecke_formula_survey.py` computes S for every Hecke state at every odd prime power up to 10 999: 1 375 sizes, one character per orbit of s ↦ −s and s ↦ ps. Below 1 000, its count of losing states and its smallest ratio match the eigenvector surveys at all 184 sizes. Losing states appear at 11 sizes, 30 states in all. They come in mirror pairs, and at 9 and 25 in Frobenius orbits of 4:

| q | losing states | smallest S / Haar mean |
|---|---|---|
| 3 | 2 | 0.9920 |
| 5 | 2 | 0.9953 |
| 7 | 2 | 0.9753 |
| 9 = 3² | 4 | 0.9901 |
| 11 | 2 | 0.9939 |
| 13 | 2 | 0.9784 |
| 17 | 4 | 0.9957 |
| 19 | 4 | 0.9733 |
| 25 = 5² | 4 | 0.9777 |
| 29 | 2 | 0.9916 |
| 53 | 2 | 0.9947 |

No size from 59 to 10 999 has a losing state. The closest calls past 53 are 1.0111 at 71, 1.0135 at 67 and 1.0141 at 59. The deepest loss is 0.9733, at 19. Over all sizes, the worst state sits at 8/(3π) − c/√q with c at most 0.520 (at 8 677). The stretch face's largest c is 0.538.

*On qutrits*, both faces side by side:

| qutrits | q | stretch: states that lose | stretch: smallest S / Haar mean | turn: states that lose | turn: smallest S / Haar mean |
|---|---|---|---|---|---|
| 1 | 3 | 0 of 1 | 1.1111 | 2 of 3 | 0.9920 |
| 2 | 9 | 3 of 7 | 0.8998 | 4 of 9 | 0.9901 |
| 3 | 27 | 6 of 25 | 0.9920 | 0 of 27 | 1.0069 |
| 4 | 81 | 0 of 79 | 1.0110 | 0 of 81 | 1.0299 |
| 5 | 243 | 0 of 241 | 1.0329 | 0 of 243 | 1.0392 |
| 6 | 729 | 0 of 727 | 1.0444 | 0 of 729 | 1.0513 |
| 7 | 2 187 | 0 of 2 185 | 1.0519 | 0 of 2 187 | 1.0544 |
| 8 | 6 561 | 0 of 6 559 | 1.0577 | 0 of 6 561 | 1.0582 |

From 9 qutrits (19 683) on, the certificate covers both faces. From 2 qutrits on, the turn's smallest ratio is above the stretch's at every size.

## Checks (all pass)

- **A. Theorem 1′, state by state.** At 17 sizes from 3 to 289, primes and prime powers, each eigenvector of the chirp has its S from its own Wigner function. Its eigenvalue names its character. The formula agrees to 3.6·10^(−14) at worst. The torus generator is the chirp's at every size, and the eigenvalue labels are exact.
- **B. Exact identities, every character, at 20 sizes up to 2 187.** These are |K(0)| = 1, Pythagoras (Σ_{n ≠ 0} |K|² = q² − 1), rung 1 (= 1 − 1/q), the functional equation (K/conj K constant over n) and the symmetries S(s) = S(−s) = S(ps). The worst error is 1.5·10^(−12).
- **C. The fixed state.** At 14 sizes, K = ±K(1, n²/(4d)) with one sign. The coin identity holds, and the Legendre values agree with the stretch page's exact fractions at 1, 2, 3, 4 and 6 qutrits.
- **D. The bound of Theorem 2′.** At 23 sizes up to 10 007, for every character and j ≤ 16, the worst ratio is 0.571 against (2j − 2⌊j/p⌋)√q and 0.489 against (2j + 1)√q.
- **The dimension count.** The exact L-functions of the turn's fixed state over F_3 have the predicted dimensions and weights for j = 1 to 9 (`turn_lfunction.py`). Rung 1 is exact at all 14 field sizes: 1 − 3^(−n) for odd n and −1 − 3^(−n) for even n, where −1 is a square and the sheaf takes the Legendre state's values.
- **The certificate**, re-run at 10 800 in exact arithmetic (`certify_turn.py`).
- **The survey.** |K(0)| = 1 at every size. Below 1 000 it agrees with both eigenvector surveys at all 184 sizes, in the count of losing states and in the smallest ratio to 2·10^(−6). There are no near-ties (|ratio − 1| < 10^(−9)).
- **The fields.** `../threshold/fieldp.py` builds each field from an explicit p and k. One power table certifies both that the polynomial is irreducible and that the chosen element generates F_q^*. Nothing is factored.

## Dead ends and corrections

- **3 qutrits.** `EXPECTATION.md` expected the turn to lose at 27. It does not: its smallest ratio is 1.0069. It does lose at 25 and 29, so 27 is a lucky size for the turn, not its threshold.
- **The first survey draft factored q.** It was rewritten to take each field as an explicit p and k.
- **The first look's guess at why the turn wins sooner pointed the wrong way.** It said the stretch's axes carry tiny Wigner values, a correction of order 1/q. But the axes are why the stretch's formula has 3 where the turn's has 1, and that adds 2/q to the stretch's S, not the turn's. The head start comes from rung 1 instead (The coin, above).
- **Nothing in the proof runs failed.** Every check passed on its first run.
- **Not covered.** The 2-dimensional eigenspace of each split torus, where an eigenstate is not one line. **Done since (2026-12-29):** [`../edge/EDGE_RESULT.md`](../edge/EDGE_RESULT.md) gives every state in it an exact Σ|W| and finds the best one.

## Is it new?

It is a small extension of known work, like the stretch page: one more sentence for the §13 entry of CONTRIBUTIONS.md, not a new entry.

- **Mittermeier** (Zenodo 10.5281/zenodo.25422439) covers one qudit of prime size and the torus-*fixed* states of both tori, with Kloosterman forms, and compares their mana with random states'. At p ≡ 3 (mod 4), with d = −1, the non-split form there reads K(1, −n²/4)/(p(p + 1)), which is Theorem 1′, step 5 (read from the paper's text on 2026-12-29). The other torus eigenvectors are bounded there only numerically, at 7, 11 and 13.
- **Katz** (2012, "Rigid local systems and a question of Wootters") proved the semicircle law for the amplitudes of the MUB-balanced states, the non-split torus's fixed vectors.
- **Kurlberg and Rudnick** defined the Hecke eigenstates (Duke Math. J. 103, 2000) and studied the distribution of their matrix elements over states. **Gurevich and Hadani** proved the sharp bound on those matrix elements, which here is the Weil bound |K| ≤ 2√q.
- **Laumon** (local Fourier transform) and **Katz** (hypergeometric sheaves) supply the sheaf theory. Nothing in Theorem 2′ is new as sheaf theory.

What this adds:
- (a) every Hecke state, not only the fixed one, at every odd prime power, many qutrits included;
- (b) one proof for both faces: the turn's sheaf is the stretch's, rescaled and twisted, with exact contrasts between them (rung 1, the constant, the Kloosterman split);
- (c) explicit sizes from which every state beats random: 59 for the turn, 79 for both faces together, 3 qutrits for the turn and 4 for both.

(a) and (c) are the parts not found in the literature checked. (b) is a short computation once the stretch page exists.

## Literature checked (2026-12-29)

- Kurlberg and Rudnick, "Hecke theory and equidistribution for the quantization of linear maps of the torus", Duke Math. J. 103 (2000) 47–77, arXiv:chao-dyn/9901031 (its abstract, for the definition).
- The stretch page's list, unchanged: Mittermeier; Katz (1988, 1990, 2012); Kurlberg and Rudnick, arXiv:math/0302277; Gurevich and Hadani, arXiv:math-ph/0404074; Wilson and White, arXiv:2011.13937.
- Ramya and Prakash, "Wigner Negativity and the Shape of a Quantum State", arXiv:2612.42029 (25 December 2026). It treats qudits of odd prime dimension and the topology of their negativity. It has no torus or Hecke states and no thresholds against random states, so there is no overlap. Read from its abstract and its text; part of the middle was read only in summary.
- Web searches for Hecke eigenstates or cat-map eigenstates together with Wigner negativity, mana or nonstabilizerness, and for non-split torus eigenvectors together with Wigner negativity and Kloosterman sums, found nothing closer.
- OpenAI's public math release (github.com/openai/math), checked again on 2026-12-29. It is now a Lean library with an index of preprints. Its Hecke items are Hecke L-functions and Hecke eigensheaves. Its index never mentions Wigner functions, Kloosterman sums, the Weil representation, cat maps or qudits.

## Run it

From this folder, with numpy, scipy, sympy and mpmath:

- `python -I -B -X utf8 hecke_proof.py` (about a minute)
- `python -I -B -X utf8 turn_lfunction.py` (a few minutes)
- `python -I -B -X utf8 certify_turn.py` (a few minutes)
- `python -I -B -X utf8 hecke_formula_survey.py 10999 hecke_formula_survey_out.txt` (about 23 minutes)
- `python -I -B -X utf8 rung1_gap.py` (seconds)

All of them run at below-normal priority. `FIRST_LOOK.md` lists the eigenvector surveys, which the survey checks against.
