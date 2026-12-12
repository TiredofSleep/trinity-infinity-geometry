# Preregistration (12 December 2026): capping second cuts on small, finished classes

**Status: WITHDRAWN on 12 December 2026 (amendment A1), before any test file was read. Registered (design) the same day.**
- **No code yet.** No code for the fix had been written.
- **No test data yet.** No file of the test dataset had been chosen or read.
- **Fixed now:**
  - the candidate fix and its two thresholds;
  - the rule that picks the test dataset;
  - the methods;
  - the verdicts and the kill.
- **Named later:** the test dataset, by applying the rule below to metadata only. It is recorded in a dated amendment
  before anything is downloaded, and downloading needs the author's yes.
- **Development data:** plaque and SEA-AD (the human spatial test) may be used to build and check the code. They are
  reported as development data only.

## Why

- **The problem.** In the human spatial test ([Outcome](../spatial_human/PREREG_2026-12-11_human_spatial.md), d22d378),
  SepSolve beat frozen on carotid plaque by 0.023 at 8 genes and 0.063 at 16, under all three classifiers.
- **The mechanism, as corrected on 12 December (e1cb201).**
  - Frozen's slots drift to second cuts on classes that are already cut away from every other class.
  - On every plaque fold, frozen's second mast-cell gene (TPSB2 or KIT) and S100A8 earned 86-94% of their gain from
    second cuts. That beat the best first-cut gain any gene could get from the pairs with no sharp gene (3.2-4.7
    units).
  - The reason is the weights. Every ordered class pair carries weight 1, so a class cut away from all 15 others is in
    30 ordered pairs. A second cut on it earns up to about half of that again.
- **The two options.** The claude.ai session of 12 December asked for a registered fix and named two:
  - (a) soft cuts: for pairs whose best gene falls below δ, credit the best available cut, scaled by its D;
  - (b) a class-size cap: stop second-cut credit for a class once its first cut is complete and the class is small.
- **(a) is not registered.**
  - ProofPanel already credits each such pair's best gene at full credit, through its floor (proofpanel.py:
    `ok = D >= min(delta, D.max())`).
  - The "zero credit" premise came from my Outcome text, which was wrong.
  - Scaling that credit by D would lower it, and slots would drift further toward second cuts.
- **(b) is registered,** because it targets what the replay shows.

## The candidate: the cap, defined

**Frozen today** (ProofPanel 0.3.0, `select(n, exact_up_to=0)`; unchanged by this test):
- **Items.** An item is (i, B): sample i of class A against another class B. Each ordered pair (A, B) carries total
  weight 1, split equally over A's samples.
- **Cuts.** A measurement cuts item (i, B) when both hold:
  - its knife for (A, B) is sharp enough: D ≥ min(δ, the pair's best D), with δ = 0.7;
  - sample i lies on A's side of the knife.
- **Phase 1.** A first cut on an item earns its weight, a second cut half of it, and later cuts nothing.
- **Phase 2.** It starts once the best phase-1 gain falls below 1% of the total weight. Each cut then earns the weight
  times 0.5 to the power of the cuts already made.

**The cap** (a flag on `select`, off by default; only these three definitions are new):
- **Small class.** A class with fewer samples than half the median class size, in the data given to ProofPanel (here
  the selection subsample, at most 500 cells per type).
- **A class's items.** Every item of an ordered pair that involves the class, on either side: (i, B) with i in the
  class, and (j, A) with j in another class.
- **Finished.** At least 90% of the weight of the class's cuttable items has at least one cut on the panel so far. An
  item is cuttable if some candidate cuts it. The check is repeated after every pick.

**The rule.**
- Once a small class is finished, further cuts on its items earn nothing, in both phases.
- An item that involves a finished small class earns nothing more, whichever side the class is on.
- Nothing else changes: first-cut credit, the floor, δ, the 1% switch, the greedy, and the exact step (off).
- If no class is small, or no small class finishes, the fix picks exactly frozen's panel.

**Certificate.** Frozen's LP bound (on the uncapped phase-1 objective) bounds the phase-1 value of any panel. The fix's
ratio to that bound is recorded only: the fix gives up some phase-1 value to spread its picks, so its ratio may be lower
than frozen's.

**Unit tests**, written with the code:
1. the fix equals frozen when no class is small;
2. after a small class finishes, no further pick gains credit from its items;
3. the default `select` is unchanged.

## Development (plaque and SEA-AD; development data only)

- **What runs.** The fix runs on the 6 folds of the human spatial test at 8, 16 and 32 genes, scored as there (LR, RF,
  kNN).
- **What is recorded:**
  - fix - frozen, fix - hybrid and fix - SepSolve;
  - which classes were small;
  - the pick at which each small class finished;
  - the genes that changed.
- **No verdict is read** on these data, and nothing is tuned.
- **Before any test data.** The development numbers go to the author before the download question.
- **Changes.** Any change to the definitions (for example, if the cap never takes effect on development data) is a
  dated amendment, made before any test file is read, and it quotes the development numbers that prompted it.

## The test dataset: the rule (fixed now; applied to metadata only)

**Requirements.** All must hold, judged from repository pages, papers and metadata, never from a data file:
1. Human tissue, measured cell by cell: imaging spatial transcriptomics (Xenium, MERSCOPE or MERFISH, CosMx) or
   single-cell or single-nucleus RNA-seq.
2. Raw counts per cell.
3. Cell labels from the authors or a consortium, at a level with at least 12 types. At least two of them must be states
   of one lineage: fibroblasts; smooth-muscle cells or pericytes; or myeloid cells (macrophages, monocytes, dendritic
   cells).
4. At least 3 donors, with a donor ID for every cell.
5. An open licence: CC0, CC BY, or public domain. Not noncommercial, not gated, not custom terms of use.
6. Not used before in this repository. That excludes plaque, SEA-AD, the mouse MERFISH, the three atlases, PBMC3k,
   Levine and Hao.
7. At most 5 GB to download.

**Search.**
- Sources, in this order:
  - CZ CELLxGENE Discover;
  - Zenodo;
  - 10x Genomics datasets;
  - Vizgen and NanoString public data;
  - GEO and ArrayExpress.
- Search terms combine "human" with a lineage word (fibroblast, smooth muscle, pericyte, macrophage, myeloid) and a
  method word (Xenium, MERFISH, MERSCOPE, CosMx, spatial, single-cell).

**Choice.**
- Among datasets that meet all seven requirements, order them by:
  - imaging spatial before RNA-seq;
  - then more donors;
  - then more cells.
- The first is the test set.
- The amendment lists every candidate considered and the first requirement each one failed.
- **Label level.** The coarsest author level with at least 12 types.

## Protocol on the test dataset

As in the human spatial test ([`../spatial_human/`](../spatial_human/)), except where stated.
- **Draw and normalization.** Drawn once, at most 3,000 cells per type per donor (seed 20261212). Raw counts go through
  `normalize_total(1e4)` and `log1p`.
- **Folds.** `GroupKFold(3)` by donor. A type is kept if it has at least 15 training cells.
- **Selection.** On the subsample of at most 500 cells per type.
- **Candidates.**
  - Imaging data: every panel gene.
  - RNA-seq: the fold's 2,000 training HVGs (scanpy default), as in the atlas test.
- **Methods:**
  - the fix;
  - frozen;
  - hybrid, through the package's option flag;
  - SepSolve, with its own tuning as in the human spatial test;
  - SpaPROS, defaults, with a 3 h limit;
  - mRMR;
  - scGeneFit ('centers');
  - markers;
  - random, the mean of 5 draws.
- **Not run:** PhenotypeCover and the Johns Hopkins CellCover. Both trailed on every dataset so far, and the question
  here is SepSolve.
- **Sizes:** 8, 16 and 32 genes.
- **Scoring.** LR decides; RF and kNN are recorded. Classifiers train on at most 2,000 cells per type.

## Verdicts

- **F1 (primary; the kill).** Does the fix close the gap to SepSolve? LR, fold mean.
  - HELD: fix - SepSolve ≥ -0.005 at both 8 and 16 genes.
  - KILLED: anything else. The cap is then dropped as a fix.
  - NO GAP: frozen itself is already within 0.005 of SepSolve at both 8 and 16 genes. Then F1 is not read, and the test
    speaks only through F2.
- **F2.** Does the fix cost accuracy?
  - HELD: fix - frozen ≥ -0.005 at 8, 16 and 32 genes.
  - MISSED: anything else.
- **Uninformative.** If the fix's panels equal frozen's at 8 and 16 genes on every fold, F1 and F2 are not read, and
  this is reported.
- **Afterwards.** If F1 and F2 hold, the cap becomes a candidate default. The author decides, with the development and
  test numbers. If F1 is killed, the cap is dropped.

**Rivals (Claude Code):**
- **R15.** Frozen trails SepSolve by ≥ 0.02 at 16 genes on the test data. The plaque pattern recurs in tissue with
  continuous states.
- **R16.** fix - frozen ≥ +0.01 at 16 genes on the test data.

**Recorded:**
- the share of type pairs with no gene at D ≥ 0.7;
- the small classes, and the pick at which each finished;
- the genes that changed against frozen;
- the fix's ratio to frozen's LP bound;
- separators;
- RF and kNN;
- run times.

## Caveats, stated now

- **One fresh dataset.**
- **The thresholds are guesses fixed in advance.** "Half the median" and "90%" were chosen before looking at any data.
- **The cap is narrow.** It removes second-cut credit only on small classes. The replay showed second-cut credit is a
  large share of many picks in both development datasets (SEA-AD's LAMP5: 24 of its 40 units), so the cap may change
  little.
- **"Small" depends on the selection subsample's cap** of 500 cells per type.
- **Labels may come from clustering the same measurements,** as plaque's did.

## Scripts

None yet. They are written after this registration and smoke-tested on synthetic files before any test file is read.

## Development results (12 December 2026; development data only, no verdict)

Source: [`dev_cap.py`](dev_cap.py), [`dev_cap.log`](dev_cap.log), [`dev_cap.json`](dev_cap.json). The cap code was
committed (8eb33c1) before this run. The default `select` reproduced all 18 committed frozen panels, so the default is
unchanged on real data. No definition has been changed.

**What the cap did.**
- **Small classes.** On plaque: mast and plasma cells on every fold, plus modulated VSMCs on fold 2. On SEA-AD: two
  GABAergic types.
- **When they finished.** Mast and plasma cells finished after 3-6 picks. Other classes' markers cut most of their
  items before their own markers were picked.
- **Panels at 8 genes.** Unchanged on every plaque fold, and on 2 of 3 SEA-AD folds.
- **Panels at 16 genes.** One gene changed per fold. On plaque, the second mast-cell gene (TPSB2 or KIT) gave way to
  MYH11, CTSD or VIM. S100A8 next to S100A9, and TAGLN next to ACTA2, stayed.
- **Panels at 32 genes.** 2-4 genes changed.
- **Certificate.** The panel's value fell to 97.5-99.8% of frozen's LP bound.

**LR fold means (development data only).** "Gap to SepSolve" = fix minus SepSolve.

| Data | Genes | fix - frozen | Gap to SepSolve, fix | Gap to SepSolve, frozen | fix - hybrid |
|---|---|---|---|---|---|
| plaque | 8 | +0.000 | -0.023 | -0.023 | -0.004 |
| plaque | 16 | +0.021 | -0.042 | -0.063 | -0.023 |
| plaque | 32 | -0.006 | -0.028 | -0.022 | -0.007 |
| SEA-AD | 8 | -0.015 | -0.040 | -0.026 | -0.053 |
| SEA-AD | 16 | -0.010 | +0.005 | +0.015 | -0.001 |
| SEA-AD | 32 | -0.009 | -0.011 | -0.002 | +0.006 |

- **Per-fold LR, fix - frozen.**
  - Plaque at 16 genes: +0.010, +0.015, +0.038.
  - SEA-AD at 8 genes: -0.045 on fold 0 (two genes changed); 0 on the other two folds.
- **RF and kNN agree.** On plaque at 16 genes, fix - frozen is +0.015 and +0.016; the fix is still 0.042 and 0.048
  behind SepSolve.

**Reading (not a verdict).**
- **F1 would fail on the data that suggested the fix.** On plaque the cap closes about a third of the 16-gene gap to
  SepSolve (from -0.063 to -0.042) and none of the 8-gene gap, because it changes no 8-gene panel.
- **F2 would miss on SEA-AD,** at all three sizes.
- **The 8-gene loss is elsewhere.** Frozen's 8-gene panels sit at its own LP bound (ratio 1.0000), so that loss is not
  a greedy or second-cut artefact. It is what the coverage objective asks for.
- **What next is the author's decision,** before any test file is read: run the registered test as it stands, or
  register a different candidate by amendment.

## Amendments

**A1 (12 December 2026): the cap is WITHDRAWN, before any test file was read.**
- **Decision.** The author, via the claude.ai session of 12 December, decided not to run the fresh test with the cap.
- **Reason.** The development data show the cap cannot touch the 8-gene loss, because the objective is the cause, not
  the greedy. Frozen's 8-gene plaque panels already sit at their own LP bound, and the cap changed none of them.
  Fresh datasets are scarce, so none is spent on a candidate expected to fail.
- **Why it is legitimate.** No fresh data had been read: the test dataset had been neither chosen nor downloaded.
- **What carries over.** The dataset rule and the protocol carry over, unchanged, to the replacement candidate:
  graded accumulation ([`../graded/PREREG_2026-12-12_graded_accumulation.md`](../graded/PREREG_2026-12-12_graded_accumulation.md)).
  R15 carries over with them.
- **What is void.** F1, F2 and R16.
- **The code.** The cap is removed from the package. It stays in history at 8eb33c1, where `dev_cap.py` runs.
