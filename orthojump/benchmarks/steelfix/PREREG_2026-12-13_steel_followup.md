# Preregistration (13 December 2026): why ProofPanel lost on steel plates, two candidate fixes on fresh tabular data

**Status (14 December 2026): DONE (see the Outcome). Both candidates KILLED: A on the fresh data (Δ = -0.0059) and on
Levine (-0.020), B on the fresh data (Δ = -0.0035). Frozen stays the default, and the package does not change. R19 and
R20 (mine) did not happen; R21 (mine) HELD.**
Earlier: the search and pick (b02c74c); the author's yes to the downloads (105c18f); the scripts, smoke test and
Amendment 1 (8d0a446).

**Registered (13 December 2026, ab10afe).** Finalized from the claude.ai session's draft
(`PREREG_DRAFT_steel_followup.md`, imported 20f634f) after the author's reply of 13 December: "Yes, finalize and commit
the steel follow-up registration, then run it. Pick the fresh datasets by the rule before reading anything." It was
committed before:
- any code for this test;
- any search for its fresh datasets, even of metadata, and any file of them;
- any local copy of the steel or Tennessee Eastman data (H51 and H53 ran in the claude.ai session's sandbox).

Any later change is an amendment: dated, explained here, and made before any accuracy is read. Stay-private hold
applies.

## Why this test

- **H53** (`../PREDICTIONS_headtohead.md`, Addendum 44): on UCI steel plates, frozen ProofPanel trailed mRMR by 0.103
  on average (RF; 3, 4, 6 and 8 measurements), although its single-feature splits were sharp (S = 0.71).
- **H51** (Addendum 42): on Tennessee Eastman it led the best filter by 0.232, with blunter splits (S = 0.64).
- **Two explanations were drafted after H53:**
  1. Other_Faults is a heterogeneous catch-all (35% of plates), so no single cut separates it.
  2. Two small, distinct classes (Dirtiness 55, Stains 72) may draw early picks through the weighting found on plaque
     (`../second_cuts/PREREG_2026-12-12_second_cut_cap.md`). Every ordered class pair carries weight 1, so a class cut
     away from all the others offers a large second-cut gain.
- **Steel suggested them, so steel cannot test them.** Fresh data decides. Steel, plaque and skin are development data.

## The candidates (benchmark arms only; the package does not change)

**Frozen (the reference).** `ProofPanel(X, y)` with δ = 0.7, panel = `greedy(n)` (the same as `select(n,
exact_up_to=0)`), as in H51 and H53.
- Items are pairs (sample i of class A, another class B).
- Each ordered pair (A, B) carries total weight 1, split equally over A's samples.

**Candidate A: split catch-all classes.**
1. Standardize each measurement on the selection data (mean 0, sd 1; a constant measurement stays 0).
2. For each class with at least 30 selection samples, run k-means with k = 2, 3 and 4 on its standardized samples
   (scikit-learn KMeans, n_init = 10, random_state = the split's seed).
   - Score each clustering by its silhouette (Euclidean), on at most 2,000 of the class's samples drawn with the same
     seed.
3. Take the k with the highest silhouette, if it is at least 0.25 and every part holds at least 15 samples.
   - Otherwise try the next-best k with a silhouette of at least 0.25.
   - If none qualifies, the class stays whole.
4. Build ProofPanel on the parts' labels, with every item between two parts of the same class at weight 0. Telling a
   class's own parts apart is not the task. Everything else is as frozen.
5. Train and score the classifier on the original classes.

Choices made here, where the draft was silent:
- which k (the highest silhouette);
- the 30- and 15-sample minimums, so that a few outliers do not become a class;
- weight 0 for pairs of parts of one class;
- the 2,000-sample limit on the silhouette, for speed.

**Candidate B: equal weight per unordered class pair.**
- Every item of the unordered pair {A, B} gets weight 1/(n_A + n_B): A's samples against B, and B's samples against A.
  So each unordered pair carries total weight 1. Everything else is as frozen.
- **What B changes, worked out before any run.** Frozen already gives every unordered pair the same total weight (2:
  1 per direction). B only changes how a pair's weight splits between its two directions: A's side gets n_A / (n_A +
  n_B) of it instead of half.
  - **With every class the same size, B is frozen.** The weights then differ by a constant factor, and nothing in the
    greedy depends on scale (its phase switch is a share of the total weight). On the TEP rerun every class fills the
    cap of 300, so B's panels there are frozen's.
  - **A clean cut earns the same under B.** A measurement that cuts a small class away from all the others cuts both
    directions of each of its pairs, so its credit does not change.
  - **In an unbalanced pair, B moves weight** from the small class's own samples to the large class's samples.
  - **So B may not do what the draft intends** ("so small, easily separated classes stop drawing early picks"). The test
    shows whether it helps anyway.

**Diagnostics** (the draft's). They are computed on each split's selection data before any accuracy is read, and
reported only.
- **A's trigger:** the classes A splits, and into how many parts.
- **B's trigger:** the class-size ratio (largest class over smallest, in the selection data), and the share of the
  objective's weight that B moves. That share is half the summed absolute difference between frozen's and B's item
  weights, each normalized to sum 1; it is 0 when the classes are balanced.

## Data

**Development data** (reported, not decisive; also used to build and check the code):
- **Steel plates** (UCI Steel Plates Faults, as in H53), with H53's protocol: 5 seeded stratified 50/50 splits, 3, 4, 6
  and 8 measurements, RF.
- **Carotid plaque Xenium and human skin MERFISH,** each with its own test's folds, selection subsample, budgets and
  deciding classifier (`../spatial_human/PREREG_2026-12-11_human_spatial.md`,
  `../firstcuts/PREREG_2026-12-12_first_cuts_first.md`). Arms: frozen, A and B only.

**Non-regression data** (decisive, by the kill below). Arms: frozen, A and B.
- **Levine_32dim,** with the first cytometry test's protocol (`../cytometry/`: two folds by donor, 4, 6, 8 and 12
  markers, LR decides).
- **Tennessee Eastman,** with H51's protocol (19 classes, 3 seeds, 4, 6, 8 and 12 sensors, RF decides).

**Fresh data: two datasets, picked by this rule.** It is fixed now. It makes exact the draft's "tabular, >= 6 classes,
>= 20 features, open licence, held-out split by group or time where available". A dataset qualifies only if all seven
hold:
1. **Public tabular classification data.** Each row is a sample and each column a numeric measurement. It can be
   downloaded without a login or a form.
2. **At least 6 classes with at least 30 samples each.** Smaller classes, and their samples, are dropped before
   counting. If the source documents several label columns, the one with the most classes that passes this item is
   used.
3. **Between 20 and 500 measurement columns.** Ids, row numbers, timestamps, group ids and columns derived from the
   label do not count.
4. **Measurements, not pixels or raw signals.** Each column is a distinct measurement, as a panel's are. Image pixels,
   raw waveform samples and text tokens fail.
5. **An open licence,** as in the cytometry tests.
   - Reuse, redistribution and commercial use must be allowed (for example CC0, CC BY, MIT or BSD).
   - The licence must be stated by the data's authors or by the repository that hosts the data.
   - Non-commercial, no-derivatives or no stated licence fails.
   - We report results on the data and do not redistribute it.
6. **Fresh.**
   - Not used in this repository before. That excludes the KEEL letter, penbased, satimage (Statlog Landsat), segment,
     texture and vowel tables, scikit-learn digits, UCI HAR, gas sensor drift, Indian Pines, Salinas, Pavia
     University, steel plates and Tennessee Eastman.
   - No row of it was read here before the pick.
   - The repository is searched for the dataset's name before the pick, and the result is recorded.
7. **At most 200,000 rows,** for compute.

**Search order** (metadata only: dataset pages and their metadata, never data files):
1. The UCI Machine Learning Repository, filtered on its own site to classification on tabular (multivariate) data
   with at least 20 features.
2. OpenML, only if UCI gives fewer than two datasets that qualify.

**The pick.**
- Candidates are listed with their facts: the licence and where it is stated, the classes and their sizes as documented,
  measurements, rows, groups or time order, and the download size.
- Among those that pass, the two picked go by, in order:
  1. a column of groups (subjects, animals, recordings, machines or batches) or a time order, usable for held-out
     splits;
  2. the most classes;
  3. the smallest download.
- The pick and its facts are committed before the author is asked to approve the downloads.
- **If fewer than two pass, the test stops and the author decides; the rule is not relaxed after looking.**

**Read check** (after the download, before any selection).
- Measurement columns missing in more than 10% of rows are dropped, then rows with any missing value.
- If fewer than 20 measurements, or fewer than 6 classes with 30 samples, remain, the dataset fails. The next one in
  the pick order replaces it, and that is recorded.

## Protocol (H51's and H53's, except where stated)

- **Splits.**
  - With groups: 3 folds by group (groups sorted by id, then dealt in turn to folds 0, 1 and 2). Each fold selects and
    trains on the other two folds and tests on its own.
  - With a time order and no groups: 3 folds of contiguous time, used the same way.
  - Otherwise: 5 seeded stratified 50/50 splits, as on steel.
- **Selection and training data.** At most 300 samples per class from the training side, drawn with a seed as in H51
  and H53, the same for every method. **Test data:** every sample of the test side.
- **Budgets.** 4, 6 and 8 measurements, keeping those at most a third of the measurement count. With 20 to 23
  measurements, that is 4 and 6.
- **Methods.**
  - Decisive: candidate A and candidate B, each against frozen.
  - Rivals, reported: mRMR (H53's: mutual information minus the mean absolute correlation with those already chosen)
    and SFS-LDA (forward search with LDA, 3-fold CV).
  - Recorded: ANOVA F, mutual information, random (the mean of 10 draws) and the package's size switch
    (`select(n, small="mrmr")`, 0.3.5).
- **Classifiers.** A random forest (200 trees) decides; an SVM (RBF, C = 100, standardized) is recorded. The score is
  balanced accuracy.

## Verdicts

**KILL, per candidate.**
- **Fresh data.** Δ = candidate minus frozen, RF balanced accuracy, averaged over budgets and splits within each
  dataset, then over the two datasets. **Killed if Δ < +0.01.**
- **Non-regression.** **Killed if** candidate minus frozen, averaged over budgets, folds and seeds, is below -0.01 on
  Levine (LR) or on TEP (RF).
- **If a candidate survives,** the author decides whether it becomes an option, and frozen stays the default until
  then. If both survive, both are reported and the author chooses.

**Recorded (decides nothing):**
- every number per dataset and per split;
- SVM;
- the rivals and the recorded arms;
- on steel (development), whether either candidate closes the gap to mRMR;
- the diagnostics;
- plaque and skin.

**Rivals (Claude Code; recorded):**
- **R19. Candidate A survives.** My prior is 25%.
  - For: catch-all classes are common in real labels.
  - Against: where A splits no class, A is frozen (Δ = 0 there).
- **R20. Candidate B survives.** My prior is 10%. By the analysis above, B leaves the plaque mechanism in place.
- **R21. On steel, neither candidate closes half the gap to mRMR** (that is, neither gains 0.052 of the 0.103). My
  prior is 60%.

## What this will and will not show

- **Will:** whether either drafted fix improves frozen on fresh tabular data without hurting cytometry or TEP.
- **Will not:**
  - whether these are the reasons ProofPanel lost on steel (steel is development data here);
  - anything about other fixes;
  - whether the thresholds are best (0.25, k up to 4, 15 and 30 samples): they are fixed, not tuned.

## Amendment 1 (14 December 2026): implementation choices, before any data was read

Written with the scripts (`sf_lib.py`, `sf_tabular.py`, `sf_levine.py`, `sf_spatial.py`, `sf_summary.py`) and their
smoke test on synthetic data (`sf_smoke.py`, `sf_smoke.log`). The data were downloaded (105c18f), but no file had been
read.
- **"The split's seed"** (A's k-means and silhouette sample) is the seed that draws the split's selection data:
  - steel and RT-IoT2022: the split number, as H53's generator;
  - TEP: the seed, as H51's;
  - Mice Protein: the fold number;
  - Levine: cyto_lib.SEED;
  - plaque and skin: atlas_lib.SEED, which draws their selection subsamples.
- **Two guards for measurements that are constant on the selection data,** found by the smoke test. Where nothing is
  constant, each equals H53's function (checked in the smoke test, and on steel against H53's results).
  - mRMR: H53's function picks a constant measurement whenever one is present, because a NaN score wins `argmax`. Its
    correlations now count as 0, as in the package's and cyto_lib's mRMR.
  - SFS-LDA: H53's function stops with an error when LDA cannot be fit on a candidate in any fold (a constant
    measurement alone). That candidate now scores NaN and is skipped, as scikit-learn already scores a candidate that
    fails in only some folds.
- **The size switch** is called as the package ships it, `select(n, small="mrmr")`, so its exact step is on at 8
  measurements.
- **Mice Protein** is read from UCI's CSV copy. The original spreadsheet would need a package not installed here.
- **On Levine, plaque and skin only the deciding classifier (LR) is run.** Each run stops unless frozen reproduces the
  stored test exactly: the same panels, and the same LR scores to within 1e-9.
- **The steel rerun includes H53's arms,** to check whether H53's numbers reproduce on UCI's copy of the data. This
  decides nothing.
- **Running order.** The read checks of steel, Mice Protein and RT-IoT2022 run first (`--check=1`), then the runs in
  the order below, one process at a time. The chain stops at any failure.

## Order of work

1. This registration, committed.
2. The search by the rule (metadata only), recorded in `CANDIDATES_2026-12-13.md`.
3. The pick and its facts, committed.
4. The author's yes to the downloads (files, sources and sizes): the two fresh datasets, steel plates and the
   Tennessee Eastman data.
5. The scripts and a smoke test on synthetic data, committed.
6. The downloads and read checks; the development runs (steel, plaque, skin); the non-regression runs (Levine, TEP);
   the fresh runs; the summary.
7. The Outcome, here.

## Compute

One process at a time, at below-normal priority, with 2 BLAS threads (the random forests with 2 jobs). Everything but
plaque and skin should take under an hour; plaque and skin, a few hours.

## Outcome (14 December 2026)

**Both candidates KILLED. A: fresh Δ = -0.0059 (it needed +0.01), and -0.020 on Levine (the floor is -0.01). B: fresh
Δ = -0.0035. Frozen stays the default, and the package does not change. R19 and R20 (mine) did not happen; R21 (mine)
HELD.**

- **Runs.** One chain in Amendment 1's order, one process at a time, at below-normal priority: 14 December, 08:23 to
  08:52 (peak memory 3.7 GB, on skin).
  - Files: `sf_<name>.json` and `sf_<name>.log` for steel, plaque, skin, levine, tep, mice and rtiot.
  - Verdicts: `sf_summary.json`, `sf_summary.log`. Post hoc checks: `sf_posthoc.py`, `sf_posthoc.log`.
- **Read checks: all three pass.**
  - Steel: 1,941 plates, 27 measurements, 7 classes.
  - Mice Protein:
    - 5 measurements missing in more than 10% of rows were dropped (BAD_N, BCL2_N, H3AcK18_N, EGR1_N, H3MeK4_N), then
      108 rows with any missing value. That leaves 972 rows, 72 measurements, 8 classes and 65 mice (12 to 15 rows
      each).
    - The folds test 22, 22 and 21 mice. Fold 1's test mice include no t-CS-s mouse (mice are dealt by id, not by
      class), so its balanced accuracy is over 7 classes.
  - RT-IoT2022: NMAP_FIN_SCAN (28 rows) was dropped, leaving 123,089 rows, 79 measurements and 11 classes.
- **Reproduction.**
  - Steel: every H53 arm reproduces exactly on UCI's copy of the data. The largest difference over splits, budgets,
    RF and SVM is 0.0000.
  - Levine, plaque and skin: frozen reproduced the stored panels and LR scores, as Amendment 1 requires.
- **The guards were needed** (`sf_posthoc.py`). On RT-IoT2022 one measurement (bwd_URG_flag_count) is constant on the
  selection data in all five splits, and H53's own mRMR would have picked it. H53's SFS-LDA would have stopped at its
  first step, as in the smoke test. Both are rivals, so this decides nothing.

**The kill (RF; Levine LR)**

| | Mice Protein | RT-IoT2022 | Fresh Δ (needs >= +0.01) | Levine, LR (>= -0.01) | TEP, RF (>= -0.01) | Verdict |
|---|---|---|---|---|---|---|
| A - frozen | -0.0059 | -0.0058 | -0.0059 | **-0.0200** | +0.0025 | **KILLED** (fresh, Levine) |
| B - frozen | -0.0022 | -0.0049 | -0.0035 | -0.0030 | 0.0000 | **KILLED** (fresh) |

- **By budget** (RF; 4, 6 and 8 measurements):
  - A: Mice Protein -0.033, -0.017, +0.032; RT-IoT2022 -0.001, -0.016, -0.001.
  - B: Mice Protein 0.000, 0.000, -0.007; RT-IoT2022 +0.001, -0.016, 0.000.
  - RT-IoT2022's -0.016 at 6, for both, is one split: on split 0, frozen 0.951, A and B 0.872. On the other four
    splits both are within 0.002 of frozen at 6. Neither candidate gains anywhere near +0.01.
- **SVM** (recorded) differs in places: A -0.027 on Mice Protein and +0.008 on RT-IoT2022; B +0.007 and +0.028.
- **Levine.**
  - On fold 1, A split Basophils (234 and 27 cells) and Pre_B_cells (448 and 52). There it lost 0.07 at 8 markers
    (0.919 to 0.848) and at 12 (0.980 to 0.906).
  - On fold 0, A split nothing.
- **TEP.** B is frozen on every seed: every class fills the cap, as worked out before the run. A split 4 or 5 of the
  19 faults in two; by budget it moved -0.009 to +0.012.

**Rivals (mine)**
- **R19, A survives (prior 25%):** did not happen.
- **R20, B survives (prior 10%):** did not happen.
- **R21, on steel neither candidate closes half the gap to mRMR (prior 60%): HELD.** A gained +0.035 and B +0.000,
  against the 0.052 needed. This rerun's gap is 0.1028 (H53's: 0.103).

**Development data (recorded)**
- **Steel** (RF, mean over 3, 4, 6 and 8): A 0.673, B 0.639, frozen 0.638, mRMR 0.741. A gained at every budget
  (+0.023 to +0.044).
- **Plaque** (LR): A split no type, so A is frozen. B: -0.001.
- **Skin** (LR): A split one type once (Plasma, fold 0) and lost 0.001. B is frozen: every type fills the cap of 500.

**What the diagnostics show**
- **On steel, A did not split the catch-all.**
  - Other_Faults' best silhouette was 0.14 to 0.15 in every split, under the 0.25 threshold. By A's measure it is
    diffuse, not a few clusters.
  - A's gain came from splitting K_Scatch (best silhouette 0.51 to 0.89) and Z_Scratch (0.25 to 0.29).
  - So, in the form A tests it, the run neither supports nor rules out explanation 1, except to show that
    Other_Faults is not clustered.
  - Dirtiness (about 27 selection plates) was never tried.
- **On Mice Protein, A split classes by mouse** (post hoc; decides nothing).
  - It split 5 to 7 of the 8 classes in every fold.
  - 89% of a split class's rows sit in their own mouse's most common part; with the parts shuffled, 59%.
  - The folds test unseen mice, so these parts are not the task.
- **A also reweights.** Splitting a class into k parts gives every pair involving that class k times its weight,
  because each part carries a full block against every other class. So A changes the objective, not only the labels.
  This is a property of the design as registered; the run does not separate its effect from the relabelling.
- **B moved 5% to 23% of the objective's weight** where classes were unbalanced: steel 0.230, RT-IoT2022 0.116, Mice
  Protein 0.048 to 0.065, plaque 0.083 to 0.113, Levine 0.076 and 0.126. It moved none on TEP and skin.

**Rivals and recorded arms (RF, mean over budgets and splits)**

| Method | Mice Protein | RT-IoT2022 | Steel (development) |
|---|---|---|---|
| SFS-LDA | **0.555** | **0.947** | 0.674 |
| frozen | 0.513 | 0.930 | 0.638 |
| B | 0.510 | 0.925 | 0.639 |
| A | 0.507 | 0.924 | 0.673 |
| mutual information | 0.489 | 0.822 | 0.715 |
| size switch (0.3.5) | 0.469 | 0.900 | 0.722 |
| ANOVA F | 0.466 | 0.847 | 0.525 |
| mRMR | 0.445 | 0.872 | **0.741** |
| random (mean of 10) | 0.342 | 0.783 | 0.588 |

Recorded; this decides nothing:
- **Frozen and the rivals.**
  - On both fresh datasets frozen led mRMR (+0.068 and +0.058) and every other filter.
  - It trailed SFS-LDA (-0.042 and -0.017), the only rival that fits a classifier while it selects. SFS-LDA was also
    ahead of frozen on steel (+0.036).
  - SVM gives the same order at the top. Mice Protein: SFS-LDA 0.583, B 0.522, frozen 0.515. RT-IoT2022: SFS-LDA
    0.880, B 0.853, frozen 0.825.
- **The size switch** trailed frozen on both fresh datasets (-0.044 and -0.029), because mRMR was weak there at 4 and 6
  measurements. On steel it led frozen by 0.083. It was registered and tested on cytometry only.

**What this shows**
- Neither drafted fix improves frozen on fresh tabular data, and A costs 0.02 on Levine. Frozen stays the default;
  nothing in the package changes.
- Steel's gap to mRMR is still unexplained.
  - Explanation 1 was not tested in the form A could test it, because Other_Faults never formed clusters.
  - B, as worked out before the run, does not address explanation 2.
- The recorded arms set the scope for any claim beyond cytometry. On these tabular datasets, frozen beat the filters on
  the two fresh sets (not on steel) and trailed the one wrapper on all three.
