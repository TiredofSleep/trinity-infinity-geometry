# Watkins's §6.4 figures: the true shapes do not give them; heights used as lengths do

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-12-23 as a draft letter, never sent. On 2026-12-24 it became this plain note, with no addressee.*

**Note added 2026-12-24, after drafting: two versions of Watkins's figures.**
- The figures quoted below as Watkins's (35.4, 9.4, 1.7 and 0.2% with y ≥ 2, 4, 8 and 16) are those of arXiv
  math/0608766v2, the version rounds 10 and 11 read.
- Mladenovski's census (Zenodo, doi:10.5281/zenodo.24484370, §4.3 and Figure 2) reports different figures in
  Watkins's self-hosted copy: 35.6, 9.7, 1.97 and 0.35%.
  - The census noticed the difference first.
  - That copy returned "not found" on 2026-12-24, so it has not been checked here.
- Distances of round 11's registered form, in standard errors, at y ≥ 1, 2, 4, 8 and 16:
  - from the hosted figures: +0.1, −0.2, −0.9, −2.3 and −2.7;
  - from the arXiv v2 figures: +0.1, +0.0, −0.2, −1.2 and −1.4.
- Both are inside the three-standard-error margin registered for round 11. Against the hosted figures, though, the
  far tail is looser than "within sampling error" suggests.
- Which version the journal printed is not known here. The distances from the hosted figures were worked out on
  2026-12-24 from round 11's committed log, and were not registered.

**What it rests on.**
- **Round 10** (`4ca6f7d` before the run, `d5bf7d5` after it, 24 November 2026). The true shapes of Watkins's
  population do not give the figures.
- **Round 11** (23 December 2026, registered and pushed before the run at `4621405`). The same shapes, computed with
  heights used as lengths, give the figures.
- Every number below was checked against the committed logs on 2026-12-23.
- Round 11's page holds the table, the predictions, the outcome, and links to round 10's page, the scripts and the
  logs:
  [`REGISTERED_2026-12-23_the_squared_lead.md`](../lab/mordell_weil_shapes/registered/REGISTERED_2026-12-23_the_squared_lead.md).

---

**The question.** Section 6.4 of Mark Watkins's "Some heuristics about elliptic curves" (*Experimental Mathematics* 17
(2008), 105–125; doi 10.1080/10586458.2008.10129019; arXiv math/0608766) is the first place this project found the
question of rank-2 shapes asked. We set out to reproduce its figures on its own population, and expected to. The true
shapes do not give them, but one slip in computing the shapes does.

**The sample.** We drew 4,000 classes uniformly from the 2,143,079 of analytic rank 2 in the Stein–Watkins
prime-conductor tables. We found generators with PARI/GP (ellrank, then ellsaturation), and got two independent points
for 3,968 of them.

**The coordinates** are Watkins's:
- the point of smallest height is the unit vector;
- the other generator is reduced into the fundamental domain with 0 ≤ x ≤ 1/2;
- the pairing is (ĥ(P+Q) − ĥ(P) − ĥ(Q))/2.

**The true shapes.**
- With y at least 1, 2, 4, 8 and 16 we find 89.1%, 9.2% (± 0.5%), 0.1%, 0 and 0. Watkins's figures are 93.5%,
  35.4%, 9.4%, 1.7% and 0.2%.
- The largest y among 5,957 curves in three bands between 10^7 and 10^10 is 5.95.
- In every band sampled, from below 5·10^5 to near 10^10, the fraction with y ≥ 2 is between 8% and 10%.
- If these numbers are right, Watkins's conclusion that the lattices are rounder than the uniform law holds even more
  strongly.

**Three checks:**
- Below 5·10^5 the tables hold exactly the 1,052 rank-2 curves of prime conductor in Cremona's tables. Our shapes
  agree with those from Cremona's tabulated generators to 4·10^-16.
- With our regulators, the BSD formula gives an analytic order of Sha that is a perfect square for 220 of 220 curves,
  with conductors up to 10^10.
- Doubling or halving the off-diagonal term gives 10.1% or 9.4% with y ≥ 2, so a factor of 2 there is not the cause.

**The lean of x.** The lean of x toward 1/2 in Watkins's Table 1 does appear in Cremona's tables over all conductors
(the tenths rise from 0.087 to about 0.103). It does not appear in our prime-conductor sample.

**The registered guess.** We then tested one guess, registered before the run: that the shapes were computed with the
ratio of heights ĥ(Q)/ĥ(P) where the ratio of lengths, its square root, belongs.
- Both registered forms of it give Watkins's five figures (arXiv v2) within sampling error. Against the hosted copy's
  figures the far tail is looser (see the dated note at the top).
- The plainer form keeps x = b/a and takes y = √((c/a)² − x²) instead of √(c/a − x²), for a reduced height matrix
  [[a, b], [b, c]]. On the same 3,968 curves it gives 93.8%, 36.2%, 9.5%, 1.5% and 0.1%.
- As seen only after the run, the plainer form also gives the lean of x toward 1/2 in Watkins's Table 1 (a chi-square
  of 12.5 on 9 degrees of freedom), which the true shapes do not show.

**Open question.** Is this what happened? Only the program's author can say.

---

**What each claim rests on** (files in `lab/mordell_weil_shapes/`):

| claim | status | where |
|---|---|---|
| Watkins's population is the 2,143,079 classes of analytic rank 2 in the Stein–Watkins prime tables | counted from the tables p.00 to p.99; the count equals Watkins's. Recounted on 23 December from a fresh download: the log is byte-identical | `watkins_sample.log`, `watkins_squared_sample.log` |
| 89.1%, 9.2% ± 0.5%, 0.1%, 0, 0 | measured: 4,000 classes drawn uniformly (seed 20261124), 3,968 with two independent points. If all 32 failures were thin, the fraction would be 9.9%. Round 11 reproduced every stratum exactly | `watkins_round.log` (W1 on line 10, the fractions on line 29); `watkins_after.log` (y ≥ 1); `watkins_squared.log` (R0) |
| largest y 5.95 among 5,957 curves | measured in strata B, C and D (10⁷ to 10⁸, 9 × 10⁸ to 10⁹, 9.9 × 10⁹ to 10¹⁰) | round 10's page, Outcome |
| between 8% and 10% in every band | measured: A 10.1%, B 8.2%, C 8.7%, D 9.8% | `watkins_round.log`, lines 11–14 |
| exactly Cremona's 1,052 curves below 5 × 10⁵; shapes agree to 4 × 10⁻¹⁶ | check W0, passed (largest difference 4.44 × 10⁻¹⁶) | `watkins_round.log`, line 7 |
| BSD: a perfect square for 220 of 220 | measured: 200 at random from U (conductors 922,619 to 9,997,557,067), plus 10 at random and the 10 thinnest near 10¹⁰. A sublattice of index k would divide the value by k² | `watkins_bsd_check.log`, `watkins_after.log` |
| doubling or halving the off-diagonal: 10.1%, 9.4% | measured on U | `watkins_after.log` |
| the lean of x: in Cremona's tables, not in U | measured: Cremona, every conductor, 258,819 curves with y ≥ 1, 0.087 rising to about 0.103 (Watkins's 0.090 to 0.105); U runs 0.107 to 0.093, standard error about 0.005 | `watkins_compare.log`, `watkins_after.log` |
| the guess was registered before the run, in two forms | `4621405`, pushed before any shape was computed. The primary form, z′ = \|z\|·z (angle kept), carried the decisive criterion; the plainer form (x kept) was registered with no criterion | round 11's page, "Transforms" and "Predictions" |
| both forms give the five figures within sampling error (arXiv v2) | measured. Primary: 93.5%, 35.4%, 9.3%, 1.5%, 0.1% (at most 1.4 s.e. from the arXiv v2 figures). Plainer: 93.8%, 36.2%, 9.5%, 1.5%, 0.1% (at most 1.2 s.e.). For the hosted copy's figures, see the dated note at the top | `watkins_squared.log` |
| the plainer form also gives Watkins's Table 1 | **read after the run, not registered.** Chi-square 12.5 on 9 d.f. (p = 0.19); the true shapes give 22.9 (p = 0.006), and the primary form leans too far (113.6) | `watkins_squared.log`; round 11's page, "Read after the run" |
| Watkins's coordinates and values for the uniform law (95.5% with y ≥ 1, a 1/Y tail) | read in §6.4 on 2026-11-24 | round 10's page, "Read after the run" |
