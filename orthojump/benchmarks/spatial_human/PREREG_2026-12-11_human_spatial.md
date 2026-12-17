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

## Outcome (11 December 2026)

Run from 19:05 to 20:27 on 11 December, with no interruptions:
- **Panels.** Both datasets in one process, 19:05-19:48.
- **Rivals.** One process per dataset: plaque 19:05-19:58, SEA-AD 19:05-20:05.
- **Scoring.** Plaque 19:58-20:12, SEA-AD 20:05-20:27.

Every key was made:
- 6 panel folds;
- 126 rival runs (7 methods, 3 folds, 3 sizes, 2 datasets), all ok on the first attempt;
- no rival panel was short, so none was completed from markers;
- 6 score folds.

Logs: [`human_panels.log`](human_panels.log), [`human_outside_plaque.log`](human_outside_plaque.log),
[`human_outside_cah.log`](human_outside_cah.log), [`human_score_plaque.log`](human_score_plaque.log),
[`human_score_cah.log`](human_score_cah.log), [`human_summary.log`](human_summary.log).

**Verdicts on P (carotid plaque), as registered.** LR; frozen minus the other method; mean ± s.e. over the 3 held-out
patient groups, with the per-fold range.

| | P, 8 genes | P, 16 genes | Verdict |
|---|---|---|---|
| HS1 frozen ≥ markers | +0.100 ± 0.011 (+0.086 to +0.123) | -0.007 ± 0.013 (-0.031 to +0.014) | **MIXED** |
| HS2 frozen ≥ top_mean | +0.118 ± 0.005 (+0.111 to +0.128) | +0.136 ± 0.012 (+0.114 to +0.153) | **HELD** |
| HS3 frozen ≥ SpaPROS | +0.011 ± 0.016 (-0.018 to +0.037) | -0.034 ± 0.010 (-0.049 to -0.016) | **MIXED** |
| HS4 frozen ≥ scGeneFit | +0.005 ± 0.015 (-0.017 to +0.034) | +0.077 ± 0.011 (+0.061 to +0.097) | **HELD** |
| HS5 frozen ≥ mRMR | +0.010 ± 0.014 (-0.019 to +0.025) | +0.047 ± 0.011 (+0.027 to +0.065) | **HELD** |
| HS6 frozen ≥ SepSolve | -0.023 ± 0.028 (-0.060 to +0.033) | -0.063 ± 0.001 (-0.065 to -0.060) | **KILLED** |
| HS7 frozen ≥ PhenotypeCover | +0.106 ± 0.003 (+0.099 to +0.111) | +0.089 ± 0.028 (+0.054 to +0.145) | **HELD** |
| HS8 frozen ≥ Johns Hopkins CellCover | +0.119 ± 0.011 (+0.106 to +0.140) | +0.072 ± 0.023 (+0.038 to +0.116) | **HELD** |

- **HS6: SepSolve beats frozen on P.**
  - It leads at every size under every classifier:
    - LR: 0.023, 0.063 and 0.022 at 8, 16 and 32 genes;
    - RF: 0.010, 0.057 and 0.021;
    - kNN: 0.027, 0.064 and 0.035.
  - At 16 genes it leads on all 9 fold-and-classifier pairs, by 0.052 to 0.074.
- **HS4 and HS5 hold at 8 genes by only +0.005 and +0.010**, inside their fold-to-fold spread.
  - With RF and kNN, scGeneFit is ahead at 8 genes (by 0.002 and 0.010).
  - mRMR is level (+0.004 and +0.000).
- **C5 (certificate): HELD.** Every frozen panel is certified ≥ 99.8% of the best possible coverage at 8 and 16 genes
  on every fold. The lowest is fold 2 at 16 genes; every other panel rounds to 100.0%.
- **Kill: not triggered, by 0.0004.**
  - SepSolve is ahead of frozen by 0.023, 0.063 and 0.022 at 8, 16 and 32 genes, so frozen alone would have been
    killed.
  - It is ahead of hybrid by 0.0196, 0.0183 and 0.0211: under the 0.02 threshold at 8 and 16 genes.
  - SpaPROS is ahead of both at 32 genes (by 0.026 and 0.025) but behind hybrid at 8 and 16.
- **Hybrid rule: MET.**
  - hybrid - frozen at 16 genes is +0.041, +0.032 and +0.059: at least +0.01 on all 3 folds.
  - The fold mean is +0.004 at 8 genes and +0.001 at 32, both at least -0.005.
  - **As registered, hybrid replaces frozen as the default.**
  - **The registered tests now disagree.** The same rule made hybrid a footnote in the cytometry test (a9a2fa6), and on
    C it does not fire (below).
  - The package is unchanged: frozen stays the default in orthojump 0.3.0. Which default ships, and for which data, is
    the author's decision.
  - With RF and kNN, hybrid also leads at 16 genes on every fold (by 0.042 and 0.036 on average). At 8 genes it trails
    by 0.008 under both, which the rule's -0.005 floor would not allow. LR decides, as registered.
- **R13 (rival, mine): HELD.** frozen - mRMR at 16 genes is +0.047 ± 0.011 (+0.027 to +0.065).
- **R14 (rival, mine): MISSED.** frozen - SpaPROS at 8 genes is +0.011 ± 0.016, not ≥ +0.05; it was +0.155 on mouse
  MERFISH. At 16 and 32 genes SpaPROS is ahead, by 0.034 and 0.026.

**Recorded.** Balanced accuracy on held-out donors, LR, mean over 3 folds (RF and kNN in the summary log):

| | frozen | hybrid | SepSolve | SpaPROS | scGeneFit | mRMR | markers | PhenotypeCover | Hopkins | scGeneFit pairwise | top_mean | random |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P, 8 genes | 0.417 | 0.421 | 0.440 | 0.406 | 0.413 | 0.407 | 0.317 | 0.311 | 0.299 | 0.346 | 0.299 | 0.198 |
| P, 16 genes | 0.548 | 0.592 | 0.610 | 0.582 | 0.470 | 0.501 | 0.554 | 0.459 | 0.476 | 0.465 | 0.412 | 0.188 |
| P, 32 genes | 0.650 | 0.651 | 0.672 | 0.676 | 0.596 | 0.575 | 0.640 | 0.595 | 0.577 | 0.557 | 0.518 | 0.263 |
| C, 8 genes | 0.531 | 0.569 | 0.557 | 0.539 | 0.479 | 0.522 | 0.431 | 0.474 | 0.369 | 0.482 | 0.431 | 0.298 |
| C, 16 genes | 0.757 | 0.748 | 0.742 | 0.766 | 0.730 | 0.685 | 0.713 | 0.704 | 0.590 | 0.694 | 0.484 | 0.387 |
| C, 32 genes | 0.841 | 0.826 | 0.843 | 0.845 | 0.823 | 0.811 | 0.815 | 0.813 | 0.743 | 0.802 | 0.561 | 0.581 |

- **Rival notes.**
  - SepSolve's tuned c: 0.425 to 0.725 on P, 0.375 to 0.65 on C.
  - PhenotypeCover's coverage: 1 to 6 on P, with up to 8 incomplete pairs at 32 genes; 1 to 9 on C, with none
    incomplete.
  - Johns Hopkins CellCover chose thresholds 0.0, 2.0 and 2.5, and no covering reached the 120 s limit. On P every
    panel left 1 to 3 populations unsolved (fold 0: CD8_Teff-cell and Inflammatory_mixed_cell); on C, one at fold 1,
    8 genes.
  - SpaPROS took 332 s per run on average.
- **Items and certificates.**
  - P: 102,075 to 107,850 items per fold; cover density 0.008 to 0.011.
  - C: 94,360 to 95,816 items; density 0.032 to 0.033; certificates 98.2% to 99.5%.
  - Frozen panels took 161 to 211 s per fold on P and 576 to 714 s on C, with peak memory 1.8 GB.
- **Separators** (share of type pairs with no single-gene separator in the panel, mean over folds), on P:
  - at 8 genes: frozen 0.17, hybrid 0.17, SepSolve 0.26;
  - at 16 genes: frozen 0.05, hybrid 0.01, SepSolve 0.05.
- **Erratum.** The Data section says P has five smooth-muscle states. It has four, as listed there: VSMC_contr,
  VSMC_fb-like, VSMC_inflamed and VSMC_modul.

**C (SEA-AD caudate): comparison only, no verdicts.** Its licence is noncommercial, so these numbers stay internal unless
the licence is cleared.
- **Frozen is ahead** of markers, top_mean, scGeneFit, mRMR, PhenotypeCover and Johns Hopkins CellCover at 8 and 16
  genes.
- **SpaPROS** is ahead by 0.008 and 0.009 at 8 and 16 genes (per-fold ranges -0.041 to +0.058 and -0.022 to +0.012),
  and level at 32 (SpaPROS ahead by 0.004).
- **SepSolve** is ahead at 8 genes (by 0.026). At 16 frozen leads on every fold (+0.012 to +0.018); at 32 they are
  level.
- **Hybrid** is ahead at 8 genes (by 0.038) but behind at 16 and 32 (by 0.009 and 0.015). The hybrid rule would not fire.
- **No rival** is ahead of both frozen and hybrid by 0.02 at all three sizes.
- **R13 and R14 on C:** R13's comparison is +0.071 (it would hold); R14's is -0.008 (it would miss).

**What the run suggests (after the run, not registered).** These are readings to test, not findings. The numbers below
come from [`human_after_pairs.py`](human_after_pairs.py) and [`human_after_pairs.log`](human_after_pairs.log), written
after the verdicts were read.
- **Many plaque pairs have no sharp separator.**
  - On P, 14 to 24 of the 120 type pairs per fold have no gene with knife sharpness D ≥ 0.7 anywhere in the 314-gene
    panel (best D 0.37 to 0.70).
  - They are the smooth-muscle states, the macrophage states, EC_1 / EC_2, and pairs among CD8 T effector,
    "Inflammatory_mixed_cell", EC_1 and Mac_ITGAXhi.
  - On C, only 2 of 105 pairs are unsplit: Endothelial / VLMC, and CN ST18 GABA / Sst Chodl.
- ~~**Frozen's objective gives such pairs nothing.** A cell is cut only by a knife with D ≥ 0.7.~~ **Wrong: see the
  correction of 12 December below.**
  - At 16 genes on P, frozen's panels reach 89-95% of the unsplit pairs' best sharpness. Hybrid and SepSolve reach
    98-100%.
  - Frozen cuts each split pair 2.26-2.46 times, against 1.90-2.25 for hybrid and SepSolve.
  - Phase 1 pays half for a second cut, so the slots go to second cuts.
  - In every P fold, frozen's 16 genes include:
    - a second mast-cell gene, TPSB2 or KIT next to CPA3 (mast cells are 185 of 120,164 cells);
    - both calprotectin genes, S100A8 and S100A9;
    - TAGLN next to ACTA2.
  - At 16 genes, neither hybrid nor SepSolve picks the mast pair or the calprotectin pair in any fold.
- **On C the extra cuts cost little.** Frozen re-cuts even more there (3.7-3.9 times per split pair at 16 genes, against
  2.6-2.8 for hybrid). It also serves the 2 unsplit pairs worse than hybrid: 49-73% of their best sharpness, against
  100%. Yet it leads hybrid at 16 and 32 genes.
  - So the cost of second cuts seems to grow with the share of pairs no gene splits: 12-20% on P, 2% on C.
- **Where hybrid wins, its genes are pure single cover.**
  - At P 16 genes and C 8 genes, all of hybrid's genes come from its pair cover (16 of 16 and 8 of 8), and it leads
    frozen by 0.044 and 0.038.
  - Where the cover finishes and markers fill the rest (C at 16 and 32 genes with 12-13 cover genes, P at 32), frozen
    ties or leads.
  - In the mouse MERFISH test, hybrid led at 16 genes on all 3 folds, by 0.010 to 0.015.
- **Hybrid's cover differs from frozen's in three ways**, and this test does not separate them:
  - it counts type pairs, not cells;
  - it pays nothing for a second cut;
  - ~~a pair that no gene splits at D ≥ 0.7 counts as covered by its best gene. Frozen gives such pairs nothing.~~
    **Wrong: frozen uses the same floor (see the correction below).**
- **The same family as queue item 18**, where both CD4 clones were picked in every Treg fold of the protein audit.
- **Label caveat.** P's labels come from clustering the same 314 genes, which may favour methods that spread over graded
  states. On C, whose labels come from an independent reference, frozen beats SepSolve at 16 genes on every fold and
  loses at 8.

**Next (proposals, not run; each would be registered first).**
- **Let frozen see unsplit pairs.** ~~Give each pair the threshold min(0.7, its best D), the rule hybrid's cover
  already uses.~~ **Moot: frozen already does this (see the correction below).** Or credit second cuts only after first
  cuts converge, the intent of "converge, then tighten".
  - P and C suggested this, so test it on data that did not: the earlier atlases, mouse MERFISH, the Levine cytometry
    and HIPC protein data, and one new human dataset.
- **Report the share of unsplit pairs** in ProofPanel's output, as a warning that tells the user when knife cuts will
  under-serve graded states.
- **Queue item 18 (clone groups)**, extended from antibody clones to co-expressed genes.
- **The default.** Hybrid met the registered rule here and failed it in cytometry. The author's decision.

## Decision and correction (12 December 2026)

**Decision: hold.** The claude.ai session of 12 December, passed on by the author, decided:
- frozen stays the default in code, and hybrid becomes an option flag;
- the reason given: the hybrid rule was registered for "the next fresh test", which was cytometry, and cytometry said
  no. Plaque said yes and SEA-AD (internal) said no. One pass against two fails is not enough, and switching now would
  mean picking the rule's outcome after seeing both results.
- So the registered consequence above ("hybrid replaces frozen as the default") is not carried out. The conflict
  stands as recorded.
- The plaque loss to SepSolve counts against every claim (see the README).

**Correction to "What the run suggests" (my error).** Three passages above are struck through.
- **What was wrong.** They say frozen's objective gives a pair with no gene at D ≥ 0.7 nothing. It does not.
  - ProofPanel has a floor (proofpanel.py: `ok = D >= min(delta, D.max())`, "the bluntest pair keeps its best cuts").
  - Such a pair is cut by its best gene at full credit: the same rule hybrid's pair cover uses.
  - I wrote the reading from the module docstring's first lines without reading the constructor.
  - The same error is in the Outcome commit's message (d22d378) and in the docstring of `human_after_pairs.py`. That
    script's numbers stand.
- **What the replay shows instead.** Source: [`human_after_gains.py`](human_after_gains.py) and
  [`human_after_gains.log`](human_after_gains.log), after the run and not registered. The replay reproduces all six
  committed 16-gene panels exactly.
  - **Second cuts bought the duplicates.** On every plaque fold, frozen's second mast-cell gene (TPSB2 on folds 0 and
    1, KIT on fold 2) and S100A8 earned 86-94% of their gain from second cuts: 3.9-6.0 units at picks 12-15.
  - **The unsplit pairs do get credit; they lost to second cuts.** At those picks, the best first-cut gain any gene
    could get from them was 3.2-4.7 units. On fold 1, TRAC (4.59) came one pick after TPSB2 (4.61).
  - **The weights explain it.** Each ordered pair carries weight 1. A class that is cut away from every other class,
    such as mast cells, is in 30 ordered pairs (15 on each side), so a second cut on it can earn up to about half of
    that again. An unsplit pair is 2 ordered pairs, and only its best gene can cut it.
  - **SEA-AD has the same second cuts.** Second-cut credit is also a large share of many picks there (LAMP5 at pick 3:
    24 of its 40 units). But its two unsplit pairs offer only 1.5-1.6 units, so second cuts have little to crowd out.
  - **Phase 2 never started** within 16 genes on any fold. The duplicates come from phase 1's half credit for a second
    cut.
- **The corrected reading.** Frozen's slots drift to second cuts on classes already cut away from every other class.
  That costs accuracy where many pairs are graded (plaque) and little where few are (SEA-AD).
- **What still stands.** The README and queue item 7 say only that 12-20% of plaque's pairs have no sharply separating
  gene, which is true.
