# Every odd prime: which tori win. Proved (2026-12-30)

Exploration on Brayden's request ("yes, push it and keep going", 2026-12-30). This is not a sealed round. Theorems C and C′ ([`../cycles/THEOREM_C.md`](../cycles/THEOREM_C.md)) sorted the tori of n qutrits. This page does the same for n qudits of any odd prime size p. The expectation was written first: [`EXPECTATION.md`](EXPECTATION.md).

## What stands

Write S = Σ|W| for the sum of the absolute Wigner values of a pure state of n qudits of size p, H(pⁿ) for its Haar-random mean, and ρ = S/√q for a one-line state of a block of size q.

The types are the same as for qutrits: signed cycle types, T(n) of them on n qudits (2, 5, 10, 20, 36, 65, 110 and 185 for n = 1 to 8). A cycle k+ is the split torus of SL(2, F_{p^k}) on a block of k qudits (the stretch face); k− is the non-split torus (the turn face). Theorem C's product rule holds for every odd p: a type's one-line eigenstates are the products of its cycles' one-line states, and S multiplies.

The single cycles are settled by the face pages. For p ≥ 5, a block of size q has a losing state on the stretch face exactly at q = 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 37, 41, 43, 47, 49, 61 and 73 (the **stretch list**). On the turn face it is exactly at q = 5, 7, 11, 13, 17, 19, 25, 29 and 53 (the **turn list**).

1. **Only qutrits carry a passenger (Theorem D(a)).** Take any prime p ≥ 5 and any n. The types whose every one-line eigenstate beats the Haar mean are exactly the single cycles: n+ when pⁿ is off the stretch list, n− when it is off the turn list. No type of two or more cycles qualifies. At p = 3 one strange qutrit can ride along with a big cycle and keep every state winning (Theorem C). No block of any larger prime can.
2. **Every eigenvector (Theorem D(b)).** For p ≥ 5, exactly one torus has every eigenvector beating the Haar mean: the Coxeter torus n−, the cyclic torus of order pⁿ + 1, when pⁿ is off the turn list. Otherwise no torus does. So for p ≥ 5 it holds at every n ≥ 3. At n = 2 it holds for every p ≥ 7. At n = 1 it holds for p = 23, 31, 37, 41, 43, 47 and every prime from 59 on.
3. **The sorting from 5 qudits on (Theorem D(c)).**
   - **p ≥ 7:** exactly two types have every one-line eigenstate winning, n+ and n−. Every other type has every one-line eigenstate losing.
   - **p = 5:** the same two win, and exactly two types are mixed: (n−1)+ 1− and (n−1)− 1−, a big cycle beside the one-ququint turn torus. Every other type has every one-line eigenstate losing.
     - From 7 ququints on, the winners in each mixed type are exactly the states that carry the best ququint state: two fifths of them.
   - Compare p = 3 (Theorem C′, from 8 qutrits on): four types win, and the same two kinds of type are mixed.
4. **The passengers.** A big cycle's states approach 8/(3π), and the Haar mean approaches √(2/π). So a small block can ride along only if one of its states has ρ above √(2/π)/(8/(3π)) = (3/8)√(2π) = 0.9400. Over all odd primes, only these one-qudit torus states clear that bar:
   - **The strange qutrit**, ρ = 0.962250. It is the only one-line state of the qutrit torus 1+, so it carries every state of a big cycle.
   - **A pair of ququint states**, ρ = 0.945121 (S = 2.11335444670113), in the one-ququint turn torus. That torus also holds three weaker states, with S = 1.98885 once and 1.86614 twice. So only some states of the type win: an edge, not a passenger for every state.

   From p = 7 on, the largest ρ of any one-qudit torus state is 0.928479 (at p = 7).
5. **The passengers are the most magic one-qudit states (an observation).**
   - The strange state has the largest mana found for a qutrit, log(5/3), tied with one other state. Jain and Prakash (2020) credit Veitch, Mousavian, Gottesman and Emerson (2014) with this ([`../../README.md`](../../README.md), round 2).
   - The ququint pair is Jain and Prakash's most magic ququint state. Its mana is arsinh(3 + √5) − ln 5, which Mittermeier proved maximal over all ququint states in December 2026 ([`../../diagonal_optimum/OPTIMUM.md`](../../diagonal_optimum/OPTIMUM.md)).
     - The repository had already found this state among the turn torus's states ([`../../README.md`](../../README.md), round 8).
     - Here S = 2.11335444670113 = (3 + √5 + √(15 + 6√5))/5 to all 15 digits printed, and their other two values match the other two states here.

   So in both dimensions the states that can ride along are the most magic one-qudit states on record. Nothing in the proof uses this.
6. **The edge at small n, exactly** (Parts 5 and 6 of [`theorem_d.py`](theorem_d.py)). For p ≥ 7 the mixed types of two or more cycles are few:
   - **p = 7:** n = 2, 3 and 4 only (table below).
   - **p = 11:** 1− 1− (n = 2) and 2− 1− (n = 3) only.
   - **p = 17, 19 and 41:** 1− 1− at n = 2 only.

   Every other prime has no mixed type of two or more cycles at any n.
7. **A floor for ququint cycles.** Every one-line state of a cycle on 9 or more ququints has ρ ≥ 0.8448072 ([`ququint_minorant.py`](ququint_minorant.py)). The floor uses the first rung exactly: by Parseval, Σ(t² − 1) is −1 − 1/q on the stretch face and 1 − 1/q on the turn face, for every state. If every rung is merely bounded, no polynomial up to degree 256 starts at 5⁹.

**p = 5**, counting types by kind (all win / mixed / all lose):

| ququints | types | all win | mixed | all lose | mixed types of two or more cycles |
|---|---|---|---|---|---|
| 1 | 2 | 0 | 1 | 1 | — |
| 2 | 5 | 0 | 3 | 2 | 1− 1− |
| 3 | 10 | 2 | 3 | 5 | 2+ 1−, 2− 1−, 1− 1− 1− |
| 4 | 20 | 2 | 4 | 14 | 3+ 1−, 3− 1−, 2− 2−, 2− 1− 1− |
| 5 | 36 | 2 | 2 | 32 | 4+ 1−, 4− 1− |
| 6 | 65 | 2 | 2 | 61 | 5+ 1−, 5− 1− |
| 7 | 110 | 2 | 2 | 106 | 6+ 1−, 6− 1− |
| 8 | 185 | 2 | 2 | 181 | 7+ 1−, 7− 1− |
| n ≥ 9 | T(n) | 2 | 2 | T(n) − 4 | (n−1)+ 1−, (n−1)− 1− |

How many one-line states win in the two edge types at p = 5:

| ququints | (n−1)+ 1− | (n−1)− 1− |
|---|---|---|
| 2 | 0 of 15 | 8 of 25 |
| 3 | 12 of 115 | 19 of 125 |
| 4 | 108 of 615 | 138 of 625 |
| 5 | 794 of 3115 | 944 of 3125 |
| 6 | 5966 of 15615 | 6050 of 15625 |
| 7 on | exactly 2/5 | exactly 2/5 |

**p = 7:**

| qudits | types | all win | mixed | all lose | mixed types of two or more cycles |
|---|---|---|---|---|---|
| 1 | 2 | 0 | 2 | 0 | — |
| 2 | 5 | 1 | 4 | 0 | 1+ 1+, 1+ 1−, 1− 1− |
| 3 | 10 | 2 | 5 | 3 | 2+ 1+, 2+ 1−, 2− 1−, 2− 1+, 1+ 1+ 1+ |
| 4 | 20 | 2 | 2 | 16 | 3+ 1+, 3− 1+ |
| n ≥ 5 | T(n) | 2 | 0 | T(n) − 2 | — |

At p = 11 the kinds are (0, 2, 0) at n = 1, (2, 1, 2) at 2, (2, 1, 7) at 3, then (2, 0, T(n) − 2). At p = 13 they are (0, 2, 0) at n = 1, then (2, 0, T(n) − 2).

## The proof

**Step 1: the product rule, at every odd p.** The four facts of Theorem C's step 1 are stated for any odd prime: Carter's classification of maximal tori, Gross's result that Clifford unitaries carry phase-point operators to phase-point operators, the splitting over orthogonal blocks (Schur's lemma), and Gurevich and Hadani's self-reducibility. [`structure_check_p.py`](structure_check_p.py) checks the rule directly at p = 3 (n ≤ 3, again), 5 (n ≤ 4), 7 (n ≤ 3), 11 and 13 (n ≤ 2).
- It builds every type as symplectic matrices, and builds their Clifford unitaries from scratch.
- It finds the joint eigenspaces and computes Σ|W| from the n-qudit Wigner function itself. Each type is also done conjugated by a random symplectic matrix.
- Over 170 cases the eigenspace dimensions are as predicted, and every one-line value equals the product of the block values to 7.4·10⁻¹³.

**Step 2: the criterion.** Let h_n = H(pⁿ)/p^{n/2}. By step 1:
- a type has every one-line state winning when the product of its cycles' smallest ρ is above h_n;
- it has every one-line state losing when the product of their largest ρ is at most h_n;
- otherwise it is mixed.

By Wendel's inequality h_n > √(2/π) = 0.797885, and h_n falls toward it.

**Step 3: the inputs.**
- **Computed blocks** ([`prime_blocks.py`](prime_blocks.py)): both faces of every p^k < 9500 with p ≥ 5, and of 5⁶, 5⁷, 5⁸, 7⁵, 7⁶, 11⁴ and 13⁴. That is 2428 blocks, with the smallest and largest S of each. Where the face pages' surveys reach (q ≤ 10 999), all 2414 smallest values agree with them to six decimals.
- **The ceiling** (Theorem C′'s, degree 48): every one-line state of a block of size q has ρ ≤ X(q) = b0 + C′/√q + 3/q^{3/2}, with b0 = 0.8507297 and C′ = 4.0871846. Here X(9500) = 0.892667, and X(9500)² = 0.796854 < √(2/π).
- **The floor** for ququint cycles of length ≥ 9 (step 8).

**Step 4: (a).** Every block's smallest ρ is at most 0.892667. The computed ones are at most 0.848057 (5⁸, turn face), and the rest are covered by the ceiling. So the worst states of any two cycles multiply to at most 0.796854 < √(2/π) < h_n. More cycles only lower the product, since every ρ is below 1. The single cycles are the face pages' theorems.

**Step 5: (b).** The corollary of Theorem C works for every p.
- A + cycle's plane E holds |0⟩. Beside any product eigenvector v of the other cycles, it gives an eigenvector with S ≤ p^{(n−1)/2} < √(2/π)·p^{n/2}, since 1/p < 2/π.
- A type with no + cycle has only one-line eigenspaces. By (a), only n− can have them all win.

**Step 6: the edge, at every prime.** Let σ_k be the largest ρ of a cycle of length k, on either face. It is computed (with a margin of 10⁻⁹), or else it is the ceiling X(p^k).
- **p ≥ 9500.** Every block has ρ ≤ X(9500), so every type of two or more cycles has every state losing, at every n.
- **p < 9500.** Choose a length K_p with X(p^{K_p})² < √(2/π), and call a cycle big when its length is at least K_p. Then:
  - two big cycles lose;
  - a big cycle beside one small cycle c loses unless X(p^{K_p})·σ_c ≥ √(2/π); call such a c exceptional;
  - a big cycle beside two or more small cycles loses, because X(p^{K_p}) times the largest product of two small σ's is below √(2/π);
  - types of small cycles alone lose from n = N_p on, where r^{N_p} < √(2/π) and r is the largest σ_k^{1/k} over small k;
  - every type below N_p is checked one by one.
- **Only p = 5 has an exceptional cycle**, among the 1175 primes from 5 to 9500. It is 1−, the one-ququint turn torus. At p = 5, K = 6 and N = 8. At p = 7, K = 7, N = 9, and there is none.

So for p ≠ 5 the edge is finite, and item 6 above lists all of it. For p = 5, the only types left from n = 8 on are (n−1)± 1−.

**Step 7: the ququint edge, at every n.** Write ρ₁ = 0.945121 for the best ququint state and ρ₂ = (1/5 + 4/√5)/√5 = 0.889443 for the next.
- *The other ququint states lose beside any block of 6 or more ququints.* Such a block has ρ ≤ X(9500), and X(9500)·ρ₂ = 0.79397 < √(2/π).
- *The best ququint state wins beside every state of a block of k ququints, for every k ≥ 6.* For k = 6, 7 and 8 the computed blocks show it: the closest is 6+ 1− at 7 ququints, whose worst winning state is at 1.0011 H. For k ≥ 9 the floor gives ρ ≥ 0.8448072, and 0.8448072·ρ₁ ≥ 0.798445 > √(2/π)·√(1 + 1/(5q)) ≥ h_{k+1}.

So both types are mixed at every n ≥ 3. From 7 ququints on, the winners are exactly the states carrying the best ququint state.

**Step 8: the floor.** As in Theorem 3 of [`../TORUS_RESULT.md`](../TORUS_RESULT.md), take an even polynomial P(t) = Σ a_2j U_2j(t/2) ≤ |t| on [−2, 2]. It bounds the mean of |t_n| from below, because each rung sum is at most (2j + 1)√q in size. That is Theorems 2 and 2′ of the face pages, for every j and in every characteristic. The first rung is exact by Parseval, so

  ρ ≥ ((q − 1)/q)·a0 − |a2|(1 + 1/q)/q − C₂/√q,   C₂ = Σ_{j≥2} (2j + 1)|a_2j|.

The right side rises with q.
- A linear program at q = 5⁹ gives a polynomial of degree 96, rounded to multiples of 2⁻⁴⁴.
- That t − P(t) > 0 on [0, 2] is proved exactly, twice: by Bernstein coefficients on 17 pieces, and by a Sturm count, which finds no roots.
- Its coefficients are a0 = 0.8479350, |a2| = 0.5101334 and C₂ = 4.3701985, and the bound at 5⁹ is 0.8448072.
- Bounding the first rung by 3√q instead, the best polynomial up to degree 256 reaches only 0.84388 at 5⁹, short of the 0.84422 needed.

## Checks (all pass)

- **A. The product rule** at five primes: 170 cases, above (`structure_check_p_out.txt`).
- **B. The blocks:** 2428 blocks; 2414 agree with the face pages' surveys (`prime_blocks_out.txt`).
- **C. The first rung, exactly:** on every one-line state of both faces in nine small fields (5, 25, 125, 625, 7, 49, 11, 121 and 169), 2256 states in all, the rung sum equals −1 − 1/q or 1 − 1/q to 1.1·10⁻¹³ (`ququint_minorant_out.txt`).
- **D. The floor:** Bernstein on 17 pieces, Sturm with no roots, and the inequality at 5⁹ in exact rationals (`ququint_minorant_out.txt`).
- **E. The proof** (`theorem_d_out.txt`): all seven parts hold, with no undecided type and no near-tie within 10⁻⁹. The ceiling is re-checked by Bernstein, and so is the floor.
  - The closest calls: among mixed types, the best state of 3+ 1+ at 7⁴ is at 1.0014 H. Among all-lose types, the best state of 1− 1− 1− 1− at 5⁴ is at 0.9996 H. That is four best ququint states, S = 19.94754 against H(625) = 19.95509. Three of them beat the Haar mean by 5.6%, but four fall short by 0.04%. In the ququint edge, the worst winning state of 6+ 1− at 5⁷ is at 1.0011 H.
  - The tightest exact margin is the ceiling's square, 0.796854 against 0.797885.

## The expectation, scored

1. **Structure: held.** 170 cases, to 7.35·10⁻¹³.
2. **The floor for (a): held.** The largest smallest-ρ for 2200 < q < 9500 is 0.844795 (p = 9041), below 0.85. Over all computed blocks it is 0.848057, at 5⁸, a size added later for the ququint edge.
3. **The edge at p ≥ 7: held in every part.**
   - p = 7 ends at n = 4, with 3± beside 1+.
   - p = 11 has exactly 1− 1− and 2− 1−; p = 13 has none.
   - Two-qudit edges occur only at 5, 7, 11, 17, 19 and 41, all below 100.
   - The risk did not come true: at p = 7, no cycle of length 4 to 6 carries the edge past n = 4.
4. **The edge at p = 5: held.** From n = 5 to 8 the mixed types of several cycles are exactly (n−1)± 1−. The fraction of winners reaches the best state's exactly at n = 7. The floor, which carries this to every n, was not forecast.

Claims (a) and (b): proved.

## Dead ends and limits

- **The first floor failed at 5⁹.** Bounding every rung by (2j + 1)√q, the best polynomial up to degree 256 gave ρ ≥ 0.84388 at 5⁹, against 0.84422 needed. At 5¹⁰ it would have worked, but then 5⁹ would have had to be computed, about seven hours. Using the first rung exactly moved the start to 5⁹, at degree 96.
- **The first run of theorem_d.py left the ququint edge open past the computed blocks, and did not say so.** It listed (n−1)± 1− only where the big block was computed (n ≤ 8) and reported no undecided types. Reading the output caught it. The floor closes it, and the script now checks n ≥ 10 explicitly.
- **Computed values carry the small cycles,** in floating point with a margin of 10⁻⁹. The closest calls are 0.9996 and 1.0011, far outside that margin.
- **The proof script's second run stopped on a name clash in the checking code.** A survey variable named `qm` hid the module imported under the same name. The module is now imported as `qfloor`, and the mathematics did not change. It is recorded here because a failure printed by a proof script has to be explained, not hidden.
- **Not covered: which vectors of the multi-line eigenspaces win,** as in Theorem C.
- **The match with Jain and Prakash is by value.** Their Section 4 and tables were read only through a fetched summary; the text read word for word covers their abstract and Sections 1 and 2. Their order-6 element matches, since every element of order 6 in SL(2, F₅) generates a non-split torus. All three of their values agree with ours, and the closed forms agree to 15 digits.

## Is it new?

It is a modest extension of Theorems C and C′: one more sentence for the torus row of CONTRIBUTIONS.md (At the research frontier), not a new entry.

Not new:
- the one-ququint values: Jain and Prakash (arXiv:2003.07164, Phys. Rev. A 102, 042409, 2020), with the maximum proved by Mittermeier (Zenodo 10.5281/zenodo.25420756, 2026);
- the structure: Gurevich and Hadani (arXiv:math/0612765).

What this adds:
- (a) for every odd prime p ≥ 5 and every n, no type of two or more cycles has every one-line eigenstate beating random; only qutrits can carry such a passenger;
- (b) the Coxeter torus is the only torus with every eigenvector beating random, at every odd prime, with the exact exceptions;
- (c) the sorting into three kinds for every n ≥ 5 at every odd prime;
- (d) the ququint edge at every n, with exactly two fifths winning from 7 ququints on;
- (e) a floor that uses the first rung exactly.

None of these turned up in the literature checked.

## Literature checked (2026-12-30)

- **Jain and Prakash**, arXiv:2003.07164. Their abstract and Sections 1 and 2 were read word for word; Section 4 and Tables 1 and 2 only through a fetched summary. Search listings confirm their numerical maximum for a ququint, arsinh(3 + √5) − log 5, which they conjectured to be the maximum.
- **Erew and Goldstein**, arXiv:2512.19657 (search listings only). States fixed by finite Clifford subgroups extremize mana and other measures of magic; they single out non-degenerate eigenstates of Clifford operations. Their mana claim is a conjecture from numerics. In what was seen there is no Haar comparison and no classification of tori.
- **Web searches** found nothing combining these:
  - mana and Wigner negativity of eigenstates of maximal tori of the Clifford group on many qudits;
  - the magic of eigenvectors in the Weil representation of Sp(2n, F_p);
  - the magic of Hecke eigenfunctions of cat maps.
- **github.com/openai/math**: no hits for "ququint", "Wigner negativity", "non-split torus" or "Hecke eigenstate". "mana" matched only unrelated words (journal DOIs, "manageable").
- The lists in the face pages and in THEOREM_C.md, unchanged.

## Run it

From this folder, with numpy, scipy, sympy and mpmath, in this order:

- `python -I -B -X utf8 structure_check_p.py` (about 5 minutes)
- `python -I -B -X utf8 prime_blocks.py` (about 50 minutes; writes `prime_blocks_summary.txt`)
- `python -I -B -X utf8 ququint_minorant.py` (about 70 seconds; writes `ququint_minorant_coefficients.txt`)
- `python -I -B -X utf8 theorem_d.py` (about a minute)

All run at below-normal priority. Each field is built from an explicit p and k by `../threshold/fieldp.py`. Primes come from sympy's `primerange`, and nothing is factored.
