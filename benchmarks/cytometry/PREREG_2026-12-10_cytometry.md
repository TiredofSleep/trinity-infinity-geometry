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
