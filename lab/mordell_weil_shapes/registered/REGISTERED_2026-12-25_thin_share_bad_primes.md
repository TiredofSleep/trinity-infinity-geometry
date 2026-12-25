# Round 12: the share of thin lattices from the bad-prime structure (registered before any curve of set X is read)

Registered on 2026-12-25, before any curve of set X was read: none of the tables a.020–a.049 has been unpacked from
the archive. The save time and the sha256 values are on the last line, which was added after saving.

**Whose.**
- **The direction** is the first of four extensions from a claude.ai chat, which Brayden pasted on 2026-12-24 with
  that chat's order: "Take the first one."
- **The model and the tests** are Claude Code's, made from it on opened data.
- **Test E** is Brayden's sentence of rounds 1 and 2 (20 November), "thin lattices get rarer as the conductor
  grows", registered again here on fresh data by Claude Code.
- **Brayden's yes to start:** "yes and yes, but wait until 3:40 when the limit resets" (2026-12-25), answering
  "Should I start on the next registered test, using the unopened Stein–Watkins tables?"
- **The guesses** near the end are Claude Code's.

## The words (verbatim, from the pasted extension)

> No accepted law for the shapes. Watkins's paper is described as ending by giving data for the lattice distribution
> of rank-2 curves, and I found no conjecture since that says what the distribution should be. You have three
> populations with different thin shares (about 9%, 21% and 20%), and the share isn't drifting toward the
> uniform-shape value.
>
> The extension: a model that predicts the thin share from the bad-prime structure. Code's split of each height into
> pieces already gives the ingredients, and it can be registered and tested on the new set.

Three of its premises were corrected on 2026-12-24, before this round:
- Set W is not a census. The Stein–Watkins tables come from a search. What is proved is that each lattice is complete
  and each rank is 2.
- W's conductors run from 500,000 to 2,000,000, not from 0.
- The 21% and 20% are both Cremona's, over different ranges. So there are two kinds of population, Cremona's complete
  tables and the Stein–Watkins search, not three. W's shapes are opened, so a fair test needs tables nobody has
  opened: the Stein–Watkins tables from 2,000,000 up.

## What the opened data showed (exploratory; decides nothing)

All of it is in [`../thin_opened.log`](../thin_opened.log), from [`../thin_opened.py`](../thin_opened.py).
- **Set W** (571,279 curves): 14.46% thin (elongation y ≥ 2). The uniform law gives 47.7%.
- **It rises with the Tamagawa product.** Among curves with trivial torsion the thin share is:

  | Tamagawa product | 1 | 2 | 3–4 | 5–8 | 9–16 | 17–64 | 65 and up |
  |---|---|---|---|---|---|---|---|
  | curves | 25,500 | 68,493 | 97,801 | 97,099 | 83,681 | 93,931 | 17,337 |
  | thin | 5.76% | 12.31% | 12.55% | 15.75% | 18.37% | 21.86% | 25.18% |

- **What matters is whether a generator sits off the identity components (G1), not the Tamagawa number itself.**
  - With trivial torsion and Tamagawa product 2, the 2,233 curves whose generators all sit on the identity
    components (G0) are 3.8% thin, against 12.6% for the other 66,260.
  - Over all of W: G0 5.4% (31,112 curves), G1 15.0% (540,167).
- **Torsion makes lattices rounder:** 16.1% thin with trivial torsion, 5.7% with ℤ/2, 3.1% with ℤ/3, 0.7% with ℤ/4.
  Cremona's curves show the same order (22.2%, 9.8%, 5.8% and 1.8%; this folder's README).
- **It falls with the conductor:** from 15.3% at 500,000–750,000 to 13.9% at 1,750,000–2,000,000.
- **A mechanism that died on opened data: equal-weight enlargements.**
  - The idea: the lattice of points on the identity components, L0, has the shape law of the G0 lattices, and the
    full lattice L is one of L0's p + 1 enlargements of index p, each equally likely.
  - It predicts 29%, 50%, 55% and 54% thin for p = 2, 3, 5, 7. The curves whose Tamagawa product is p at a single
    prime (trivial torsion, G1) show 12.6%, 16.7%, 16.3% and 12.6%.
  - So the true lattice is far rounder than a random enlargement.
- **The bad-prime mix accounts for little of the gap between W and Cremona.**
  - Applying W's thin share in each stratum (torsion, Tamagawa class, G0) to Cremona's own mix (sets S, F and C,
    conductors 10,000–500,000, 277,087 curves) predicts 15.5%. Cremona's curves are 19.9% thin.
  - So the mix accounts for about 1 of the 5.4 points between them. The rest is inside the strata. With trivial
    torsion, Cremona's curves are thinner in every Tamagawa class: by 0.6 to 1.5 points up to a product of 4, and by
    4 to 9 points above it (34.1% against 25.2% at 65 and up).
  - W is a search and Cremona's tables are complete, and their conductors differ too. This round does not try to
    separate selection from conductor.
- **At a fixed Tamagawa product, more primes with c_p > 1 make lattices rounder** (coefficient −0.67 ± 0.02 when
  added to the model below). Recorded only; it is not in the model.
- **A model fitted on W's tables a.005–a.012 predicts its tables a.013–a.019** (the model below, refitted on the
  lower tables; [`../thin_selftest.log`](../thin_selftest.log), part 1):
  - overall 13.93% predicted, 14.04% observed;
  - in each Tamagawa class with trivial torsion, within 1.2 points.

## Set X

- **Source.** The Stein–Watkins tables a.020–a.049 of the 2011-07-13 database on disk (SageMath's
  `database_stein_watkins-20110713.tar.gz`, checked against SageMath's SHA-256 on 23 December). They cover
  conductors 2,000,000 ≤ N < 5,000,000.
- **Selection, as for W:** every isogeny class of analytic rank 2, the first curve listed. Prime conductors are left
  out, because set P opened them up to 2·10⁷.
- **The pipeline of set W, unchanged:**
  - `d1w_stage1.py`, with MIN_N 2000000;
  - [`../thin_x_inputs.py`](../thin_x_inputs.py), which is W's `d1w_inputs.py` with X's tables and range;
  - `d1w_stage2.py`, which uses `d1_saturation.py`, `d1_local_heights.py` and `d1_local_pieces.py`.
  - All but `thin_x_inputs.py` are in `lab/frontiers/scripts/`.
  - Each basis is proved to generate the group modulo torsion. Curves without a proof are counted and dropped.
  - Nothing computes an a_p.
- **Kept, as for W:** stage 2 complete, rank proved to be 2, and the analytic Sha within 10⁻³ of a square.
  - **BSD gate:** if more than 2% of the remaining curves fail the square test, nothing runs.
- **X is a selected set.** The tables come from a search, and their completeness falls as the conductor grows. So a
  fall of the thin share with conductor inside these tables mixes the conductor with a growing selection.
- **Expected size:** roughly 0.7 to 1.0 million curves. W's tables held 35,000 to 41,000 each.

## Definitions

- **Shape.** Reduce the height Gram matrix [[a, b], [b, c]] of the proved basis (Lagrange: |b| ≤ a/2, a ≤ c). The
  elongation is y = √(ac − b²)/a, as in the rest of this folder. **Thin** means y ≥ 2.
- **Bad-prime structure:**
  - the torsion order, in classes 1, 2 and 3 or more;
  - the Tamagawa product ∏c_p (PARI `ellglobalred`);
  - **G0:** both generators sit on the identity component at every bad prime, after each is moved by the torsion
    point that brings it closest to the identity components. Equivalently, the correction matrix K of stage 2 is zero.
    **G1** is the rest.

## The model M (frozen; fitted on all of set W)

A logistic model for thin, with eight coefficients ([`../thin_model_W.json`](../thin_model_W.json)):

| term | coefficient |
|---|---|
| torsion 1 | −2.1067 ± 0.0095 |
| torsion 2 | −3.2832 ± 0.0463 |
| torsion 3 or more | −1.6617 ± 0.3603 |
| torsion 1 × log Tamagawa product | +0.2301 ± 0.0037 |
| torsion 2 × log Tamagawa product | +0.1660 ± 0.0140 |
| torsion 3 or more × log Tamagawa product | −0.6716 ± 0.1225 |
| G0 | −0.6874 ± 0.0267 |
| log(N/10⁶) | −0.1084 ± 0.0098 |

## Tests and what decides them

All are computed by [`../thin_bad_primes.py`](../thin_bad_primes.py) `run`, once.
- **Primary: the model predicts set X. It holds if A and B both hold; otherwise it FAILS, naming the part.**
  - **A.** The thin share of X is within 0.010 of the mean of M's predictions over X's curves.
  - **B.** In every Tamagawa class with trivial torsion that has at least 2,000 curves in X, the observed thin share
    is within 0.020 of M's mean prediction there.
  - A alone cannot see structure: in the self-test, shuffling the thin labels keeps A and breaks B. That is why the
    primary needs both.
- **C: the slope repeats.** Refit M's form on X alone. Its coefficient of torsion 1 × log Tamagawa product:
  - HOLDS if z ≥ 3 and the coefficient lies between 0.1150 and 0.3451 (half and one and a half times W's 0.2301);
  - DIRECTION ONLY if z ≥ 3 and it lies outside that band;
  - FAILS if z < 3.
- **D: the identity components.** In the same refit, the G0 coefficient: HOLDS if z ≤ −3; otherwise FAILS.
- **E: Brayden's sentence of rounds 1 and 2, "thin lattices get rarer as the conductor grows".** Each part HOLDS at
  z ≤ −2, is REVERSED at z ≥ 2, and is NOT DECIDED in between.
  - **E1, as said:** the thin share of X against W's.
  - **E2, at fixed structure:** a joint fit on W and X of M's form without log N, plus an indicator for X. The
    indicator's z.
  - **E3, inside X:** the log(N/10⁶) coefficient of the refit on X.
- **Recorded, with no decision:**
  - X's thin share in each stratum of torsion and Tamagawa class;
  - G0 against G1;
  - the equal-weight enlargement model on X, for p = 2, 3, 5 and 7;
  - each table's thin share;
  - every coefficient of the refit on X.
- **No novelty is claimed.** Earlier literature passes (24 November and 23 December) found nothing on the distribution
  of these shapes beyond Watkins. Before anything here is called new, the literature is checked again.

## Power, stated before the run ([`../thin_power.log`](../thin_power.log))

Computed as if X were W's own curves moved up to X's conductors: log N shifted by ln(3.2/1.2), at 850,000 curves.
- **M would predict** 13.2% thin, against W's 14.5%.
- **A:** sampling sd 0.0004 and model sd 0.0012, against a bar of 0.010.
- **B:** sampling sd 0.0009–0.0027 per class, against a bar of 0.020.
- **So the bars of A and B test the model's fit, not the noise.** Inside W the fit missed by up to 0.012 in one class.
- **C:** sd about 0.0030, so z about 76 at W's slope. The band is ±0.115.
- **D:** sd about 0.022, so z about −31 at W's value.
- **E1:** X − W would be −0.012 if the decline went on at W's rate, at z about −21.
- **E3:** sd about 0.012 (X spans less log N than W), so z about −9 at W's slope.

## Self-test ([`../thin_selftest.log`](../thin_selftest.log))

On opened data: M refitted on W's tables a.005–a.012, with a.013–a.019 standing in for X.
- **As is:** every test holds. A misses by +0.0012; B's largest miss is 0.0118.
- **Thin labels shuffled inside a.013–a.019** (seed 20261261): A still holds, while B, C and D fail.
- **2.5% of the round lattices made thin at random** (seed 20261262): A and B fail, and E1 and E2 come out
  REVERSED.

## What I expect (Claude Code's guesses; not Brayden's, not the pasted chat's)

- **Primary: HOLDS, about 45%.** A alone about 65%, B alone about 55%.
  - X lies beyond W's conductors, and the search's selection grows with conductor. A stratum could drift where W
    gives no sign of it.
  - The log-linear Tamagawa term already missed by 1.2 points inside W.
- **C: HOLDS, about 85%.** The rise is large in both of Cremona's and W's curves. The band is wide.
- **D: HOLDS, about 95%.**
- **E1: HOLDS, about 85%. E2: about 80%. E3: about 65%.** The decline held inside Cremona's range and inside W.
  Inside X the conductor range is shorter.

## Seeds, scripts, order

- **Seeds:** 20261261 and 20261262, for the self-test only. The run uses no random numbers.
- **Scripts:** in this folder, `thin_bad_primes.py`, `thin_x_inputs.py` and `thin_opened.py`. The pipeline is in
  `lab/frontiers/scripts/`: `d1w_stage1.py`, `d1w_stage2.py`, `d1_saturation.py`, `d1_local_heights.py` and
  `d1_local_pieces.py`. Their sha256 values are on the last line.
- **Order:**
  1. Save this file, and record its time and the sha256 values.
  2. Commit and push this registration, with Brayden's yes, before any table of X is unpacked.
  3. Unpack a.020–a.049 from the archive into a new folder. Run `d1w_stage1.py` on each table with MIN_N 2000000,
     then `thin_x_inputs.py`, then `d1w_stage2.py` on each table. At most 6 processes at a time, at below-normal
     priority.
  4. Run `python -I thin_bad_primes.py run W_DIR X_DIR thin_model_W.json` once.
  5. Append the outcome below the last line, leaving everything above it unchanged.

Saved 2026-12-25 04:16:31 CST. sha256 of this file as saved (everything above this line, trailing newlines removed, LF line ends as stored in git): e14c3d6ecf871d6d7fcf80e87a3df4c2b1e3d74093b3ed51a26034d2257213e5. sha256 at registration (LF line ends): thin_bad_primes.py: 2dd1c2eab9a00478b42681879e2d295a4b9e6dc4f580d1e1ca61521df1024aaf; thin_x_inputs.py: 7e4835645a1344488acf95358ac4d20e6b2c0226582fd56a10d7765e5b33a6cd; thin_opened.py: d54e24ba7a57dd5df1612bb8cd5411d4c97c44d3f84aa95a05cd7c7ec3e04158; thin_model_W.json: 959aa01776aef4079fed0af892373e8d8fb8053c1737387019a8ee3f05a1d4e4; thin_selftest.log: c0a799cf7f35250b28b969b86155d09de52e275d1772fdc3feb3c3723b3f874f; thin_opened.log: dbb8b14d0408a1f6f0719315be29ee2337d325665b36a389cc46e015dbff2b5a; thin_power.log: 03ea7bc5cc255f24cc8a93c409424fbf83c816fbccb8bf9873c2d7deab15f4d1; lab/frontiers/scripts/d1w_stage1.py: 2ab206d3b42769d42a8580187f70673ed6466bfbe9f5e9449d51840c1efe2e42; lab/frontiers/scripts/d1w_stage2.py: 3aeed71c9b4afd8d4d0edfdd860b0885b37e5d0d2f0e367286d7ad4967b8452d; lab/frontiers/scripts/d1_saturation.py: 6d97302eed5716a99c723fd2111bb13435fabcd7609c6bc93636cbc40eefee4c; lab/frontiers/scripts/d1_local_heights.py: 4696ad24880a8d2f6a914049827ee828d90e1356d9ab267e9af74a857eade66a; lab/frontiers/scripts/d1_local_pieces.py: 003b47ebd227b153fdf8fcf16f83fdb00c6fee0f8fa614ce66cddc629a96d935.

---

## Outcome (added after the run, 2026-12-25)

**The run.** `python -I thin_bad_primes.py run W_DIR X_DIR thin_model_W.json`, run once, from 15:19:47 to 15:20:20
CST. Its whole output is [`../thin_x_run.log`](../thin_x_run.log).

**Before the run.**
- This registration was pushed at `719cb2f` (14:06:24 CST), before any table of X was unpacked.
- The archive's SHA-256 was checked again (it begins `00fd8610`), and a.020–a.049 were unpacked into a new folder at
  14:07:35.
- Stage 1 found 985,166 rank-2 classes with 2,000,000 ≤ N < 5,000,000. It left out 3,185 prime conductors, so
  981,981 curves went to stage 2. Stage 2 ran from 14:08:55 to 15:19:18 on five workers at below-normal priority.
  No worker crashed.
- Just before the run:
  - everything above the seal line still hashed to `e14c3d6e…`;
  - every file named in the seal still matched its hash;
  - stage 2 had written one line for each of the 981,981 inputs.
- The run printed the model file's hash as `959aa017…`, the sealed value.
- Stage 2's output for X (the 30 tables in order, LF line ends) hashes to `3488be38…`.

**What it found.**
- **Set X:** 981,981 curves.
  - 185 were incomplete at stage 2: 141 with fewer than two independent points, and 44 with saturation not proved.
  - None had its rank not proved 2, and none had an analytic Sha that is not a square, so the BSD gate passed.
  - 981,796 were kept, at the top of the expected 0.7 to 1.0 million.
- **PRIMARY: HOLDS.** Both of its parts hold.
  - **A:** X is 13.36% thin, and M predicted 13.15%. The difference, +0.0021, is inside the bar of 0.010 (sampling
    sd 0.0003, model sd 0.0013).
  - **B:** every Tamagawa class with trivial torsion is within 0.020 (differences in points):

    | Tamagawa product | 1 | 2 | 3–4 | 5–8 | 9–16 | 17–64 | 65 and up |
    |---|---|---|---|---|---|---|---|
    | curves | 46,345 | 122,205 | 175,722 | 175,368 | 148,573 | 152,683 | 26,239 |
    | thin, observed | 5.75% | 11.81% | 12.27% | 14.47% | 16.37% | 18.95% | 23.32% |
    | thin, M's prediction | 5.09% | 10.88% | 12.68% | 14.36% | 16.13% | 18.93% | 23.95% |
    | difference | +0.66 | +0.92 | −0.40 | +0.11 | +0.24 | +0.02 | −0.63 |

- **C: HOLDS.** On X alone, the coefficient of torsion 1 × log Tamagawa product is +0.188 ± 0.003 (z 63.5). That
  lies inside the band 0.1150–0.3451, though it is 18% below W's 0.230.
- **D: HOLDS.** The G0 coefficient is −0.687 ± 0.020 (z −34.9). W's was also −0.687.
- **E1: HOLDS.** X is 13.36% thin against W's 14.46%, z −19.1.
- **E2: HOLDS.** At fixed structure, X's indicator is −0.098 ± 0.005, z −20.2.
- **E3: HOLDS.** Inside X, the log(N/10⁶) coefficient is −0.089 ± 0.012, z −7.8. W's was −0.108.
- **Recorded, no decision:**
  - G0: 57,279 curves, 5.46% thin. G1: 924,517 curves, 13.85% thin. On W they were 5.4% and 15.0%.
  - With torsion ℤ/2 the share stays between 5.2% and 7.5% in every Tamagawa class (7.2, 5.6, 5.4, 5.2, 5.9 and 7.5%
    from product 2 up). On X the slope for torsion 2 is +0.052 ± 0.011, against W's +0.166 ± 0.014.
  - With torsion 3 or more, the three classes with at least 200 curves are 5.2%, 2.6% and 2.4% thin.
  - The equal-weight enlargement model gives 29%, 50%, 55% and 54% again, for p = 2, 3, 5 and 7. X's curves with
    trivial torsion are 5.8% to 23.3% thin, whatever their Tamagawa class. So the model stays dead.
  - Each table's thin share falls from 13.99% (a.020) to 13.20% (a.049). The lowest is 12.77% (a.048).
  - The refit on X: t1 −2.026, t2 −2.825, t3+ −1.246, t1 × log Tam +0.188, t2 × log Tam +0.052,
    t3+ × log Tam −0.547, G0 −0.687, log(N/10⁶) −0.089. Their standard errors are in the log.
- **Realized sds, with the predicted ones in brackets:**
  - A: sampling 0.0003 (0.0004), model 0.0013 (0.0012);
  - C 0.0030 (0.0030), D 0.020 (0.022), E3 0.012 (0.012);
  - E1's difference was −0.011 at z −19 (predicted −0.012 at z about −21).

**Against my expectations above.** I gave the primary about 45% (A 65%, B 55%), C 85%, D 95%, E1 85%, E2 80% and
E3 65%. All of them held.

**Brayden's words.** The registration quotes Brayden's sentence as "thin lattices get rarer as the conductor grows".
That is this folder's short form, from its README's row for round 1, and not Brayden's own words. Those were, on
20 November, "Larger numbers make a long thin triangle less and less likely" (round 1, 19:51) and "It keeps getting
more rare" (round 2, 20:21). Test E is this round's form of them.

**What it means, and its limits.**
- **The model carries over from W to X.** It was fitted at conductors 0.5 to 2 million, and it predicts the thin
  share at 2 to 5 million, both overall and in each Tamagawa class with trivial torsion.
  - Lattices with every generator on the identity components are rounder, by the same amount on both sets.
- **It fits worst at small Tamagawa products:** +0.66 and +0.92 points at products 1 and 2, inside the bar of 2.
  - Its Tamagawa slope is also gentler on X.
  - The log-linear term describes the rise. It does not explain it.
- **Brayden's sentence holds in all three registered forms on X:** overall, at fixed structure, and inside X.
  - But X is a selected set. The tables come from a search, and their completeness falls as the conductor grows.
    So the decline mixes the conductor with a growing selection, as registered.
  - On prime conductors out to 10¹⁰ (round 10), the same sentence was not decided: the share fell from stratum A to
    B and then stayed flat at 8–10%. Both results stand.
- **What this round does not explain:** why Cremona's complete tables are thinner than the Stein–Watkins search
  (19.9% against W's 14.5%).
  - On opened data, the bad-prime mix accounts for about 1 of those 5.4 points.
  - This round does not separate selection from conductor.
- **No novelty is claimed.** As registered, the literature is checked again before anything here is called new.
