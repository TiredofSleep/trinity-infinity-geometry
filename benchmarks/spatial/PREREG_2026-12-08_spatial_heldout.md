# Preregistration (8 December 2026): gene panels on imaging spatial data, held-out animals

**Status: REGISTERED on 8 December 2026.** The author said yes to the Zhuang download that day, in these words:
"yes, download zhuang and start the run". This was written and committed before any file was fetched.
- M (Moffitt) was not downloaded. It joins the test only if its file arrives before any Z accuracy is computed;
  otherwise every verdict is read on Z alone, as stated below.
- Any later change is an amendment: dated, explained here, and made before any accuracy is read.

## Why this test

- The atlas tests of 4–8 December used dissociated cells. A panel is used to image tissue sections, which brings
  segmentation errors, imaging noise and a gene set fixed in advance.
- The question here is the same, asked on imaging data. Choose 8, 16 and 32 genes from a dataset's measured panel on
  training animals. Then, on held-out animals' sections, does the frozen CellCover panel sort cell types better
  than SpaPROS, scGeneFit, markers, the brightest genes and random?
- This is item 7 of `EXTENSIONS_QUEUE.md`, as agreed with the claude.ai session.

## Data (chosen from metadata only)

Facts and sources are in [`CANDIDATES_2026-12-08.md`](CANDIDATES_2026-12-08.md).

**Rule (fixed before any file is read).** A dataset qualifies if it has all of these:
- an imaging-based per-cell matrix with ≥ 100 measured genes;
- ≥ 3 animals or donors;
- ≥ 15 labelled types in the public files;
- public access without a login or a form;
- a total download ≤ 20 GB.

Labels transferred from an independent reference come before labels from clustering the same measurements.

- **Z (required): Zhang et al. 2023,** the Zhuang lab whole-brain MERFISH (Allen ABC atlas).
  - 1,122 genes and 4 mice.
  - Labels are the WMB taxonomy, transferred from the independent Allen scRNA-seq atlas.
  - 9 files, 4,223,535,417 bytes, CC BY 4.0.
- **M (optional): Moffitt et al. 2018,** MERFISH of the preoptic hypothalamus.
  - 155 genes and 36 mice.
  - Cell_class comes from clustering the MERFISH data itself, so its labels are circular. That is stated, not
    hidden.
  - 1 file, 1,031,419,408 bytes, CC0.
  - Dryad refuses scripted downloads, so M is in the test only if the author downloads it in a browser. Otherwise
    every verdict is read on Z alone.
- **Not used:**
  - He 2022 CosMx: form-gated, and no labels in its flat files.
  - Yao 2023: one mouse.
  - Zhang 2021 MOp: two mice, and its host was unreachable.
  - Janesick 2023: one labelled donor.
  - Shi 2023: whether its metadata gives a mouse for every slice is unverified. It is the fallback for M.

## Protocol

As in the atlas tests (`../atlas/atlas_lib.py`), except where stated here.

**Cells and labels.**
- Z:
  - label = `class` (34 in the taxonomy);
  - cells with `high_quality_transfer` True; if that leaves under half of a mouse's annotated cells, all of its
    annotated cells are used instead;
  - counts from the raw h5ad (must be integers), all 1,122 genes, then `normalize_total(1e4)` and `log1p`.
  - a drawn cell with no counts in any gene is dropped (and counted), since it cannot be normalized.
- M:
  - label = `Cell_class` without "Ambiguous";
  - the 155 panel genes without Fos and the blanks, and without any gene that is missing (empty) in a drawn cell;
    the genes dropped this way are recorded;
  - the published values (counts per cell volume ×1000) go through `log1p` without further normalization.
- **Drawn once, before anything else** (seed 20261208): at most 3,000 cells per type from each animal. Every later
  step uses only these cells. This keeps memory near the atlas tests.

**Folds (held-out animals).**
- Z: three folds. The test mouse is ABCA-1, ABCA-2 and ABCA-3 in turn; the other mice train, ABCA-4 (3 sections)
  always among them.
- M: `GroupKFold(5)` by `Animal_ID`.
- A type is kept if it has ≥ 15 training cells (as before), and test cells are limited to kept types.

**Candidates.** Every panel gene (Z 1,122, M up to 155): no HVG step and no brightness ceiling. Imaging panels are
already designed for imaging.

**Methods.** All choose from the same candidates and the same selection subsample (≤ 500 cells per type, as before):
- frozen CellCover, δ = 0.7, with the exact step off: `select(n, exact_up_to=0)`.
  - Under the ceiling run's ILP report, the 60 s ILP was inert at atlas size at 35 of 35 keys. Turning it off makes
    every panel deterministic (queue item 13).
  - The LP certificate is computed at 8 and 16 genes only. The ceiling run also computed it at 32, where no
    prediction used it.
- the others, as in the ceiling test:
  - hybrid;
  - markers;
  - top_mean (brightest genes by training mean);
  - SpaPROS (documented defaults). It chooses among genes flagged `highly_variable`, so every panel gene is
    flagged, as every candidate was in the atlas tests;
  - scGeneFit 'centers' (labels as integer codes in sorted name order);
  - random (mean of 5).

  scgenefit_pw is recorded.

**Scoring.** Balanced accuracy on the held-out animals' cells, at 8, 16 and 32 genes:
- classifiers train on at most 2,000 cells per type from the training animals (seed 20261208);
- LR decides; RF and kNN are recorded;
- mean ± s.e. over folds.

## Predictions

**Verdict rule** (LR, frozen minus the other method, on each dataset in the test):
- HELD: ≥ 0 at both 8 and 16 genes on every dataset.
- KILLED: the other method beats frozen by ≥ 0.02 at both sizes on every dataset.
- MIXED: anything else, reported dataset by dataset.

**The comparisons:**
- **Q1.** frozen ≥ markers.
- **Q2.** frozen ≥ SpaPROS.
- **Q3.** frozen ≥ scGeneFit.
- **Q4.** frozen ≥ top_mean.

**Certificate and product kill:**
- **C3 (certificate).** Every frozen panel is proven ≥ 95% of optimal at 8 and 16 genes on every fold.
  - Miss: below 95% anywhere.
- **Product kill.** Both conditions together:
  - SpaPROS beats frozen and hybrid by ≥ 0.02 at 8, 16 and 32 genes on every dataset;
  - C3 misses.

**Rivals (Claude Code):**
- **R6 (a designed panel shrinks the margin).** frozen − SpaPROS at 8 genes, LR, is below +0.05 on every dataset.
  On dissociated atlases, with no ceiling or with SpaPROS's own, it was +0.13 to +0.15.
  - Reason: an imaging panel is already chosen to separate these types, so any sensible method does well.
  - Miss: ≥ +0.05 on any dataset.
- **R7 (classifiers agree).** At 8 genes, frozen − SpaPROS has the same sign under LR, RF and kNN on each dataset.
  - Miss: any classifier flips it, that is, one classifier gives a positive difference and another a negative one.
    An exact zero flips nothing.

**Recorded, with no prediction:**
- hybrid, random and scgenefit_pw;
- per-fold spread (which mouse or animal is hardest);
- panel brightness (raw counts per cell, Z) and weakest-pair separators;
- certificate ratios;
- run time, peak memory and failures.

## Compute

- At most 3 processes at below-normal priority, with 2 BLAS threads each. The PC is held awake, and runs stop on a
  new corrected hardware error, as in the ceiling run.
- The LP certificate is the slow step: about 29 minutes at 8 genes for a kidney fold (205,000 items). Z's selection
  subsample has up to about 560,000 items (34 types × 500 cells × 33 other types), so certificates may take 1–2 hours
  per size. They are computed at 8 and 16 only.
- Memory: the certificate makes a dense copy of the cover matrix (items × genes, 8 bytes each), about 5 GB on Z, so
  a panel process may peak near 10 GB. At most two panel processes run at once on this 32 GB PC.
- SpaPROS took a median of 18 minutes per panel in the ceiling run (about 10,000 cells, 2,000 genes). Z has 9 runs.
- Expected: about a day for Z, plus a few hours for M.

## Scripts (written 8 December, before any data were fetched)

- `spatial_lib.py`: the two loaders, the one-time draw, folds, kept types, the classifiers' draw. It reuses
  `../atlas/atlas_lib.py` unchanged.
- `spatial_panels.py`: frozen, hybrid, markers, top_mean, random; certificates.
- `spatial_outside.py`: SpaPROS and scGeneFit through `../atlas/atlas_spapros_job.py` and `../atlas/scgenefit_job.py`,
  unchanged, with the ceiling test's limits and retry rule.
- `spatial_score.py`: LR, RF, kNN on the held-out animals; separators and brightness.
- `spatial_summary.py`: the verdicts above, computed as written here.
- A fold can run as its own process (`--folds=`, each with its own output file); the readers merge the files and stop
  if one key differs between them.
- Before any data, the scripts ran end to end on synthetic files in the real layout (`smoke_test.log`). Those files
  had these traps:
  - genes in another order than `gene.csv`;
  - unannotated cells in the matrix;
  - one mouse stored dense;
  - one mouse under half `high_quality_transfer`;
  - a class above the 3,000 cap;
  - a class in only one mouse;
  - for M, Fos, blanks, "Ambiguous" and genes missing in some animals.

  No number from the smoke test is a result. It found one bug, fixed before any data were fetched: SpaPROS stopped
  because the subsample had no `highly_variable` flag, which the atlas subsamples always carried. The scripts and the
  synthetic generator are in `smoke/`.

## Needs the author's yes before anything runs

Given for Z on 8 December 2026 (see Status). M: not given.

- **Z:** download the 9 files listed in `CANDIDATES_2026-12-08.md` from the Allen bucket (4.22 GB) into
  `~/orthojump_data/spatial/zhuang/`.
- **M (optional):** the author downloads `Moffitt_and_Bambah-Mukku_et_al_merfish_all_cells.csv` (1.03 GB) from Dryad
  (doi:10.5061/dryad.8t8s248) in a browser.

## What this will not show

- **The labels are not independent of the measurements.**
  - Z's labels were transferred through these same 1,122 genes, and the panel was chosen from that taxonomy's
    markers.
  - M's labels are clusters of its own 155 genes.
- **Every method chooses inside a panel someone already designed** for these types. The test is sub-panel choice,
  not genome-wide design.
- **Z is normalized by each cell's total over the full panel,** which an 8-gene experiment would not have. Every
  method gets the same normalization.
- **Mouse brain only**, with no human tissue.
- **SpaPROS and scGeneFit at documented settings only.**

## Outcome (9 December 2026)

Run from 22:33 on 8 December to 22:00 on 9 December. Every key was made: 3 panel folds, 27 runs of SpaPROS, scGeneFit
and scGeneFit pairwise (9 each, all ok on the first attempt) and 3 score folds. Fold k holds out mouse ABCA-(k+1);
ABCA-4 always trains. Logs: [`spatial_panels.log`](spatial_panels.log), [`spatial_panels_f2.log`](spatial_panels_f2.log),
[`spatial_outside.log`](spatial_outside.log), [`spatial_score_zhuang_f0.log`](spatial_score_zhuang_f0.log),
[`spatial_score_zhuang_f1.log`](spatial_score_zhuang_f1.log), [`spatial_score_zhuang_f2.log`](spatial_score_zhuang_f2.log),
[`spatial_summary.log`](spatial_summary.log).

**Interruptions** (none changed a method or a number):
- Windows Update restarted the PC at 01:33 on 9 December (System event 1074; no hardware error logged). The panel run
  had saved nothing yet: it was 3 h into fold 0's first certificate. SpaPROS and scGeneFit had saved folds 0 and 1.
  Both runs restarted at 07:25 from what was saved. Notes added by hand to the logs say so.
- From 08:49, fold 2's panels ran in a second process with its own file
  ([`spatial_panels_f2.json`](spatial_panels_f2.json)), a split the scripts allow. Both files hold the same draw.
- The fold 1 panel process was suspended from 17:05 to 21:06 while the author played a game. Nothing was lost, but its
  16-gene time (19,949 s) and fold time (31,468 s) include those 4 hours.

**M is not in the test.** Its file was never downloaded. Scoring first started at 17:00, when the window I had given
the author closed. The author then asked about M, so I stopped the scoring at 17:04, before any result was written,
and the author answered "no just go". Scoring was paused again for the game and ran from 21:06. Every verdict below is
read on Z alone, as registered.

**Verdicts, as registered.** LR; frozen minus the other method; mean ± s.e. over the 3 held-out mice, with the
per-fold range.

| | Z, 8 genes | Z, 16 genes | Verdict |
|---|---|---|---|
| Q1 frozen ≥ markers | +0.238 ± 0.002 (+0.234 to +0.241) | +0.311 ± 0.015 (+0.295 to +0.341) | **HELD** |
| Q2 frozen ≥ SpaPROS | +0.155 ± 0.007 (+0.148 to +0.168) | +0.123 ± 0.016 (+0.102 to +0.154) | **HELD** |
| Q3 frozen ≥ scGeneFit | +0.060 ± 0.008 (+0.043 to +0.068) | +0.066 ± 0.016 (+0.046 to +0.098) | **HELD** |
| Q4 frozen ≥ top_mean | +0.142 ± 0.009 (+0.124 to +0.153) | +0.208 ± 0.010 (+0.195 to +0.227) | **HELD** |

All 24 per-fold differences behind the table are positive.

- **C3 (certificate): HELD.** Every frozen panel is proven ≥ 99.4% of optimal at 8 genes and ≥ 99.7% at 16, on all 3
  folds (lowest: fold 1 at 8 genes; fold 2 is ≥ 100.0% at both sizes).
- **Product kill: not triggered.** C3 held, and SpaPROS beat neither frozen nor hybrid at 8 or 16 genes. At 32 genes
  frozen and SpaPROS are level: +0.007 ± 0.008, with SpaPROS ahead by 0.008 on one fold.
- **R6 (rival, mine): MISSED.** I predicted that inside a panel already designed for these types, frozen − SpaPROS at
  8 genes would fall below +0.05. It is +0.155 ± 0.007, as large as on the dissociated atlases (+0.13 to +0.15).
- **R7 (rival, mine): HELD.** At 8 genes, frozen − SpaPROS is positive under all three classifiers: LR +0.155,
  RF +0.175, kNN +0.156.

**Recorded.**
- Balanced accuracy on the held-out mice, LR, mean over the 3 folds (RF and kNN in the summary log):

  | | frozen | hybrid | SpaPROS | scGeneFit | scGeneFit pairwise | top_mean | markers | random |
  |---|---|---|---|---|---|---|---|---|
  | 8 genes | 0.447 | 0.443 | 0.292 | 0.388 | 0.317 | 0.305 | 0.209 | 0.146 |
  | 16 genes | 0.648 | 0.660 | 0.525 | 0.581 | 0.513 | 0.440 | 0.336 | 0.171 |
  | 32 genes | 0.798 | 0.793 | 0.792 | 0.752 | 0.703 | 0.643 | 0.613 | 0.386 |

- **hybrid** (orthojump's knife-edge pair cover, then markers) is level with frozen at 8 genes (frozen ahead by
  0.004 ± 0.005) and at 32 (0.006 ± 0.006). At 16 it leads on all 3 folds, by 0.010 to 0.015.
- **The mice differ little.** Frozen scores 0.444 to 0.451 at 8 genes and 0.624 to 0.682 at 16.
- **What frozen picks.** Its 8 genes are the same on folds 0 and 1, and one differs on fold 2: Slc32a1 and Slc17a6
  (vesicular transporters for GABA and glutamate, which split inhibitory from excitatory neurons), then Ptk2b, Zic1,
  Ddc, Coro6 (Sox10 on fold 2), Dlx6os1 and Cdhr1. SpaPROS's 8 change more from fold to fold (fold 0: Gnrh1, Ret,
  Ctss, Gja1, Cbln1, Ppp1r1b, Tal1, Cldn5; 4 to 6 of them shared between any two folds, against 7 or 8 for frozen).
- At 8 genes, mean over folds:

  | | frozen | hybrid | SpaPROS | scGeneFit | scGeneFit pairwise | top_mean | markers | random |
  |---|---|---|---|---|---|---|---|---|
  | raw counts per cell from the panel's genes | 20 | 18 | 7 | 19 | 30 | 28 | 3 | 3 |
  | share of type pairs no panel gene separates | 0.12 | 0.10 | 0.52 | 0.25 | 0.34 | 0.36 | 0.62 | 0.89 |

- **Certificates and compute.** 532,884 to 547,470 items per fold (cover density 0.009 to 0.010). A certificate took
  2.9 to 3.3 h at 8 genes and 1.5 to 2.2 h at 16 (fold 1 without the pause), against the 1 to 2 h guessed above. Peak
  memory 7.6 GB per panel process and 7.0 GB per score process. SpaPROS took 1,609 s per run on average, scGeneFit
  3 s, pairwise 8 s.
- **The draw.** On all four mice every annotated cell is a high-quality transfer, so the fallback rule never applied.
  No duplicate cell labels and no zero-count cells. Drawn: 94,183, 89,354, 87,370 and 36,085 cells (ABCA-1 to 4);
  ABCA-4, which only trains, has 25 of the 34 types.

**What this shows.**
- On imaging data, choosing 8 or 16 genes inside a 1,122-gene MERFISH panel and testing on a mouse the choice never
  saw, frozen beats markers, SpaPROS, scGeneFit and top_mean on every fold, by 0.043 to 0.341. Each frozen panel comes
  with a proof that it is ≥ 99.4% of optimal for the cover objective. That bounds the cover, not accuracy.
- My rival prediction failed. I expected a designed panel to leave little room between sensible methods. The margin
  over SpaPROS at 8 genes is the same as on dissociated atlases.
- The advantage is at small panels. By 32 genes SpaPROS is level with frozen.
- The limits above stand. Z's labels were transferred through these same genes, every method chooses inside a panel
  already designed for these types, and this is one dataset (four mice from one lab), mouse brain only.
