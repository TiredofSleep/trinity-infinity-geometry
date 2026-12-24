# Direction 1: the registered held-out test (murmurations, rank 2)

Written by Claude Code on 2026-12-23, saved at 23:46:56, **before any held-out file was downloaded or opened**
(the download of blocks 20–49 started at 23:47:07, as printed by the download job). Not committed: committing
is Brayden's call, so this registration has no outside timestamp. The kill rules are claudechat's, from `FRONTIERS.md`
(written before this session). The extra tests R3, R4 and the secondary prediction are mine, added here before any
held-out data was seen.

## What was settled before writing this
- **Not in the two papers.** Wachs (arXiv 2603.04604, read in full as LaTeX source) conditions on L(E,1) at rank 0 only;
  it says "The conditioning on L(E,1) was not repeated at rank ≥ 1", and it has no regulator or lattice analysis.
  Sawin and Sutherland (arXiv 2504.12295) mention rank ≥ 2 only as a possible explanation of a decay; no regulator,
  no BSD invariants. So the regulator claim passes the first half of its kill rule.
- **Wachs's definitional point applies here.** At rank 2, BSD ties the regulator to the leading value L''(E,1)/2, the real
  period, the Tamagawa product, torsion and Sha, and Cremona's Sha column is computed from that formula. A regulator
  effect could be the leading value, or the period, seen through the regulator. Hence R2 (the kill rule) and R3, R4.
- **Columns** (Cremona `curvedata`, counted from 1): 3 number in class, 10 conductor, 11 a-invariants, 29 rank,
  34 generator heights, 35 regulator, 36 torsion, 39 Tamagawa product, 40 real period, 44 leading value L^(r)(E,1)/r!,
  46 Sha. Checked on the exploratory blocks 10–19: the BSD identity col 40 × col 35 × col 39 × col 46 / col 36² = col 44
  holds on all 55,813 rank-2 class representatives, largest relative error 4.3e-16.

## Data
Blocks 20–49 of Cremona's `curvedata` (conductors 200,000–499,999), from the URL pattern in `fetch_data.sh`.
Curves: rank 2 (col 29) and number 1 in their isogeny class (col 3), as in the exploratory run. Before any test, the
BSD identity above is checked on them; if its largest relative error exceeds 1e-12, nothing is run and that is reported.

Traces: a_p from PARI `ellap` for every prime p below 75,000 (0.15 × 500,000), bad primes included, as in the exploratory
run. Spot checks against brute-force point counts as in `scripts/d1_checks.py`.

## Statistic (as in `scripts/d1_shape_murmuration.py`, with exact bins)
- Profile of a curve: mean a_p in each of the 15 bins j = floor(100 p / N) = 0..14 (integer arithmetic), so p/N in
  [j/100, (j+1)/100). Profiles are averaged over curves with equal weight.
- For a split variable v with held-fixed variables: strata = product of quantile bins of the held-fixed variables
  (conductor always in 10). Inside each stratum with at least 30 curves, label the terciles of v; smaller strata get
  the middle label. Statistic = root mean square over the 15 bins of (top-tercile profile − bottom-tercile profile).
- Null: 2,000 shuffles of the labels inside strata, seed 20261224. z = (observed − null mean)/null sd;
  p = (1 + number of null values ≥ observed)/2001.
- Lattice as in the exploratory script: Gauss-reduced Gram matrix of the two generator heights and the regulator;
  y = sqrt(regulator)/hmin (elongation), x = |Re tau| (skew).

## The tests and what decides them

| Test | Split by | Held fixed (bins) | Decides |
|---|---|---|---|
| S1 | y (elongation) | conductor (10), regulator (5) | shape claim |
| S2 | x (skew) | conductor (10), regulator (4), y (4) | shape claim |
| R1 | regulator | conductor (10) | replication only |
| R2 | regulator | conductor (10), real period (4), Tamagawa product (4) | regulator claim |
| R3 | regulator | conductor (10), leading value (5) | reading of R2 (mine) |
| R4 | leading value | conductor (10), regulator (5) | reading of R2 (mine) |

- **Shape claim** (claudechat's rule): dead, and stays dead, if S1 and S2 both give z < 3. Reopens if either gives z ≥ 5.
  Otherwise inconclusive, reported as such.
- **Regulator claim** (claudechat's rule): dies if R2 gives z < 3.
- **Reading (mine).** If R2 ≥ 3 but R3 < 3, the effect is the leading L-value seen through the regulator: the rank-2 form
  of Wachs's rank-0 finding. It would then be described as a leading-value effect, not a regulator effect. If R3 ≥ 3
  and R4 < 3, the regulator carries it. If both are ≥ 3, neither variable alone explains it.
- **Secondary prediction (mine, no kill attached):** the large-minus-small regulator difference curve (regulator
  thirds inside conductor tenths, 15 bins) on 200,000–500,000 correlates with the same curve on 100,000–200,000 at
  0.9 or more.

The same script also runs on blocks 10–19 for comparison. Those numbers are exploratory, because those blocks were
opened before this registration.
