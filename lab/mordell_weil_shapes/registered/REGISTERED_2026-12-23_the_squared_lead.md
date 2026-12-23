# Registered before looking: the squared lead (round 11)

Written 2026-12-23.
- No shape of any Stein–Watkins curve has been computed since round 10.
- Round 10 kept only totals. Its per-curve file was lost with the November copy of the tables.
- The script, [`../watkins_squared.py`](../watkins_squared.py), is committed with this page. Before the run it is
  exercised only on synthetic lattices.
- An abandoned attempt earlier the same day left a different script. It never computed a shape: the PARI binding
  was not installed on this computer until this round. It is not used here.

**The author's instruction (23 December 2026):** "yes, commit and push it, chase the lead...". This is a new round.
The grounding rule says no new rounds until a result has passed an outside gate. The author was reminded of it once,
as the handoff asks, and the author's word decides.

## What is being tested

- **The lead.** Watkins's published shares at elongation 4 and 16 (9.4%, 0.2%) are close to round 10's at 2 and 4
  (9.2%, 0.1%), as if y had been squared. It was seen after round 10, so part of it is not blind (below).
- **The mechanism proposed: heights used as lengths.**
  - A canonical height is a squared length, since ĥ(nP) = n²ĥ(P). Taking ĥ(Q)/ĥ(P) as the ratio of the lengths
    squares that ratio.
  - The angle between the points, from the pairing, would still be right.
  - In this folder's coordinates, the true shape z = x + iy becomes z′ = |z|·z, which is then reduced into the
    fundamental domain again.
- **What the mechanism implies.**
  - For thin lattices |z| ≈ y, so y′ ≈ y².
  - On the arc |z| = 1 nothing changes.
  - x′ = |z|·x can pass ½ and fold back, which piles shapes up near x = ½. Watkins reports a lean toward ½, and
    round 10's true shapes show none.
- **What is still blind.**
  - Round 10 measured shares at y ≥ 1, 2, 4, 8 and 16 only. Under the mechanism, Watkins's y′ ≥ 2 and y′ ≥ 8 come
    from about y ≥ 1.4 and y ≥ 2.8, which were never measured. Those two shares and the lean are the real tests.
  - The shares at y′ ≥ 4 and 16 are the pattern that suggested the lead, so they are not independent.
  - At y′ ≥ 1 the true share (89.1%) and Watkins's (93.5%) were both known. The mechanism predicts a rise of
    unknown size.

## Data and run

- **Tables:** the same as round 10. They are the Stein–Watkins prime tables, from the SageMath package
  `database_stein_watkins-20110713.tar.gz` (2 769 562 109 bytes). It was downloaded again on 23 December from the
  MIT SageMath mirror and checked against the SHA-256 in SageMath's `checksums.ini`, which begins `00fd8610`.
- **Sample:** the same, from [`../watkins_round.py`](../watkins_round.py) `sample` with seed 20261124. Stratum U is
  therefore the same 4 000 classes drawn uniformly from Watkins's 2 143 079. Strata A to D are drawn with it.
- **Computation:** round 10's script, unchanged. `compute` runs on 2 workers at below-normal priority, with PARI
  2.15.4 through cypari 2.5.7, as in November.
- **Scored:** stratum U, Watkins's population. Strata A to D only check the reproduction.

## Transforms, from each curve's reduced true shape (x, y)

- **S, the mechanism (primary).** z′ = |z|·(x + iy). Then x′ is translated into [−½, ½], z′ is inverted if
  |z′| < 1, and this repeats; x′ is taken as |Re z′|.
- **T (secondary).** x is kept and |z′| = |z|², so y′ = √(|z|⁴ − x²). This is the same squaring with the
  projection computed correctly.
- **Q (rival).** y′ = y² and x is kept. This is literal squaring.
- **I.** The true shapes: round 10's quantity.

## Predictions

The standard error is s.e. = √(p(1 − p)/n), at Watkins's p, where n is the number of curves in U with two
independent points.
- **R0, the reproduction (a check).**
  - I on U gives two independent points for 3 968 ± 10 curves, and a thin share within 0.003 of 364/3 968 = 0.0917.
  - The thin shares of A, B, C and D are within 0.005 of round 10's: 106/1 052, 163/1 998, 172/1 985, 194/1 974.
  - If R0 fails, the round is void, and nothing below is scored.
- **R1, the vertical figures (decisive).**
  - **Holds** if, under S, the share with y′ ≥ 2 is within 3 s.e. of 0.354 and the share with y′ ≥ 8 is within
    3 s.e. of 0.017. For n = 3 968 the windows are 0.331 to 0.377 and 0.0109 to 0.0231.
  - **Dies** if either share is more than 6 s.e. away: outside 0.308 to 0.400, or outside 0.0047 to 0.0293.
  - Anything else is undecided.
- **R2, the other three shares (not independent).** Under S, the shares with y′ ≥ 1, 4 and 16 fall within 3 s.e.
  of 0.935, 0.094 and 0.002. They are reported; R1 decides.
- **R3, the lean (blind).**
  - Among the curves with y′ ≥ 1 under S, let p be the share with x′ ≥ ¼. R3 **holds** if 2p − 1 ≥ 2 s.e., where
    the s.e. of 2p − 1 is 2√(p(1 − p)/n′).
  - Watkins's Table 1 gives p = 0.517.
  - The same comparison for I is the control.
- **R4, the rival (known before the run).** Q leaves the share with y ≥ 1 at its true value, 89.1%, which is 11 s.e.
  below 93.5%. It is listed so that the rival's numbers are reported in full.
- **T** is reported beside S, with no criterion.

## What follows

- **If R1 holds,** the unsent email to Watkins can say so in one sentence, as a reproduction: a slip of this kind
  turns his population into his figures. Only he can say what his program did.
- **If R1 dies,** the lead goes to the graveyard with its numbers, and the email loses its sentence about squaring.
- **If R1 is undecided,** the numbers are reported as they are, and the email says only what they show.

# Outcome

The registration was committed and pushed in `4621405`, and the run came after it.
- The tables were downloaded again, and their SHA-256 matched SageMath's.
- The sample log is byte-identical to round 10's ([`../watkins_squared_sample.log`](../watkins_squared_sample.log)).
- The computation took 65 seconds on 2 workers, for 11 052 curves. As in round 10, 75 lacked two independent points
  ([`../watkins_squared_compute.log`](../watkins_squared_compute.log)).
- The scores are in [`../watkins_squared.log`](../watkins_squared.log).

| share with y′ at least | 1 | 2 | 4 | 8 | 16 |
|---|---|---|---|---|---|
| Watkins (2006), as published | 0.935 | 0.354 | 0.094 | 0.017 | 0.002 |
| **S: heights as lengths, z′ = \|z\|·z** | **0.9352** | **0.3543** | **0.0930** | **0.0146** | **0.0010** |
| T: heights as lengths, x kept | 0.9383 | 0.3621 | 0.0945 | 0.0146 | 0.0013 |
| Q: y′ = y², x kept (rival) | 0.8906 | 0.3415 | 0.0917 | 0.0144 | 0.0010 |
| I: the true shapes (round 10) | 0.8906 | 0.0917 | 0.0010 | 0 | 0 |

The table is for stratum U, n = 3 968. In standard errors from Watkins, S lies at +0.1, +0.0, −0.2, −1.2 and −1.4;
T at +0.8, +1.1, +0.1, −1.2 and −1.0; the true shapes at −11.3, −34.5, −20.1, −8.3 and −2.8.

Round 10's page, [`REGISTERED_2026-11-24_the_watkins_tension.md`](REGISTERED_2026-11-24_the_watkins_tension.md),
holds the checks on the true shapes. Below 5 × 10⁵ they agree with Cremona's tables to 4 × 10⁻¹⁶, and for 220 of 220
curves out to 10¹⁰ the BSD formula gives a perfect square for Sha.

- **R0 passes.** Every stratum reproduces round 10 exactly, A to D and U: 364 of 3 968 are thin.
- **R1 holds.** Under S, 0.3543 have y′ ≥ 2 (+0.0 s.e. from 0.354) and 0.0146 have y′ ≥ 8 (−1.2 s.e. from 0.017).
- **R2 holds.** At y′ ≥ 1, 4 and 16 the shares are 0.9352, 0.0930 and 0.0010, at +0.1, −0.2 and −1.4 s.e.
- **R3 holds, but too strongly.** Under S, 0.579 of the curves with y′ ≥ 1 have x′ ≥ ¼, so 2p − 1 = +0.159
  (+9.8 s.e.). The true shapes give 0.4997. Watkins's Table 1 gives 0.517, a far weaker lean than S's.
- **R4, as known.** The rival Q leaves 0.8906 with y ≥ 1, 11.3 s.e. below 93.5%. It matches the other four shares
  about as well as S does, so it is the share at 1 that rules it out.

**The decisive prediction held: Watkins's §6.4 figures are his population's true shapes, computed with heights
used as lengths.**

## Read after the run (not registered)

- **The horizontal table picks T.** Against Watkins's Table 1, the ten bins of x for y′ ≥ 1, the chi-square on
  9 degrees of freedom is:
  - 12.5 for T (p = 0.19);
  - 113.6 for S (p = 3 × 10⁻²⁰);
  - 22.9 for the true shapes (p = 0.006).
  T's bins run 0.101, 0.098, 0.100, 0.088, 0.096, 0.100, 0.098, 0.106, 0.111, 0.103, against his 0.090 to 0.106.
- **T is the plainest form of the slip.** For a reduced basis with height pairing [[a, b], [b, c]]:
  - the true shape is x = b/a and y = √(c/a − x²);
  - T computes x = b/a, the same, and y′ = √((c/a)² − x²).
  So T takes the ratio of heights c/a for the ratio of lengths, which is √(c/a), and does everything else right. With
  x right, the result stays in the fundamental domain, so it needs no second reduction.
- **The lean in his Table 1 is part of the same slip.** Under T, the curves admitted to y′ ≥ 1 include part of
  the sliver below y = 1, and that sliver is widest near x = ½. The true shapes with y ≥ 1 show no lean.
- **T was registered as secondary, with no criterion.** Choosing it over S after the run is a reading, not a
  registered result. The registered result is R1 under S, and both forms reproduce the five vertical figures.
- **What stands.**
  - Watkins's population is what round 10 measured: 9.2% thin, against the uniform law's 47.7%.
  - His conclusion, that these lattices are rounder than the uniform law, holds, and more strongly than his figures
    showed.
  - Only he can say what his program did. The email to him (unsent) can now say what reproduces his figures.
