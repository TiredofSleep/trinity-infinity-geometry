# Preregistration DRAFT (8 December 2026): gene panels on imaging spatial data, held-out animals

**Status: DRAFT, not registered.** Nothing is downloaded and no data are read. This file becomes the registration
when the author says yes to the downloads. That yes, with its date, is written here before any file is fetched.
Until then any part can change.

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
- M:
  - label = `Cell_class` without "Ambiguous";
  - the 155 panel genes without Fos and the blanks;
  - the published values (counts per cell volume ×1000) go through `log1p` without further normalization.
- **Drawn once, before anything else** (seed 20261208): at most 3,000 cells per type from each animal. Every later
  step uses only these cells. This keeps memory near the atlas tests.

**Folds (held-out animals).**
- Z: three folds. The test mouse is ABCA-1, ABCA-2 and ABCA-3 in turn; the other mice train, ABCA-4 (3 sections)
  always among them.
- M: `GroupKFold(5)` by `Animal_ID`.
- A type is kept if it has ≥ 15 training cells (as before), and test cells are limited to kept types.

**Candidates.** Every panel gene (Z 1,122, M 155): no HVG step and no brightness ceiling. Imaging panels are
already designed for imaging.

**Methods.** All choose from the same candidates and the same selection subsample (≤ 500 cells per type, as before):
- frozen CellCover, δ = 0.7, with the exact step off: `select(n, exact_up_to=0)`.
  - Under the ceiling run's ILP report, the 60 s ILP was inert at atlas size at 35 of 35 keys. Turning it off makes
    every panel deterministic (queue item 13).
  - The LP certificate is computed at 8 and 16 genes, as before.
- the others, as in the ceiling test:
  - hybrid;
  - markers;
  - top_mean (brightest genes by training mean);
  - SpaPROS (documented defaults);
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
  - Miss: any classifier flips it.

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
- Expected: about a day for Z, plus a few hours for M.

## Needs the author's yes before anything runs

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
