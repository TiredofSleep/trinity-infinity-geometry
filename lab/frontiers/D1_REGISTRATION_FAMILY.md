# Direction 1, extend 8: which lattice of an isogeny class carries the shape effect, and which statistic decides (registered before any trace is computed)

Written by Claude Code on 2026-12-25, after Brayden's "new zip in downloads, keep going". It registers two tests from
that day's handoff:
- **Part A, the family test.** The draft Claude (chat) wrote that afternoon, registered as written, with the additions
  marked below.
- **Part B, which statistic decides.** a_p/√p or raw a_p, fixed before either is used on a fresh set (the handoff's
  third item).

Brayden's words are quoted with their times. The readings that make them exact are Claude's (chat). The added rules,
the power and the predictions are Claude Code's. The save time and the sha256 values are on the last line.

## Part A. The family test

### The draft, as written

Claude (chat) wrote it at 13:57–14:05 CST and added the addendum at 14:56, before any set below was used for it. It
is reproduced unchanged (the copy received is in `chat_2026-12-25/family_test/`):

> # Registration draft: which lattice in an isogeny class carries the murmuration shape effect?
> Written 2026-12-25 13:57-14:05 CST by Claude (chat), before family_test_lowpower.py was run.
>
> **Brayden's words** (answer to a three-way choice, typed by him, 2026-12-25): *"Roundest and thinnest are two sides of
> the coin, with optimal being the edge.. extrapolate from there"*
> Kind of input: his own sentence, in reply to options Claude wrote (roundest / optimal / thinnest).
>
> **Made exact (Claude's reading, not his words).** In a class whose lattices differ, the flip is the swap of the
> roundest and the thinnest lattice; the edge is what the flip leaves fixed, the optimal curve. So:
> - F1. The shape effect is strongest when each class is represented by its optimal curve's lattice.
> - F2. Representing each class by its roundest or by its thinnest lattice weakens it, and by about the same amount
>   (the two faces are equivalent).
> **Rival reading (Claude).** The effect follows one face: it is strongest for the roundest (or for the thinnest) and
> weakest for the other, with the optimal curve in between.
> **A fact already seen that bears on the reading** (class_shapes.py, before this file): in classes whose shapes differ the
> optimal curve IS the roundest in 57.4% and the thinnest in 39.3%; it lies strictly between in only 3.4%. So "optimal is
> the edge" cannot mean "optimal sits between the two"; it can only mean F1/F2.
>
> **Statistic.** Classes of rank 2 whose curves do not all share one shape. Profile: mean of a_p/sqrt(p) in 15 bins of
> p/N up to 0.15. For each representative (optimal, roundest, thinnest): thirds of that lattice's elongation inside
> strata of conductor (5) x that lattice's own regulator (4); RMS over bins of top third minus bottom third; z against
> 2,000 shuffles inside strata.
> **Scoring on a properly sized set:** F1 holds if z(optimal) exceeds both others by at least 2; F2 holds if
> |z(roundest) - z(thinnest)| < 2. The rival holds if one face exceeds the other by at least 2 and the optimal is between.
> **This run decides nothing.** It uses the opened 100,000-200,000 set, about 6,000 such classes, where the whole-set
> effect was only z 3.1. Expected z values here are near zero. It is run to test the script. Claude Code should run the
> registered version on every set it holds (about 850,000 classes, roughly one in ten usable).
>
> ---
> ## Addendum, 2026-12-25 14:56 CST: Brayden's answer on what "the edge" means
> Asked whether "optimal being the edge" means the effect is strongest there or that it is the zero crossing with the
> two faces showing opposite signs, he answered: *"zero is never truly reached"*.
> **Made exact (Claude's reading):** the optimal curve is the crossing, not the peak, and the crossing is not exact.
> - F3a. The two faces carry opposite signs: the top-minus-bottom difference curve built on the roundest lattices and
>   the one built on the thinnest lattices are negatively correlated across the p/N bins.
> - F3b. The effect built on the optimal curves is smaller in size than either face's, and is not zero.
> F3 replaces F1 (it contradicts it). F2 stands. The rival is unchanged.
> **Already seen before this addendum** (family_test_lowpower.txt): z 1.8 optimal, 0.5 roundest, 2.4 thinnest, at a
> size where nothing is decided. So F3b has been glimpsed on this set and must be scored on other data. F3a has not been
> looked at; family_test_signs.py computes it next, on the same low-power set, to test the script only.
> **Scoring at full size:** F3a holds if the correlation is negative and below the 2.5% point of a label-shuffle null.
> F3b holds if z(optimal) is below both faces' z by at least 2 and above 2 itself.

### Kinds of input

- **Brayden's:** two sentences, each a reply to a question the chat wrote.
  - "Roundest and thinnest are two sides of the coin, with optimal being the edge.. extrapolate from there" answered
    a three-way choice (roundest, optimal, thinnest).
  - "zero is never truly reached" answered a two-way question about what "the edge" means.
- **Claude (chat)'s:** the readings F1, F2, F3a and F3b, and the rival. F3 replaces F1.
- **Claude Code's:** everything below this heading.

### Sets

- **The test needs isogeny classes.** Cremona's tables list them. The Stein–Watkins tables (sets W and X, and the
  prime-conductor set P) do not, so only Cremona's sets can be used.
- **The three Cremona sets held have 277,087 rank-2 classes.** In 29,007 of them (10.5%) the curves do not all share
  one shape. The draft expected about 850,000 classes, one in ten usable: the share is right, the count was too high.

| Set | Conductors | Rank-2 classes | More than one curve | Shapes differ | Optimal is the roundest / thinnest / between |
|---|---|---|---|---|---|
| S | 10,000–99,999 | 43,527 | 8,794 | 4,794 | 2,757 / 1,851 / 186 |
| first look | 100,000–199,999 | 55,813 | 11,253 | 5,996 | 3,439 / 2,354 / 203 |
| C | 200,000–499,999 | 177,747 | 35,609 | 18,217 | 10,233 / 7,386 / 598 |

(`scripts/d1_family_classes.py`, `results/d1_family_classes.txt`. Shapes only: heights and regulators.)

- **Decides: S and C pooled, 23,011 classes.**
  - On S and C, only the optimal curves (number 1 in each class) have met a trace before. Those runs used raw a_p on
    every rank-2 class: the registered shape effect, z 6.2 on C, repeated on S at z 6.1 along C's curve.
  - The roundest and thinnest lattices have never been compared with any trace there. The shape effect on S and C
    has only been measured with raw a_p.
  - So the optimal arm is partly known. The comparison is not.
- **Recorded, no decision:** S alone, C alone, the first look (opened by the chat's low-power run), and raw a_p on S
  and C pooled.

### Exact rules (`verdicts()` in `scripts/d1_family_test.py`)

- **The statistic is the draft's.**
  - Profile: mean a_p/√p over the primes (bad primes included) in each of 15 bins of p/N below 0.15.
  - Each class is labelled three ways, by the elongation of its optimal curve, of its roundest lattice and of its
    thinnest lattice. The labels are thirds inside strata of conductor quintile × that lattice's own regulator
    quartile. Strata of fewer than 30 classes are left out.
  - Statistic: RMS over the bins of (top-third mean − bottom-third mean). z against 2,000 shuffles of the labels
    inside strata.
- **F2:** held if |z(roundest) − z(thinnest)| < 2; died otherwise (the draft's rule).
- **F3a:** held if the correlation of the roundest- and thinnest-based difference curves is negative and below the
  2.5% point of both nulls; died if it is above the 97.5% point of the overlap-keeping null; not decided otherwise.
  - The draft gave the holding rule and one null, the two labels shuffled independently. Added here: the death rule,
    and a second null that permutes the profiles among classes inside cells of conductor quintile × all three
    regulators' quartiles.
  - The second null keeps the overlap of the two labellings (a class is often low on both), so a correlation that the
    overlap alone produces cannot kill F3a.
  - On the first look the two nulls barely differ: their 2.5% and 97.5% points are −0.51 and +0.53 (independent)
    against −0.50 and +0.55 (overlap-keeping).
- **F3b:** held if z(optimal) is at least 2 below both faces' z and above 2 itself (the draft's rule); died if
  z(optimal) is above either face's z; not decided otherwise.
- **The rival:** held if one face's z exceeds the other's by at least 2 and z(optimal) lies between them; died
  otherwise (the draft's rule).
- **F1** was withdrawn by the draft's addendum. Its criterion, z(optimal) at least 2 above both faces, is printed and
  not scored.
- **Seeds:** 20261225 + 1, 2, 3 for the optimal, roundest and thinnest arms, + 4 and + 5 for F3a's two nulls. S alone,
  C alone and the first look add 10, 20 and 30. Raw a_p adds 40.

### Power, stated before sealing (`scripts/d1_family_power.py`, `results/d1_family_power.txt`)

It uses the first look only.
- **Method.**
  - The noise of the three difference curves is estimated jointly from 2,000 permutations of the profiles.
  - The true curves are taken to be the first look's, each shrunk by the noise's expected share. The optimal's curve
    keeps 0.68 of its size, the roundest's 0.39, the thinnest's 0.72.
  - The noise is scaled to each set's size, and 4,000 simulated runs per size are scored with the rules above.
- **The model was checked.** On half-size subsamples drawn without replacement, the mean z's (1.28, 0.18, 1.16) are
  close to the model's predictions for them (1.05, 0.28, 1.29).
- **At the deciding size, 23,011 classes:**

| | z optimal | z roundest | z thinnest | F3a correlation |
|---|---|---|---|---|
| simulated | 5.72 ± 1.42 | 1.57 ± 1.20 | 6.56 ± 1.31 | +0.31 ± 0.21 |

  - F2 dies in 96% of runs and F3b in 99%.
  - F3a is not decided in 88% and dies in 12%. It held in none of the 4,000 runs.
  - The rival holds in 66%. F1's criterion is met in 6%.
  - At S's size alone (4,794) the outcomes are less sure (F2 holds in 61% of runs, F3b dies in 82%). At C's size
    (18,217) the shares are close to the pooled ones.
- **What this means.** If S and C behave like the first look, F2 and F3b will die, F3a will stay undecided, and the
  rival will hold about two times in three.
- **A dead method, kept as evidence.**
  - An earlier power run drew classes with replacement. It gave z 9.7, 7.2 and 10.3 at the deciding size.
  - That method fails: a class drawn twice keeps its label and its profile, while the shuffle null splits the pair, so
    duplicates inflate z.
  - Shown on the first look: with the profiles permuted so that no shape effect is left, such draws still give
    z +1.6, +1.1 and +1.6, where a fair method gives about 0.
  - Its output is in `results/d1_family_power_bootstrap_DEAD.txt`. It is not used.

### Claude Code's predictions (not Brayden's)

From the simulation's majority outcomes:
- **F2 dies.** The thinnest lattices carry the effect more strongly than the roundest.
- **F3b dies.** The optimal curve's effect is not smaller than both faces'.
- **F3a is not decided.**
- **The rival holds.** The thinnest face is strongest, the roundest weakest, and the optimal lies between.

### What the outcomes would mean (written before the run)

- **F2 and F3b dead, the rival held:** the effect follows one face.
  - The optimal curve would sit between because it is the roundest lattice in 57% of these classes and the thinnest
    in 39%.
  - Brayden's sentence, as made exact here, would not describe it. Other readings of it stay open.
- **F3a held:** the two faces carry opposite signs. That is the strongest form of Brayden's reading.
- **F2 and F3b held:** Brayden's reading, as made exact, holds on fresh classes.

### Run

1. Seal this file and commit it with the scripts and results named on the last line.
2. Compute the traces with `scripts/d1_family_traces.py` for S, C and the first look. It checks a_p against point
   counts first and prints counts and timings only.
3. Run `python d1_family_test.py CLASSES_S TRACES_S CLASSES_C TRACES_C CLASSES_F TRACES_F` once. Save its output as
   `results/d1_family_test.txt` and add the outcome below the last line.

## Part B. Which statistic decides the shape effect: a_p/√p or raw a_p?

- **The question.** The handoff's third item: register which statistic decides before using it on a fresh set.
- **What was seen (opened).**
  - On the first look (55,813 rank-2 curves, number 1 of each class), the chat's `coin_harmonics.py` found the shape
    effect at fixed conductor and regulator at z 3.1 with a_p/√p and at z 1.5 with raw a_p.
  - The chat writes a_p = 2√p cos θ_p, so a_p/√p = 2 cos θ_p, the first harmonic of the turning angle.
  - Recomputed here with other shuffles: z 2.90 and 1.55.
- **The fresh set: set X's tables a.020–a.024.** These are Stein–Watkins curves with conductors 2,000,000–2,499,999.
  - It takes every curve that passed round 12's rule (rank 2 proved, analytic Sha a square): 174,449 curves.
  - Round 12 read these curves' shapes and bad-prime data. No a_p profile or trace sum has been computed for any
    curve of set X.
  - Tables a.025–a.049 are not used here. Their traces stay uncomputed for later tests.
- **The statistic is `coin_harmonics.py`'s "elongation y, fixed: conductor, regulator".**
  - Profile: mean of U over the primes (bad primes included) in each of 15 bins of p/N below 0.15.
  - Labels: thirds of the elongation inside strata of conductor decile × regulator quintile. Strata of fewer than 30
    curves are left out.
  - Statistic: RMS over the bins of (top-third mean − bottom-third mean). z against 2,000 shuffles of the labels
    inside strata.
  - The shapes are round 12's, from its own function on the height Gram matrix. The regulator is that matrix's
    determinant.
  - **U = a_p/√p decides.** Raw a_p is computed in the same run, on the same labels.
- **Rules.**
  - **B1, the effect is there in a_p/√p:** held if z ≥ 3; died if z < 1; not decided otherwise.
  - **B2, a_p/√p shows it better than raw a_p:** held if z(a_p/√p) − z(raw) ≥ 2; died if z(raw) − z(a_p/√p) ≥ 2;
    not decided otherwise.
  - Seeds: 20261226 + 1 (a_p/√p) and + 2 (raw).
- **Power** (`scripts/d1x_power.py`, `results/d1x_power.txt`). It uses the first look only and Part A's method.
  - At 174,449 curves: z 6.93 ± 1.29 with a_p/√p and 3.75 ± 1.27 raw; the difference is +3.17 ± 0.67. B1 holds in
    99.9% of 4,000 runs and B2 in 96.5%.
  - The model's check on half-size subsamples ran 0.4 to 0.5 low (observed z 2.14 and 1.19, predicted 1.64 and
    0.82).
    So these figures may understate.
  - They are a rough guide only. Set X is another population, Stein–Watkins curves at about 15 times the conductor,
    and each of its bins holds about eleven times as many primes per curve.
  - The old with-replacement method gave z 10.9 and 7.6. On profiles with no shape effect it gives +3.3 and +2.9, so
    it is dead here too (`results/d1x_power_bootstrap_DEAD.txt`).
- **Claude Code's predictions:** B1 holds; B2 holds.
- **Pipeline test, on opened data** (`results/d1x_pipeline_W.txt`).
  - On the first 4,000 curves of set W's table a.005, the trace script reproduced set W's stored raw sums exactly.
  - The test then ran end to end: z 0.41 and 0.43 at that size, which decides nothing.
- **Run.**
  1. Compute the traces with `scripts/d1x_traces.py`, one table per worker, five workers at below-normal priority.
     Set W's table a.019 took 2.8 hours; these will take about 3 to 4. The script checks a_p against point counts
     first and prints counts and timings only.
  2. Run `python d1x_test.py S2_DIR TRACES_DIR 020 021 022 023 024` once. Save its output as `results/d1x_test.txt`
     and add the outcome below the last line.

## After the runs

- **The ledger rows come after the outcomes.**
  - F2, F3a and F3b are Brayden's sentences made exact ("[author: sentence made exact]").
  - The rival and B1–B2 are Claude's. F1 is recorded as withdrawn.
- **No novelty is claimed.** The literature is checked again before anything here is called new.

---
Saved 2026-12-25 17:14:54 CST. sha256 of this file as saved (everything above this line, trailing newlines removed, LF line ends as stored in git): 269cd6b96d29724b23754608e979f14c4fc1b5ebf0c0466ad874f33920f989a8. sha256 at registration (LF line ends, paths from lab/frontiers/): scripts/d1_family_classes.py: 49e53f0d23d276db4e04a8315543a1bb0c0a9dd13c611b3e68fffd667ceb95db; scripts/d1_family_traces.py: 37dc8752af4335b17a14398e6e8edca6fdda52c26da8bc3f9c4918091e4af2f8; scripts/d1_family_test.py: e87b440eaa72328ec96ff83552576ece440fd6db857ca504fa46d5e29f386768; scripts/d1_family_power.py: 37e06031c9fd933e2ee6a182c6d2745546a0ef04a592e6ee530190b616f0b0d8; scripts/d1x_traces.py: 02a13a09ade74fb89ec6a7b77361d9a9ed8e8f222a5f3116781e893ba09fe7fc; scripts/d1x_test.py: 95ac32a5b0d7ee34cb6f6b5de4f049b583c4642ab2e214599e0bc67f2eeed7a4; scripts/d1x_power.py: c6e1a19310356897deac6f580571d97d60b06df24ba7b0f7ad1e45bf79f21177; results/d1_family_classes.txt: 863c4033614659932c6d7d756f43a713a7a5103025930a1e5868699faf8ebae6; results/d1_family_power.txt: ea26a788f10c61459b1dd537c57187650d23ea8633492272e8072a237eb170ca; results/d1_family_power_bootstrap_DEAD.txt: fc00aaf6c710bb81c7da12e3e2110d67bc968966dac072e094c6fe61567df1c9; results/d1x_power.txt: 6399c1899c2ce5abb5c05cda77b0f7b4478713f90fc5c530f5cad2133ff314de; results/d1x_power_bootstrap_DEAD.txt: 348ebbb1891ed199227e5234b08a0e39cb3605f5d198cc0d42247406431eccb8; results/d1x_pipeline_W.txt: 3f6c8ec4951374d77289717443356fc063866a46b37ac5e990bb543c0856c11d; chat_2026-12-25/family_test/FAMILY_REGISTRATION.md: 603a86256a173457c461b1a8fa7b66c6572d75053cb51d9be82e69532ff0224d; chat_2026-12-25/triangle_coin/coin_harmonics.py: 5883f96d29b3744947039a14db28a13c8798d74f3d9f71f9e00d93199182f5a4. No trace of S, C or set X had been computed for these tests.

---

## Outcome of Part A (added after the run, 2026-12-25)

**The run.** `python d1_family_test.py classes_S.npz traces_S.npz classes_C.npz traces_C.npz classes_first.npz
traces_first.npz`, run once, from 17:58:34 to 17:59:59 CST. This file and its scripts reached GitHub at 17:57:12,
before the run. The whole output is `results/d1_family_test.txt`.

**A slip in the title.** It says "extend 8". Set W's registration is extend 8, so this one is extend 9, as
`FRONTIERS.md` numbers it. The text above the seal is left as sealed.

**Checked before the run.**
- Everything above the seal line still hashes to `269cd6b9…`, and all 15 files named in the seal still match.
- The traces: 4,794 classes for S, 5,996 for the first look and 18,217 for C, the counts in the table of sets. Each
  set first checked a_p against point counts at the primes below 60 on 20 classes: 282 of 282, 264 of 264 and 279 of
  279 agreed. No trace job logged an error.

**What it found, on S and C pooled (23,011 classes, a_p/√p), the set that decides.**
- z: 4.62 for the optimal curve, 0.60 for the roundest lattice, 4.52 for the thinnest lattice.
- **F2: DIED.** The two faces' z differ by 3.92; the rule needed less than 2.
- **F3a: NOT DECIDED.** The correlation is +0.317: not negative, so it cannot hold, and below the overlap-keeping
  null's 97.5% point (+0.540), so it does not die.
  - The nulls' 2.5% and 97.5% points: −0.525 and +0.525 (independent shuffles), −0.520 and +0.540 (overlap-keeping).
- **F3b: DIED.** z(optimal), 4.62, is above both faces' z.
- **The rival: DIED.** The thinnest face leads the roundest by 3.92, but z(optimal) does not lie between the faces: it
  is 0.10 above the thinnest.
- **F1, withdrawn by the draft's addendum:** its criterion, z(optimal) at least 2 above both faces, is not met (4.62
  against 4.52).
- The roundest lattice gives a class the same third as the optimal curve does in 44.3% of classes, the thinnest in
  31.6%. Unrelated labels would agree in about one in three.

**Recorded, no decision.**

| Set | Classes | z optimal | z roundest | z thinnest | F3a correlation | The same rules would give |
|---|---|---|---|---|---|---|
| S alone | 4,794 | 3.28 | −0.46 | 2.87 | +0.327 | F2 died, F3a not decided, F3b died, the rival died |
| C alone | 18,217 | 2.24 | 0.90 | 3.19 | +0.205 | F2 died, F3a not decided, F3b died, the rival held |
| first look | 5,996 | 1.87 | 0.54 | 2.26 | +0.514 | F2 held, F3a not decided, F3b died, the rival died |

- Raw a_p on S and C pooled: z 2.98 for the optimal curve, 0.42 for the roundest lattice, 1.27 for the thinnest.
- The first look gives the same values as the recomputation in `results/d1_family_power.txt`.

**Against Claude Code's predictions above.**
- F2 dies, F3b dies, F3a not decided: as predicted.
- The rival holds: wrong. The optimal curve came out level with the thinnest lattice, not below it.
- Against the power figures: the simulation expected z 5.72 ± 1.42 (optimal), 1.57 ± 1.20 (roundest) and 6.56 ± 1.31
  (thinnest), and F3a +0.31 ± 0.21. All four results lie within 1.6 sd of that; the thinnest fell furthest short
  (−1.6 sd). The rival held in 66% of the simulated runs.

**What it means, and its limits.**
- **On these classes the shape effect is in the thin face and in the optimal curve, not in the round face.**
  - The thinnest lattice and the optimal curve carry it about equally (z 4.52 and 4.62). The roundest lattice carries
    none that this test can see (z 0.60).
  - No reading written before the run predicted that. The optimal curve is the roundest lattice in 56.5% of these
    classes and the thinnest in 40.1%, yet it carries the effect as strongly as the thinnest. Why is not tested here.
  - The 57% and 39% written above the seal are the first look's shares (57.4% and 39.3%, from the chat's count). On
    S and C pooled they are 56.5% and 40.1%.
- **Brayden's two sentences, as made exact here, do not describe it.** The faces are not equal (F2), and the edge is
  not weaker than both faces (F3b). The strongest form of the reading, faces of opposite sign (F3a), is not decided:
  the correlation came out positive, inside both nulls. Other readings of the sentences stay open.
- **The rival came closest and still died,** by 0.10 in z, far less than the noise in each z (about 1.3). The rule
  decides it as written.
- **Limits.** Only Cremona's rank-2 classes whose curves do not all share one shape, at conductors 10,000–99,999 and
  200,000–499,999. The optimal arm repeats part of the registered shape effect, which was measured on optimal curves
  with raw a_p.
- **Part B** runs when set X's traces finish.

**For the ledger,** as registered above: F2, F3a and F3b as Brayden's sentences made exact, the rival as Claude
(chat)'s, F1 as withdrawn. No novelty is claimed.

## Outcome of Part B (added after the run, 2026-12-25)

**The run.** `python d1x_test.py S2_DIR TRACES_DIR 020 021 022 023 024`, run once, from 21:43:21 to 21:44:35 CST, at
below-normal priority. This file and its scripts reached GitHub at 17:57:12, before the run. The whole output is
`results/d1x_test.txt`.

**Checked before the run.**
- Everything above the seal line still hashes to `269cd6b9…`, and all 15 files named in the seal still match.
- The traces ran from 17:16 to 20:58: after the seal, partly before the push. The trace script prints counts and
  timings only.
- Tables a.020–a.024 hold 35,614, 34,876, 34,978, 34,542 and 34,439 curves: 174,449, the count registered above.
- Each table first checked a_p against point counts at the primes below 60 on 20 curves: 271 of 271, 283 of 283, 287
  of 287, 284 of 284 and 290 of 290 agreed. No trace job logged an error.

**What it found, on set X (174,449 curves).**
- a_p/√p: z 10.66 (observed 0.00038, the shuffles 0.00013 ± 0.00002).
- Raw a_p: z 5.93 (observed 0.1211, the shuffles 0.0536 ± 0.0114).
- **B1: HELD.** z 10.66; the rule needed at least 3.
- **B2: HELD.** z(a_p/√p) − z(raw) = 4.73; the rule needed at least 2.

**Against Claude Code's predictions above.**
- B1 holds and B2 holds: both as predicted.
- Both z came out above the power figures: 10.66 against 6.93 ± 1.29 (2.9 sd above), 5.93 against 3.75 ± 1.27 (1.7 sd
  above), and the difference, 4.73, against +3.17 ± 0.67 (2.3 sd above). The registration warned that the figures may
  understate (the model's own check ran 0.4 to 0.5 low) and that set X is another population.

**What it means, and its limits.**
- **On curves whose a_p had never been computed, the shape effect at fixed conductor and regulator is there in
  a_p/√p, and dividing by √p shows it more clearly than the raw trace does.** Later tests of the effect can register
  a_p/√p as their statistic.
- z measures the distance from the shuffles, not the size of the effect. B2 compares the two z, as registered. Why
  the divided trace shows the effect more clearly is not tested here.
- Conductor and regulator are held only coarsely (deciles and quintiles), as registered. What varies inside a stratum
  is not removed.
- The profile includes the bad primes, as registered. Round 12 found that the thin share follows the bad-prime
  structure; whether this effect comes through the bad primes is not tested here.
- Only set X's tables a.020–a.024: Stein–Watkins curves with conductors 2,000,000–2,499,999, rank 2 proved, analytic
  Sha a square. Tables a.025–a.049 stay uncomputed for later tests.
- The chat matched its reading of Brayden's sine-wave remark, the reading Brayden chose ("I meant the first one",
  13:50), to a_p = 2√p cos θ_p: the wave is the coin's turning. a_p/√p = 2 cos θ_p is that turning without the size
  √p. The day's predictions record the choice as a reading, not a test (row 4 of `PREDICTIONS_2026-12-25.md`), and B2
  does not test it. It says only that, on this set, the turning shows the effect more clearly than the raw trace.
- No novelty is claimed.

**For the ledger,** as registered above: B1 and B2 as Claude's (source ai).
