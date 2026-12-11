# Preregistration (10 December 2026): marker panels for mass cytometry, held-out donor

**Status: REGISTERED on 11 December 2026.** The author said "yes" that day to a question that named four things:
1. download Levine_32dim_SE.rda (44.2 MB) from Bioconductor's ExperimentHub;
2. install into the orthojump environment rdata and xarray (to read it), phenotype-cover and multiset-multicover, the
   Hopkins CellCover package with gurobipy (proprietary, with a size-limited trial license), and scmer with torch;
3. skip MiniMarS and RECOMBINE;
4. the hybrid rule's mapping given below.

This was written and committed before any file was fetched or any package installed. Samusik_all was not in that
question, so it is not downloaded, and every verdict is read on Levine_32dim alone. The facts behind the choices are in
[`CANDIDATES_2026-12-10.md`](CANDIDATES_2026-12-10.md). Any later change is an amendment: dated, explained here, and
made before any accuracy is read. A package that fails to install or to run is dropped, and this page says so.

## Why this test

- Queue item 14. On 10 December the claude.ai session chose it as the next test: flow and mass cytometry is the
  small-budget market (4-20 markers), and a cytometry panel tool is the first licensing target.
- The question: choose 4, 6, 8 and 12 of Levine_32dim's 32 markers on one donor. On the other donor, does the frozen
  CellCover panel sort the 14 gated populations better than the rivals?

## Data

- **Levine_32dim (required).** Human bone marrow, mass cytometry, donors H1 and H2; 32 surface markers; 14 manually
  gated populations. HDCytoData's SummarizedExperiment from Bioconductor ExperimentHub (EH2240), 1 file of 44,173,817
  bytes. `fetch_levine.py` downloads it, checks its size and MD5, converts it once, and stops unless it finds 265,627
  cells, 104,184 gated cells in 14 populations, 32 type markers, and donors H1 and H2.
- **Samusik_all: not in this test.** Mouse bone marrow, 10 mice, 39 markers, 24 populations; 192,164,364 bytes. It
  was proposed as the optional second (Samusik_01, the queue's optional second, is one mouse and cannot hold out an
  animal), but it was not in the author's yes.
- **Values.** The 32 type markers, arcsinh(x / 5); ungated cells dropped.

## Protocol

- **Folds.** Fold 0 selects and trains on H1 and tests on H2 (the queue's direction). Fold 1 is the reverse. Both
  decide.
- **Populations.** A population is kept if it has >= 15 training cells; test cells are limited to kept populations.
- **Selection subsample.** At most 500 cells per population from the training donor (seed 20261210), the same for
  every method, as in the atlas and spatial tests.
- **Classifiers.** They train on at most 2,000 cells per population from the training donor (seed 20261210) and are
  tested on every gated cell of the other donor in a kept population. LR decides; RF and kNN are recorded (the
  classifiers of the atlas tests). The score is balanced accuracy.
- **Budgets.** 4, 6, 8 and 12 markers.

## Methods

All choose from the same 32 markers and the same selection subsample.

- **frozen (the default arm):** CellCover, delta = 0.7, `select(n, exact_up_to=0)`. The LP certificate is computed at
  every budget; it is small here (at most 7,000 cells x 13 other populations, about 91,000 items).
- **hybrid (the second named arm):** knife-edge pair cover (PairCover, k = 1), then markers, as in the spatial test.
- **In this repository:** markers (one-vs-rest standardized mean difference, round-robin over populations in name
  order); random (mean of 5); mRMR (mutual-information relevance minus mean absolute correlation); SepSolve (its own
  c-tuning workflow on a HiGHS port of its LP, as in the H-series).
- **Published packages (the author's yes, 11 December):**
  - PhenotypeCover: `GreedyPC(ordered=True)` with its defaults, then `select(coverage, max_iters=n)` with coverage
    set to 10^6, so it runs for n steps.
  - CellCover (Johns Hopkins): its README pipeline, once per population, with covering depth 3 and alpha = 0.05 (the
    defaults of its R version). The binarization threshold is chosen from 0.5, 1, 1.5, 2, 2.5 and 3 (arcsinh units)
    by the inner workflow SepSolve gets: a 70/30 stratified split of the selection subsample, scored by macro-F1 of
    LR. The joint panel takes markers round-robin over populations in name order, each population's markers in
    order of their weight (most specific first).
  - SCMER: `UmapL1.tune(target_n_features=n)` with its defaults; labels unused.
- A package's panel with fewer or more than n markers is completed or cut by the markers order, and this is recorded.
- **Not run:** MiniMarS and RECOMBINE. Both are R packages, R is not installed here, and the author agreed to skip
  them.

## Predictions

**Verdict rule** (LR, frozen minus the other method, mean over the two folds):
- HELD: >= 0 at every budget (4, 6, 8 and 12).
- KILLED: the other method is ahead by >= 0.02 at every budget.
- MIXED: anything else, reported fold by fold.

**The comparisons** (each only if its arm ran):
- K1. frozen >= markers.
- K2. frozen >= SepSolve.
- K3. frozen >= mRMR.
- K4. frozen >= PhenotypeCover.
- K5. frozen >= CellCover (Johns Hopkins).
- K6. frozen >= SCMER.

**Certificate and kill:**
- C4 (certificate). Every frozen panel is proven >= 95% of optimal at every budget on both folds.
- Kill on cytometry. Some rival is ahead of both frozen and hybrid by >= 0.02 at every budget (fold mean). CellCover
  then makes no cytometry claim.

**Hybrid arm** (the claude.ai rule of 10 December, mapped to these budgets; the author confirmed the mapping on 11
December):
- hybrid replaces frozen as the default only if hybrid - frozen >= +0.01 at 8 markers on both folds (the rule's 16
  genes; "at least 2 of 3 folds" becomes 2 of 2), and the fold mean of hybrid - frozen is >= -0.005 at 4 and at 12
  markers (the rule's 8 and 32 genes; 32 markers here would be the whole panel). Otherwise hybrid is a footnote.

**Rivals (Claude Code):**
- R9. frozen - markers >= +0.05 at 4 markers (fold mean).
  - Reason: markers fill a budget round-robin over populations in name order, so 4 markers serve 4 of the 14
    populations, while a pair cover spreads them over all pairs.
- R10. |frozen - SepSolve| <= 0.02 at 12 markers (fold mean).
  - Reason: the populations were gated on these markers, so by 12 of 32 any method that finds the gating markers is
    near the ceiling.

**Recorded, with no prediction:** RF and kNN; per-fold differences; certificate ratios; hybrid's knife-edge pair
coverage; SepSolve's tuned c and the Hopkins threshold; panels that needed completing; run time.

## Compute

One process at below-normal priority with 2 BLAS threads. The LP certificate is slowest at 4 markers: 9-12 minutes per
fold on the synthetic smoke data (about 77,000 items), against 20-30 s at 8 and 12. Scoring is dominated by RF (300
trees on at most 28,000 cells per fit), about 13 minutes per fold on the smoke data. SCMER's tuning is the unknown.
Expected total: 1-2 hours.

## Scripts (written 10 December, before any data were fetched)

- `fetch_levine.py`: download, size and MD5 check, one-time conversion with the shape check.
- `cyto_lib.py`: loader, folds, draws, mRMR, SepSolve, classifiers; reuses `../atlas/atlas_lib.py` unchanged.
- `cyto_panels.py`: frozen, hybrid, markers, mRMR, SepSolve, random; certificates.
- `cyto_outside.py`: PhenotypeCover, CellCover (Johns Hopkins), SCMER.
- `cyto_score.py`, `cyto_summary.py`: accuracies and the verdicts above.
- `cyto_smoke.py`: the whole chain on synthetic data shaped like Levine_32dim (`smoke_test.log`).

## Amendments

All were made on 11 December 2026, before any accuracy was computed.

- **A1. Reading the file.** `fetch_levine.py`'s reader did not enter R environments, which is where the
  SummarizedExperiment keeps its assays. It now walks an environment's frame and hash table, and skips code objects.
  The download matched its size and MD5, and the converted file matches the published shape: 265,627 cells, of which
  104,184 are gated in 14 populations; 32 type markers; 72,463 gated cells from H1 and 31,721 from H2.
- **A2. PhenotypeCover.**
  - (a) Its `fit()` calls scikit-learn helpers that were removed in versions 1.6-1.8 (`_get_tags`, and
    `_validate_data` with `force_all_finite`). The installed scikit-learn is 1.9.1, so `fit()` fails.
    `cyto_outside.py` therefore runs the body of `fit()` itself: the package's own `pairwise_differences` on the same
    inputs. Only the input check is skipped (array conversion and a finiteness test, done here with an assert).
  - (b) The registered coverage of 10^6 never fills any class pair, which turns the multicover into a one-at-a-time
    ranking. That is not how the method is meant to run. The authors' experiment code
    (euxhenh/phenotype-cover-experiments, `src/utils/experiment.py`) sets the panel size through the coverage (1 to
    19), with multiplier None.
  - So the coverage is now the smallest integer c >= 1, up to 100, at which the uncapped greedy picks at least n
    markers, and the panel is `select(c, max_iters=n)`. If no c up to 100 reaches n, the largest selection is completed
    by markers and recorded as short.
  - The input stays arcsinh(x / 5), the same for every method. The authors also z-scored; that is not done here.
- **A3. CellCover (Johns Hopkins).**
  - (a) Its `weight()` default, `top_num_gene=6000`, cannot run with 32 markers: numpy's argpartition needs a value no
    larger than the number of features. It is set to min(6000, number of markers), which keeps the default's meaning:
    every marker is a candidate.
  - (b) Some populations may have no covering solution: fewer than 3 markers pass the weight filter, or no set covers
    95% of the population's cells at depth 3. Such a population contributes no markers, and this is recorded. The
    round-robin continues over the other populations, and a short panel is completed by markers, as registered.
  - (c) Gurobi runs with 2 threads and no console output, for gentle compute. The optimum is unchanged up to Gurobi's
    default gap.
- **A4. SCMER.**
  - Its default lasso range, [1e-8, 1e-2], cannot reach small panels on 32 markers. It was probed on fold 0's selection
    subsample (6,128 cells) at 4 markers; panels only, no accuracy.
    - The tuning ended at lasso 0.008 with 30 of 32 weights nonzero.
    - SCMER warned that it stopped before reaching the target, after 24 minutes.
    - A toy problem behaved the same way.
  - So `tune` now runs over [1e-8, 1]. That range contains the default one, and the package's own warning asks for
    such a change.
  - If more than n weights are still nonzero, the panel is SCMER's own cut: `get_mask(target_n_features=n)`, its n
    largest weights, not the markers order.
  - With fewer than n, the panel is completed by markers, as registered.
  - Panels are listed by weight. The final lasso and SCMER's warnings are recorded.
  - It runs in-process (`n_threads=1`) with 4 torch threads. That doesn't change the method, only its speed.

## Outcome (11 December 2026)

**Runs.** Each run below took the time shown. No arm failed and no accuracy was read before scoring.

| Run | Time | Notes |
|---|---|---|
| `cyto_panels.py` | 16:03-16:14 | frozen, hybrid, markers, mRMR, SepSolve, random |
| `cyto_outside.py` | 16:29-17:29 | PhenotypeCover, Hopkins CellCover and SCMER, as amended in A2-A4 |
| `cyto_score.py` | 17:29-17:40 | scoring |

Every panel was committed (3015b07) before scoring started. Outputs: `cyto_panels.*`, `cyto_outside.*`,
`cyto_scores.json`, `cyto_score.log` and `cyto_summary.log`.

**MiniMarS and RECOMBINE stay out.** They need R, and the author said to skip them (item 3 of the registration). HOME_TODO
of 11 December still lists them; that list was written before the author's answer.

**Scores.** LR balanced accuracy on the held-out donor, as a mean over the two folds. The folds are train H1/test H2
and train H2/test H1.

| method | 4 | 6 | 8 | 12 |
|---|---|---|---|---|
| frozen | 0.655 | 0.804 | **0.894** | **0.982** |
| hybrid | 0.581 | 0.764 | 0.874 | 0.969 |
| mRMR | **0.719** | **0.813** | 0.852 | 0.916 |
| Hopkins CellCover | 0.609 | 0.731 | 0.724 | 0.975 |
| SCMER | 0.550 | 0.727 | 0.803 | 0.868 |
| PhenotypeCover | 0.543 | 0.679 | 0.726 | 0.968 |
| SepSolve | 0.527 | 0.528 | 0.515 | 0.619 |
| markers | 0.430 | 0.589 | 0.700 | 0.946 |
| random (mean of 5) | 0.306 | 0.354 | 0.487 | 0.664 |

**Verdicts, as registered.** Each difference is frozen minus the other method, by LR, as a fold mean.

| | 4 | 6 | 8 | 12 | Verdict |
|---|---|---|---|---|---|
| K1 frozen >= markers | +0.225 | +0.215 | +0.194 | +0.036 | **HELD** |
| K2 frozen >= SepSolve | +0.128 | +0.276 | +0.380 | +0.364 | **HELD** |
| K3 frozen >= mRMR | -0.063 | -0.009 | +0.043 | +0.066 | **MIXED** |
| K4 frozen >= PhenotypeCover | +0.112 | +0.125 | +0.169 | +0.014 | **HELD** |
| K5 frozen >= Hopkins CellCover | +0.047 | +0.073 | +0.171 | +0.007 | **HELD** |
| K6 frozen >= SCMER | +0.105 | +0.077 | +0.091 | +0.115 | **HELD** |

- **C4 (certificate): HELD.** Every frozen panel is proven >= 97.9% of optimal. The lowest is fold 1 at 4 markers;
  the others are 98.5-100.0%.
- **Kill: not triggered.** No rival is ahead of both frozen and hybrid by 0.02 at every budget.
- **Hybrid: a footnote.**
  - At 8 markers, hybrid - frozen is +0.009 on fold 0 and -0.049 on fold 1.
  - The fold means are -0.075 at 4 markers and -0.013 at 12.
  - Frozen stays the default.
- **R9 (mine): HELD.** frozen - markers is +0.225 at 4 markers.
- **R10 (mine): MISSED.** |frozen - SepSolve| is 0.364 at 12 markers.
  - I expected every method to reach the ceiling by 12 of 32 markers. SepSolve did not get there; the next section
    says why.
- **RF and kNN agree in sign with LR on every comparison.** mRMR is ahead at 4 and 6 markers under all three
  classifiers.

**What it shows.**
- **Frozen versus the published methods.** Frozen beats every published marker-selection method in the test at every
  budget, with one exception: mRMR at the two smallest budgets.
  - mRMR's lead comes from fold 0. Trained on H1, frozen's 4 markers were HLA-DR, CD45, CD19 and CD123 (0.611), while
    mRMR took HLA-DR, CD38, CD34 and CD123 (0.738).
  - On fold 1 (trained on H2), frozen chose exactly mRMR's 4 markers, and the two tie at 0.699.
  - By 8 markers frozen is ahead on both folds.
- **SepSolve is below random at 12 markers** (0.619 against 0.664).
  - Its tuning chose c = 0.90 to 1.00.
  - Its panels leave out CD3 and HLA-DR at every budget, and lean on markers of small populations (CD41, CD61, CD133,
    CD15, CD117).
  - This is SepSolve's own workflow on the same arcsinh values every method saw. Whether another scaling would rescue
    it is untested.
- **Hopkins CellCover could not solve many populations at its strict thresholds.**
  - 8 of 14 populations were unsolved on fold 0 at 4-8 markers, and 12, 12 and 5 on fold 1 at 4, 6 and 8 markers.
  - Its small panels are therefore built from a few populations. This is recorded under A3(b).
- **Completions.** SCMER returned 5 of 6 and 10 of 12 markers on fold 0; both panels were completed by markers, as
  registered.
- **PhenotypeCover's coverage.** It was 1 at 4, 6 and 8 markers and 2 at 12, on both folds.

**What this will not show.**
- One dataset: two donors from one study, gated by its authors on these markers.
- Fold 0 tests on H2's 31,721 cells and fold 1 on H1's 72,463.
- The MiniMarS and RECOMBINE comparisons were not run.
