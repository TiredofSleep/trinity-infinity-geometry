# Direction 1, extend 7: a fair repeat on Cremona's conductors 10,000–99,999 (registered before the data are downloaded)

Written by Claude Code on 2026-12-24, after Brayden's "yes to all, keep going". The tests and the predictions below are
Claude Code's, not his. The save time and the sha256 values are on the last line.

## Why this set

- **S1 held out of sample on Cremona's tables, then failed to carry over.**
  - On Cremona's held-out set C it gave z 6.2, and 7.5 with no bins.
  - It did not carry over to the prime-conductor set P: z 3.19, under the raised bar. Along C's pattern P landed on
    the other side (z −2.8).
- **P turned out to be a different population** (exploratory, `D1_REGISTRATION_CLOSENESS.md`, outcome on P). It has a
  murmuration of its own, which Cremona's curves with |Δ| = N share.
- **So the fair repeat of S1 needs fresh curves of Cremona's kind.** Cremona's blocks 1–9 (conductors 10,000–99,999)
  have never been downloaded or opened in this work.
  - Blocks 10–19 were the first look. Blocks 20–49 are set C. Rank 1 used blocks 10–19.
- **Two other results get tested on the same set.**
  - **The discriminant effect.** Found exploratory on C (z 27.1); this is its first registered test.
  - **R3, the regulator at fixed leading value.** Registered on C (27.2). On P it was not shown, and its estimated
    size there was a fifth to a half of C's.

## Data

- **Source:** Cremona's `curvedata` files, blocks 1–9, from github.com/JohnCremona/ecdata. The URL pattern is the one
  in `fetch_data.sh`.
- **Curves:** rank 2 (column 29), number 1 in the isogeny class (column 3).
- **Block 0 (N < 10,000) is not used.** At such small conductors the bins of p/N hold too few primes. From N = 10,000
  up, each bin is at least 100 wide in p, and no gap between primes below 15,000 is longer than 36.
- **Traces:** `scripts/d1_traces_heldout.py`, unchanged.
  - It checks the BSD identity first; the run stops if the largest relative error exceeds 1e-12.
  - It checks 150 traces against brute-force point counts.
  - Bins are floor(1000 p / N) for p/N < 0.15, with bad primes included.
- **Set C, the reference:** `d1_bins_20_50.npz`, the same file as in every test on C.
- **Set P, for one secondary comparison:** the prime set of `D1_REGISTRATION_CLOSENESS.md`, with its gates.

## The three deciding tests

**What each test does.**
- It measures an effect on set S and projects the effect curve on C's own effect curve (the unit vector u).
- The test is one-sided: it asks whether S's effect points the way C's did.

| test | variable | held fixed | decides by |
|---|---|---|---|
| S1 | y, the lattice's elongation | conductor, regulator | no bins |
| DISC | log log\|Δ_min\| | conductor, regulator, smallest height A = √Reg / y | thirds in strata (10 × 5 × 5) |
| R3 | regulator | conductor, leading value | no bins |

**Two ways, one decides.**
- Each test is computed two ways.
  - **Binned:** thirds inside quantile strata, with label shuffles inside strata, as in `d1_registered_test.py`.
  - **No bins:** cubic splines plus pairwise products, with residual permutations, as in `d1_closeness_test.py`.
    The slope is per unit of the variable.
- The way that decides was chosen by power on set C alone (the expected z below), before set S was downloaded. The
  other way is recorded.
  - DISC's two ways are nearly equal in power, 7.93 against 7.81. The rule picks the binned way.

**Sizes and power, from set C** (`results/d1_small_directions.txt`, seed 20261251; the u vectors are printed there).
- **c0** is what an independent set with C's effect is expected to give along u:
  c0 = (|curve_C|² − E|noise_C|²) / |curve_C|, with the noise taken from C's own null curves.
- **sd** is the null spread of the projection on C.
- **Expected z on n curves** ≈ c0 / (sd · √(177,747 / n)). This assumes the per-curve noise is the same at smaller
  conductors. That is checked after the run: the null spread on S is printed.

| test (deciding way) | c0 | sd on C | expected z: 20k | 30k | 40k | 60k |
|---|---|---|---|---|---|---|
| S1 (no bins) | 0.5023 | 0.0596 | 2.83 | 3.46 | 4.00 | 4.90 |
| DISC (binned) | 1.2290 | 0.0520 | 7.93 | 9.71 | 11.21 | 13.73 |
| R3 (no bins) | 0.4667 | 0.0211 | 7.43 | 9.10 | 10.50 | 12.87 |

- **The number of curves in S is not known before the download.** From the counts in blocks 10–49 I expect 25,000 to
  45,000.
- At the bar, S1's power is about 0.66 at 20k, 0.85 at 30k, 0.94 at 40k and 0.99 at 60k. That is for an effect of
  C's size.

## What decides

- **The bar is 2.43:** the base bar of 2 (a one-sided tail of 0.0228), with Bonferroni for three tests.
- **For each test,** with est the projection on S, and z and sd from S's own null:
  - **REPLICATES** if z ≥ 2.43. If est is under c0/2, the line adds "in direction, but smaller than half of C's size".
  - **FAILS** if est + 2.43 · sd < c0/2, that is, if an effect of half C's size or more is excluded.
  - **NOT DECIDED** otherwise.

## What I expect (Claude Code's predictions)

- **S1: replicates.** I give it about 60%. The effect may depend on the conductor's size, and its power is only fair.
- **DISC: replicates**, at most of C's size.
- **R3: replicates.** It held at ranks 2 and 1 on Cremona's tables. A failure here would mean that the conductor's
  size matters, not only the kind of curve.
- **Secondary** (recorded, no decision):
  - S's mean murmuration is nearer C's than P's (correlation).
  - Within S, the curves with |Δ| = N are nearer P than the rest are. This is made only if there are at least 100
    such curves.

## What each outcome would mean (written before the run)

- **S1 replicates:** the shape effect belongs to Cremona's population at conductors from 10⁴ to 5 · 10⁵. P's failure
  is then about the kind of curve, not a fluke on C.
- **S1 fails:** the result on C may belong to its conductor range, or to chance. The shape claim would then be in doubt
  even on Cremona's tables.
- **DISC replicates:** the discriminant effect has its first registered support, and the population difference has a
  candidate cause.
- **DISC fails:** the discriminant effect was an artefact of C, or it belongs to C's range only.
- **R3 fails:** the regulator beyond the leading value depends on the conductor's size, and P's result says nothing
  about the kind of curve.
- **Not decided:** the set was too small for that test.

## Recorded, no decision

- The other way of each deciding test, and each curve's correlation with C's.
- The original omnibus tests of `D1_REGISTRATION.md`: S1, S2 and R1–R4. Also the omnibus S1c and DISCc with no bins.
- The mean murmuration of S, and the secondary comparisons above.

## Seeds and order

- **Seeds:** 20261251 for C's reference (the same as in `results/d1_small_directions.txt`); 20261250 for S; 20261350
  for the recorded tests.
- **Order:**
  1. Save this file, and record its time and sha256 and the script's.
  2. Download blocks 1–9 into a new folder.
  3. Compute the traces.
  4. Run `python d1_small_test.py run S.npz RAW_S 1 10 C.npz RAW_C 20 50 P.npz` once.
- **The script is `scripts/d1_small_test.py`.** Its sha256 is on the last line.

---
Saved 2026-12-24 15:30:04 CST. sha256 of this file as saved (everything above this line): 836d63e119e45ba48372c9d3e50650593e9bd816b1ed48a02e1d2b86c25a401d. sha256 of scripts/d1_small_test.py at registration: 2c2f439abcfa81e3d6ef0cf7f7b941389c7784e8897e0116059e618c4819ecae. sha256 of results/d1_small_directions.txt: d84c2f70de3d2b177f1a15962d40c5ab51a7f892bd47514a3bb49b15e55b6152. Set S not yet downloaded.

---

# Outcome on set S (run 15:34:07–15:38:44 CST, once, as registered)

- **Timeline.**
  - The download ran 15:30:12–15:32:06, after the registration was saved at 15:30:04.
  - Traces: `results/d1_small_traces.txt`, 80 s. The output is `results/d1_small_S.txt`.
- **The script was the registered one:** its sha256 (2c2f439a…) was checked just before the run.
- **The data passed every gate.** 43,527 rank-2 classes, conductors 10,017–99,999. The BSD identity's largest
  relative error is 4.41e-16, and 150 of 150 traces agree with brute-force point counts.
- **C's reference was recomputed in the run** and printed the same numbers as `results/d1_small_directions.txt`.

| test (deciding way) | along C's curve | C-sized c0 | ratio | null sd on S | z | curve vs C | decision |
|---|---|---|---|---|---|---|---|
| S1 (no bins) | +0.6583 | 0.5023 | 1.31 | 0.1073 | **+6.11** | +0.910 | **REPLICATES** |
| DISC (binned) | +1.1081 | 1.2290 | 0.90 | 0.0895 | **+12.35** | +0.966 | **REPLICATES** |
| R3 (no bins) | +0.4802 | 0.4667 | 1.03 | 0.0406 | **+11.82** | +0.852 | **REPLICATES** |

- **The other ways (recorded) agree.** S1 binned: z 5.65, ratio 1.41, curve +0.796. DISC with no bins: z 11.96. R3
  binned: z 13.05.
- **The omnibus tests (recorded).**
  - S1 binned: z 4.0, under the old held-out bar of 5. S1 with no bins: z 4.3. S2: −0.8.
  - R1: 27.7. R2: 38.5. R3: 17.1. R4: 133.0. DISC with no bins: 10.5.
- **Both secondary predictions held.**
  - S's mean murmuration correlates +0.971 with C's and +0.551 with P's.
  - S's 1,273 curves with |Δ| = N correlate +0.907 with P's mean; the other 42,254 correlate +0.540.
- **The power assumption held.** S1's null spread on S was 0.1073, under the 0.120 the registration's scaling
  predicted. So the per-curve noise is no larger at these conductors.

**As registered: all three replicate.**
- **S1:** the lattice shape moves the murmuration of Cremona's curves at conductors 10⁴–10⁵, as at 2 · 10⁵–5 · 10⁵.
  It points the same way, with the same curve shape (+0.91), at about C's size or more (ratio 1.31 ± 0.21).
  - So, as the registration said beforehand, P's failure is about the kind of curve, not a fluke on C.
- **DISC:** the discriminant effect has its first registered support, at 0.9 of C's size.
- **R3:** the regulator beyond the leading value holds at these conductors, at C's size.
- **My predictions:** all three replications held. I had given S1 about 60%.

**Read after the run** (interpretation, not tested).
- **At fixed conductor, log|Δ_min| is the top of Szpiro's ratio** σ = log|Δ_min| / log N. So DISC is an effect of
  that ratio, at fixed conductor, regulator and smallest height.
- **Curves with |Δ_min| = N sit at the bottom of it, σ = 1.** Set P is all such curves. So the population difference
  and the discriminant effect may be one thing, seen from two sides.
  - That would also fit Sawin and Sutherland: ordering by naive height, which tracks |Δ|, changes the murmuration
    density.
- **A question this raises:** does S1 fade at low Szpiro ratio? That would explain why it did not carry over to P. It
  is asked after the run (exploratory) in `scripts/d1_posthoc_szpiro.py`.

**The Szpiro question, answered after the run** (exploratory: `scripts/d1_posthoc_szpiro.py`,
`results/d1_posthoc_szpiro.txt`). The question, stated before it ran: does S1 fade at low Szpiro ratio?
- **Not in the lowest third.**
  - S's thirds give 1.87 ± 0.44, 2.23 ± 0.37 and 0.46 ± 0.32 times C's size, from low σ to high.
  - C's thirds look the same, but they overlap the data u came from.
- **At σ = 1 exactly, the |Δ| = N curves, it is not seen in any set.**
  - C: −2.10 ± 1.15. S: +0.42 ± 1.60. P: −0.84 ± 0.65.
  - Pooled (C and S together, then with P): −1.01 ± 0.53 times C's size. That is 4.2 sd from the σ > 1 value on C
    (1.27 ± 0.12) and on S (1.41 ± 0.21).
- **The reading after three sets.** The shape effect lives on curves with σ > 1. At σ = 1 it is absent, perhaps
  reversed. That would explain P.
  - This was found after the fact, so it needs a registered test on unseen curves with |Δ| = N.
