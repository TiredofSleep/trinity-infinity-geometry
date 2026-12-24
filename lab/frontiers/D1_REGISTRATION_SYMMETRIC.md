# D1, Extend 6: Brayden's second prediction, the shape effect near the symmetric shapes

Registered on 2026-12-24, before any result on set P. The save time and the file's sha256 are on the last line, which
was added after saving.

## Receipt and timing

- **Arrival.** The message arrived just before 13:20:27 CST, the time of my first action after it.
- **What had been reported by then.** The message says it was "sent before any result on the first". By the time it
  arrived, the first prediction's result on set C had already been reported in this chat: both halves failed.
- **What did not exist yet.** No result on set P.
  - P's traces were at 150 of 340 chunks at 13:20:27.
  - No profile, height or shape from P had been printed or read.
- **What the self-test used.** The script was self-tested before this file was saved.
  - It used set C's real shapes, conductors and regulators, with C's profiles shuffled across curves, so no real link
    between profile and shape survives.
  - It also read c0, the size of S1 on C (below), from C's real profiles. That is S1 itself, already registered and
    reported.
- **What was not looked at.** No real profile was compared with δ or b before this file was saved.

## The words (Brayden, 2026-12-24, verbatim)

> "Second prediction, 2026-12-24, sent before any result on the first. Origin: suggested by Claude in chat, adopted by
> Brayden. The shape effect also concentrates near the symmetric shapes (square and hexagonal) and is weakest in the
> interior of the shape map. Test it separately from the first prediction, on the same fresh set, and raise the bar for
> both since there are now two."

**Origin**, in his words: suggested by Claude in chat, adopted by Brayden.

## Made exact

- **The shape map.** The shape is τ = x + iy of the reduced Mordell–Weil lattice, with 0 ≤ x ≤ 1/2 and |τ| ≥ 1.
  - The map is a triangle. Its corners are i (the square lattice), ρ = 1/2 + i√3/2 (the hexagonal lattice) and the
    cusp, where lattices grow ever longer.
  - Its sides are x = 0 (rectangular lattices), x = 1/2 (centred rectangular) and the arc |τ| = 1 (rhombic).
- **Distances are hyperbolic**, the natural metric on shapes: d(τ, σ) = arccosh(1 + |τ − σ|² / (2 Im τ Im σ)).
  - δ is the distance to the nearer of i and ρ.
  - b is the distance to the nearest side.
- **Regions.** NEAR: δ ≤ 0.15. INTERIOR: b ≥ 0.10 and not NEAR.
  - b is at most about 0.21, at the centre of the triangle near τ = 0.25 + 1.2i.
  - The cusp hugs the two vertical sides, so INTERIOR leaves it out.
  - The radii are fixed from geometry alone. On set C they give 16,085 NEAR curves (9.0%) and 51,438 INTERIOR (28.9%).
    These counts come from shapes only.
- **"The shape effect" is S1.** At fixed conductor and regulator, more elongated lattices (larger y) have a flatter
  murmuration. Its direction is C's S1 curve, u, scaled to unit length.

## Why the test holds elongation fixed

- **A raw comparison would pass on S1 alone.** The two symmetric shapes are the map's two least elongated corners. So
  any effect of elongation alone is large there and small in the middle of the map.
- **What the words add.** They say more than S1 only if the corners show more of the shape effect than other lattices
  of the same elongation. So the deciding test holds y fixed.

## Q1: decides, on set P

- **The test.** NEAR | s(log N), s(log Reg), s(log y), by the continuous method of the first registration:
  - cubic splines with 7 interior knots, and their pairwise products;
  - 2,000 permutations of the residual.
- **The statistic is directional.** It is the NEAR-minus-rest coefficient curve projected on u.
  - The words predict a negative value: the corners look less elongated than their elongation.
  - z comes from the permutations.
- **The size needed.** c0 is S1's effect on C by the same method, per residual sd of log y, along u: c0 = 0.196.
  "Concentration" needs a corner effect of at least c0/2 = 0.098.
- **Holds** if z ≤ −3.21 and the effect is at least c0/2.
- **Fails** in either of two cases:
  - z ≥ +3.21: the corners look more elongated, which is the opposite;
  - the data exclude a corner effect of c0/2 or more: the estimate minus 2.28 permutation sd lies above −c0/2.
- **Not decided** otherwise.
- **Recorded beside it:** the all-directions version (the RMS statistic of the first registration) and the curve's
  correlation with u.

## Power, stated before the run

These figures come from the self-test, in `results/d1_symmetric_selftest.txt`: profiles shuffled, effects planted at
the corners along u.

- **No false alarms.** z ran from −0.5 to −0.2 for three planted worlds:
  - no effect;
  - an effect of log y alone (linear);
  - a steep effect of y alone at the bottom of the map.
- **All of set C.** The test sees a corner effect only at about 1.3 c0 or more.
  - Planted 0.68: z −5.8, holds.
  - Planted 0.20: z −2.2, not decided.
  - Its permutation sd is 0.087. So it cannot exclude a corner effect of c0/2 even when there is none.
- **A set of P's size.** The sd is about 0.29, so the test sees only a corner effect of about 5 c0 or more. Planted at
  0.67, two draws gave z −1.1 and −1.2.
- **So the expected outcome on P is "not decided (not shown at this power)".**
  - A fail by exclusion would need about 45 times P's size, or 4 times C's.
  - Set C cannot decide it either, except for a corner effect larger than the whole shape effect.

## Recorded, no decision

- **Q1 sensitivities:**
  - NEAR radius 0.10 and 0.25;
  - the kernel exp(−δ/0.15) in place of NEAR;
  - 11 knots in place of 7.
- **Q2, the interior clause as a slope.**
  - Inside NEAR, INTERIOR and the rest: the slope of the S1-projected score on log y.
    - The score is each curve's profile, net of conductor and regulator, projected on u.
    - Errors come from 500 bootstraps, with the ratio NEAR / INTERIOR.
  - The words predict a ratio above 1.
  - It has no power: in the self-test, the ratio's 95% interval on all of C ran from −48 to +42.
- **Q3, the raw table.**
  - By region, the mean S1-projected score minus its overall mean. It is net of conductor and regulator only, not of y.
    - The regions are NEAR, INTERIOR, CUSP (y ≥ 2) and SIDES (the rest).
  - Read raw, the words put NEAR's deviation first and INTERIOR's last.
  - A pure linear effect of log y would put CUSP's first: its median y is 2.57, against NEAR's 1.02.
- **The secondary run on set C.** Q1 to Q3 are run on C too, for power.
  - C is opened data. Its profiles were used for S1 and for the first prediction, though δ and b were never put
    against them.
  - So C decides nothing. Its reading is reported beside P's, under the same rules.

## Raised bars, for both predictions

- **Why.** Two predictions are now tested on set P. So every bar is raised until the chance that either passes by luck
  is what one prediction alone had.
- **How.** Bonferroni, one-sided tails halved: 2 → 2.28, 3 → 3.21, 5 → 5.12.
- **Here** they are built into Q1 above.
- **For the first prediction**, see amendment 1 of `D1_REGISTRATION_CLOSENESS.md`, written at the same time.

## Seeds, script, order

- **Seeds:** 20261240 (P), 20261241 (C), 20261247 (self-test).
- **Script:** `scripts/d1_symmetric_test.py`. Its sha256 is on the last line.
- **Order:**
  - The secondary run on C goes once this file is saved.
  - P runs when its traces are done, right after the first registration's run on P.

---
Saved 2026-12-24 13:32:12 CST. sha256 of this file as saved (everything above this line): 0be59d15c6a57becdc21d491b8d358ed19858036334b541671d3486f08b90fb1. sha256 of scripts/d1_symmetric_test.py at registration: eb2aa73017a5b09cd8c9f4bb79f2519189ebdd95714e3ccb3c6e8508eaa138c0.

---

# Secondary run on set C (13:32:24–13:33:21 CST, as registered; decides nothing)

- **Output:** `results/d1_symmetric_C.txt`.
- **Regions on C:** 177,747 curves; NEAR 16,085, INTERIOR 51,438.
- **Q1.** Along S1: **+0.129 ± 0.085, z +1.5.** This is the opposite sign to the words' prediction, and it is not
  significant.
  - All-directions z −0.9; the curve's correlation with S1 is +0.49.
  - Under the registered rule this reads: **fails (a corner effect of half S1's size or more is excluded).** The
    estimate minus 2.28 sd is −0.065, above −c0/2 = −0.098.
  - The power section expected that C could not exclude a half-size effect. It can here because the estimate came out
    on the other side of zero.
- **Q1 sensitivities**, all along S1:
  - radius 0.10: +0.181 ± 0.127;
  - radius 0.25: −0.036 ± 0.075;
  - kernel: +0.24 ± 0.25;
  - 11 knots: +0.139 ± 0.089.
  - None reaches |z| 2.
- **Q2 (slopes on log y).**
  - NEAR −0.29 ± 0.94, which carries no information.
  - INTERIOR **+0.77 ± 0.21**, against +0.53 ± 0.06 everywhere else. The interior is not where the effect is weakest.
  - The ratio NEAR / INTERIOR is −0.37 (interval −3.3 to +2.1).
- **Q3 (the raw table).**
  - CUSP **+0.353 ± 0.048**, NEAR −0.117 ± 0.068, INTERIOR −0.069 ± 0.038, SIDES −0.076 ± 0.031.
  - The raw shape effect sits in the cusp, among the most elongated lattices, as a pure effect of elongation would
    place it. It does not sit at the symmetric corners.
- **Reading on set C (opened data, not the decision).** Nothing here points to the symmetric shapes.
  - At fixed elongation the corners show no extra effect.
  - In the raw table, the effect is largest at the far end of elongation.
  - This agrees with the first prediction's result on C: the shape effect is raw elongation.

---

# Outcome on set P (run 14:07:24–14:07:31 CST, as registered; deciding)

- **Output:** `results/d1_symmetric_P.txt`.
- **The script was the registered one:** its sha256 matched (eb2aa730…) when checked after the run.
- **Regions:** 16,967 curves; NEAR 2,537 (15.0%), INTERIOR 5,034 (29.7%).
- **Q1:** along S1, **−0.076 ± 0.273, z −0.3**. All-directions z 0.1.
  - **As registered: NOT DECIDED (not shown at this power).** The power section expected this before the run.
- **Sensitivities**, all along S1:
  - radius 0.10: −0.19 ± 0.36;
  - radius 0.25: −0.35 ± 0.25;
  - kernel: −0.09 ± 0.75;
  - 11 knots: −0.09 ± 0.27.
  - None reaches |z| 2.
- **Q2:** no power. The ratio's interval is −75 to +90.
  - The overall slope of the S1-projected score on log y is **−0.54 ± 0.29** on P, against +0.53 ± 0.06 on C. This is
    the first registration's P1t result seen another way.
- **Q3:** nothing beyond noise.
  - NEAR +0.24 ± 0.20, INTERIOR −0.03 ± 0.14, CUSP +0.06 ± 0.29, SIDES −0.06 ± 0.11.

**Reading.**
- **The second prediction is not decided on the fresh set.** On set C (opened data, secondary) there is no sign of it.
- **A caveat found after the run.** On P, "the shape effect" measured along C's direction is not the effect P shows.
  - The first registration's P1t is −2.8, and P is a different population, with a murmuration of its own.
  - So on P this test asked about C's pattern, in curves that do not carry it.
