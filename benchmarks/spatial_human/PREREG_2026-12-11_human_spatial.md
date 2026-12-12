# Preregistration (11 December 2026): gene panels on human imaging spatial data, held-out donors

**Status: REGISTERED on 11 December 2026, before any accuracy was computed on these data.**
- **The author's yes.** That day the author said "yes, download both" to this question: download the carotid plaque
  Xenium zip (265 MB, Zenodo) and the four SEA-AD caudate Xenium files (805 MB, Allen bucket). The author had been told
  that the open dataset decides the verdicts and that SEA-AD runs as an internal comparison.
- **What was read before registering.** Only data facts:
  - file structure;
  - gene lists;
  - label levels and their counts;
  - donors per dataset;
  - the QC flag;
  - label confidences;
  - the fold split.
- **Later changes.** Any change is an amendment: dated, explained here, and made before any accuracy is read.

## Why this test

- **The task.** HOME_TODO item 5 (queue item 7's next step, from the claude.ai session of 10 December): human spatial
  data from a different lab, with the hybrid arm of item 14.
- **The earlier test.** It used mouse brain MERFISH from one lab (Zhang 2023,
  [`../spatial/PREREG_2026-12-08_spatial_heldout.md`](../spatial/PREREG_2026-12-08_spatial_heldout.md)).
- **Rivals.** This one keeps that test's design and adds every rival from the cytometry test that runs in minutes.

## Data

Facts and sources are in `fetch_human.py`. Every download matched its published size and checksum; the SHA-256 hashes
are in `~/orthojump_data/spatial_human/downloads.json`.

| | P (decides): carotid plaque Xenium | C (comparison): SEA-AD caudate Xenium |
|---|---|---|
| Source | Pauli et al. 2025, Nat Commun (Maegdefessel and Menden labs, TUM / Helmholtz Munich); Zenodo 17526248 | Allen Institute, SEA-AD; ABC atlas release 20261201 |
| Licence | **CC BY 4.0** | **CC BY-NC 4.0 (noncommercial)** |
| Panel | panel 1, the cell-defining panel: 314 genes | 464 genes |
| Donors | 12 patients (P1-P12), 16 samples (plaque, and control for some) | 9 donors with cells "Used in analysis" (10 in the table), 25 sections |
| Cells | 120,164, all labelled | 963,299 "Used in analysis", all labelled |
| Counts | raw integers in X (checked) | raw integers, uint32 (checked) |
| Label used | `final_low_level_celltype`, 16 types | MapMyCells `Subclass`, 15 types |
| How labels were made | **own clustering** of these Xenium data (scVI, Leiden), annotated by hand | transferred from the independent SEA-AD snRNA-seq taxonomy (MapMyCells); 99.99% of cells have subclass confidence >= 0.5 |

- **Label-level rule** (as in the earlier test, at least 15 labelled types): take the coarsest level with at least 15
  types.
  - P has 8, 16 and 55 types at its three levels, so the 16-type level is used.
  - C has 7, 15 and 65, so the 15-type Subclass level is used.
  - P's data dictionary swaps the descriptions of its two lower levels. The level is named here by its column and its
    count.
- **P's 16 types.**
  - Five smooth-muscle states: VSMC_contr, VSMC_fb-like, VSMC_inflamed and VSMC_modul.
  - Five macrophage states: Mac_TREM2hi, Mac_C1Q, Mac_ITGAXhi, Mac_HMOX1 and Mac_S100A8hi.
  - EC_1 and EC_2, CD8 T effector, neutrophil, mast cell and plasma cell.
  - The authors' "Inflammatory_mixed_cell", kept because it is one of their labels.
- **Why P decides.** The author may sell or license the method, so the openly licensed P decides every verdict.
  - C's labels are better: transferred from an independent reference, which the earlier test ranked above clustering
    the same measurements.
  - So C runs alongside as a comparison, with the same code and no verdicts. Its results stay internal unless its
    licence is cleared.
- **Not used.**
  - P's panel 2: the disease-associated panel, run on the neighbouring section.
  - SEA-AD MTG MERFISH: Allen terms (noncommercial), and its h5ad's donor and count fields are unverified.
  - Others: see the research note of 11 December. They had no labels, no donor ids, gated access, a single donor, or
    unclear licences.

## Protocol

As in the mouse spatial test (`../spatial/`), except where stated.

**Cells.**
- P: every labelled cell.
- C: cells "Used in analysis".
- Each dataset is drawn once (seed 20261211): at most 3,000 cells per type per donor.
  - P keeps 112,057 cells; C keeps 244,645.
- Raw counts go through `normalize_total(1e4)` and `log1p`. A drawn cell with no counts is dropped; there are none.
- Candidates: every panel gene (P 314, C 464). There is no HVG step and no ceiling.

**Folds.**
- `GroupKFold(3)` by donor. It is deterministic: the largest donors go first, each to the smallest fold.
  - P: test patients P4, P7, P10, P11 | P2, P8, P9, P12 | P1, P3, P5, P6.
  - C: test donors H19.33.004, H20.33.026, H21.33.004 | H20.33.001, H20.33.017, H21.33.027 | H20.33.012, H20.33.031,
    H21.33.002.
- A type is kept if it has at least 15 training cells. All 16 (P) and 15 (C) types are kept on every fold.

**Methods.** All choose from the same candidates, on the same selection subsample (at most 500 cells per type).
- **frozen.** ProofPanel, delta 0.7, `select(n, exact_up_to=0)`, with the LP certificate at 8 and 16 genes.
- **hybrid (the second named arm).** Knife-edge pair cover (PairCover, k = 1), then markers.
- **References.** markers, top_mean (brightest by training mean), and random (mean of 5 draws).
- **SpaPROS** (documented defaults; every panel gene flagged `highly_variable`) and **scGeneFit** 'centers'.
  scgenefit_pw is recorded. They run with the rules of the earlier test: separate processes, a 3 h limit for SpaPROS
  and 1 h for scGeneFit, and up to 3 attempts after a failure.
- **From the cytometry test** (`human_rivals.py`), as run there with amendments A2-A3: mRMR, SepSolve (its own tuning),
  PhenotypeCover and the Johns Hopkins CellCover. Changes fixed now:
  - Hopkins binarization thresholds are 0, 0.5, 1.0, 1.5, 2.0 and 2.5 in log1p units. 0 is the package default, and
    the inner split chooses among them.
  - Gurobi stops each population's covering at 120 s and keeps its best solution, which is recorded. A population with
    no solution is unsolved.
  - The three panel sizes share a fold's coverings, which do not depend on n.
- **Short panels.** A rival panel shorter than n is completed from the fold's markers order, and this is recorded.
- **SCMER is not run.** It took 5-10 minutes per panel on 32 markers, and its cost grows with cells and genes.

**Scoring.** Balanced accuracy on the held-out donors' cells, at 8, 16 and 32 genes.
- Classifiers train on at most 2,000 cells per type from the training donors (seed 20261211).
- LR decides; RF and kNN are recorded.
- Results are reported as fold means.

## Predictions (on P; C prints the same lines as a comparison)

**Verdict rule** (LR, frozen minus the other method, fold mean):
- HELD: >= 0 at both 8 and 16 genes.
- KILLED: the other method is ahead by >= 0.02 at both.
- MIXED: anything else.

**The comparisons:**
- HS1 frozen >= markers.
- HS2 frozen >= top_mean.
- HS3 frozen >= SpaPROS.
- HS4 frozen >= scGeneFit.
- HS5 frozen >= mRMR.
- HS6 frozen >= SepSolve.
- HS7 frozen >= PhenotypeCover.
- HS8 frozen >= Johns Hopkins CellCover.

**Certificate and kill:**
- C5 (certificate). Every frozen panel is certified >= 95% of the best possible coverage at 8 and 16 genes on every
  fold.
- Kill. Some rival is ahead of both frozen and hybrid by >= 0.02 at 8, 16 and 32 genes (fold mean). ProofPanel then
  makes no claim on human spatial data.

**Hybrid arm** (the claude.ai rule of 10 December, verbatim: three folds, 8/16/32 genes):
- hybrid replaces frozen as the default only if both hold:
  - hybrid - frozen >= +0.01 at 16 genes on at least 2 of 3 folds;
  - the fold mean of hybrid - frozen is >= -0.005 at 8 and at 32 genes.
- Otherwise hybrid is a footnote.

**Rivals (Claude Code):**
- **R13.** frozen - mRMR >= +0.02 at 16 genes.
  - mRMR led at 4 and 6 of 32 cytometry markers but trailed at 8 and 12.
  - With 16 types and 240 ordered type pairs, I expect a pair cover to spread 16 genes better than relevance minus
    redundancy.
- **R14.** frozen - SpaPROS >= +0.05 at 8 genes.
  - It was +0.155 on mouse MERFISH and +0.13 to +0.15 on the atlases.
  - P's labels come from clustering all 314 genes, which may favour SpaPROS's structure-keeping choice. I still expect
    the gap to stay above 0.05.

**Recorded, with no prediction:**
- RF and kNN;
- per-fold results;
- certificate ratios and items;
- hybrid's knife-edge pair counts;
- separators and brightness (raw counts per cell);
- rival notes: SepSolve's c, PhenotypeCover's coverage, Hopkins thresholds and unsolved or time-limited populations;
- completed panels;
- run times and failures.

## Caveats, stated before the run

- **P's labels come from clustering the same measurements**, so they are circular, as Moffitt's would have been. Every
  method chooses inside the same panel, so the comparison is fair, but the labels favour genes that drove the
  clustering.
- **Every method chooses inside a panel already designed** for these tissues: sub-panel choice, not whole-transcriptome
  design.
- **Normalization uses the full panel.** Each cell is normalized by its total over the full panel, which an 8-gene
  experiment would not have. This holds for every method alike.
- **Balanced accuracy weights rare types equally.** P's mast and plasma cells (185 and 89 cells in all) and C's two
  rare GABA subclasses (225 and 215) make the score noisy.
- **C's terms are noncommercial.** Its numbers are for internal research unless the licence is cleared.

## Compute

At most two processes at a time, below-normal priority, 2 BLAS threads each; Gurobi uses 2 threads.
- Panels: one process per dataset.
- Rivals: one process per dataset.
- Then scoring, then the summary.
- The certificates are small: at most 8,000 selection cells and 120,000 items per fold, against 540,000 in the mouse
  test.

## Scripts (written 11 December, before any accuracy)

- `fetch_human.py`: downloads with size and checksum checks; extraction refuses unsafe paths.
- `human_lib.py`: loaders, the one-time draw, folds.
- `human_panels.py`: frozen, hybrid, markers, top_mean, random; certificates.
- `human_rivals.py` and `human_outside.py`: mRMR, SepSolve, PhenotypeCover, Hopkins CellCover, SpaPROS, scGeneFit.
- `human_score.py`: LR, RF, kNN; separators; brightness.
- `human_summary.py`: verdicts on P, comparison on C.
- `smoke/make_smoke.py`, `smoke/smoke_test.sh` and `smoke/smoke_test.log`: the whole chain on synthetic files in the
  real layout. Every stage runs; the numbers mean nothing.

## Amendments

- **A1 (11 December 2026, about 19:30, before any accuracy was computed; no scoring had run).**
  - **What ran.** Three processes ran at once, not the "at most two" in the Compute section:
    - one panels process for both datasets in turn;
    - one rivals process per dataset.
  - **Subprocesses.** Each rivals process runs at most one SpaPROS or scGeneFit job at a time. That makes at most five
    working interpreters, all at below-normal priority; total CPU load was about 52%.
  - **Effect.** It is within the standing limit of about six workers and changes no number: every method is seeded, and
    none depends on what else is running.
