# Direction 1, extend 8: generators on the simplest components (registered before any trace of set W)

Registered on 2026-12-24, before any trace of set W was computed: no a_p of a curve of W has been saved, binned or
read. PARI's saturation step counts points modulo small primes internally. The save time and the sha256 values are
on the last line, which was added after saving. The tests are the hypothesis Brayden sent, made exact. The guesses
near the end are Claude Code's.

## Receipt and timing (CST, 2026-12-24)

- **The message.** Brayden sent it as pasted text. It does not say who drafted it, so below it is "the message".
  - It arrived before 16:33:45, when commit 58c9804, which it asked for, was made and pushed.
- **What had been reported by then.** Only the exploratory Szpiro analysis on opened data
  (`results/d1_posthoc_szpiro2.txt`).
  - "The step that came out 3.5 standard deviations below zero" is its |Δ|/N = 4 line: −5.49 ± 1.56 times C's size,
    pooled over S, F and C (1,558 curves).
- **What was done after it, before this file, in order.** None of it formed a profile of W.
  1. 16:38–16:56: the mechanism check the message asked for, on opened data only (below).
  2. 16:57–16:58: set W, stage 1. The classes and their local data were read from the tables, with no points and no
     traces.
  3. 17:15–17:36: the stage-2 and trace scripts.
     - Both were checked on 400 opened curves near 450,000.
     - A first stage-2 run on W was stopped and discarded (the bound bug, below).
  4. 17:25–17:32: the noise calibration and the self-test, on opened data.
  5. 17:39–17:42: the fixed saturation proof and its checks.
  6. 17:41–18:12: stage 2 on all of W (points, proofs, local pieces, BSD).
  7. 18:00–18:07, on opened data:
     - per-set errors for the mechanism check's Tamagawa line (`results/d1_posthoc_mechanism3.txt`);
     - the self-test again, with the recorded lines added.
  8. 18:12:36: the power calculation on W's points (`results/d1w_power.txt`).
- **What does not exist yet.** No trace of any curve of W, and so no profile of W. W's traces start after this file is
  saved.

## The words (verbatim)

> "Then register, as one primary test: curves where every generator sits on the simplest component at every bad prime
> show a smaller shape effect than curves where one doesn't. Pool ratio-exactly-1 curves with the Tamagawa-all-1
> curves above it; they are the same class and pooling gives the power.
> * Frame it as a difference between the two groups, with a stated minimum size. "The effect is absent" can't be
>   passed by a test; "the gap is at least this big" can.
> * Run the power calculation before sealing, as you did for the corner test, and write down what the set can and
>   can't detect.
>
> Secondary, registered alongside: a dose-response. Among curves with a generator off the simplest component, the
> effect should grow with the size of the bad-prime correction relative to the height. Presence-or-absence can be
> mimicked by any difference between the two classes of curve, and a graded response is much harder to mimic.
>
> Named in advance: the step that came out 3.5 standard deviations below zero. Register a prediction for that step
> specifically on the new set, so that it either repeats or is dropped.
>
> On the new curves:
> * The Stein–Watkins tables have no generators. The generators you compute must be proved saturated, or the lattice
>   is a sublattice and its shape is wrong. Gate on that the way you gate on the BSD identity.
> * Exclude every conductor below 500,000. Those are opened.
>
> Not separable, and say so: "a Tamagawa number above 1" against "a generator off the simplest component." If the
> new set still can't split them, the write-up claims the first and mentions the second as the likely reading."

Before that, the message asked for one check on opened data, to be run first: "exploratory, decides nothing, but it
changes what we register".

## What the opened check found, and what it changed

The details are in `FRONTIERS.md` ("The mechanism test"), with `results/d1_posthoc_mechanism.txt`,
`results/d1_posthoc_mechanism2.txt` and `results/d1_posthoc_mechanism3.txt`.
- **The effect does not vanish from the stripped lattice.**
  - Each height pairing was split into its local pieces, H = A + D + K, with K the bad-prime corrections. The pieces
    were checked against PARI's height on every point.
  - The lattice was then rebuilt without the corrections: H0 = H − K.
  - Under the registered controls, the stripped shape carries the effect in every opened set. Fitted together with
    the correction part, it gives +4.66 ± 0.31 per unit, against +0.74 ± 0.10 for the correction part.
  - With the Tamagawa product also held, the split between the two pieces is not settled. On the stripped shape the
    sets give S +2.96 ± 0.76, F +4.40 ± 0.70, C +0.64 ± 0.40. On the correction part they give +1.55 ± 0.23,
    +0.66 ± 0.22, +1.76 ± 0.13.
- **The dose-response the message predicts went the other way.**
  - On curves with a generator off the identity components, by thirds of the correction share: +2.31 ± 0.18,
    +0.85 ± 0.17, +0.45 ± 0.16. It falls under every control tried.
  - The prediction ("should grow") was written before this check ran.
- **What it changed here.**
  - The dose-response is registered with both directions named: GROWS is the prediction as sent; FALLS is the
    opened direction.
  - The primary is kept as sent.
  - The stripped and correction pieces are recorded on W, with no decision.
  - The held note to Wachs will not say "bad-prime structure seen through the lattice".

## Set W

- **Source.** The Stein–Watkins tables a.005–a.019 (the 2011-07-13 database on disk). These cover conductors
  500,000 ≤ N < 2,000,000.
  - W takes every class of analytic rank 2 there, using the first curve listed (as for set P).
  - The tables come from a search (Stein and Watkins, ANTS V, 2002), not a census, so they need not hold every
    rank-2 class in the range.
  - Measured on W: |Δ| reaches 2.8·10³⁰. The Szpiro ratio minus 1 has median 0.79, 99th percentile 2.37 and largest
    value 3.98.
- **Left out.**
  - Every conductor below 500,000 (opened: Cremona's tables, sets S, F and C).
  - The 2,050 prime conductors, which set P opened. A conductor counts as prime when the table's own list of bad
    primes is that one number.
  - That leaves 571,332 curves.
- **Stage 1, on every class** (`scripts/d1w_stage1.py`, then `scripts/d1w_inputs.py`).
  - Checks: PARI's conductor equals the table's; the model is minimal; |Δ| = ∏ p^(v_p) with the table's valuations
    and sign.
  - 573,382 classes, 0 failures. Rerun on tables 005, 012 and 019 after its last edit: byte for byte. The inputs to
    stage 2 rebuild byte for byte.
- **Stage 2, per curve** (`scripts/d1w_stage2.py`), with each failure counted.
  - Two independent points from PARI's ellrank (effort 0, then 2, then 5).
  - The rank's upper bound must be 2 (ellrank's descent bound), so the rank is proved to be 2.
  - The points must be proved to generate E(Q) modulo torsion (below). If they do not, they are replaced by a basis
    that does.
  - The local pieces of the Gauss-reduced basis, checked on four points against PARI's height. Each generator is
    first moved by torsion as close to the identity components as it goes.
  - BSD: Sha_an = L* / (Ω ∏c_p Reg / |T|²) must be within 10⁻³ of a square, with L* the table's L''(1)/2. If more than
    2% fail, nothing runs.
- **The saturation proof** (`scripts/d1_saturation.py`).
  - **The bound.** For every rational point, ĥ(P) − h(x(P)) ≥ LB. Here LB = (1/3) log ε_∞ + Σ_p κ_min(p) log p.
    - ε_∞ is the smallest value on the real points of max(|f|, |g|)/max(1, |x|)⁴, with x(2P) = g/f. This is the
      archimedean argument of Cremona, Prickett and Siksek (J. Number Theory 116, 2006).
    - κ_min(p) is the most negative correction that the Kodaira type and c_p allow.
  - **The search.** Every point with ĥ ≤ A has h(x) ≤ A − LB, and PARI's hyperellratpoints lists them all. A is the
    smallest height in the lattice of the points.
    - When that search would pass 10⁷, a second route searches points on the identity components and uses mP.
  - **The index.** Hermite's bound in rank 2 gives n ≤ (2/√3) √Reg / λ, where λ is the smallest height found. Then
    PARI's ellsaturation removes or rules out every prime up to the bound.
  - **Checks.**
    - On 396 of Cremona's curves, every basis proves saturated.
    - Planted sublattices of index 2, 3 and 4 (131 of each) are all found and removed.
    - On 400 opened curves near 450,000, the computed lattices reproduce Cremona's regulators to 4·10⁻¹⁶. On 43 of
      those, ellrank's points were not saturated (index 3 or 5), and the proof repaired them.
  - **A bug, found and fixed before this file.**
    - In the first stage-2 run, on 127 curves a generator broke the bound. The cause: cypari's polrootsreal returns
      roots at 64 bits whatever the precision default says. So the edges of the real locus came out a hair outside
      it and were dropped, along with the true minimum.
    - The minimum is now computed by GP code at a precision that grows with the coefficients. It is computed twice,
      at that precision and at twice it, and the two must agree. Every proof is also gated on a grid check of ε_∞.
    - Every earlier proof was discarded and stage 2 was run again.
    - `results/d1_saturation_check.txt`: no point breaks either half of the bound. That covers the 127 curves (3,663
      points) and 3,000 sampled curves of W (80,950 points).
- **After the gates** (`results/d1w_power.txt`):
  - **Stage 2 incomplete: 53.**
    - 32 have fewer than two independent points.
    - 13 have no search that fits under the cap.
    - 7 have an index bound too large.
    - 1 crashes PARI. Table 019's worker stopped at [1,1,1,77,−47] (N = 1,992,718). PARI 2.15.4's ellrank crashes on
      it (a segmentation fault) at efforts 0, 1 and 2, also when run alone.
      - It is counted here. The table's last 2,619 curves ran in a fresh process.
      - The three pieces were joined in table order and checked against the input.
  - Rank not proved 2: 0.
  - Sha_an not a square: 0.
  - **Kept: 571,279.**
    - Saturation index 1: 536,752 curves.
    - The other 34,527 (6.0%) had ellrank bases that were not saturated, and the proof replaced them. Indices: 3 on
      32,559, 5 on 1,856, 7 on 94, 9 on 17, 11 on 1.

## Groups (fixed from W's points; no trace was needed)

- **G0: every generator sits on the identity component at every bad prime, torsion allowed.**
  - Some torsion translate of each generator lies there, so the image of E(Q) in ⊕_p E(Q_p)/E_0(Q_p) is the image of
    the torsion. This does not depend on the basis.
  - In the reduced basis moved by torsion, it reads: both generators' corrections are 0.
  - G0 holds every curve with every Tamagawa number 1 (T1), and so every curve with |Δ| = N. That is the message's
    pooling of ratio-exactly-1 curves with the Tamagawa-all-1 curves above them.
  - G0 also holds 5,536 curves with a Tamagawa number above 1 whose generators land on the identity components anyway.
- **G1:** the rest. A generator sits off the identity component somewhere.
- **T2:** a Tamagawa number above 1. G1 lies inside T2.
- **The correction share:** ρ = −tr K / tr H0, the share of the generators' naive height that the bad-prime
  corrections take away.
  - Thirds of ρ inside G1 are cut at 0.429812206919636 and 0.632143106748343. The script checks them.
  - The median is 0.538, lower than on the opened sets (0.65–0.68): on W the corrections take a smaller share.
  - "The size of the bad-prime correction relative to the height" could also be read against the full height, as
    −tr K / tr H = ρ / (1 − ρ). That gives the same thirds.
- **The step:** |Δ|/N = 4 exactly, from the table's valuations (Ogg's formula). It means three components at 2, with
  c₂ = 1 or 3.
- **Sizes**, of 571,279:

  | group | curves | | group | curves |
  |---|---|---|---|---|
  | G0 | 31,112 | | \|Δ\|/N = 1 | 11,860 |
  | G1 | 540,167 | | T1 with \|Δ\|/N > 1 | 13,716 |
  | T1 | 25,576 | | \|Δ\|/N = 4 | 3,883 |
  | T2 | 545,703 | | \|Δ\|/N = 4, T1 | 1,504 |
  | T2 and G0 | 5,536 | | \|Δ\|/N = 4, T2 | 2,379 |
  | G1, each third of ρ | 180,055–180,056 | | | |

## The statistic (as on the opened sets)

- **The shape effect of a group** is the registered no-bins S1 slope inside the group.
  - It is the slope of the profile on log y, with controls s(log N) and s(log Reg). These are cubic splines with 7
    interior knots, plus their pairwise products, fitted inside the group.
  - The slope is projected on u_C, set C's S1 curve, and divided by c = 0.5023. So ratio 1 is the shape effect on
    all of C.
  - The profile is the mean a_p in 15 bins of p/N below 0.15, with exact integer bins.
  - y = √Reg / ĥ_min of the Gauss-reduced lattice.
- **Its noise** comes from 2,000 residual permutations per group.
  - A difference of two disjoint groups takes the difference of their permutation draws.
  - z = (estimate − null mean) / null sd.
- **Script:** `scripts/d1w_test.py` (run once), seed 20261258.

## Tests and what decides them

Bars are one-sided. The primary keeps the base bar of 2. The two secondaries have 2.24 each (Bonferroni for two).

**PRIMARY: the gap.** D = R(G1) − R(G0), the shape effect where a generator sits off the identity components minus
where none does.
- **The minimum size is 0.5**, half the shape effect on all of C. The message asks for a stated minimum but does not
  give one; it is set here.
- **PASSES** if (D − 0.5) / sd ≥ 2: the gap is at least 0.5.
- **FAILS** if D + 2 sd < 0.5: a gap of 0.5 or more is excluded.
- **NOT DECIDED** otherwise. The line says so if D/sd ≥ 2: a gap is shown, but not that it reaches 0.5.
- **Recorded beside it, under the same rule:** R(T2) − R(T1), the same comparison by Tamagawa numbers. It decides
  nothing on its own; it serves the wording rule below.

**SECONDARY 1: the dose-response, inside G1.** Dr = R(the third with the largest ρ) − R(the third with the smallest).
- **GROWS** if z ≥ 2.24. This is the prediction as sent.
- **FALLS** if z ≤ −2.24. This is the opened direction.
- **NOT DECIDED** otherwise.
- **Recorded:** the three thirds, and whether they rise or fall in order.

**SECONDARY 2: the step at |Δ|/N = 4.** R over every curve of W with |Δ|/N = 4.
- **REPEATS** if z ≤ −2.24: below zero, as on opened data.
- **DROPPED** otherwise.
- **Recorded:** the step inside T1 and inside T2.

**THE SPLIT: Tamagawa number or generator position.** This rule sets the write-up's wording only.
- A = R(G1) − R(T2 and G0): a position effect, among curves that all have a Tamagawa number above 1.
- B = R(T2 and G0) − R(T1): a Tamagawa effect, among curves whose generators all sit on the identity components.
- Each is decided at z ≥ 2.24:
  - only A: split for position;
  - only B: split for Tamagawa;
  - both: both matter;
  - neither: not split.
- **Not separable, as the message says, unless W splits them.** "A Tamagawa number above 1" and "a generator off the
  simplest component" differ only on the 5,536 curves of T2 and G0.
- **The wording, as the message sets it.** If the primary passes and the split is not made, the write-up claims
  "a Tamagawa number above 1". It mentions "a generator off the simplest component" as the likely reading.
  - On opened data the T2-and-G0 curves gave +1.75 ± 1.96, nearer G1 than G0. That is too wide to lean on.

**Recorded, no decision:**
- R(G0), R(G1), R(T1), R(T2), the ratio-1 group alone, and T1 above ratio 1.
- The pieces of the shape on G1: log y0 with δ held, and δ with log y0 held. Each is fitted with and without
  s(log Tamagawa) among the controls.
- The realized permutation sds, against the predicted ones below.

## Power, stated before the run (`scripts/d1w_power.py`, `results/d1w_power.txt`)

- **How it was computed.**
  - Each group's sd comes from W's own points: the spread of log y after the controls, curve by curve.
  - The profile noise is the one fitted on opened data, σ_m² = −55.9 + 29.68 log N (`results/d1w_power_calib.txt`).
    There, this formula matched 2,000 permutations to within about 2% in every group.
  - Power uses the normal approximation, one-sided.
- **Predicted sds** (ratio units):
  - G0 0.443, G1 0.081, T1 0.480, T2 0.081;
  - T2 and G0 1.187;
  - the thirds of ρ 0.141, 0.140, 0.146;
  - |Δ|/N = 4: 1.165.
- **Primary** (sd of D 0.451).

  | true gap | P(PASSES) | P(FAILS) |
  |---|---|---|
  | 0 (no gap) | 0.001 | 0.186 |
  | 0.5 (the minimum) | 0.023 | 0.023 |
  | 1.21 (G0 without any effect, G1 at its opened +1.21) | 0.335 | 0.000 |
  | 2.0 | 0.908 | 0.000 |
  | 3.49 (the opened pattern, +1.21 against −2.28) | 1.000 | 0.000 |

- **Dose-response** (sd of Dr 0.203). The opened −1.86 gives FALLS with probability 1.000. A drop of 0.5 gives 0.586.
  Flat gives 0.013 each way.
- **The step** (sd 1.165). P(REPEATS):
  - 0.993 at the opened −5.49;
  - 0.548 at half of it;
  - 0.389 at the opened G0 level (−2.28);
  - 0.013 at zero.
- **The split** (sd of A 1.190, of B 1.280).
  - A pure position effect at the opened size (A 3.87, B 0) splits for position with probability 0.834.
  - The opened values as measured (A −0.54, B +4.41) decide B with probability 0.886 and A with 0.004: a split for
    Tamagawa.
- **What W can detect.**
  - A gap of 1.78 or more passes with 80% probability, and the opened pattern passes almost surely.
  - A dose-response of 0.63 either way shows with 80% probability. The opened fall shows almost surely, if it holds
    at W's thirds.
  - The step repeats with 80% probability if its true value is −3.59 or below.
  - The split is made with 80% probability if A is 3.67 or more, or B is 3.95 or more.
- **What W cannot detect.**
  - **It cannot show that a gap is absent.** With no true gap, FAILS comes up only 19% of the time. 80% would need a
    true gap of −0.78 or below. A near-zero gap will most often read NOT DECIDED.
  - **It cannot tell a gap of 1.2 from 0.5 reliably.** If G0 carries no effect and G1 its opened +1.21, passing has
    probability 0.34. A gap is still shown (D/sd ≥ 2) with probability about 0.75.
  - **The step at half its opened size is a coin flip** (0.55).
  - **The split needs a large effect.** If the true gap is near 1.5 or less, A and B are each about 1.5 or less, and
    the split will most likely not be made (about 15% chance or less). Then the wording rule applies.

## What I expect (Claude Code's guesses; not Brayden's, not the message's)

Written after the power table, before any trace.
- **Primary: PASSES, about 65%.**
  - The opened gap of 3.49 is an exploratory number, from data already looked at in several ways. So its true size
    is probably smaller.
  - My spread over the true gap gives about 65%. The rest is mostly NOT DECIDED with a gap shown; FAILS is unlikely.
- **Dose-response: FALLS, about 80%.**
  - On opened data the fall held in all three sets and under every control, at about 8 sd. W's sd is smaller.
  - The doubt: W's thirds sit at lower ρ, and W is a different table.
- **The step: REPEATS, about 35%.** It was the most extreme of three steps on opened data (m = 2, 3, 4), so I expect
  it to shrink toward the G0 level, where W's chance is 39%.
- **The split: not split, about 65%.** It is made only if the gap is near its opened size. If it is made, I lean to
  Tamagawa, only because the opened value of T2 and G0 (+1.75 ± 1.96) does. That is weak.
- **The recorded pieces.** I expect both pieces to stay positive on W.
- **Before the power table** I had guessed 65% / 75% / 40% for the first three, and 85% for not split.
  - FALLS went up because W's sd for it is smaller than I had assumed.
  - Not split went down because W can split an opened-size effect with about 85% probability.
  - The step went down a little, for the reason given above.

## Seeds, scripts, order

- **Seeds:**
  - 20261258: the run;
  - 20261259: the self-test (`results/d1w_selftest.txt`; its plant shuffle uses 20261260 as a NumPy seed);
  - 20261257: the calibration (`results/d1w_power_calib.txt`);
  - 20261260: the bound check (`results/d1_saturation_check.txt`, Python's random module);
  - 20261254, 20261255: the opened mechanism checks.
- **The self-test** (opened set C, profiles shuffled across curves, then slopes planted):
  - With nothing planted, nothing is decided.
  - The opened pattern planted gives PASSES, FALLS, REPEATS and a split for position.
  - A planted rising response gives GROWS.
  - A planted Tamagawa world gives PASSES, not split: C has only 1,184 curves in T2 and G0.
- **Scripts.** The pipeline is `d1w_stage1.py` → `d1w_inputs.py` → `d1w_stage2.py` (with `d1_saturation.py`,
  `d1_local_heights.py`, `d1_local_pieces.py`) → `d1w_traces.py` → `d1w_test.py`.
  - The trace script reproduced every bin of set C's stored traces on 400 opened curves.
  - Before its run it checks a_p against point counts on the first 20 curves of each table.
- **Order:**
  1. Save this file, and record its time and sha256 and the scripts'.
  2. Compute the traces of every curve kept by stage 2: `d1w_traces.py s2_0XX.jsonl tr_0XX.npz` per table, at most 6
     at a time, below-normal priority.
  3. Run `python d1w_test.py run C.npz W_DIR` once. C.npz is set C's trace file, which fixes u_C.
  4. Append the outcome below the last line, leaving everything above it unchanged.

Saved 2026-12-24 18:19:08 CST. sha256 of this file as saved (everything above this line): 7aeabdf1308fc636eadf24a7a9db0e3ac9e6841ba0c76f717a2007723efc6f55. sha256 at registration: scripts/d1w_test.py: 56d28370c2e554862ac57341ca81134e0b55d5ca1c589490eb28b15fb3e8face; scripts/d1w_traces.py: fa1fd505e2a42ac4182bb500124d40a50458c6f2e8e5e1fc577960eea756d1d4; scripts/d1w_stage1.py: 2ab206d3b42769d42a8580187f70673ed6466bfbe9f5e9449d51840c1efe2e42; scripts/d1w_inputs.py: 2de354f3387f15126f44e395b74eff41b1246687825cd7bc6be650968e09b54b; scripts/d1w_stage2.py: 3aeed71c9b4afd8d4d0edfdd860b0885b37e5d0d2f0e367286d7ad4967b8452d; scripts/d1_saturation.py: 6d97302eed5716a99c723fd2111bb13435fabcd7609c6bc93636cbc40eefee4c; scripts/d1_local_heights.py: 4696ad24880a8d2f6a914049827ee828d90e1356d9ab267e9af74a857eade66a; scripts/d1_local_pieces.py: 003b47ebd227b153fdf8fcf16f83fdb00c6fee0f8fa614ce66cddc629a96d935; scripts/d1w_power.py: 91909c7edf866272b2600259a97fbb18137b9707a20e6deb8c716db97a476553; scripts/d1_posthoc_mechanism.py: ea010921167440beb798abd1bafd0ea0bd397d3d0956c4a80af3020f13b994a1; scripts/d1_szpiro_lib.py: 2d881ff1067f646edf79ee537953dbfb512164670aff8de156e0e775d804ea67; scripts/d1_closeness_test.py: 4fd91ac709c0220bd4a959184c268e8e86959319e562023d56870ef35e9a414c; scripts/d1_registered_test.py: 03ebd8ea77ea05ae7139fd7790efbf5ca30ae403c63ade7cf179199cb7797ddf; results/d1w_power.txt: d2207d6b4afdcf274fc733dee32de3ab1058117022281981f1bc39078e70cd94. sha256 of stage 2's output (s2_005.jsonl to s2_019.jsonl joined in order, 571332 lines, kept outside the repository): 7154245faeb48e4ed872459fad0c625af6d96de7cf91d5b75c01999023398f42. No trace of set W exists.

---

## Outcome (added after the run, 2026-12-24)

**The run.** `python d1w_test.py run C.npz W_DIR`, run once, from 23:43:50 to 23:47:27 CST. Its whole output is
`results/d1w_test.txt`.

**Checked before the run.**
- Everything above the seal line still hashes to `7aeabdf1…`. The seal hashes the text above that line, without
  the newline that ends it.
- Every script and result named in the seal still matches its hash. `results/d1w_power.txt` was hashed as saved
  here, with CRLF line ends. Git stores it with LF, so a copy checked out from GitHub hashes to `e7e33b6d…` unless
  its line ends are converted back.
- Stage 2's output still hashes to `7154245f…` (571,332 lines).
- The traces: 15 tables, 571,279 curves, the number stage 2 kept. Each table first checked a_p against point counts
  at the primes below 60 on 20 curves: 4,295 of 4,295 agreed. No trace job logged an error.

**What it found.**
- **Set W:** 571,332 curves. 53 were incomplete at stage 2: 32 with fewer than two independent points, 20 with
  saturation not proved, 1 error. None had its rank not proved 2, and none had an analytic Sha that is not a square.
  571,279 were kept.
- **PRIMARY: NOT DECIDED.** D = R(G1) − R(G0) = +1.232 ± 0.449, z +2.73.
  - (D − 0.5)/sd = +1.63, below the bar of 2, so it does not pass.
  - D + 2 sd = 2.13 is not below 0.5, so it does not fail.
  - A gap is shown (D/sd ≥ 2), but not that it reaches 0.5.
- **SECONDARY 1: FALLS, so the prediction as sent (GROWS) died.** Dr = −1.506 ± 0.199, z −7.63. The thirds of ρ:
  +1.70, +1.61, +0.19, falling. The opened direction held.
- **SECONDARY 2: DROPPED; the prediction that the step repeats died.** R(|Δ|/N = 4) = −0.542 ± 1.136, z −0.52.
- **THE SPLIT: not split.** A = +0.640 ± 1.178 (z +0.52); B = +0.828 ± 1.262 (z +0.68).
  - The wording rule applies only if the primary passes. It did not.
  - So the write-up claims neither "a Tamagawa number above 1" nor "a generator off the simplest component".
- **Recorded, no decision:**
  - R(G0) +0.031 ± 0.441. R(G1) +1.263 ± 0.080 (z +15.83). R(T1) −0.204 ± 0.466. R(T2) +1.258 ± 0.081.
  - T2 and G0 +0.623 ± 1.174. The ratio-1 group alone +0.393 ± 0.696. T1 above ratio 1 +0.293 ± 0.751.
  - The step inside T1 +1.499 ± 2.082, and inside T2 +1.240 ± 1.471.
  - Beside the primary, by Tamagawa numbers: R(T2) − R(T1) = +1.462 ± 0.476, z +3.09. Under the primary's rule this
    would pass, narrowly: (D − 0.5)/sd = 2.02. It was registered to decide nothing on its own. T1 lies inside G0,
    and G1 inside T2, so the two comparisons share most of their curves.
  - The pieces of the shape on G1 (all 540,167 curves; the stripped matrix is positive on every one):
    - with s(log N) and s(log Reg): log y0 +3.118 ± 0.207, δ +0.743 ± 0.097;
    - with s(log Tamagawa) added: log y0 +1.713 ± 0.202, δ +1.243 ± 0.098.
- **Realized sds, with the predicted ones in brackets:**
  - G0 0.441 (0.443), G1 0.080 (0.081), T1 0.466 (0.480), T2 0.081 (0.081), T2 and G0 1.174 (1.187);
  - the thirds 0.142, 0.140, 0.146 (0.141, 0.140, 0.146); |Δ|/N = 4 1.136 (1.165);
  - D 0.449 (0.451), Dr 0.199 (0.203), A 1.178 (1.190), B 1.262 (1.280).
  - All are within 3% of the prediction.

**Against my expectations above.**
- Primary: I gave PASSES about 65%. It came out NOT DECIDED with a gap shown, the case I called most of the rest.
- Dose-response: FALLS, as I expected (80%).
- The step: DROPPED. I had given REPEATS 35%.
- The split: not split, as I expected (65%).
- Both pieces stayed positive, as I expected.

**What it means, and its limits.**
- **"Not decided" is the outcome.** It is not a pass and not a failure: W cannot show whether the gap reaches half
  of C's effect.
- **The opened gap of 3.49 came mostly from G0,** at −2.28 on opened data. On W, G0 gives +0.03 ± 0.44, and the gap
  is about the size of G1's own effect. That is the power table's third row (G0 without any effect, G1 at its opened
  +1.21), where passing had probability 0.34 and a shown gap about 0.75.
- **The shape effect itself is present on W (recorded, not tested).** On G1, 95% of W, it is 1.26 ± 0.08 times C's
  effect along C's curve, z 15.8.
- **The pieces: the sets still disagree.**
  - With Tamagawa held, W puts part of the effect in the stripped shape (+1.71 ± 0.20) and part in the corrections
    (+1.24 ± 0.10). Both are well away from zero.
  - W's stripped slope lies 2.4 sd above C's (+0.64 ± 0.40), 1.6 sd below S's (+2.96 ± 0.76) and 3.7 sd below F's
    (+4.40 ± 0.70).
  - W's correction slope lies 3.2 sd below C's (+1.76 ± 0.13), 1.2 sd below S's (+1.55 ± 0.23) and 2.4 sd above
    F's (+0.66 ± 0.22).
  - W is close to the opened pooled values (+1.75 and +1.49), but it does not match any one set.
  - Without Tamagawa, W's correction slope equals the opened one (+0.74), and its stripped slope is smaller
    (+3.12 ± 0.21 against +4.66 ± 0.31, 4.1 sd apart).
  - So which piece carries the effect, once Tamagawa is held, stays open.
- **W is a selected set.** The Stein–Watkins tables list the curves found by a search over Weierstrass equations
  with small coefficients, not every curve of each conductor as Cremona's tables do. Effect sizes on W may differ
  from Cremona's for that reason alone.
