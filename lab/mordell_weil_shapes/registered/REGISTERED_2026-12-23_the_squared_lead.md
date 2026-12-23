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
