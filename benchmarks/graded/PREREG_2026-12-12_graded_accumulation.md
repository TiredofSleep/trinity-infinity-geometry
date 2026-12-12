# Preregistration (12 December 2026): graded accumulation for pairs with no sharp gene

**Status: REGISTERED (design) on 12 December 2026.** It replaces the withdrawn second-cut cap
([`../second_cuts/PREREG_2026-12-12_second_cut_cap.md`](../second_cuts/PREREG_2026-12-12_second_cut_cap.md),
amendment A1).
- **No code yet.** No code for the candidate had been written.
- **No test data yet.** No file of the test dataset had been chosen or read.
- **Fixed now:**
  - the candidate's formula;
  - the certificate;
  - the non-regression reruns;
  - the verdicts and the kill;
  - the order in which things run;
  - a recorded check for near-duplicate genes.
- **Carried over unchanged from the withdrawn registration:** the rule that picks the test dataset, and the protocol.
- **Decided by:** the author, via the claude.ai session of 12 December. Claude Code wrote the precise formula, as asked.

## Why

- **The loss.** On carotid plaque, SepSolve beat frozen by 0.023 at 8 genes and 0.063 at 16, under all three
  classifiers (human spatial Outcome, d22d378).
- **The objective is the cause.** The cap's development run (06101bb) found that frozen's 8-gene panels sit at their
  own LP bound.
- **One place the objective falls short.** It handles the pairs that no gene splits at D ≥ δ ("floor pairs": 14-24 of
  plaque's 120 type pairs) with one all-or-nothing cut, by the pair's single best gene.
- **The candidate.** Let several weak genes add up for those pairs.

## The candidate: graded accumulation, defined

**What frozen does** (ProofPanel 0.3.1, `select(n, exact_up_to=0)`). These definitions are unchanged and shared.
- **Knives.** For an ordered class pair (A, B) and a gene g, the knife is the grid cut (32 quantiles, 2%-98%) where the
  share of A's samples above the cut differs most from the share of B's.
- **Sharpness.** D_g(A, B) is that largest difference.
- **A's side.** Above the cut if A's share above is the larger one, otherwise at or below it. (A, B) and (B, A) share
  the knife and D, with sides swapped.
- **Items.** An item is (i, B): sample i of class A against another class B. Its weight is w = 1/n_A, so each ordered
  pair's items carry total weight 1.
- **Sharp and floor pairs.** A pair is *sharp* if some gene has D ≥ δ (δ = 0.7). Otherwise it is a *floor* pair.
- **Frozen's cuts.** A gene cuts item (i, B) (e = 1) when D_g(A, B) ≥ min(δ, the pair's best D) and sample i is on A's
  side. Otherwise e = 0.
- **Scoring.** For a panel P, an item's count is c = Σ_{g∈P} e_g, and its value is w · (1[c ≥ 1] + ½ · 1[c ≥ 2]).
  - So on a floor pair only the best gene or genes cut, with full credit.
  - A floor item effectively never gets a second cut (ties aside).

**The candidate:**
- **Sharp pairs:** scored exactly as now.
- **Floor pairs:** every gene adds graded credit to an item. For item (i, B) with i in A:

  e_g(i, B) = (D_g(A, B) / δ) · s_g(i)

  Here s_g(i) = 1 if sample i lies on A's side of g's knife for (A, B), and 0 otherwise. Since every D_g < δ on a floor
  pair, each e_g is below 1. A gene at δ would give full credit.
- **A floor item's value** is w · min(1, Σ_{g∈P} e_g(i, B)).

**How this sits with the two levels:**
- A floor item has one level, the first-cut level, filled by accumulation and capped at 1.
- It has no second-cut level. Under frozen it effectively has none either.
- The maximum of the objective becomes 1.5 × (the weight of sharp items) + 1 × (the weight of floor items).
- **Unlike frozen,** a floor pair's best gene alone no longer gives full credit. It gives D_best / δ, and further genes
  add to it.

**Pair balance** (the optional normalization): nothing to add.
- Each ordered pair's items already carry equal total weight (1), so it is left out. One candidate.
- The imbalance found on plaque is elsewhere. One sharp gene for a distinct class cuts that class's items in all 30 of
  its ordered pairs, so a second cut on it earns across all of them.

**The greedy** (same procedure; the exact step off, as for frozen in every benchmark):
- **Phase 1.** A gene's gain is:
  - the sum over sharp items of w · [f(c + e_g) - f(c)], with f(c) = 1[c ≥ 1] + ½ · 1[c ≥ 2], as now;
  - plus the sum over floor items of w · [min(1, c + e_g) - min(1, c)].
- **The switch.** Phase 2 starts once the best phase-1 gain falls below 1% of the total item weight, as now.
- **Phase 2.** Sharp items earn w · ½^c per cut, as now. Floor items earn as in phase 1, so their total stays capped
  at 1.
- **The package.** `select(n, graded=True)`, off by default. It cannot be combined with `hybrid=True`. The default and
  the hybrid option are untouched.

## The certificate on the new objective

**The per-item LP.** It is frozen's LP with one change for floor items. Each gene has x_g in [0, 1], with Σ x_g ≤ n.
- **Sharp items,** as now: z1, z2 in [0, 1], with z1 + z2 ≤ Σ_g e_g x_g and z2 ≤ z1. Value w · (z1 + ½ z2).
- **Floor items:** z in [0, 1], with z ≤ Σ_g e_g x_g. Value w · z.
- **Why it is valid.** Any n-gene panel gives a feasible point whose objective equals the panel's value. So the LP
  optimum bounds every panel's value, on the candidate's own objective.
- **The certificate** is the candidate panel's value divided by that optimum.

**The coarse bound.** Floor items' rows are dense (every gene on an item's side has e > 0), so this LP is larger than
frozen's.
- **The bound.** Each floor ordered pair p's items are replaced by one variable Z_p, with Z_p ≤ 1 and
  Z_p ≤ Σ_g x_g Σ_{i∈p} w_i e_g(i).
- **Why it is valid.** Σ_i w_i min(1, c_i) ≤ min(Σ_i w_i, Σ_i w_i c_i). It is looser than the per-item LP, never
  tighter.
- **When it is used.** It is always computed (it is small). The per-item LP is run with a 30-minute limit.
- **What is reported.** The per-item certificate when that LP finishes, otherwise the coarse one, with which bound was
  used.

**Rule.**
- A panel is certified if either bound is computed.
- The candidate can become the default only if every one of its fresh-data panels at 8 and 16 genes is certified at
  95% or more (C6 below).
- If neither bound can be computed, the candidate is uncertified and cannot become the default.

## Order of work

1. This registration (no code).
2. The code and its unit tests, committed. The tests:
   - the default is unchanged (against a copy of 0.3.0's greedy);
   - with no floor pairs, the candidate equals the default;
   - floor credit accumulates and caps at 1, matching an independent reference written from this text;
   - both bounds are at least the value of the candidate's panel and of random panels, and the coarse bound is at
     least the per-item bound.
3. Development reruns (below): non-regression on cytometry and mouse MERFISH, and plaque and SEA-AD.
4. The fresh test runs only if NR1 and NR2 hold.
   - **If either rejects the candidate,** the fresh test is not run, and the fresh data stays unread for a later
     candidate.
   - **If plaque development already shows the kill condition** (the candidate trailing SepSolve by more than 0.005 at
     8 or 16 genes), the numbers go to the author first, and the author decides whether to run it.

## Development reruns (registered)

**NR1: cytometry (decisive).**
- **Protocol.** Levine_32dim, as in [`../cytometry/PREREG_2026-12-10_cytometry.md`](../cytometry/PREREG_2026-12-10_cytometry.md):
  - select on one donor, score on the other, both ways;
  - budgets 4, 6, 8 and 12;
  - LR balanced accuracy, mean over the two folds.
- **Rule.** The candidate is rejected if it falls more than 0.01 below frozen at any budget, even if it fixes plaque.
  Cytometry is the lead product claim.
- **Recorded:** its margins over the cytometry rivals, from the committed scores (markers, SepSolve, mRMR,
  PhenotypeCover, the Johns Hopkins CellCover, SCMER).

**NR2: mouse MERFISH (decisive).**
- **Protocol.** Zhuang whole brain, as in [`../spatial/PREREG_2026-12-08_spatial_heldout.md`](../spatial/PREREG_2026-12-08_spatial_heldout.md):
  3 held-out mice, LR fold mean.
- **Rule.** The candidate is rejected if it falls more than 0.01 below frozen at 8 or 16 genes.

**Plaque and SEA-AD (development data only; recorded, no verdict):**
- the candidate against frozen, hybrid, SepSolve and SpaPROS, at 8, 16 and 32 genes;
- the share of floor items' weight credited;
- the genes that changed.

**In every rerun:**
- **Frozen is checked.** It must reproduce its committed panels.
- **Same rules.** The candidate uses the same selection data, candidates and scoring as frozen did there.

## The test dataset: the rule (carried over unchanged from 12f31cb; applied to metadata only)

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
- **Label level.** The coarsest author level with at least 12 types.
- **The amendment.** It names the dataset and lists every candidate considered, with the first requirement each one
  failed. It is made before anything is downloaded.
- **The download.** The author approved downloading the files the search picks on 12 December. Reading accuracy on
  them waits for step 4 above.

## Protocol on the test dataset (carried over unchanged)

As in the human spatial test ([`../spatial_human/`](../spatial_human/)), except where stated.
- **Draw and normalization.** Drawn once, at most 3,000 cells per type per donor (seed 20261212). Raw counts go through
  `normalize_total(1e4)` and `log1p`.
- **Folds.** `GroupKFold(3)` by donor. A type is kept if it has at least 15 training cells.
- **Selection.** On the subsample of at most 500 cells per type.
- **Candidates.**
  - Imaging data: every panel gene.
  - RNA-seq: the fold's 2,000 training HVGs (scanpy default), as in the atlas test.
- **Methods:**
  - the candidate, `select(n, exact_up_to=0, graded=True)`;
  - frozen;
  - hybrid, through the package's option flag;
  - SepSolve, with its own tuning;
  - SpaPROS, defaults, with a 3 h limit;
  - mRMR;
  - scGeneFit ('centers');
  - markers;
  - random, the mean of 5 draws.
- **Sizes:** 8, 16 and 32 genes.
- **Scoring.** LR decides; RF and kNN are recorded. Classifiers train on at most 2,000 cells per type.

## Verdicts on the fresh data

- **G1 (primary; the kill).** Does the candidate close the gap to SepSolve?
  - HELD: candidate - SepSolve ≥ -0.005 at both 8 and 16 genes (LR fold mean).
  - KILLED: anything else. The candidate is dropped.
- **G2.** Does it cost accuracy?
  - HELD: candidate - frozen ≥ -0.01 at 8 and 16 genes. This is the non-regression tolerance, applied to the fresh
    data. Claude Code added it, so that a candidate that loses to frozen there cannot pass.
  - MISSED: anything else. It cannot become the default.
- **C6 (certificate).**
  - HELD: every candidate panel at 8 and 16 genes, on every fold, is certified at ≥ 95% on its own objective.
  - MISSED: anything else. It cannot become the default.
- **Uninformative.** If the candidate's panels equal frozen's at 8 and 16 genes on every fold, nothing is read.
- **Afterwards.** Frozen stays the default unless G1, G2, C6, NR1 and NR2 all hold. Then the author decides.

**Rivals (Claude Code, stated before any code):**
- **R15** (carried over unchanged): frozen trails SepSolve by ≥ 0.02 at 16 genes on the fresh data.
- **R17:** on plaque (development), the candidate's 8-gene panels equal frozen's on at least 2 of the 3 folds.
  Graded credit should not reach picks driven by large first cuts on sharp pairs.
- **R18:** on plaque (development), the candidate still trails SepSolve by more than 0.005 at 16 genes. The
  second-cut credit on sharp pairs, which the replay showed buying duplicates, is unchanged.

## Recorded check D1: near-duplicate measurements

This is the protein audit's defect (both CD4 clones picked in every Treg fold), which the author called the same
weighting problem. Recorded only; no verdict; nothing is fixed.

**Where it runs.** On every panel scored in this test (every method, size and fold; the development reruns and the
fresh data), and on the committed panels of the protein audit.

**What it counts.** For each panel, the number of pairs of its measurements that either:
1. target the same protein. This applies to antibody panels only: the names are equal once a trailing clone number is
   removed, as with CD4-1 and CD4-2;
2. or are near-duplicates: Pearson r ≥ 0.8 between their values on the selection subsample (the matrix the methods
   were given).

**What is reported:** the count, the pairs and each panel's highest r, per method and size.

## Caveats, stated now

- **The duplicates are not addressed.**
  - The candidate changes floor pairs only. The second-cut credit on sharp pairs, which bought plaque's duplicates, is
    unchanged by definition.
  - SepSolve's LP (`../prior_methods/competitors.py`) minimizes the summed shortfall of every pair's separation. So it
    gives any pair nothing once it is past its threshold.
- **Graded credit may draw fewer genes to floor pairs.** A floor pair's best gene alone now gives D/δ instead of full
  credit. Genes picked for other pairs add credit to floor items in passing. So the candidate may pick fewer genes for
  graded pairs than frozen, not more.
- **Every gene adds credit, weak ones included,** so a floor item can fill from many small contributions.
- **The certificate is harder.** The per-item LP is denser than frozen's, so the coarse bound may be what certifies,
  with lower ratios.
- **One fresh dataset.**
- **Fixed in advance:** δ = 0.7, 0.005, 0.01, 95%, r ≥ 0.8 and 30 minutes.

## Amendments

None yet.
