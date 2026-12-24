# Direction 1, extend 5: closeness to the height floor (registered before any test)

Written by Claude Code on 2026-12-24. The save time is printed by the shell right after saving and copied into
the Outcome. This was written before closeness was computed on any curve, and before any a_p of the prime-conductor
set was looked at. A timing probe computed a_p for two prime-conductor curves and printed only the run time.
Not committed: committing is Brayden's call, so this registration has no outside timestamp.

## The prediction (Brayden, 2026-12-24, his words)

> "Prediction, 2026-12-24, before any test. The shape effect on murmurations is an admissibility effect: it tracks
> how close the smallest height sits to its floor for that curve, and at fixed closeness, raw elongation adds
> nothing. Register this, then test it on the prime-conductor rank-2 set, which no murmuration test has opened."

## Reading it exactly

- **Smallest height** A: the minimum of the height form on the lattice. It is the short side of the Gauss-reduced
  Gram matrix (D1's `a`).
- **Floor**: Lang's conjectured floor c·log|Δ_min| (as in `lab/mordell_weil_shapes/README.md`).
  - The constant c is unknown.
  - It cancels below, because only logarithms and ranks enter.
- **Closeness** κ = A / log|Δ_min|. A small κ means the smallest height sits close to the floor.
- **Raw elongation** y = √Reg / A, the variable of S1.
- **My reading of "admissibility"**, in the author's paradox types (`coin/PARADOX_TYPES.md`, Type III):
  - a lattice whose shortest vector would sit below the floor cannot exist;
  - the effect would then come from how near a curve's lattice is to that edge.
- **Half 1:** the shape effect follows κ.
- **Half 2:** with conductor, regulator and κ held, y adds nothing.

## Why the prime-conductor set cannot split the halves

- **On the Stein–Watkins prime tables, |Δ| = N.** This held on 400 of 400 random rank-2 curves with
  5×10⁵ ≤ N < 2×10⁷. Every curve is checked again before the test.
  - So log κ + log y = ½ log Reg − log log N.
  - With conductor and regulator held, as S1 holds them, closeness and elongation are one variable there.
  - Half 2 then has nothing left to vary.
- **With the regulator left free**, "elongation at fixed closeness" becomes the regulator at a fixed smallest height.
  - By BSD the regulator carries the leading value, whose effect is large (R4: z 247 on the held-out set).
  - That is test P2 below. It is a reading of the words, not the decision.
- **On Cremona's tables the floor moves at fixed conductor.** The discriminant carries each bad prime to its own power,
  so there the halves separate. The decision is therefore made on D1's held-out set.
  - **That set is not fresh.** S1 and seven post-hoc checks were run on it. Closeness has never been computed on it.
  - **One earlier check comes close.** S1 with log|Δ| also held gave z 6.9. But at fixed discriminant and regulator
    the two variables are again one, so that check does not decide between them.

## Sets

- **C (decides):** D1's held-out rank-2 class representatives.
  - Cremona blocks 20–49, conductors 200,000–499,999, 177,747 curves, from the npz built for D1.
  - log|Δ_min| is computed from the a-invariants in exact integers, as in `scripts/d1_posthoc_size.py`.
- **P (fresh; Brayden's set):** every class of analytic rank 2 in the Stein–Watkins prime table p.00 with
  5×10⁵ ≤ N < 2×10⁷. That is 16,973 classes, one curve each.
  - Below 5×10⁵ is Cremona's range, already opened.
  - Above 2×10⁷ the traces cost too much: a_p up to 0.15N takes about 3 s per curve at the top.

## Per curve on P

- **Generators**, as in round 10 (`lab/mordell_weil_shapes/watkins_round.py`):
  - PARI `ellrank` with effort 0, 2, 5;
  - then `ellsaturation(…, 100)` and `ellheightmatrix`.
  - Curves without two independent points are dropped and counted.
- **Gates, before any test:**
  - |Δ| = N on every curve.
  - **BSD:** L*·tors²/(Ω·Tam·Reg) lies within 10⁻³ (relative) of a perfect square.
    - L* is the header's leading coefficient. It is L^(r)(1)/r!: for 389 it reads 0.759317.
    - Ω·Tam/tors² comes from PARI `ellbsd`.
  - If more than 2% of the curves fail a gate, nothing is run, and that is reported.
- **Traces:**
  - PARI `ellap` at every prime p < 0.15N.
  - Fine bins floor(1000p/N), summed in tens to D1's 15 bins (integer arithmetic).
  - Checked against brute-force point counts at the first primes, on 20 curves.

## Statistics

- **Binned (D1's, unchanged):**
  - terciles of the split variable inside strata, made from quantile bins of the held variables (conductor always in 10);
  - root mean square over the 15 bins of the top-minus-bottom profile;
  - 2,000 shuffles inside strata.
- **Continuous (new; no bins in any variable):**
  - For each of the 15 bins, least squares of the profile on smooth controls and on the tested variable (in logs,
    linear).
  - Each control enters as cubic B-splines with 7 interior knots at its quantiles, plus products of the controls'
    linear and quadratic terms.
  - Statistic = root mean square over bins of (coefficient × sd of the tested variable after the controls are taken
    out).
  - Null = 2,000 permutations of that residual variable.
  - z and p are as in D1. Seed 20261233 for everything in this registration.
- **Why the continuous form decides.** A "nothing" claim is the one coarse bins bias against: inside a bin of κ, κ still
  varies, and that variation leaks into y. So the continuous form decides, and the binned form is reported beside it.

## Tests and what decides them

| Test | Set | Tested | Held (binned) | Controls (continuous) | Role |
|---|---|---|---|---|---|
| C1 | C | log y | conductor 10, regulator 5, κ 10 | s(log N), s(log Reg), s(log κ) | decides half 2 |
| C2 | C | log κ | conductor 10, regulator 5, y 10 | s(log N), s(log Reg), s(log y) | decides half 1 |
| C1b, C2b | C | as C1, C2 | — | the same plus s(log L*), s(log Ω) | recorded |
| ρ | C | log A and log log\|Δ\| together | — | s(log N), s(log Reg) | recorded |
| S1c | C | log y | — | s(log N), s(log Reg); then plus s(log L*) | claudechat's check of S1 |
| P1 | P | y | conductor 10, regulator 5 | — | fresh replication of S1 |
| P1t | P | P1's difference curve, projected on C's S1 curve | conductor 10, regulator 5 | — | the same, as one number |
| P2 | P | log y | conductor 10, κ 10 | s(log N), s(log κ) | the words, with the regulator free |
| P3 | P | regulator; leading value | as R1, R3, R4 | — | fresh replication (mine) |

- **What C1 and C2 move.** At fixed conductor and regulator, both move only the discriminant once their controls
  are taken out.
  - C1 holds κ, so A moves with log|Δ|.
  - C2 holds y, so A stays put.
- **Half 2 (C1, continuous):**
  - holds if z < 2;
  - fails if z ≥ 3;
  - is not decided in between.
- **Half 1 (C2, continuous):**
  - holds if z ≥ 3 and its coefficient curve correlates with C's S1 curve at −0.5 or below (a low κ should look like a
    high y);
  - fails if z < 2, or if z ≥ 3 with a correlation of 0 or more;
  - is not decided otherwise.
- **Brayden's reading holds if both halves hold.** The other outcomes read:
  - half 2 fails and half 1 holds: both variables carry part;
  - both halves fail: it is raw elongation;
  - half 2 holds and half 1 fails: this set cannot split them.

### Recorded, no decision

- **ρ.**
  - In the joint fit, project both coefficient curves on C's S1 curve.
  - ρ = −(the log log|Δ| part) / (the log A part).
  - ρ = 1 is pure closeness; ρ = 0 is pure elongation.
  - The 95% interval comes from 200 bootstrap resamples.
- **S1c.** This is S1's z by the continuous method.
  - If it is below 3 both ways, the S1 pass is called a binning artefact in the held note to Wachs.
  - At 5 or more both ways, the binning worry is answered.
- **P1 and P1t.** Their expected power is low.
  - With 16,973 curves the null is about √(177,747/16,973) ≈ 3.2 times wider than on C.
  - So an effect of C's size gives z about 1 (P1) and about 1.7 (P1t).
  - "Replicates" means P1 z ≥ 3 or P1t z ≥ 2.
  - Otherwise the result is "not replicated at this power", which is not a kill.
- **P2.**
  - The words predict z < 2.
  - My expectation, stated now, is z ≥ 3, because the regulator carries the leading value through BSD.
- **P3 (mine).** I expect:
  - R1 z ≥ 5, R4 z ≥ 5 and R3 z ≥ 3;
  - R1's difference curve correlating with C's at 0.8 or more.

C runs first, because its inputs exist. P runs when its traces are done.

---

# Outcome on set C (run 12:43:29–12:47:47 CST, as registered)

- **Timing.** The registration was saved at 12:37:54 CST: that is the file time, and sha256 begins cd05f336. The
  set C run started at 12:43:29.
- **Output and tools.** Output in `results/d1_closeness_C.txt`, script `scripts/d1_closeness_test.py`.
- **Self-test first.** Before the run, the continuous statistic was tried on synthetic data.
  - With no effect it gave z 1.7, 0.9 and −0.4.
  - In a planted closeness world it gave C1 −0.1 and C2 23.6.
  - In a planted elongation world it gave C1 11.2 and C2 −1.0.
  - ρ came out +1.12 and −0.01 in those two worlds.

| test | continuous z | binned z | its curve against the S1 curve |
|---|---|---|---|
| S1c: log y \| s(log N), s(log Reg) | **7.5** | (S1 as registered: 6.2) | +0.944 |
| S1c′: the same plus s(log L*) | **7.1** | | +0.863 |
| C1: log y \| s(log N), s(log Reg), s(log κ) | **21.6** | 18.5 | +0.596 |
| C2: log κ \| s(log N), s(log Reg), s(log y) | **27.2** | 27.5 | **+0.297** |
| C1b: C1 plus s(log L*), s(log Ω) | 11.1 | | |
| C2b: C2 plus s(log L*), s(log Ω) | 14.2 | | −0.379 |

- **ρ = −0.611**, with a 95% bootstrap interval of [−0.872, −0.404]. ρ = 1 would be pure closeness; ρ = 0 would be pure
  elongation.
- **The HC0 Wald z values agree:** S1c 11.1, C1 26.7, C2 37.0.

**Decisions, as registered.**
- **Half 2 FAILS.** At fixed closeness, raw elongation still moves the profile (z 21.6).
- **Half 1 FAILS.** Closeness moves the profile at fixed elongation (z 27.2), but its curve does not look like the
  shape effect's.
  - The correlation is +0.30.
  - The rule needed −0.5 or below for a pass, and fails anything at 0 or above.
- **Reading, from the registered table:** "it is raw elongation, not closeness."
- **S1c:** the binning worry is answered, with z ≥ 5 both ways.
  - The shape effect does not come from coarse bins. With no bins anywhere it is stronger: z 7.5 against 6.2.

**Read after the run.**
- **The registered label is too strong.** It says "raw elongation", but ρ's interval excludes 0 as well as 1.
- **What the data show, first: the closeness combination is contradicted.**
  - ρ is negative.
  - So at a fixed smallest height, a larger discriminant moves the profile the way a rounder lattice does.
  - That is the opposite of what nearness to the floor would need.
- **Second: the discriminant has a large effect of its own.**
  - As the registration said, C1 and C2 move only the discriminant once their controls are taken out.
  - So both large z values are the discriminant's.
- **Exploratory follow-ups.** They decide nothing. Outputs: `results/d1_posthoc_closeness_C.txt` and
  `results/d1_posthoc_closeness2_C.txt`.
  - **No floor of Lang's or Hindry–Silverman's kind can rescue the reading.**
    - The joint fit's two curves, for log A and for log log|Δ|, correlate at +0.39.
    - One closeness variable, with any floor of the form c(σ)·log|Δ|, needs a correlation of ±1.
  - **The discriminant effect** at fixed conductor, regulator and smallest height has z 26–27.
    - It rises to 93–101 with log Tamagawa held.
    - It is 14.5 with L* and Ω held, 13.7 with the reduction type held (semistability and ω(N)), and 17.3 with all of
      these held.
    - It is 14.0 on semistable curves alone and 23.5 with torsion indicators.
    - It is 27.2 with the sign of Δ held, 21.2 on trivial torsion alone, and 11.5 and 18.2 with Δ > 0 and Δ < 0 taken
      separately.
  - **In short:** at fixed conductor and regulator, the size of the minimal discriminant moves the murmuration profile.
    - None of the BSD factors, the Tamagawa product, the reduction type, torsion or the sign of Δ removes it.
    - It was not registered. It needs its own registration, and a set that has not been looked at.
    - It may be known. The nearest place to look is murmurations of curves ordered by naive height (Sawin and
      Sutherland, arXiv 2504.12295). That has not been checked.
- **Brayden's prediction is a clean miss on the set where it can be decided.** The shape effect is not the closeness of
  the smallest height to Lang's floor.
  - What it pointed at, the floor's own variable (the discriminant), turned out to carry a large effect that was not
    looked for.

---

# Amendment 1: raised bars for set P (2026-12-24, written with D1_REGISTRATION_SYMMETRIC.md, before any result on P)

- **Brayden, 2026-12-24:** "raise the bar for both since there are now two".
- **The rule.** A second prediction is now tested on set P, so the bars on set P are raised: Bonferroni, one-sided tails
  halved (2 → 2.28, 3 → 3.21, 5 → 5.12).
  - The tests stay as they were. Only how their printed numbers are read changes.
- **P1 and P1t.** "Replicates" now means P1 z ≥ 3.21 or P1t z ≥ 2.28.
- **P2.**
  - The words are contradicted on P if P2 or P2s reaches 3.21.
  - They pass P2 only if both are below 2. Before this amendment, the version was not named.
- **P3 (mine).** R1 ≥ 5.12, R4 ≥ 5.12 and R3 ≥ 3.21. The 0.8 bar on the curve correlation stays.
- **The decision on set C stands under the raised bars.**
  - C1's z, 21.6, is far above 3.21.
  - C2 fails on its curve correlation (+0.30, at or above 0), whatever the z bar.
- **The script is unchanged.** `scripts/d1_closeness_test.py` still prints the old bars on its "RECORDED" line; that line
  is read through this amendment.

Amendment 1 saved 2026-12-24 13:32:12 CST; sha256 of this file with the amendment (everything above this line): e7d3b41f2724425aa310155801609a48ba281cbbf0cdbd9d9dd2f68104fd77c6.

---

# Outcome on set P (run 14:05:35–14:06:00 CST, as registered, read through amendment 1)

- **Outputs:** `results/d1_closeness_P.txt`. The traces' log is `results/d1_prime_traces_P.txt`, from the 85-minute
  run that ended 14:05:12; 340 of 340 brute-force point counts agree.
- **Gates.**
  - 16,973 classes: 6 without two independent points, none with |Δ| ≠ N, none with Sha off a square (Sha values 1
    and 4).
  - 16,967 curves used, conductors 500,393 to 19,997,837.
  - Every curve has Tamagawa product 1 and trivial torsion.

| test | result | bar (amendment 1) | reading |
|---|---|---|---|
| P1: y \| conductor, regulator | z **3.19** (0.3061 against 0.1808 ± 0.0393) | 3.21 | below the bar by 0.02 |
| P1t: P1's curve along C's S1 curve | **−0.525 ± 0.188, z −2.8** | 2.28 | the other side |
| P's S1 curve against C's | correlation **−0.445** | — | — |
| P2s / P2: the words, regulator free | z **17.2** / **20.1** | contradicted at 3.21 | the words fail here too |
| R1: regulator \| conductor | z 24.8 | 5.12 | held |
| R4: leading value \| conductor, regulator | z 11.5 | 5.12 | held |
| R3: regulator \| conductor, leading value | z **1.8** | 3.21 | failed |
| R1's curve against C's | **−0.159** | 0.8 | failed |

**As registered.**
- **S1 on fresh prime conductors: not replicated at this power, which is not a kill.**
  - The script's RECORDED line says "REPLICATES" because it prints the old bar (3.19 ≥ 3).
  - Amendment 1 was saved at 13:32:12, before this run, and it governs. Under it, 3.19 is short of 3.21.
- **P2: the words are contradicted on P as well**, as I expected (z ≥ 3).
- **P3 (mine): two of four held.** R1 and R4 held; R3 and the curve match failed.

**Read after the run.**
- **"Not replicated at this power" understates what happened.** Along C's pattern the fresh set lands on the other
  side (z −2.8). Its own elongation effect (z 3.19) has another shape. So S1's pattern did not carry over to these
  curves.
- **The exploratory checks below say why** (scripts `d1_posthoc_P.py`, `_P2.py`, `_R3c.py`, `_sizes.py`, `_R2P.py`;
  outputs under the same names in `results/`).
  - **The pipeline is the same.**
    - Cremona's own 3,290 held-out curves with |Δ_min| = N, read with C's code, match P closely:
      - mean murmuration +0.934;
      - regulator curve +0.950;
      - leading-value curve +0.907.
    - The rest of C matches P at only +0.51, −0.14 and +0.80.
    - P's lower and upper conductor halves agree with each other at +0.987, +0.990 and +0.961.
  - **So set P is a different population, not a fresh sample of C.** Curves with |Δ| = N (squarefree conductor; here
    also Tamagawa 1 and trivial torsion) have a murmuration of their own, and their effects follow it.
    - That fits Sawin and Sutherland (arXiv 2504.12295), who give prime-conductor curves a density of their own.
  - **On C, S1 flattens C's own murmuration:** S1's curve correlates −0.54 with C's mean profile. On P it does not:
    +0.03. So the shape effect is not one universal flattening.
  - **On P the regulator acts through the leading value.** R1 and R4 curves correlate +0.92 there, against −0.58 on C,
    as BSD suggests when Tamagawa and torsion are fixed.
  - **R3 without bins.**
    - On C it holds: z 27.9, and 19.5 with s(log Tam) also held. Rank 1 (Q3c) gives 20.3. So the regulator results
      on Cremona's tables are not an artefact of conditioning on the leading value in fifths. That was a live worry:
      Wachs's 2603.22807v2 withdrew a "Tamagawa channel" for that reason.
    - On C's 6,114 curves with Tamagawa 1 and trivial torsion, the effect has the same size as on all of C (0.15
      against 0.14 in the statistic's units). Their lower z (3.3) is the smaller sample.
      - This corrects the reading written into `d1_posthoc_R3c.py`'s docstring after part 2: that C's R3 was carried
        by curves with Tamagawa > 1 or torsion > 1. That mistook z for size.
    - **On P it is not shown, and it is smaller** (`d1_posthoc_sizes.py`; arithmetic on the printed statistics, rough).
      - Its estimated size there is 0.51 of C's binned and 0.19 without bins. Rough one-sided 95% upper bounds are 0.77
        and 0.53.
      - An effect of C's size would give z about 5.1 and 5.4.
      - So the effect is smaller on P, but not shown to be zero.
    - **Through the leading value, the regulator is larger on P.**
      - R1 is 2.1 times C's size.
      - At fixed real period it gives z 29.2 binned and 28.5 without bins (`d1_posthoc_R2P.py`). On P, with Tamagawa 1
        and trivial torsion, that is the leading value again.
    - Cremona's |Δ| = N curves give binned z 2.3, about C's size on few curves. So what separates P from C here is not
      settled: the kind of curve, or the conductor's size.
