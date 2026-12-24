# Direction 1, Extend 3: the registered rank-1 test (murmurations and the regulator)

Written by Claude Code on 2026-12-24. Saved before any rank-1 trace was computed and before the BSD columns of any
rank-1 row were read for this question (the save time is the file time, printed by the run). The files for blocks
10–19 are already on disk, downloaded for the rank-2 exploratory run, which read only rank-2 rows. Nothing about
rank-1 murmurations has been computed in this repository. Not committed (Brayden's call), so this registration has
no outside timestamp.

## What is known going in (rank 2, 2026-12-24; `FRONTIERS.md`, direction 1)
- R2, the registered regulator test, survived (z 71.8). By the BSD identity it is partly the leading value again.
  The leading value's own effect (R4, z 247) is the largest in the table, in the classical direction: a bigger leading
  value goes with more points mod p.
- The part that is not the leading value is R3, the regulator at fixed leading value: z 27.2. By the identity that is
  the same as period × Tamagawa product × Sha / torsion² at fixed leading value.
- Wachs (arXiv 2603.04604; 2603.22807v2) conditions on L(E,1) at rank 0 only.
- There is no lattice shape at rank 1 (the lattice is one height), so this test says nothing about S1.

## Data
- Cremona `curvedata` blocks 10–19 (conductors 100,000–199,999). Curves: rank 1 (col 29), number 1 in their isogeny
  class (col 3). At rank 1 the regulator (col 35) is the canonical height of the generator.
- **BSD gate.** Before anything else, the identity col 40 × col 35 × col 39 × col 46 / col 36² = col 44 (now L'(E,1))
  is checked on every curve. If its largest relative error exceeds 1e-12, nothing is run and that is reported.
- **Traces.** a_p from PARI `ellap` for every prime p < 0.15 N (all below 30,000), bad primes included, as at rank 2.
  150 spot checks against brute-force point counts; any disagreement stops the run.

## Statistic and null
As in `D1_REGISTRATION.md`:
- 15 bins j = floor(100 p / N).
- Terciles of the split variable inside strata of at least 30 curves.
- Statistic = RMS over bins of (top-third profile − bottom-third profile).
- 2,000 shuffles inside strata, seed 20261231.

## Tests

| Test | Split by | Held fixed (bins) | Decides |
|---|---|---|---|
| Q1 | regulator | conductor (10) | replication only |
| Q2 | regulator | conductor (10), real period (4), Tamagawa product (4) | regulator claim at rank 1 |
| Q3 | regulator | conductor (10), leading value (5) | the part that is not the leading value |
| Q4 | leading value | conductor (10), regulator (5) | for scale |

- **Regulator claim at rank 1:** holds if Q2 gives z ≥ 3. Otherwise it is a rank-2 finding only.
- **Q3 ≥ 3:** the part that is not the leading value is present at rank 1 too. **Q3 < 3:** at rank 1 the regulator
  signal is the leading value alone.

## Predictions (mine, made before the run)
- **P1.** Q2 ≥ 3 and Q3 ≥ 3.
- **P2 (the classical direction, a sanity check).** The difference curve of Q4 (largest minus smallest
  leading-value third) has a negative mean over the 15 bins, as at rank 2 (−2.07): a bigger leading value, more
  points, smaller a_p.
- **P3 (the one that can fail informatively).** The rank-1 Q3 difference curve correlates with the rank-2 R3
  difference curve on the same conductors (blocks 10–19, the exploratory rank-2 data) at |r| ≥ 0.5, with the same
  strata rule.
  - A positive r says the effect does not care about the root number.
  - A negative r says it flips with the murmuration itself (rank 1 has root number −1, rank 2 has +1).
  - |r| < 0.5 says the two ranks differ, and P3 has failed.

## What follows
Extend 4, the one-page draft for the author of arXiv 2603.04604, is written if Q2 ≥ 3. It is a draft only; sending it
is Brayden's call. S1, the rank-2 shape result, goes in it either way, labeled rank 2 only.

## Outcome (run on 2026-12-24: traces from 01:31 to 01:42, tests from 01:42)
Files: `results/d1_rank1_traces.txt`, `results/d1_rank1_test.txt`; scripts `scripts/d1_traces_rank1.py`,
`scripts/d1_rank1_test.py`.
- **Data.** 221,906 rank-1 class representatives, conductors 100,002–199,998. BSD gate: largest relative error
  4.4e-16. 150 of 150 traces agree with brute-force point counts. Sha: 1 for 221,187 curves, 4 for 653, 9 for 62,
  16 for 3, 25 for 1.

| Test | Split by, held fixed | Observed | Null | z |
|---|---|---|---|---|
| Q1 | regulator at conductor | 0.1347 | 0.0424 ± 0.0093 | 9.9 |
| Q2 | regulator at conductor, period (4), Tamagawa (4) | 0.7851 | 0.0423 ± 0.0091 | **82.0** |
| Q3 | regulator at conductor, leading value (5) | 0.2137 | 0.0421 ± 0.0089 | **19.2** |
| Q4 | leading value at conductor, regulator (5) | 2.7693 | 0.0421 ± 0.0089 | 308.1 |

**Decisions, as registered.**
- Regulator claim at rank 1: **HOLDS** (Q2 z ≥ 3).
- The part that is not the leading value: **present at rank 1** (Q3 z ≥ 3).

**Predictions.**
- **P1 held.**
- **P2 FAILED.** The Q4 difference curve has mean **+2.31**, not negative:
  −1.56 −0.51 +0.86 +1.84 +2.62 +3.09 +3.54 +3.64 +3.21 +3.58 +3.44 +3.41 +2.97 +2.74 +1.76.
  At rank 1 the largest-leading-value third has larger a_p at murmuration scale; at rank 2 it has smaller.
- **P3 FAILED.** r = −0.433, so |r| < 0.5. The rank-1 Q3 curve is
  −0.03 +0.23 +0.14 +0.11 +0.10 −0.03 −0.18 −0.25 −0.10 −0.14 −0.31 −0.43 −0.42 −0.05 +0.02.
  The rank-2 R3 curve on the same conductors is
  +0.12 −0.26 +0.24 −0.06 −0.01 −0.29 +0.18 +0.47 +0.25 +0.26 +0.43 +0.36 −0.09 −0.53 −0.96.
  It leans opposite but not cleanly; the last two bins disagree most.

**What follows.** Extend 4 goes ahead (Q2 ≥ 3): one page, draft only.

## Read after the run (not registered; exploratory)
- **The leading-value curves of ranks 1 and 2 are near mirror images.** Correlation −0.933 on the same conductors,
  −0.964 against the held-out rank-2 range. The R2 and Q2 curves mirror too (−0.856; means +0.64 and −0.60). So do
  the mean profiles themselves (−0.903). At murmuration scale the leading value's effect flips with the root number,
  as the murmuration does. P2 assumed one fixed direction, and there is none.
- **My stated reason for P2 was wrong too.**
  - I called "a bigger leading value, more points, smaller a_p" the classical direction. Goldfeld's form of the
    Birch–Swinnerton-Dyer partial products, ∏_{p≤x} N_p/p ~ C (log x)^r, has C inversely proportional to the
    leading value. That is the opposite direction, and only as x → ∞.
  - On these curves neither sentence is a usable guide. The sum of a_p over p < 200 falls as the leading value
    rises, at both ranks: rank correlations inside conductor tenths −0.24 (rank 1), −0.32 and −0.36 (rank 2). By
    decile of L'(E,1) at rank 1 (first conductor tenth), that sum is +0.5 in the lowest decile, +12.9 in the second
    and −46.3 in the top one.
  - Column 44 is PARI's L'(E,1) exactly, on 200 random rank-1 curves of block 10 (`scripts/d1_check_leading_value.py`,
    `results/d1_check_leading_value.txt`).
  - I have no explanation for the sign at small primes, and I withdraw "expected direction" wherever I wrote it.
