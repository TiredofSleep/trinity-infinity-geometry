# Preregistration (12 December 2026): first cuts first

**Status: REGISTERED (design) on 12 December 2026.** It is the third candidate for the plaque loss to SepSolve.
- **The earlier candidates.** The second-cut cap was withdrawn before its test. Graded accumulation was rejected by its
  mouse MERFISH non-regression check (16c5b0c).
- **No code yet.** No code for this candidate had been written.
- **No test data read for accuracy.** The fresh test data has been downloaded and checked, but no expression value
  has been read.
- **The author's decisions** (in chat, 12 December): "yes, third candidate; detailed labels, drop Doublet and
  Unknown".
- **Carried over unchanged from the graded registration** (`../graded/PREREG_2026-12-12_graded_accumulation.md`):
  - the verdicts (G1 kill against SepSolve, G2, C6);
  - the non-regression reruns (NR1, NR2) and the order of work;
  - the D1 near-duplicate check;
  - the test dataset (its A1).

## Why

**The mechanism** (replay `../spatial_human/human_after_gains.py`).
- Frozen's slots drift to second cuts on classes already cut away from every other class.
- On plaque, the second mast-cell gene and S100A8 earned 86-94% of their gain from second cuts. That outbid the first
  cuts still available on graded pairs (3.2-4.7 units).

**Both earlier candidates left that credit in place.**
- SepSolve's LP gives a pair nothing more once it is separated past its threshold, for every pair.
- This candidate removes second-cut credit for as long as real first cuts remain anywhere.

## The candidate, defined

**Frozen is unchanged** (ProofPanel, `select(n, exact_up_to=0)`):
- the knives, items and weights (each ordered pair weighs 1);
- the floor (a pair with no gene at D ≥ δ is cut by its best gene);
- the cuts e ∈ {0, 1}, an item's count c, and its value w · (1[c ≥ 1] + ½ · 1[c ≥ 2]);
- **phase 1:** a cut earns w if it is the item's first and w/2 if its second. Phase 2 starts once the best phase-1 gain
  falls below 1% of the total item weight W;
- **phase 2:** a cut earns w · ½^c.

**The candidate adds one stage before phase 1.**
- **Stage A, first cuts only.** A gene's gain is the weight of the items it would cut for the first time (c = 0).
  Second cuts earn nothing. Stage A lasts while its best gain is at least 1% of W.
- **Then frozen's phase 1, exactly.** First cuts earn 1 and second cuts ½, until its best gain falls below 1% of W.
- **Then frozen's phase 2.**
- **Nothing else changes:** δ = 0.7, the floor, the knives, the items and weights, and the exact step (off).

**In words.** No item earns second-cut credit while some gene can still add first cuts worth 1% of the total weight.

**Why the threshold.** The samples of a pair straddle every knife, so a pair's items are never all cut. "Every pair
has its first cut" is therefore made operational by the threshold frozen already uses to say first cuts have
converged. It is not tuned.

**In the package.**
- `select(n, first_cuts=True)`, off by default. It cannot be combined with `hybrid=True`.
- The default and the hybrid option are untouched.
- The rejected graded option is removed from the package when this code is added. It stays in history at 101ef35.

## The certificate (C6)

**What it certifies.** First-cut coverage, F(P) = Σ_items w · 1[c ≥ 1], which stage A maximizes.

**Bound 1: the LP.**
- max Σ w z, subject to:
  - z ≤ 1;
  - z ≤ Σ_g e_g x_g;
  - Σ x_g ≤ n;
  - x in [0, 1].
- **Merging is exact.** Items with identical cut patterns are merged, with their weights summed. Identical constraints
  give identical z at the optimum, so the LP's optimum does not change.
- **Time limit:** 60 minutes per panel.

**Bound 2: always computed.** F(P) plus the sum of the n largest first-cut gains any single gene would add to P.
- It is valid because first-cut coverage is monotone and submodular (Nemhauser, Wolsey and Fisher 1978; the "online
  bound" of Leskovec et al. 2007).

**The certificate.** F(P) divided by the smaller of the bounds computed, reporting which was used.

**Rule (C6, fresh data).**
- HELD: the certificate is at least 95% at 8 and 16 genes on every fold.
- MISSED: anything else. The candidate cannot become the default.

**Also recorded:**
- the ratio on frozen's own objective, through frozen's LP, where it finishes;
- both panels' first-cut coverage.

## Order of work (as registered for graded accumulation)

1. This registration (no code).
2. The code and its unit tests, committed. The tests:
   - the default is unchanged (against a copy of 0.3.0's greedy);
   - the candidate matches an independent reference written from this text;
   - on the plaque-like toy (two clean markers for a small, distinct class and one graded pair), the default buys the
     small class's second marker and the candidate does not;
   - merging items leaves the LP's optimum unchanged;
   - both bounds are at least the best value of every panel of the size, by brute force on a small toy.
3. Development reruns (below), in this order: NR1 (cytometry), NR2 (mouse MERFISH), then plaque and SEA-AD.
   - **If NR1 or NR2 rejects the candidate, work stops there.** The later reruns are not run unless the author asks for
     them, and the fresh skin test is not run.
   - The author settled this in chat on 12 December, before any code: "if the cytometry or mouse MERFISH rerun falls
     more than 0.01 below frozen, stop there and don't run the fresh skin test. Cytometry is the lead claim, so it has
     to hold."
4. The fresh test runs only if NR1 and NR2 hold.
   - **If either rejects the candidate,** the fresh data stays unread.
   - **If plaque development shows the kill condition** (the candidate trailing SepSolve by more than 0.005 at 8 or
     16 genes), the numbers go to the author first, and the author decides.

## Development reruns

**NR1: cytometry (decisive).**
- **Protocol.** Levine_32dim, as in its registration; budgets 4, 6, 8 and 12; LR fold mean.
- **Rule.** The candidate is rejected if it falls more than 0.01 below frozen at any budget.
- **Recorded:** its margins over the cytometry rivals.

**NR2: mouse MERFISH (decisive).**
- **Protocol.** Zhuang, 3 held-out mice; LR fold mean.
- **Rule.** The candidate is rejected if it falls more than 0.01 below frozen at 8 or 16 genes.

**Plaque and SEA-AD (development only; recorded):**
- the candidate against frozen, hybrid, SepSolve and SpaPROS, at 8, 16 and 32 genes;
- the genes that changed;
- whether each 16-gene plaque panel holds a second mast-cell gene (TPSB2 or KIT next to CPA3);
- the pick at which stage A ended;
- the certificate.

**In every rerun:**
- **Frozen is checked.** It must reproduce its committed panels.
- **D1 is recorded:** pairs that target the same protein, or correlate at r ≥ 0.8 on the selection subsample.

## The test dataset

The Human Skin MERFISH Atlas (Zenodo 16795569, CC BY 4.0).
- **How it was picked.** By the registered rule; recorded in `../graded/PREREG_2026-12-12_graded_accumulation.md`,
  A1, with the search in `../graded/DATASET_SEARCH_2026-12-12.md`.
- **The file.** Downloaded on 12 December and verified (md5 `8d11329603920a3ec599a2bf6df3b9a6`): 1,201,886 cells,
  22 donors, 562 genes.

**The author's decisions of 12 December:**
- **Labels:** `cell_type.detailed`.
- **QC:** cells labelled "Doublet" (112,480) or "Unknown" (3,594) are dropped before the draw, which leaves 45 types.

## Protocol on the test dataset (carried over unchanged)

- **Draw and normalization.** Drawn once, at most 3,000 cells per type per donor (seed 20261212). Raw counts
  (`layers['counts']`) go through `normalize_total(1e4)` and `log1p`.
- **Folds.** `GroupKFold(3)` by donor. A type is kept if it has at least 15 training cells.
- **Selection.** On the subsample of at most 500 cells per type.
- **Candidates:** all 562 panel genes.
- **Methods:**
  - the candidate, `select(n, exact_up_to=0, first_cuts=True)`;
  - frozen;
  - hybrid;
  - SepSolve, with its own tuning;
  - SpaPROS, defaults, with a 3 h limit;
  - mRMR;
  - scGeneFit ('centers');
  - markers;
  - random, the mean of 5 draws.
- **Sizes:** 8, 16 and 32 genes.
- **Scoring.** LR decides; RF and kNN are recorded. Classifiers train on at most 2,000 cells per type.

## Verdicts on the fresh data (carried over)

- **G1 (primary; the kill).**
  - HELD: candidate - SepSolve ≥ -0.005 at both 8 and 16 genes (LR fold mean).
  - KILLED: anything else. The candidate is dropped.
- **G2.**
  - HELD: candidate - frozen ≥ -0.01 at 8 and 16 genes.
  - MISSED: anything else.
- **C6.** The certificate above, at ≥ 95%.
- **Uninformative.** If the candidate's panels equal frozen's, as gene sets, at 8 and 16 genes on every fold, nothing
  is read.
- **Afterwards.** Frozen stays the default unless G1, G2, C6, NR1 and NR2 all hold. Then the author decides.

**Rivals (Claude Code, stated before any code):**
- **R15** (carried over): frozen trails SepSolve by ≥ 0.02 at 16 genes on the fresh data.
- **R19:** on plaque (development), the candidate's 16-gene panels hold no second mast-cell gene on at least 2 of the
  3 folds.
- **R20:** on plaque (development), candidate - frozen ≥ +0.01 at 16 genes.
- **R21:** on plaque (development), the candidate still trails SepSolve by more than 0.005 at 8 genes. So the
  development hold applies, and the numbers go to the author before the fresh test.

## Caveats, stated now

- **The 8-gene loss may stand.** Frozen's first eight picks are mostly first-cut picks already, so the candidate may
  change little at 8 genes (R21).
- **Second cuts may carry real accuracy where frozen leads** (cytometry at 8-12 markers). NR1 protects that claim.
- **The 1% threshold decides when stage A ends.** It is frozen's own threshold, not tuned.
- **The certificate may miss for reasons of proof, not accuracy.**
  - It certifies first-cut coverage, not frozen's objective.
  - On the skin data (about 990,000 items before merging) the LP may not finish within 60 minutes.
  - Bound 2 may be loose at 8 genes.
  - So C6 may miss even if accuracy holds.
- **One fresh dataset,** with 45 types: more than any earlier imaging test.

## Amendments

None yet.
