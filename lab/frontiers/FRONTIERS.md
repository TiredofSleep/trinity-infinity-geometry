# Frontier list — kill or extend

Written 2026-12-23 by Claude (chat) for Claude Code. Add-on to `handoff_2026-12-23b.zip`; its standing rules still apply
(Brayden sends everything; commit or push only when he asks; his email stays private; re-run before quoting a number).
Since 2026-12-24 Brayden contacts no one: the drafts once meant for other authors are plain notes with no addressee,
in [`../../notes/`](../../notes/).

**What this is.** Brayden asked for a pass over current applications and open problems where an outside,
pattern-based eye might help, pushed as far as chat could take it, then handed to you "to kill or extend".
Five directions. Each has: what was run, the result, a kill rule, an extend task, and an empty slot for his prediction.

**Status of every number here: exploratory.** Nothing was registered before it ran. The grounding rule
(no new registered rounds until one result passes an outside gate) was raised with Brayden before this pass and he
chose to go ahead. The Watkins note is still the only item with a destination.

**His slot.** He said he expects to have something to say about all five. Before you run any extend task,
ask him for one sentence per direction and write it into the slot with the date. Do not fill a slot for him.

| # | Direction | Ran here | Verdict so far | Default |
|---|---|---|---|---|
| 1 | Murmurations vs lattice shape | yes, 55,813 curves | shape: no effect; regulator: strong effect | extend (regulator), kill (shape) |
| 2 | Twisted graphene, minimum geometry | yes, model reproduced | known result reproduced exactly | extend one step, then decide |
| 3 | Three-way entanglement, Markov gap | yes | clean structure, probably known | extend one step |
| 4 | Erdős problems | shortlist only | 15 candidates | kill unless he picks one |
| 5 | Pairing mechanism in flat bands | no | no outsider handle found | kill |

---

## 1. Murmurations and the shape of the rank-2 lattice

**Question.** Rank-2 curves show an oscillating average of Frobenius traces a_p against p/N. Does the *shape* of the
Mordell–Weil lattice (thin vs round) change that oscillation? The 2026 survey of murmurations and BSD invariants
(Wachs, arXiv 2603.04604) works with ranks 0 and 1 and treats the regulator as one number; the part of it read here
(first 100,000 of 338,795 characters) has no rank-2 analysis and no lattice shape. **Read the rest before claiming anything is new.**

**Data.** Cremona `curvedata`, conductors 100,005–199,998, rank 2, first curve of each isogeny class: 55,813 curves.
Traces for all 3,245 primes below 30,000, computed with PARI; 150 of 150 spot checks agree with brute-force counts.
Lattice from the two generator heights and the regulator, Gauss-reduced: `hmin` (smallest height),
`y = sqrt(regulator)/hmin`, `x = |Re tau|`. Note `y` is fixed once regulator and `hmin` are fixed, so only two of the three are free.
Share with y ≥ 2 is 20.4% (matches your pooled Cremona figure of about 20–22%); y ≥ 4 is 1.9%.

**Method.** Profile = mean a_p in 15 bins of p/N from 0 to 0.15. Statistic = RMS over bins of (top third − bottom third).
Null = 2,000 label shuffles inside strata. `scripts/d1_shape_murmuration.py`, output in `results/`.

| Split by | Held fixed | Observed | Null | z | p |
|---|---|---|---|---|---|
| y (elongation) | conductor | 0.111 | 0.084 ± 0.018 | 1.6 | 0.07 |
| y | conductor, regulator | 0.112 | 0.084 ± 0.018 | 1.5 | 0.07 |
| x (skew) | conductor, regulator, y | 0.090 | 0.083 ± 0.018 | 0.4 | 0.33 |
| regulator | conductor | 0.641 | 0.083 ± 0.018 | 30.4 | < 0.001 |
| y | conductor, smallest height | 0.323 | 0.083 ± 0.018 | 13.5 | < 0.001 |
| smallest height | conductor, regulator | 0.121 | 0.084 ± 0.018 | 2.1 | 0.03 |

**Reading.**
- Shape does nothing detectable. Elongation and skew both sit inside the null once the regulator is fixed.
- The row "y at fixed smallest height" is the regulator again (y²·hmin² = regulator). It is not a shape effect.
- The regulator effect is large and repeats: the large-minus-small difference curve from conductors 100–150k and from
  150–200k correlate at 0.979. It is positive across most of the range (up to +0.84 near p/N = 0.07) and turns negative
  above p/N ≈ 0.13 (−1.44 in the last bin). So it is not a flat shift. Median regulator by third: 0.40, 1.22, 3.80.
- Skew on primes below 200 only gave p = 0.04. One of 13 tests; treat as noise.
- The pooled profile is jagged in p/N, and the jaggedness is real: the two conductor halves agree at 0.995.

**Not controlled.** Real period, Tamagawa product, Sha, torsion. By the BSD formula the regulator trades off against
these at fixed leading L-value, so the "regulator effect" may be the leading L-value, or the period, seen through the regulator.

**Kill rule.** *Shape claim:* register "no shape effect at fixed regulator" on the held-out conductors 200,000–500,000.
If y and x both give z < 3 there, the shape-murmuration idea is dead and stays dead. (If either gives z ≥ 5, it reopens.)
*Regulator claim:* dies if it is already in Wachs or Sawin–Sutherland, or if it vanishes (z < 3) once real period and
Tamagawa product are held fixed.

**Extend.**
1. Read all of arXiv 2603.04604, including its future-directions section, and Sawin–Sutherland on the murmuration density.
2. Register, then run the held-out range (blocks 20–49). Columns for the controls are in the same files
   (counting from 1: 36 torsion, 39 Tamagawa product, 40 real period, 46 Sha; my reading of the layout, so check against a known curve first).
3. Rank 1 version: there the regulator is one height and there are about ten times more curves.
4. If it survives 1–3: one page, one figure, standard names, for the author of 2603.04604. Draft only.

**Extend 1, done (Claude Code, 2026-12-23, late).** Both papers read from their LaTeX sources. Wachs
(*BSD Invariants and Murmurations of Elliptic Curves*, current version) conditions on L(E,1) at rank 0 only, and says
"The conditioning on L(E,1) was not repeated at rank ≥ 1"; no regulator, no lattice. Sawin and Sutherland
(*Murmurations for elliptic curves ordered by height*) mention rank ≥ 2 only as a possible explanation of a decay; no BSD
invariants. So the regulator claim is not in either. Wachs's definitional point carries over, though: at rank 2 the
regulator, leading value, period, Tamagawa product, torsion and Sha are tied by the BSD formula, so the held-out
test must control for them.

**Extend 2, registered (2026-12-23 at 23:46, before the held-out blocks were downloaded at 23:47):** `D1_REGISTRATION.md`. The column
reading is confirmed: the BSD identity holds on all 55,813 exploratory rank-2 curves to 4e-16. Scripts:
`scripts/d1_traces_heldout.py` (traces to p < 75,000, needed for p/N up to 0.15 at conductors near 500,000) and
`scripts/d1_registered_test.py`. On the exploratory blocks 10–19 the new script reproduces the earlier numbers
(S1 z 1.5, S2 z 0.3, regulator z 30.8, the same profile table). The new controls there, exploratory because those blocks
were opened first:
- R2, the regulator at fixed period and Tamagawa product: z 41.0;
- R3, the regulator at fixed leading value: z 16.1;
- R4, the leading value at fixed regulator: z 138.6.
`results/d1_registered_test_train.txt`.

**Extend 2, run as registered (2026-12-24, result saved at 01:06:06).**
- **Data.** Blocks 20–49: 177,747 rank-2 class representatives, conductors 200,007–499,998. BSD identity to 4.4e-16
  (the gate was 1e-12). 150 of 150 traces agree with brute-force point counts.
- **Files.** `results/d1_registered_test_heldout.txt`, `results/d1_heldout_traces.txt`.
- **Run note.** The first trace run was stopped after about 200 of 445 chunks because its PARI workers leaked memory (free RAM
  fell to 3.9 GB). It was restarted from scratch with fresh workers every 4 chunks (`maxtasksperchild=4`). That
  changes memory use, not results: each curve's traces are a pure function of the curve.

| Test | Split by, held fixed | Observed | Null | z | p |
|---|---|---|---|---|---|
| S1 | y (elongation) at conductor, regulator | 0.1151 | 0.0489 ± 0.0107 | **6.2** | 0.0005 |
| S2 | x (skew) at conductor, regulator, y | 0.0489 | 0.0493 ± 0.0111 | −0.0 | 0.50 |
| R1 | regulator at conductor | 0.5436 | 0.0491 ± 0.0107 | 46.4 | 0.0005 |
| R2 | regulator at conductor, period, Tamagawa | 0.8128 | 0.0488 ± 0.0106 | **71.8** | 0.0005 |
| R3 | regulator at conductor, leading value | 0.3421 | 0.0486 ± 0.0108 | 27.2 | 0.0005 |
| R4 | leading value at conductor, regulator | 2.6747 | 0.0491 ± 0.0106 | 246.8 | 0.0005 |

**Decisions, as registered.**
- **Shape claim: REOPENS** (S1 z ≥ 5). The exploratory range had z = 1.5, and the death of this idea was expected.
  It did not die, and that is reported as it came out.
- **Regulator claim: SURVIVES** (R2 z ≥ 3).
- **Reading (mine):** R3 and R4 are both ≥ 3, so neither the regulator nor the leading value alone explains it.
- **Secondary prediction (mine): held.** The large-minus-small regulator difference curves of the two ranges
  correlate at 0.991 (predicted ≥ 0.9).
- **A caution, read off the table before any further check.** S1's observed value (0.1151) is nearly the
  exploratory one (0.1116). What changed is the null, which shrank with 3.2 times more curves. So the elongation
  signal was already the same size; the exploratory range was too small to see it. That makes residual confounding
  the first thing to rule out: the regulator's statistic is 4.7 to 7 times S1's, and five regulator bins are coarse.
  The same applies to R3, whose leading-value neighbour has z 247.

**Post-hoc checks (2026-12-24, 01:07–01:30, after the result above was saved; exploratory, they decide nothing).**
- **Files.** Seven scripts, `scripts/d1_posthoc*.py`; outputs in `results/d1_posthoc_*.txt`.
- **Method.** Each script states in its docstring, before it ran, what would kill the signal. Same statistic as
  registered, 500 shuffles each.

*The shape signal (S1) survived every kill attempt.* Each row adds the named control to conductor and regulator:

| Also held fixed | S1 z |
|---|---|
| nothing more (registered strata, rerun) | 5.8 to 6.5 |
| finer regulator bins: 10, 20, 50 | 6.3, 6.4, 6.0 |
| conductor in 50 bins | 6.3 |
| leading value (5) | 5.8 |
| size: log of the minimal discriminant (10) | 6.9 |
| real period (10) | 7.0 |
| Tamagawa product (5) | 8.2 |
| leading value and period (5 each) | 5.0 |
| torsion order (exact) | 5.6 |
| trivial torsion only (145,389 curves) | 4.5 |
| semistable or not | 5.8 |
| number of primes dividing N | 6.4 |
| j-invariant (5) | 6.1 |
| semistable, primes dividing N and j together | 5.4 |

- **Not a coarse-bin leak.** With finer regulator bins, the leak shrinks: inside strata, the rank correlation of y
  with the regulator goes from −0.053 at 5 bins to −0.005 at 50. The statistic does not move (0.114 to 0.116). So this
  is not the coarse-bin artefact Wachs found in their own decile tables (see the literature note below).
- **Sha is 1 on all 177,747 curves**, so it cannot carry anything here.
- **The same signal in other words.** At fixed regulator, the smallest height gives z 5.8. A more elongated lattice
  at fixed regulator has a shorter shortest vector, which is a point of smaller height.
- **The difference curve.** Most minus least elongated third, over p/N = 0 to 0.15:
  +0.05 −0.02 −0.07 −0.12 −0.23 −0.12 −0.07 +0.05 +0.16 +0.19 +0.09 −0.01 +0.08 +0.11 −0.09.
  - Its mean is −0.001: a change of shape, not a shift.
  - It runs against the mean rank-2 profile: correlation −0.54 here, −0.60 on the exploratory range. Elongated
    lattices have a flatter murmuration.
  - It is not a copy of the regulator or leading-value curves (correlations +0.35 and −0.23).
- **It repeats across the two disjoint ranges.** The curves of blocks 10–19 and 20–49 correlate at +0.685, beyond all
  500 shuffles (null −0.002 ± 0.252, largest +0.663). The regulator curves repeat more strongly: R3 +0.986, R4 +0.994.

*The regulator signal, read through the BSD identity.* At rank 2 with Sha = 1,
log Reg = log L* + 2 log tors − log Ω − log Tam holds to 1.8e-15 on every curve. So:
- **R4 (the leading value)** is the largest effect in the table. The third with the largest leading value has
  profile RMS 2.81, against 1.22 for the smallest. (I first called it "the expected one", citing Birch and
  Swinnerton-Dyer's partial products. That was wrong in direction and is withdrawn; see Extend 3 below.)
- **R2 (the registered regulator test)** holds period and Tamagawa product fixed in 4 bins each.
  - Inside those strata the regulator still moves with the leading value (rank correlation +0.33), so R2 is partly
    the leading value again.
  - It does not move when semistability, the number of primes dividing N or j are held as well (z 70.4 to 71.3).
- **R3 (the regulator at fixed leading value)** is the part that is not the leading value.
  - By the identity it is the same as period × Tamagawa / torsion² at fixed leading value. Inside R3's strata, the
    rank correlation of the regulator with period × Tamagawa is −0.845. The data cannot split it further.
  - Holding Tamagawa as well takes R3 from 0.342 to 0.241; holding the period, to 0.31.
  - Holding leading value, period, Tamagawa and torsion together leaves 0.183 (z 12.2), not the null I predicted.
    The bins are too coarse: five each still leave 17.8% of the variance of log(regulator) inside strata. Twenty each
    leave 2.3%, but the strata are then too thin to test.
  - R3 does not fall with finer leading-value bins (5 to 50: z 26.5 to 29.0), or when size or torsion is held.

*Literature, rechecked 2026-12-24.*
- No arXiv abstract pairs murmurations with the regulator or the Mordell–Weil lattice. "Murmuration" with "height"
  finds only orderings by naive height: Sawin–Sutherland; Kumar (arXiv 2611.33781); Cowan.
- **Wachs's second paper**, *Murmurations, Periods, and Local Factors* (arXiv 2603.22807v2), read from its LaTeX.
  - It is rank 0 only: the correlation of a_p with the real period at fixed L(E,1), at small fixed primes (positive
    at every p ≤ 31). No regulator, no rank 2.
  - It shows that a sign flip in its own first version was an artefact of decile conditioning. That is why the bin
    checks above were run.
- **Wachs's function-field paper** (arXiv 2603.13802) has a Mordell–Weil lattice (E8 over F_q(t)), in a different setting.
- **Nearest neighbour.** R3's nearest neighbour is Wachs's rank-0 period-at-fixed-L(E,1) correlation. R3 is that theme at
  rank 2, at murmuration scale (p/N up to 0.15) instead of fixed small p: an extension, not a discovery.
- Nothing found touches S1.

*Where D1 stands.*
- **S1 is the one signal here that the BSD identity cannot explain away.** The elongation of the Mordell–Weil lattice
  is not in the BSD formula.
  - It is registered (z 6.2), it survived every one of the post-hoc kill attempts above, and its curve repeats on a
    second range.
  - It is small (0.115, against 0.54 for the regulator), and I have no mechanism for it.
- **Rank 3 is out of reach.** It would test the shape claim in three dimensions, but Cremona has only about 150
  rank-3 classes per block of 10,000 conductors: too few.
- **An outside gate for S1** needs a larger rank-2 set (for example, computing generators for the Stein–Watkins
  curves) or a reader who knows murmurations.

**Extend 3, rank 1, registered at 01:30:47 and run as registered (2026-12-24).** `D1_REGISTRATION_RANK1.md` holds the
registration, the outcome and what was read after the run.
- **Data.** Blocks 10–19: 221,906 rank-1 class representatives, conductors 100,002–199,998. BSD gate 4.4e-16;
  150 of 150 traces agree with brute-force counts.
- **The regulator claim holds at rank 1.** Q2, the regulator at fixed period and Tamagawa product: z 82.0.
- **The part that is not the leading value is there too.** Q3, the regulator at fixed leading value: z 19.2.
- **Both of my directional predictions failed.**
  - P2: I predicted the leading-value curve would keep its rank-2 sign. Its mean is +2.31 against −2.07 at rank 2.
  - P3: I predicted the regulator-at-fixed-leading-value curves of the two ranks would match or mirror (|r| ≥ 0.5).
    r = −0.433.
- **Read after the run.** The leading-value curves of ranks 1 and 2 are near mirror images (−0.93; −0.96 against the
  held-out range), as are the mean profiles (−0.90). At murmuration scale the leading value's effect flips with the
  root number, as the murmuration does.
- **A puzzle, unexplained.** At both ranks the sum of a_p over p < 200 falls as the leading value rises (rank
  correlations −0.24 and −0.32). Column 44 is PARI's L'(E,1) exactly, so the data are not the problem; my
  understanding is.
- **Next.** Extend 4 goes ahead (Q2 ≥ 3): a one-page draft for the author of arXiv 2603.04604.

**Extend 4, done (2026-12-24).** It began as a draft letter and is now a plain note with no addressee:
[`../../notes/7_rank2_murmurations.md`](../../notes/7_rank2_murmurations.md).
- It was revised the same afternoon after claudechat's review:
  - the regulator first;
  - the current versions of the two papers, 2603.04604v3 and 2603.22807v2 (both 9 October 2026);
  - one question at the end.
- Brayden held it that day, and decided the same night to contact no one. It was never sent. It became a plain note,
  with two dated corrections.

**Extend 5, Brayden's prediction: registered at 12:37:54 and run as registered (2026-12-24).**
`D1_REGISTRATION_CLOSENESS.md` holds the registration, the outcome and what was read after the run.
- **Brayden's words:** "The shape effect on murmurations is an admissibility effect: it tracks how close the smallest height
  sits to its floor for that curve, and at fixed closeness, raw elongation adds nothing."
- **Made exact.**
  - Closeness κ = ĥ_min / log|Δ_min|. This is Lang's floor; its unknown constant cancels.
  - Half 1: the effect follows κ.
  - Half 2: at fixed conductor, regulator and κ, the elongation y adds nothing.
- **The set Brayden named cannot split the two halves.**
  - On the Stein–Watkins prime tables |Δ| = N. So at fixed conductor and regulator, κ and y are one variable.
  - The decision was therefore made on Cremona's held-out set, where the floor moves at fixed conductor. That set was
    opened before, but κ was never computed on it.
- **Both halves failed.**
  - At fixed closeness, elongation still matters: C1, z 21.6 with no bins and 18.5 binned.
  - Closeness matters at fixed elongation (C2, z 27.2), but along a curve unlike the shape effect's: its correlation
    with S1's curve is +0.30, where the rule needed −0.5 or below.
  - ρ = −0.61, with interval [−0.87, −0.40]. At a fixed smallest height, a larger discriminant looks like a rounder
    lattice. That is the opposite of nearness to the floor.
- **claudechat's check of S1, by a method with no bins, passed.**
  - With smooth controls and no strata, z is 7.5. It is 7.1 with the leading value also controlled, and 6.6–8.1
    across 5 to 11 knots.
  - So the shape effect is not a binning artefact. This was the worry Wachs's 2603.22807v2 raises about decile conditioning.
- **Read after the run (exploratory).**
  - Both C tests move only the discriminant once their controls are taken out.
  - At fixed conductor, regulator and smallest height, the size of the minimal discriminant moves the profile:
    z 26–27.
  - None of the following removes it: the BSD factors, the Tamagawa product, the reduction type, torsion, or the sign
    of Δ. Across those checks z runs from 11.5 to 101.
  - Not registered. It needs its own registration and a set that has not been looked at.
  - It may follow from known work. Sawin and Sutherland, "Murmurations for elliptic curves ordered by height" (arXiv
    2504.12295; only the abstract was read, 2026-12-24), give a different murmuration density when curves are ordered by
    naive height. Naive height is tied to the discriminant. Whether their density implies this effect at fixed conductor
    has not been checked.
- **A correction to the set's premise.** The same abstract predicts the murmuration density of prime-conductor curves
  ordered by conductor, and matches it to data. So the prime-conductor set has been opened for murmurations.
  - What has not been tested, as far as we know, is splitting it by lattice shape and regulator. That needs Mordell–Weil
    generators, which the Stein–Watkins tables do not carry; they are computed here.
- **The fresh prime-conductor set (P), run at 14:05 and read through amendment 1.**
  - **The set:** 16,967 curves, conductors 5·10⁵ to 2·10⁷, all with |Δ| = N, Tamagawa 1 and trivial torsion.
  - **S1 is not replicated.**
    - P1 z 3.19, short of the raised bar of 3.21 (it would have passed the old bar of 3).
    - Along C's pattern P lands on the other side: P1t z −2.8, curve correlation −0.45.
  - **The words fail here too:** P2 z 20.1.
  - **My P3: two of four held.** R1 24.8 and R4 11.5 held. R3 1.8 failed, and R1's curve matched C's at −0.16, not
    the 0.8 or more I expected.
  - **Why, found after the run (exploratory).**
    - Set P is a different population.
      - Cremona's own |Δ| = N curves, read with C's code, match P: murmuration +0.93, regulator curve +0.95.
      - The rest of C does not.
      - P's two conductor halves agree with each other at +0.99.
    - The flattening reading of S1 holds on C (−0.54) but not on P (+0.03).
    - Without bins, the regulator at fixed leading value holds on C (27.9; 19.5 with the Tamagawa product held; rank
      1, 20.3), at the same size on C's Tamagawa-1 curves.
    - On P it is not shown (binned 1.8, no bins 0.4). Its estimated size there is a fifth to a half of C's, where a
      C-sized effect would give z about 5. Through the leading value, the regulator is larger on P than on C: at
      fixed real period, z 29.2.

**The small-prime puzzle, sharpened (2026-12-24, exploratory).** `scripts/d1_check_small_primes.py` and
`_small_primes2.py`, on 2,000 curves per rank from block 10.
- **The series is fine.** At rank 1 the approximate functional equation, with its positive weights, reproduces column 44
  to 2·10⁻¹⁵.
- **The smallest primes go the way the series says.** a_p correlates with the leading value at +0.65, +0.60, +0.44 and
  +0.30 for p = 2, 3, 5, 7. The 1/p-weighted sum over p < 200 correlates at +0.80.
- **Beyond them the sign turns.**
  - At rank 1, from about p = 40 the correlation is about −0.05 at almost every prime, out to at least 400.
  - At rank 2, it is negative from p = 11 (about −0.1, out to about 150), and slightly positive above 200.
- **So the plain sum's −0.30 is the larger primes, weighted by √p.**
- **Part 3 (`_small_primes3.py`).** My guess was that the real period or the discriminant carries the negative part.
  It **failed**.
  - The BSD factors each correlate with the moderate-prime mean of a_p/√p at |r| ≤ 0.13 at rank 1. At rank 2, only
    the Tamagawa product goes beyond 0.17 (−0.31).
  - Holding all of them, and log|Δ_min|, leaves the correlation with L* at −0.30 to −0.38.
  - At rank 1, log Ω does not predict log L* at all (Spearman +0.004).
- **Part 4 (`_small_primes4.py`), the lowest zero.** g1 is the height of the lowest nonzero zero, from PARI `lfunzeros`.
  My guess: the explicit formula's response to that zero. Three checks were stated before the run.
  - **(a) held.** g1 tracks L*: Spearman +0.86 at rank 1 and +0.85 at rank 2.
  - **(b) failed as stated.** With g1 held, the moderate-prime correlations with L* did not shrink to half. They
    reversed:
    - rank 1: −0.31 → +0.29 and −0.39 → +0.20;
    - rank 2: −0.39 → −0.01 and −0.32 → +0.19.
  - **(c) held.** The sign turns at a larger prime when g1 is small:
    - rank 1: about 157 in the lower half of g1, against 5 in the upper half;
    - rank 2: 19 against 3. In rank 2's upper half the correlation turns positive again from about 53.
- **Reading (exploratory).** The negative part belongs to the lowest zero.
  - Moderate primes correlate with g1 at −0.46 to −0.56. That is stronger than with L*, and it stays at −0.26 to −0.50
    with L* held.
  - The sign pattern moves with g1 the way a wave in g1·log p would.
  - It is very likely the explicit formula, so it is not new. The note now asks whether that is the whole story, and
    for a reference.

**Brayden's prediction (2026-12-23):** passed. Brayden's words: "skip the predictions".

**Brayden's prediction (2026-12-24):** missed, on the set where it can be decided.
- The shape effect is not the closeness of the smallest height to Lang's floor.
- The floor's own variable, the discriminant, turned out to carry a large effect of its own (exploratory).

**Extend 6, Brayden's second prediction: registered at 13:32:12 (2026-12-24).** Its origin, in Brayden's words: "suggested
by Claude in chat, adopted by Brayden". `D1_REGISTRATION_SYMMETRIC.md` holds the registration.
- **Brayden's words:** "The shape effect also concentrates near the symmetric shapes (square and hexagonal) and is weakest in
  the interior of the shape map. Test it separately from the first prediction, on the same fresh set, and raise the bar
  for both since there are now two."
- **Made exact.** At fixed conductor, regulator *and elongation*, do the lattices nearest the square or hexagonal shape
  (hyperbolic distance 0.15 or less) show more of the shape effect?
  - Elongation has to be held, because the two symmetric shapes are the map's least elongated corners. Without it,
    any elongation effect would "concentrate" there automatically.
- **The test.** It is directional, along S1's curve, with a size rule. It holds only if the corner effect is at least
  half of S1's per-sd effect.
- **Bars raised for two predictions.** Bonferroni gives 2 → 2.28, 3 → 3.21, 5 → 5.12. They apply to both predictions
  on set P; the first prediction's are in amendment 1.
- **Power, stated before the run.** Planted effects on shuffled profiles show the limits:
  - set P can see only a corner effect about five times the whole shape effect;
  - set C, only one of about 1.3 times.
  - The expected outcome on P was "not decided".
- **The secondary run on set C (opened data; decides nothing): no sign of it.**
  - The corners lean the other way, at +0.13 ± 0.09 along S1. That excludes a half-size concentration.
  - The interior's slope is not the weakest: +0.77 ± 0.21, against +0.53 elsewhere.
  - The raw shape effect sits in the cusp, among the most elongated lattices (+0.35 ± 0.05), not at the corners
    (−0.12 ± 0.07).
- **On set P (deciding): not decided (not shown at this power).** Along S1 the result is −0.08 ± 0.27, z −0.3, as the
  power section had said beforehand.
  - Found after the run: on P, the direction this test measures along (C's S1 pattern) is not the one P's curves
    carry.

**Where D1 stands (2026-12-24, after set P; superseded by "after set S" below).** This replaced the first and
third bullets of "Where D1 stands" above (S1, and its outside gate: the Stein–Watkins generators were computed, and S1 did not carry over).
- **The regulator moves the profile in both populations.**
  - R1: z 46.4 on Cremona's held-out set, 24.8 on the prime set.
  - At fixed real period: 71.8 and 29.2.
- **The part beyond the leading value is Cremona's.**
  - R3 stands on Cremona's tables, at ranks 2 and 1, with or without bins.
  - On the prime set it is not shown, and its estimated size is a fifth to a half.
  - So it is a property of the population measured, not yet a law of all rank-2 curves.
- **S1 is also a property of Cremona's population, not yet a law.**
  - It held out of sample there: z 6.2, and 7.5 with no bins.
  - It did not carry over to prime conductors.
- **Brayden's two predictions of 12-24: one missed and one is undecided.**
  - The closeness prediction missed.
  - The symmetric-shape prediction is not decided on P, and set C shows no sign of it.
- **A fair replication of S1 needs fresh curves of Cremona's kind.**
  - Cremona's blocks 0–9 (conductors below 100,000) have never been downloaded or opened in this work. They could
    be registered first, then read.
  - Their conductors are smaller, so each bin of p/N holds fewer primes.
  - The prime set asks a different question.
- **The next registration worth making is the population difference itself.**
  - Curves with |Δ| = N against the rest, and the discriminant effect, on unseen data.
  - The nearest outside work is Sawin and Sutherland on prime-conductor murmurations.

**Extend 7, a fair repeat on Cremona's conductors 10,000–99,999 (registered 15:30:04, run once at 15:34).**
`D1_REGISTRATION_SMALL.md` holds the registration, the outcome and what was read after.
- **Data.** Blocks 1–9 were downloaded after the registration was saved: 43,527 rank-2 classes. BSD gate 4.4e-16;
  150 of 150 traces agree.
- **All three registered replications held.** Each is projected on C's own curve, one-sided, against a bar of 2.43.
  - **S1, the lattice shape:** z 6.11, curve +0.91, 1.31 ± 0.21 times C's size.
  - **DISC, the discriminant at fixed conductor, regulator and smallest height:** z 12.35, curve +0.97, 0.90 times
    C's size. This is its first registered test.
  - **R3, the regulator at fixed leading value:** z 11.82, 1.03 times C's size.
- **Both secondary predictions held.**
  - S's murmuration is Cremona's (+0.97 with C, +0.55 with P).
  - Its 1,273 curves with |Δ| = N have P's (+0.91, against +0.54 for the rest).
- **Read after the run** (interpretation).
  - At fixed conductor, the discriminant is Szpiro's ratio σ = log|Δ_min| / log N. The ratio is at least 1, and it is
    exactly 1 when |Δ| = N.
  - So set P sits at its floor, and the population difference and the discriminant effect may be one thing.
- **Exploratory, after the run** (`scripts/d1_posthoc_szpiro.py`). S1 does not fade in the lowest third of σ. It is
  weakest in the top third, 0.46 ± 0.32 times C's size on S.
  - At σ = 1 exactly, it is not seen in any of C, S or P. Pooled: −1.01 ± 0.53 times C's size, 4.2 sd from its value
    at σ > 1.

**Brayden's two questions (2026-12-24, evening; exploratory, on opened data, decides nothing).**
`scripts/d1_posthoc_szpiro2.py` (output `results/d1_posthoc_szpiro2.txt`), with the figure from
`scripts/d1_szpiro_figure.py` (`results/d1_szpiro_figure.png`). The questions are in the script's header, written
before it ran.
- **What is being read.** By Ogg's formula, |Δ|/N = ∏ p^(m_p − 1), where m_p is the number of components of the fibre
  at p. So Szpiro's ratio − 1 = log(|Δ|/N) / log N counts reducible fibres.
  - At ratio 1, every fibre is irreducible and every point sits on the identity component.
  - The ratio only takes the values log m / log N for whole m. Its first step above 1 is 0.05–0.06.
- **(1) Smooth fade or jump? A jump, as far as the steps allow.**
  - At ratio 1 the effect is absent: −1.45 ± 0.83 times C's size on S, F and C pooled, and −0.84 ± 0.63 on P.
  - In the first bins above 1 it is already at full size or more:
    - set S: 2.32 ± 0.78, with median ratio − 1 of 0.25;
    - set F: 1.76 ± 0.71, at 0.28;
    - set C: 0.78 ± 0.61 at 0.18, then 2.37 ± 0.57 at 0.37.
  - The single steps |Δ|/N = 2, 3, 4 are noisy and disagree: −0.28 ± 1.49, +3.93 ± 1.72, −5.49 ± 1.56. The value at 4
    is 3.5 sd below zero, one of eight steps looked at, and unexplained.
  - From |Δ|/N = 5 up, the steps sit at full size or more: 1.67 ± 1.07, 2.06 ± 0.67, 2.65 ± 0.41, 1.19 ± 0.10.
  - **No fade toward 1, so there is no fade exponent.** Fitting A·(ratio − 1)^α above 1 gives α = −0.39 ± 0.09 (all
    bins; χ² 61 on 30). That exponent describes a slow decline at larger ratios, not a fade toward 1. In S and F the
    effect falls to half of C's overall size or less from ratio − 1 ≈ 1.4; in C it stays near 0.7–1.0.
  - **Scaling collapse: not decidable.** Ratio − 1 against log(|Δ|/N) as the common variable gives χ² 45.0 against
    47.9 on 29 degrees of freedom. That is a slight preference for ratio − 1, with no minimum inside β ∈ [−0.5, 2]. The
    three conductor ranges differ in log N by only about 20%, too little to tell the variables apart.
- **(2) Bad-prime structure? It fits.**
  - Above ratio 1, only 5,652 of 271,281 curves have both generators on the identity component at every bad prime.
    4,297 of them are there because every Tamagawa number is 1.
  - On those curves the effect is absent: −1.32 ± 1.04 times C's size. Where a generator sits off the identity
    component somewhere, it is +1.21 ± 0.10. The gap is 2.4 sd.
  - With trivial torsion only, where the split does not depend on the choice of generators: −1.78 ± 1.14 against
    +0.95 ± 0.10.
  - Together with ratio 1, where every point is on the identity component: on no group with all its generators on
    identity components is the effect seen.
  - **What it cannot separate.** The split is mostly Tamagawa product 1 against more than 1. The 1,355 curves with a
    Tamagawa number above 1 whose generators sit on the identity component anyway are too few: C's 887 give
    +1.23 ± 2.81.
  - **Reducible fibres alone do not carry it.** Curves above ratio 1 with every Tamagawa number 1 give −1.72 ± 1.20.
  - **Why it would make sense (not tested).** A point on a non-identity component carries a local height correction at
    p, a rational multiple of log p fixed by its component. Those corrections enter the height pairing, so the lattice
    shape would partly record where the generators sit.
    - If so, the shape effect is bad-prime local structure seen through the lattice. That is the territory of Wachs's
      local-factors paper.
- **Before any Szpiro test is registered:** these findings suggest a sharper registration. Test whether the effect is
  present exactly when a generator sits off the identity component, rather than only at ratio 1. Either needs unseen
  curves with generators.

**The mechanism test (2026-12-24, evening; exploratory, on opened data, decides nothing).** Brayden sent it before it
ran: "Split each height pairing into its local pieces. Rebuild the lattice with the bad-prime corrections removed and
rerun the shape test on that lattice. Then run it on the correction part alone." If the effect vanished from the
stripped lattice and lived in the corrections, the shape effect would be bad-prime structure seen through the lattice.
- **Scripts and outputs.**
  - `scripts/d1_local_heights.py` (the pieces) and `scripts/d1_local_pieces.py` (every curve of S, F and C).
  - `scripts/d1_posthoc_mechanism.py`, output `results/d1_posthoc_mechanism.txt`.
  - `scripts/d1_posthoc_mechanism2.py` (more controls, run after the first result was seen), output
    `results/d1_posthoc_mechanism2.txt`.
  - Both outputs were rerun under these names and came out byte for byte.
  - `scripts/d1_posthoc_mechanism3.py`, output `results/d1_posthoc_mechanism3.txt`: the Tamagawa line set by set, with
    errors.
- **The pieces.** For a point P, ĥ(P) = λ_∞(P) + log den x(P) + Σ_p κ_p(P) log p.
  - The archimedean piece λ_∞ comes from the σ and η functions.
  - The bad-prime corrections κ_p come from Silverman's 1988 algorithm, doubled to PARI's normalization.
  - On all 277,087 curves the pieces of P1, P2, P1 + P2 and P1 − P2 add up to PARI's height, with worst relative
    error 2.6·10⁻¹⁵. The corrections take only the values the Kodaira types allow.
  - Each generator was first moved by torsion as close to the identity components as it goes.
- **What was compared.** The height matrix is H = A + D + K, with K the corrections.
  - The stripped lattice is H0 = H − K, with shape y0.
  - The correction part is δ = log y − log y0, so log y = log y0 + δ exactly.
- **The effect does not vanish from the stripped lattice.**
  - These figures are pooled over S, F and C, under the registered controls s(log N), s(log Reg), on curves with a
    generator off the identity components (G1).
  - log y gives +1.20 ± 0.09. log y0 alone gives +4.82 ± 0.30 per unit, and δ alone +0.86 ± 0.10.
  - The stripped shape varies less: sd 0.11, against 0.37 for log y. So its slope per unit is larger.
  - Fitted together: log y0 +4.66 ± 0.31 (S, F, C: +4.72, +5.52, +4.34) and δ +0.74 ± 0.10.
  - On all curves, G0 included: log y0 +3.68 ± 0.28 and δ +0.60 ± 0.10, fitted together.
- **With the Tamagawa product also held, the split between the pieces is not settled.**
  - Fitted together, log y0 gives +1.75 ± 0.31 and δ +1.49 ± 0.10, while log y itself gives +1.52 ± 0.10.
  - The sets disagree on log y0: S +2.96 ± 0.76, F +4.40 ± 0.70, C +0.64 ± 0.40. On δ they give +1.55 ± 0.23,
    +0.66 ± 0.22, +1.76 ± 0.13.
  - With log Tamagawa as a linear control instead, the pattern is the same: C's stripped slope is −0.17 ± 0.40.
  - On C, the largest set, most of the effect moves to the correction part once Tamagawa is held.
- **The dose-response falls.**
  - These figures are on G1, by thirds of the correction share ρ = −tr K / tr H0. Its median is 0.65–0.68: the
    corrections take about two thirds of the naive height.
  - Pooled: +2.31 ± 0.18, +0.85 ± 0.17, +0.45 ± 0.16. Each set falls the same way (S 3.20, 1.26, 0.41; F 2.28, 0.97,
    0.11; C 2.07, 0.66, 0.58).
  - The fall survives every control tried: leading value, Tamagawa product, period, det H0. With Tamagawa held, the
    lowest third gives +2.98 ± 0.18 and the highest +1.39 ± 0.16.
- **Reading (exploratory).**
  - Under the registered controls, the bad-prime corrections do not carry the effect. The stripped lattice carries it
    in every set.
  - The effect is absent, or reversed, where every generator sits on the identity components: G0, −2.28 ± 0.62
    pooled. Most of G0 (84%) has every Tamagawa number 1.
  - Among the rest, it is strongest where the corrections take the least. So G0 looks like a different population of
    curves, not the low end of a gradient in the corrections.
  - With Tamagawa held, C puts most of the effect in the correction part. The question is therefore open in that
    form, not closed.
- **What it changed.**
  - The rank-2 note ([`../../notes/7_rank2_murmurations.md`](../../notes/7_rank2_murmurations.md)) will not say
    "bad-prime structure seen through the lattice".
  - The registration on fresh curves (`D1_REGISTRATION_BADPRIMES.md`) names both directions for the dose-response,
    since the prediction sent with the hypothesis ("grows") had gone the other way on opened data by the time it was
    sealed.

**Registered on fresh curves: set W (2026-12-24, saved 18:19:08).** `D1_REGISTRATION_BADPRIMES.md`, written before any
trace of set W. It makes exact the hypothesis Brayden sent that evening.
- **Set W.** The Stein–Watkins rank-2 classes with conductors 500,000 to 2,000,000, less the prime conductors (set P):
  571,332 curves.
  - Every basis is proved to generate the Mordell–Weil group modulo torsion (`scripts/d1_saturation.py`).
  - 571,279 curves pass every gate. On 34,527 of them, PARI's ellrank points were not saturated, and the proof
    replaced them.
- **Primary.** The shape effect where a generator sits off the identity components (G1, 540,167 curves) minus where
  none does (G0, 31,112). It passes if the gap is shown to be at least 0.5 times C's effect.
- **Secondaries.** The dose-response in the correction share, with both directions named. The |Δ|/N = 4 step, which
  repeats or is dropped.
- **Power, stated first.** W passes a gap of 1.78 or more with 80% probability. It cannot show that a gap is absent.
- **A bug found on the way and fixed before sealing.** cypari's polrootsreal returns 64-bit roots whatever the
  precision. That made the first height-difference bounds too generous on 127 curves. The registration describes it.
- **Outcome (run once, 2026-12-24, 23:43–23:47 CST): primary NOT DECIDED; dose-response FALLS; the step DROPPED; not
  split.** The registration's Outcome section and `results/d1w_test.txt` give every line. "Where D1 stands (after set
  W)" below sums it up.

**Two outside works checked (2026-12-24, night; from Brayden's novelty search).**
- **Sawin and Sutherland (arXiv 2504.12295v2): the discriminant effect does not follow from their density.**
  - Their murmuration density is a function of u = p/N alone.
  - The conductor enters only through local factors at each prime. These depend on whether reduction there is good,
    multiplicative or additive, never on how often p divides Δ.
  - Their averages run over the whole family ordered by naive height, with N varying inside the average. They never
    fix the conductor; the only conditions are prime conductor, and small primes not dividing N.
  - So their formula neither implies nor rules out a discriminant effect at fixed conductor.
  - Their height-ordered and conductor-ordered densities differ only at the prime 3, because the naive height uses the
    short Weierstrass model, not through |Δ|. "Where D1 stands (after set S)" below calls their density the nearest
    outside work; that holds only in this weak sense.
  - One route stays open (a reading here, not theirs). Their density depends on the family's average traces at small
    primes, so if curves of one conductor with different Szpiro ratios differ there, a discriminant effect could
    follow. That is untested.
- **Mladenovski's census: it overlaps with D1 in the shapes only.**
  - The reference: T. Mladenovski, "A Reproducible Census of Rank-Two Mordell–Weil Lattice Shapes for Elliptic
    Curves of Conductor Below 50,000", preprint v0.3.4, Zenodo, 23 November 2026, doi:10.5281/zenodo.24484370.
    doi:10.5281/zenodo.24484369 resolves to the same record.
  - It computes the same shape coordinate as D1, y = √det G / h1 of the Gauss-reduced height lattice. It covers all
    23,612 rank-2 curves of Cremona's tables below conductor 50,000, part of set S's range, with Cremona's generators
    accepted.
  - It compares their distribution with the hyperbolic measure and with Watkins's §6.4. Its y tail is short: 21% have
    y ≥ 2, against 47.7% under the hyperbolic measure.
  - It is descriptive. It has no murmurations or a_p, and no Tamagawa numbers, bad primes, Szpiro's ratio or local
    heights.
  - It reads Cremona's allgens points [X:Y:Z] as (X/Z, Y/Z), which is right for those files. D1's Cremona data use
    weighted triples (X/Z², Y/Z³); on 10001a1 only that reading lies on the curve.
  - It also reports that Watkins's §6.4 tail fractions differ between arXiv v2 (35.4, 9.4, 1.7 and 0.2% for
    y ≥ 2, 4, 8, 16) and Watkins's hosted copy (35.6, 9.7, 1.97 and 0.35%).

**Where D1 stands (2026-12-24, after set S; superseded by "after set W" below).** This replaced the two "Where D1
stands" summaries above.
- **The lattice shape moves the murmuration of Cremona's rank-2 curves.**
  - It is registered on two disjoint sets: held out at conductors 2·10⁵–5·10⁵ (z 6.2), and repeated at 10⁴–10⁵
    (z 6.1 along C's pattern, with the same curve).
  - It is the one effect here that the BSD formula does not contain.
- **It is not seen on curves with |Δ| = N** (Szpiro ratio 1). That includes the whole prime set. This is exploratory,
  and needs a registered test on unseen curves of that kind.
  - Brayden's second question points to why (exploratory). The effect is seen only where a generator sits off the
    identity component at some bad prime. It jumps on just above ratio 1; it does not fade in.
- **The discriminant effect is registered.**
  - At fixed conductor, regulator and smallest height, Szpiro's ratio moves the murmuration.
  - At its floor, the |Δ| = N curves have a murmuration of their own, replicated on S.
  - Sawin and Sutherland's height-ordered density is the nearest outside work.
- **The regulator moves the profile in every set.** Its part beyond the leading value (R3) holds on Cremona's
  curves at both conductor ranges and at ranks 2 and 1. It was not shown on P.
- **Brayden's two predictions of 12-24: closeness missed; symmetric shapes not decided.**
- **Not checked for novelty yet.** Before anything is called new, check the murmuration literature again (Wachs,
  Sawin–Sutherland, Zubrilina, He–Lee–Oliver–Pozdnyakov and their followers) and the OpenAI math release.
- **Next.**
  - A registered test of S1 on unseen curves with |Δ| = N. The Stein–Watkins package on disk also lists 1,000
    all-conductor tables (a.000–a.999). They are still packed and unopened; only the 100 prime tables were extracted.
  - An outside reader. None is being sought: since 2026-12-24 Brayden contacts no one. The rank-2 findings are in a
    plain note, [`../../notes/7_rank2_murmurations.md`](../../notes/7_rank2_murmurations.md).

**Where D1 stands (2026-12-24, after set W).** This replaces the summaries above.
- **The lattice shape moves the murmuration of rank-2 curves.**
  - Registered on two disjoint ranges of Cremona's tables: held out at conductors 2·10⁵–5·10⁵ (z 6.2), and repeated
    at 10⁴–10⁵ (z 6.1 along C's pattern, with the same curve).
  - On set W, fresh Stein–Watkins curves of composite conductor 5·10⁵–2·10⁶, it is present at 1.26 ± 0.08 times C's
    size on the 95% of curves with a generator off the identity components (z 15.8; recorded, not tested).
  - On the Stein–Watkins prime-conductor curves (set P) it went the other way (z −2.8).
  - It is the one effect here that the BSD formula does not contain.
- **Where it lives is not decided.**
  - Set W's registered primary, the hypothesis Brayden sent (the effect lives where a generator sits off the identity
    components), came out NOT DECIDED. The gap is shown (+1.23 ± 0.45, z 2.7), but not shown to reach the
    registered minimum, half of C's effect.
  - The opened gap of 3.49 came mostly from G0's −2.28. W did not repeat it: G0 gives +0.03 ± 0.44.
  - "Not decided" is the outcome, not a near pass: W cannot settle it.
  - The split between "a Tamagawa number above 1" and "a generator off the simplest component" was not made, so
    neither is claimed.
- **The effect falls as the bad-prime corrections grow** (registered on W, z −7.6). The prediction as sent, that it
  grows, died. On W the fall sits in the top third of the correction share (+1.70, +1.61, +0.19).
- **The |Δ|/N = 4 step is dropped** (W, z −0.5).
- **Which piece carries it stays open: the sets still disagree.**
  - On W, with s(log N) and s(log Reg): the stripped shape +3.12 ± 0.21, the corrections +0.74 ± 0.10. With the
    Tamagawa product also held: +1.71 ± 0.20 and +1.24 ± 0.10. Both pieces carry part of it.
  - With Tamagawa held, W's stripped slope lies 2.4 sd above C's (+0.64 ± 0.40), 1.6 sd below S's (+2.96 ± 0.76) and
    3.7 sd below F's (+4.40 ± 0.70). Its correction slope lies 3.2 sd below C's (+1.76 ± 0.13) and 2.4 sd above F's
    (+0.66 ± 0.22).
- **W is a selected set.** The Stein–Watkins tables come from a search, not a complete census like Cremona's, so
  effect sizes on W may differ for that reason alone.
- **The discriminant effect is registered.**
  - At fixed conductor, regulator and smallest height, Szpiro's ratio moves the murmuration.
  - At its floor, the |Δ| = N curves have a murmuration of their own, replicated on S.
  - Sawin and Sutherland's density does not imply it ("Two outside works checked", above).
- **The regulator moves the profile in every set.** Its part beyond the leading value (R3) holds on Cremona's
  curves at both conductor ranges and at ranks 2 and 1. It was not shown on P.
- **Brayden's two predictions of 12-24: closeness missed; symmetric shapes not decided.**
- **Not checked for novelty yet.** Before anything is called new, check the murmuration literature again (Wachs,
  Sawin–Sutherland, Zubrilina, He–Lee–Oliver–Pozdnyakov and their followers) and the OpenAI math release.
- **Next.**
  - A registered test of S1 on unseen curves with |Δ| = N.
  - The all-conductor Stein–Watkins tables a.020–a.049 (conductors 2 to 5 million) were opened on 2026-12-25 for
    round 12 of the shapes tower, which looked at shapes and bad primes, not at a_p. Extend 9's Part B then used the
    a_p of a.020–a.024; a.025–a.049 have none computed yet. The tables from a.050 up are still packed and unopened.
  - An outside reader. None is being sought: since 2026-12-24 Brayden contacts no one. The rank-2 findings are in a
    plain note, [`../../notes/7_rank2_murmurations.md`](../../notes/7_rank2_murmurations.md).

**Extend 9, registered 2026-12-25 at 17:14:54, before any trace was computed.** `D1_REGISTRATION_FAMILY.md` holds two
tests from that day's handoff. (Its title says "extend 8" by a slip: set W's registration is extend 8. The sealed
file is left as it was.)
- **The family test.** In a rank-2 isogeny class whose lattices differ, which lattice carries the shape effect: the
  optimal curve's, the roundest or the thinnest?
  - It makes exact Brayden's "Roundest and thinnest are two sides of the coin, with optimal being the edge" and
    "zero is never truly reached", as Claude (chat) read them. The chat's draft is registered as written.
  - It decides on Cremona's sets S and C pooled: 23,011 classes. The Stein–Watkins sets list no isogeny classes.
  - Power, from the first look: if S and C behave like it, F2 (the two faces equal) and F3b (the optimal curve's
    effect smaller than both faces') will die, and F3a (the faces of opposite sign) will not be decided.
- **Which statistic decides the shape effect.** a_p/√p against raw a_p, on set X's tables a.020–a.024: 174,449
  curves whose a_p have never been computed.
- **A dead method, kept.** Power by drawing with replacement inflates z (duplicates keep their labels, the null splits
  them). It gave z +1.6 and more on data with no effect, and is replaced by a checked simulation.

**Extend 9, Part A run as registered (2026-12-25, 17:58:34 to 17:59:59, after the push at 17:57:12).** The outcome is
below the seal of `D1_REGISTRATION_FAMILY.md`; the output is `results/d1_family_test.txt`.
- On S and C pooled (23,011 classes): z 4.62 for the optimal curve, 0.60 for the roundest lattice, 4.52 for the
  thinnest.
- **F2 died, F3b died, F3a was not decided, and the rival died.** The rival needed the optimal curve between the
  faces; it came out 0.10 above the thinnest.
- So the effect is in the thin face and the optimal curve, not in the round face. Brayden's sentences, as made exact,
  do not describe it, and other readings stay open. Why the optimal curve carries as much as the thinnest is not
  tested.
- Claude Code's predictions: three of four right; it expected the rival to hold.

**Extend 9, Part B run as registered (2026-12-25, 21:43:21 to 21:44:35, after the push at 17:57:12).** The outcome is
below Part A's in `D1_REGISTRATION_FAMILY.md`; the output is `results/d1x_test.txt`.
- On set X's tables a.020–a.024 (174,449 curves whose a_p had never been computed): z 10.66 with a_p/√p and 5.93
  with raw a_p.
- **B1 held and B2 held.** The shape effect at fixed conductor and regulator is there in a_p/√p, and dividing by √p
  shows it more clearly than the raw trace does: z 4.73 higher, where the rule needed 2.
- Claude Code's predictions: both right. Both z came out above the power figures (6.93 and 3.75).
- Later tests of the shape effect can register a_p/√p. Conductor and regulator are held only coarsely here, and the
  bad primes are in the profile; neither is separated out.

---

## 2. Twisted graphene and the least geometry a wound band can carry

**Question.** Brayden guessed the magic angle is "the minimal amount of curve to be considered a curve". The literal
version is wrong (the magic angle is a resonance and there is a series of them). The version that is a theorem:
a band with winding number C has integrated quantum metric G ≥ |C|, and the idealised magic-angle band sits on G = |C|.

**Ran.** Chiral continuum model (Tarnopolsky–Kruchkov–Vishwanath 2019), 61 plane waves per layer, 24×24 mesh.
`scripts/d2_magic_geometry.py`. Angle conversion 1.09° × 0.586/α is approximate.

| α | angle | band width | winding | G | excess G − 1 |
|---|---|---|---|---|---|
| 0.300 | 2.13° | 0.4353 | −1 | 1.299 | 0.299 |
| 0.400 | 1.60° | 0.2694 | −1 | 1.113 | 0.113 |
| 0.500 | 1.28° | 0.1174 | −1 | 1.023 | 0.023 |
| 0.550 | 1.16° | 0.0473 | −1 | 1.004 | 0.004 |
| **0.586** | **1.09°** | **0.0004** | −1 | **1.000** | **0.000** |
| 0.650 | 0.98° | 0.0795 | −1 | 1.013 | 0.013 |
| 0.800 | 0.80° | 0.2340 | −1 | 1.164 | 0.164 |
| 0.950 | 0.67° | 0.3438 | −1 | 1.641 | 0.641 |
| 2.221 | 0.29° | 0.0035 | −1 | 0.998 | 0.000 (truncation shows at this size) |

**Reading.** The band goes flat and lands on the geometric floor at the same coupling, twice (first and second magic
angle). This reproduces published results (Ledwith et al. 2020; Wang et al. 2021); it is a correct baseline, not a finding.
One thing seen and not looked up: below the magic angle the excess tracks roughly 1.6 × width²; above it the ratio grows
(2.1 to 3.0). Probably standard perturbation theory.

**Kill rule.** One more session. If it ends with only reproductions, keep the script as a teaching piece and stop.

**Extend.**
1. Convergence: mesh 48, cutoff 6; the second magic angle should then give excess 0 to three places.
   **Done (2026-12-23): held.** 127 plane waves per layer, 48×48 mesh (`results/d2_magic_geometry_m48_c6.txt`; the
   low-memory script `scripts/d2_magic_geometry_chunked.py`). At α = 2.221 the excess is 0.000, the winding −1.000
   (it was −0.998) and the band width 0.00005 (it was 0.0035). The coarse run had the winding slipping to −0.990 near
   the second magic angle and the excess dipping below zero (−0.002), which G ≥ |C| forbids; both were truncation, and
   at this size the winding is −1.000 and the excess ≥ 0 at every α. Up to α = 0.95 nothing moved by more than 0.0015
   in winding, G or excess (widths by at most 0.0025).
2. Turn on the non-chiral coupling (ratio 0.7–0.8, the realistic value) and measure how far real graphene sits above
   the floor. Published; reproduce and cite.
3. Three layers, the part closest to his wheels: the flat-band condition is reported as lines in the plane of the two
   twist angles (Xia et al., arXiv 2509.03583), with superconductivity generic in the quasicrystal class. The abstract
   does not give the lines. Read the paper, plot them, and test one registered guess about which angle ratios land on them.
   Public data: NIMS MDR "Robust flat bands in twisted trilayer graphene moiré quasicrystals".

**Brayden's prediction (2026-12-23):** passed. Brayden's words: "skip the predictions".

**Closed under the kill rule (Claude Code, 2026-12-24).** This session produced only a reproduction (extend 1, the
convergence check). Extend 2 is a reproduction by its own wording ("Published; reproduce and cite"). For extend 3,
the paper was read (Xia et al., *Magic continuum in multi-moiré twisted trilayer graphene*, arXiv 2509.03583, from its
LaTeX source). Its lines come from a generalised Bistritzer–MacDonald model on commensurate approximants
(θ12, θ23) ≈ (pθ0, qθ0), at each local displacement d between the two moiré lattices, choosing the angle that
maximises the d-averaged density-of-states peak. They are published only as a figure. The text gives two points
(about 1.8° for θ12 = θ23, about 1.6° for θ12 = −θ23) and the large-angle limit (magic-angle bilayer, 1.1°, plus a
decoupled layer). So plotting the lines means rebuilding that model, which is another reproduction (Popov and
Tarnopolsky; Yang et al., their refs). A guess written after reading those numbers would not be blind. One
illustration, not a test: the naive chiral rule 1/θ12² + 1/θ23² = 1/(1.1°)² gives 1.56° at both symmetric points and
the right limit, but it cannot tell helical from alternating, and the paper's helical point is 1.8°.
`scripts/d2_magic_geometry.py` and `_chunked.py` stay as teaching pieces.

---

## 3. Three-way entanglement: which kind does the code use?

**Background.** A 2026 result (Phys. Rev. Lett. 136, 031602) argues that purely GHZ-type three-way entanglement is not
allowed in holographic states. The diagnostic is the Markov gap: reflected entropy minus mutual information. Zero gap
means pairwise links plus GHZ-type blocks only. The three-qutrit code in the trinity pack is the standard toy model of
holographic error correction, so it is fair to ask which kind it holds.

**Ran.** `scripts/d3_markov_gap.py`, `scripts/d3_zero_set.py`. Bits.

| State | Markov gap |
|---|---|
| GHZ (two-level) | 0.0000 |
| W | 0.5697 |
| Code word for a basis message | 0.0000 (it is a three-level GHZ state) |
| Colour singlet | 1.3333 |
| Code, 2,000 random messages | min 0.111, median 1.092, max 1.333 |
| Random three-level states (2,000) | min 0.319, median 0.719, max 0.969 |

**Found.**
- The colour singlet **is a code word**: (message 1 − message 2)/√2, overlap 1.000000. Exact algebra, almost certainly known.
- The gap depends on the message. It is exactly 0 on the 12 messages that form the four mutually unbiased bases, and
  300 numerical searches found no other zero (98.7% converged to one of the 12; the rest stalled above zero).
- The largest gap seen, 4/3 bits, is the colour-singlet value, reached by any difference of two basis messages.

**Reading.** The code stores "classical-looking" messages (the 12 stabilizer states) in the Borromean, GHZ way and
generic messages in the fully linked way. That the 12 have zero gap follows from stabilizer theory; that they are the
*only* zeros is a numerical observation here. For Brayden's language: the difference between GHZ and colour singlet is
not two kinds of code, it is two kinds of message in one code.

**Kill rule.** If a ten-line proof or a citation covers "exactly these 12", and step 2 below shows nothing, fold this
into the essay (T6) as an illustration and stop.

**Extend.**
1. Prove or cite the zero set.
2. Read the PRL and compute the Markov gap, and the PRL inequality's two sides, along your three T5 paths
   (straight 9.6%, plain circuit 23.4%, best found 1.4%). Does fragility track the gap? Where does each path leave gap 0?
3. Same table for the five-part code.

**Extend 1, done (Claude Code, 2026-12-23, late): proved.** The gap of the code word is zero exactly on the 12
messages of the four mutually unbiased bases. `scripts/d3_zero_set_proof.py`, `results/d3_zero_set_proof.txt`.
- (a) Every one-qutrit marginal of every code word is I/3 (checked identically in the message).
- (b) Zero Markov gap is the same as being a "sum of triangle states" (Zou, Siva, Soejima, Mong and Zaletel,
  arXiv:2011.11864, Phys. Rev. Lett. 126, 120501 (2021), their Theorem: "A state is a SOTS if and only if h(A:B)=0";
  read in the source). With all one-qutrit marginals I/3, each block has the same dimension d in all three parts and
  each part is maximally mixed in it. So the three links have one common Schmidt rank x and d = x². Since d ≤ 3, d = 1:
  three blocks, a GHZ-type state (1/√3)Σ|a_m b_m c_m⟩ in some local bases. Then the support of ρ_AB is spanned by
  product vectors.
- (c) That support, as 3×3 matrices, is M(t) = [[c0t0, c1t2, c2t1], [c2t2, c0t1, c1t0], [c1t1, c2t0, c0t2]].
  Every 2×2 minor has the form (row of K(c))·(t_j t_k, t_i²) for one 3×2 matrix K(c). So M has rank 1 for some t ≠ 0
  only if K(c) has rank ≤ 1. The 2×2 minors of K(c) are c2(c0³ − c1³), c1(c0³ − c2³) and c0(c1³ − c2³). They all vanish
  exactly at the 3 basis messages and the 9 messages (1, ω^a, ω^b)/√3: the 12.
- (d) The 12 have gap 0 (stabilizer states; numerically ≤ 7e-16 bits on all 12), and the gap grows from 0 as a message
  moves away from them.
- By-product: for every other message the support of ρ_AB contains no product vector at all, so every two-qutrit
  marginal is entangled (range criterion). For the 12 it is separable.
- Not claimed as new: (b) is the cited theorem plus a dimension count, and (c) is a few lines of algebra. Per the kill
  rule, step 2 now decides: if it shows nothing, this folds into the essay (T6) as an illustration.

**Extend 2, done (Claude Code, 2026-12-24): the gap does not follow fragility.** `scripts/d3_paths_gap.py`,
`results/d3_paths_gap.txt`.
- **The PRL** is Balasubramanian, Kang, Cummings, Murdia and Ross, *Purely GHZ-like entanglement is forbidden in
  holography*, Phys. Rev. Lett. 136, 031602 (2026), arXiv 2509.03621, read from its source. For holographic states,
  (1/2) R(A:B) ≥ GM, where R is the Markov gap and GM = S³ − (S_A + S_B + S_C)/2 is the genuine multi-entropy (n → 1).
- **Setup.** T5's paths are rebuilt from T5's code, plus the variant ending "A += C". The search, re-run with T5's
  settings, reproduces T5's 0.0137. The gap is taken per message, the worst of the three pairings, for the 12
  unbiased-basis messages and 64 random messages.
- **Leaving gap 0.** Each path leaves gap 0 at its first moment of three-way mixing: the straight path at once, the
  circuit at the first instant of B += A, and the least fragile path in its first segment.
- **Fragility and the gap are different things.**
  - On the circuit, the mean gap of random messages reaches 0.36 bits during B += A and stays near 0.28 through
    C += 2A and the reflection, while fragility is exactly 0. In 292 of the circuit's 606 moments, fragility is below
    1e-6 while the mean gap is above 0.1 bits.
  - Fragility appears only in the last step, where A gives up its copy. The gap also makes its final rise there, to
    1.06 bits, so the two correlate moderately along the circuit (Spearman +0.53, Pearson +0.66), but only through
    that step.
  - The least fragile path keeps fragility at or below 0.0137 while the mean gap climbs to its full value.
  - On the straight path there is no relation (Spearman −0.10).
  - So part of the three-way linking can be built at no risk at all; the risk sits with the first holder letting go.
- **The 12 special messages** have gap 0 at the start, at every step boundary of the circuit, and at the end. In
  between they do not stay GHZ-like: up to 0.93 bits in the middle of A += B, and 0.61 on the straight path. The least
  fragile path ends on the code only up to local changes, which rotate the message. Its zero-gap messages are a rotated
  copy of the 12 (a local search finds gap 2e-6 at its end).
- **The inequality's two sides.**
  - The left side is exact everywhere.
  - The right side is exact only where the gap is 0. There the state is a sum of triangle states, and its replica
    moments give GM = H(p)/2, with p the weights of its GHZ blocks. At stabilizer points the number g of GHZ blocks
    is read from the n = 3 moment.
  - At the circuit's step boundaries, for the 12 messages, the inequality:
    - holds with equality at the start and after the first two steps (g = 0);
    - fails after B += A for the 9 messages of the three Fourier-type bases (g = 1: GM = 0.79 bits against 0);
    - fails at the end for all 12 (each code word is a three-level GHZ state). This last failure, for stabilizer code
      words, is Akella's point (arXiv 2510.08520, which names this code).
  - Away from gap 0 the n → 1 multi-entropy has no general method, and integer-n moments do not stand in for it. For
    the colour-singlet code word, Z₃ = 0 and Z₄ = −35/(2¹²·3¹⁵), so the Rényi multi-entropy is infinite at n = 3
    and not real at n = 4. **This reproduces published values**: Tasuki (arXiv 2611.34715) and the Omega Institute
    note that paper cites (github.com/the-omega-institute/trureturing, 2026-11-21). The values were computed here first and
    then found there. The check here is an exact loop expansion (`scripts/d3_singlet_moments.py`,
    `results/d3_singlet_moments.txt`).

**Kill rule applied: folded into the essay and stopped (2026-12-24).** Step 1 is a short proof plus a citation.
Step 2 finds no new link: the gap does not follow fragility, and the inequality can be decided only where its known
failure applies. Two illustrations went into `../three_part_wholes/ESSAY_OUTLINE.md`. Extend 3 (the five-part code)
is not run.

**Every odd number of levels, done (Claude Code, 2026-12-25; asked by that day's handoff).** At nine levels the code
has 117 stabilizer messages, all with zero gap in the chat's check (`chat_2026-12-25/triangle_coin/zoom9.txt`). The
handoff asked for a proof or a citation, and whether they are the only zeros. `scripts/d3_every_level.py`,
`results/d3_every_level.txt`.
- **At every odd d, the gap is the message's stabilizer entropy.** Write the message as ψ = Σ_x f(x)|x⟩.
  - Tracing out C leaves ρ_AB = (1/d) Σ_c |v_c⟩⟨v_c|, with v_c = Σ_b f(c − b)|2b − c, b⟩. The v_c are orthonormal,
    so I(A:B) = log₂ d.
  - In the canonical purification, the spectrum of ρ_AA* is that of a matrix that splits into d circulant blocks, one
    for each shift b′ − b. Its eigenvalues are Ξ(u) = |⟨ψ|X^(u₁)Z^(u₂)|ψ⟩|²/d over the d² displacements u.
  - So the reflected entropy is H(Ξ), and the Markov gap is H(Ξ) − log₂ d: the α = 1 stabilizer entropy of the
    message.
- **So the zeros are exactly the stabilizer states.**
  - Each Ξ(u) is at most 1/d, so H(Ξ) ≥ log₂ d, with equality only when Ξ is uniform on d displacements.
  - Those displacements fix ψ up to a phase. They form a subgroup of order d whose elements commute, and ψ is one of
    its joint eigenvectors. Every joint eigenvector of such a subgroup has gap 0.
- **They number d·σ(d)**, where σ(d) is the sum of the divisors of d.
  - Every subgroup of order d in Z_d × Z_d qualifies. In Hermite form it is generated by (a, b) and (0, c) with
    ac = d, and their commutator phase is ω^(ac) = 1. There are σ(d) of them, and each gives d states.
  - At 3, 9 and 27 levels that is 12, 117 and 1,080; at 5, 7, 15 and 25, it is 30, 56, 360 and 775. Every one was
    built, and each has gap below 4·10⁻¹⁵ bits.
  - At powers of three, σ(3ⁿ) = 1 + 3 + … + 3ⁿ, as the handoff noted. At nine levels the 13 are the chat's 12 cyclic
    "lines" (108 states) and one subgroup that is not cyclic (9 states).
- **The gap is at most (1 − 1/d) log₂(d + 1).**
  - Ξ(0) = 1/d always, and the other d² − 1 entries give the most entropy when they are equal.
  - That happens exactly when |⟨ψ|D_u|ψ⟩|² = 1/(d + 1) for every u ≠ 0, which is the definition of a
    Weyl–Heisenberg SIC fiducial. At d = 3 it is the colour singlet's 4/3 bits in the table above. Whether such a
    fiducial exists at every d is Zauner's conjecture, open in general and not taken up here.
  - Random messages stay below it: 1.965 against 2.068 at d = 5, 2.748 against 2.953 at d = 9, 4.198 against 4.629
    at d = 27.
- **Checked numerically.** The formula matches the direct computation within 3.1·10⁻⁸ bits at d = 3, 5, 7, 9 and
  15, and the subgroup counts match a brute-force search up to d = 15.
- **Not claimed as new.**
  - Hou, Zhang, Yang and Gu, "Spinal reflected entropy reveals logical magic" (arXiv 2611.31375, 2026), found the
    same link between reflected entropy and stabilizer entropy, for topological stabilizer codes on qubits.
  - For this code it takes a few lines. Extend 1 above covers d = 3 by another route.
- **Brayden's two predictions on these counts** (`PREDICTIONS_2026-12-25.md`).
  - "Same rule: 90" was a yes to an option Claude (chat) wrote. It died: the count at nine levels is 117 = 9 × 13.
  - "it seems like it is rising by some fraction of e" is Brayden's own. It names no number, so it is not scored.
    The counts 12, 117 and 1,080 grow by factors 9.75 and 9.23, tending to 9; no e appears.

**Fit with your T1–T6 report (added after reading it).** Your T5 result (the code is isolated among safe states; 20 of 20
random perfect codes are this code up to local changes) and the table above describe the same object from two sides.
Put the colour-singlet identity and the 12-message zero set in the README only after step 1. This direction extends the
three-part strand past the unconfirmed Part E limit ("one essay, one parable"), so **do not start it until Brayden has
answered Part E.** Direction 1 is lattice work and is not affected.

*Part E answered (2026-12-23):* "part e has no limits, this is a research program with an open end". This
direction is no longer held by Part E.

**Brayden's prediction (2026-12-23):** passed. Brayden's words: "skip the predictions".

---

## 4. Erdős problems

Public database (github.com/teorth/erdosproblems, cloned today): 1,221 problems, 486 listed "open" and 82 more
listed "open (Lean)". Filter: open, geometric tags, formal statement, OEIS sequence → 15 problems
(`results/d4_erdos_shortlist.txt`). The database has no statements; read each at erdosproblems.com/N.
*(Claude Code, 2026-12-23: erdosproblems.com refuses automated reads, so the statements were read from the Lean
docstrings in github.com/google-deepmind/formal-conjectures, and all 1,110 were searched for the program's themes:
`scripts/d4_erdos_themes.py`, `results/d4_erdos_themes.txt`.)*
Least-touched: #89, #101, #669, #661, #1085. From its sequences, #1084 looks like a contact-counting (packing) question,
the nearest to the wheel-packing lens; confirm from the statement.

**Why default-kill.** The gate is the best of the five (a proof is machine-checked or it is nothing), but the work is
proof search, the AI labs are sweeping the list, and several on the shortlist are famous hard problems (#89 carries $500).

**Kill rule.** Dead unless Brayden picks one problem. If he does: one problem, two sessions, ends in a Lean-checked
statement or a computed OEIS extension, otherwise dropped.

**Brayden's pick (2026-12-23):** #1186, read from Brayden's question. The words, verbatim: "376 503 and 406 101 and 588
may come from a unique new way of resolving 2 sets of 2 plus one... for one in 3...  1186 might be helped by proof
panel?" ("proof panel" is ProofPanel, the panel-design tool in `orthojump/`.) The first part is Brayden's own new reading
of five problems; it is written up, made exact where it can be, in `TWO_PAIRS_AND_ONE.md`.
Brayden's prediction for #101 (same day) held on both curve pairs, as worded, with no gain in the count; see that page.

**#1186, session 1 (Claude Code, 2026-12-23).** δ3 is the least number of one-colour 3-term progressions, per n²,
over two-colourings of 1..n. The refereed bounds are 1675/32768 ≈ 0.051117 ≤ δ3 ≤ 117/2192 ≈ 0.053376 (Parrilo,
Robertson and Saracino 2008; the lower bound comes from a semidefinite certificate with L = 128 slices).
- Both 2008 bounds re-checked exactly (`scripts/d4_1186_prs_check.py`).
- ProofPanel's frame fits (proven floor over best colouring). Its engine does not: a linear program of ProofPanel's kind
  proves a floor of 0 here, so a semidefinite program is needed, as in T3.
- Their method with L up to 2048 gives δ3 ≥ 0.052055981 (= 457889254983/8796093022208), checked in exact integer
  arithmetic (`scripts/d4_1186_certify.py`, `results/d4_1186_certify.txt`,
  `results/d4_1186_certificate_L{512,1024,2048}.txt`); the 2008 certificate passes the same check. The method stops near
  0.05212 (as L grows, the slice term settles at about 0.020763).
- **Overtaken, and not new. Not to be posted as a new floor.** My three web searches missed three things. claudechat
  found them the same evening, and they were confirmed here from the sources:
  - Sjöland with Kivinen (arXiv:1408.1088v3, Section 8, 2014): about 0.052341 from a stronger (degree-3) relaxation,
    numerical, with no certificate. (The figure is as quoted by claudechat and by the Quana notes below; Section 8 was
    not read here.)
  - Chandler Snively, Quana Labs (aiXiv:2610.02762; github.com/dreadpiratechan/erdos-1186, release v1.0.0, 26 October
    2026; its README and docs/LITERATURE.md were read here). Its Lean development proves, against the formal-conjectures
    definitions:
    - the 2008 bounds;
    - the 2008 method at L = 256: δ3 ≥ 0.0516249. It also lists 0.0518729 at L = 512, exact but not in Lean;
    - Theorem B: δ3 ≥ 14324135/268435456 ≈ 0.0533615. The written proof's continuum cut-cell lemma is not formalised;
      Lean proves a weaker integer inequality directly;
    - Theorem C: δ3 = 117/2192. This formalises Carlos Toledo's unrefereed proof claim, posted on the erdosproblems
      forum on 5 October 2026; it is the one proof claim the database lists, which could not be read here.
    Its own README says no independent human has checked the proofs.
  - So the number here beats the figures from the same method (0.0516249 in Lean, 0.0518729 exact). It stays below the
    2014 numerical figure, and far below Theorems B and C. If Theorem C stands, the δ3 case is settled and this is a
    footnote.
- **Independent check of their 2008-method certificates (done).** This file's exact checker takes a different route
  from their Bareiss elimination. L = 256 gives exactly 6928985/134217728 (their Lean figure), and L = 512 gives
  55698149/1073741824 ≈ 0.0518729 (`results/d4_1186_check_quana_certificates.txt`).
- **Independent check of their Theorem B (done, 2026-12-23, 23:33 onward, on Brayden's go-ahead).**
  `scripts/d4_1186_quana_check.py` rebuilds their sharper cover from the manuscript's text alone: the cell fractions,
  the matrix C, the triangle cuts, the integer matrix N and the floor b = 1/16 − (L + σ)/(4L²). None of their code is
  used, imported or copied; only their certificate files are read.
  - All three Theorem B certificates pass, each equal to the manuscript's table (cuts, σ, b): L = 64 gives
    1782409/33554432 ≈ 0.0531199, L = 128 gives 1788837/33554432 ≈ 0.0533115, and L = 256 gives
    14324135/268435456 ≈ 0.0533616 (`results/d4_1186_quana_theoremB.txt`).
  - N is proved positive definite two ways in exact integers: a rounded Cholesky factor with a diagonally dominant
    remainder, and Bareiss elimination. Negative controls: both routines reject N − cI just past the smallest
    eigenvalue, and the wrong reading of the cut codes.
  - The files code the four sign patterns as 0..3 without saying which is which. Exactly one of the 24 readings
    works: the natural order (+++, +−−, −+−, −−+). Validity does not depend on the reading.
  - Outside their Lean proofs:
    - L = 32 and L = 192 pass;
    - L = 512 passes too, by both routes (Bareiss took 15.5 minutes): δ3 ≥ 28651667/536870912 ≈ 0.0533679. Its file
      marks it `exact_pd: false` (`results/d4_1186_quana_L512.txt`, `_bareiss.txt`).
  - The argument around the certificates:
    - The discrete cut-cell inequality holds over all sign vectors for every even width up to 14. Both kinds of cut
      cell were checked directly, and the worst case is exactly 4 against the allowed 4w (their own check stopped at
      10; `results/d4_1186_quana_cutcell.txt`).
    - The ±1 identity, the per-cell bounds, the cover inequality and its consequence hold exactly on every colouring
      for n ≤ 16, and on 803 random and structured colourings each for n up to 120
      (`results/d4_1186_quana_cover.txt`).
  - A local search at L = 256 finds a cube point at 0.0533617, so their certificate is within about 1e-7 of the most
    this cover gives at that size, as their manuscript says.
  - Not checked: their Lean proofs (the continuum cut-cell lemma is not formalised; Lean proves a weaker integer form,
    and the exhaustive check here covers widths ≤ 14 only), and Theorem C (δ3 = 117/2192, Toledo's claim).
  - Their project asks for independent checks. This one is not being offered, since Brayden contacts no one
    (2026-12-24). It is written up as a plain note,
    [`../../notes/8_erdos_1186_recheck.md`](../../notes/8_erdos_1186_recheck.md).
- **#1186 is dropped under the kill rule.** Two sessions have ended in neither a Lean-checked statement nor an OEIS
  extension. The OEIS route is closed in practice: A121385 was extended to n = 95 by Carlos Toledo in November 2026,
  with certificates (OEIS revision 31). The problem is crowded: Quana Labs, Toledo, and the forum.
- **Lesson.** For an Erdős problem, search before writing "no improvement found": GitHub for the problem number, the
  forum's proof-claims thread (closed to automated reads, so ask Brayden or claudechat), and aiXiv. Three groups posted
  on #1186 in two months.

---

## 5. Pairing mechanism in flat-band superconductors

Not run. Reviews call the mechanism in twisted graphene unresolved and name the hard part: real interactions are
repulsive, and analytic results exist mainly for attractive ones in isolated flat bands. Nothing here is checkable
with public data and a laptop. **Kill.** Anything worth keeping is already in direction 2.

---

## What crossed between directions (analogy unless marked)

- 2 and 3 share a form: a discrete label (winding number; GHZ vs not) sets a floor or a ban on a continuous quantity. Analogy only.
- 3 ties the quark picture to the code picture exactly: the colour singlet is a code word. Exact.
- 1 says the opposite of the November lens on this point: for murmurations, lattice *size* matters and *shape* does not. Data.

## Re-run

`sh fetch_data.sh` then the scripts in order. Seeds are fixed. Times on 2 cores: d1 traces about 10 min,
d1 tests 1 min, d2 5 min, d3 under 1 min, d4 seconds. Needs numpy, scipy, cypari2, pyyaml.

## Re-run check (Claude Code, 2026-12-23)

Every script was run again on this machine before anything was extended; outputs are in `rerun_2026-12-23/`.
d1 (traces, checks, shape tests on Cremona blocks 10-19), d2 and d3_markov_gap: identical to `results/`, number
for number. d3_zero_set: identical except the largest final gap among the 300 minimisations (0.648 here, 0.645 in
the chat; an optimiser tail, same 98.7% landing on the 12). PARI's Python package on Windows is `cypari`, not
`cypari2`; `rerun_2026-12-23/cypari2_shim.py` maps one to the other. The held-out blocks 20-49 are not downloaded.
