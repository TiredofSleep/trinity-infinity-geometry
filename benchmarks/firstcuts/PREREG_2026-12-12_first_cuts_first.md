# Preregistration (12 December 2026): first cuts first

**Status (12 December 2026): done. On the fresh skin test G1 KILLED the candidate (candidate - SepSolve -0.0105 at 8 genes); G2 and C6 HELD. The candidate is dropped; frozen stays the default. Removed from the package in 0.3.4 (tag first-cuts-tested).** Before that: NR1 and NR2 HELD; plaque showed the development kill condition; the author approved the fresh test (A1); A2 and the skin code were committed (32cc80b) before any skin expression value was read. Registered (design) the same day. It is the third candidate for the plaque loss to SepSolve.
- **The earlier candidates.** The second-cut cap was withdrawn before its test. Graded accumulation was rejected by its
  mouse MERFISH non-regression check (16c5b0c).
- **No code yet.** No code for this candidate had been written.
- **No test data read for accuracy before the code.** The fresh test data was downloaded and checked; no expression
  value was read until the skin code and A2 were committed (32cc80b).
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
- **Candidates:** all 562 panel genes. *Changed by A2, before any expression value was read: the 434 genes on both
  of the atlas's gene panels.*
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

## Development results and status (12 December 2026)

**Status: NR1 and NR2 HELD. Plaque development shows the kill condition.** By the registration, the numbers go to the
author before the fresh test, and the author decides. The fresh data stays unread.

**Provenance.**
- **Source:** [`dev_firstcuts.py`](dev_firstcuts.py), committed (4da3f1f) after the code (a29da3a) and before any of
  its numbers.
- **Logs:** `dev_firstcuts_{cyto,mouse,human,summary}.log`, with the matching `.json`.
- **One fix after a crash (874168f).** The human part stopped at plaque fold 0, 32 genes, because the human test stored
  no LP bound at 32 genes. It now records n/a for that one ratio. No rule, panel or score changed. The part was rerun
  from the start, and it reproduced the fold-0 numbers printed before the crash.
- **The default is unchanged.** It reproduced every committed frozen panel and objective value: cytometry 8, mouse 6,
  plaque and SEA-AD 18.

**NR1, cytometry: HELD, with a gain.**
- Levine_32dim has no floor pairs, so every change comes from stage A skipping second cuts.

| Markers | candidate - frozen | by fold |
|---|---|---|
| 4 | +0.031 | +0.128, -0.066 |
| 6 | +0.039 | +0.078, +0.000 |
| 8 | +0.075 | +0.099, +0.052 |
| 12 | -0.000 | -0.000, -0.000 (same panels) |

- **Margins over the rivals** (candidate - rival at 4/6/8/12):
  - markers +0.256/+0.254/+0.269/+0.036;
  - SepSolve +0.159/+0.315/+0.455/+0.363;
  - mRMR -0.033/+0.030/+0.118/+0.066 (frozen trailed mRMR at 4 and 6; the candidate trails only at 4);
  - PhenotypeCover +0.143/+0.165/+0.244/+0.014;
  - the Johns Hopkins CellCover +0.077/+0.112/+0.246/+0.007;
  - SCMER +0.136/+0.116/+0.167/+0.114.
- **Certificates** (first-cut coverage, LP bound): 96.8-100%. Each LP took under a second.
- **First-cut coverage at 8 markers:** 0.998 and 0.997, against frozen's 0.977 and 0.987.

**NR2, mouse MERFISH: HELD.**
- **8 genes:** -0.005 (folds +0.004, -0.012, -0.006).
- **16 genes:** +0.006 (folds -0.002, +0.007, +0.014).
- **Other classifiers:** RF -0.008 / +0.004; kNN -0.004 / +0.003.
- **Panels:** one or two genes changed in each.
- **Certificates:** online bound only, since the LP was not tried at this scale. 89.3-90.1% at 8 genes and 92.3-93.0%
  at 16. Frozen's own panels score the same on that bound.

**Plaque (development only).** LR fold means:

| Genes | candidate | - frozen | - hybrid | - SepSolve | - SpaPROS |
|---|---|---|---|---|---|
| 8 | 0.417 | -0.000 | -0.004 | -0.023 | +0.011 |
| 16 | 0.590 | +0.042 | -0.002 | -0.020 | +0.008 |
| 32 | 0.647 | -0.003 | -0.004 | -0.025 | -0.029 |

- **At 16 genes, by fold:** +0.046, +0.029, +0.052 over frozen; -0.014, -0.034, -0.013 against SepSolve.
  - RF: +0.042 over frozen, -0.015 against SepSolve.
  - kNN: +0.027 and -0.037.
- **What changed.**
  - **8 genes:** no panel changed. Frozen's first eight picks were first-cut picks already.
  - **16 genes:** every fold dropped its second mast-cell gene (TPSB2 or KIT), and two folds dropped S100A8. These are
    the duplicates the replay identified. In their place: COL18A1, TRAC, CTSD, VIM and MYH11.
  - **32 genes:** panels identical to frozen's.

**SEA-AD (development only; internal).**

| Genes | - frozen | - SepSolve |
|---|---|---|
| 8 | +0.035 | +0.009 |
| 16 | +0.001 | +0.016 |
| 32 | +0.001 | -0.001 |

**Certificates on plaque and SEA-AD:** 97.3-100%, almost all on the LP bound (each LP under 10 s). Two 32-gene panels
used the online bound, both at 100%.

**My rivals.**
- **R19: HELD.** No second mast-cell gene in the 16-gene plaque panel on 3 of 3 folds.
- **R20: HELD.** +0.042 over frozen at 16 genes.
- **R21: HELD.** Still trails SepSolve by 0.023 at 8 genes.

**The development kill condition: shown** (-0.023 at 8 genes, -0.020 at 16).

**D1:** no pair at r ≥ 0.8 or with the same target in any panel (cytometry, mouse, plaque, SEA-AD), for every method.

**Reading (not a verdict).**
- **The mechanism is confirmed where it acts.** At 16 genes on plaque, stage A removed exactly the second-cut
  purchases. The gap to SepSolve fell from 0.063 to 0.020.
- **The 8-gene loss stands, as the caveat said.** The remaining 0.023 there is not caused by second cuts.
- **Cytometry, the lead claim, improves at 4-8 markers.**
- **Risk to C6 on the fresh data: small.** On mouse, the scale nearest the skin data, the online bound alone
  certifies only 89-93%, below 95%. But the LP finishes quickly at that scale (`lp_feasibility.py`, not registered;
  fold 0, no accuracy):
  - 532,884 items merge to 95,236 distinct patterns (1,552,573 nonzeros);
  - the LP took 56 s at 8 genes and 22 s at 16, against its 60-minute limit;
  - its certificates were 99.4% and 98.7%; peak memory 4.5 GB.

## Fresh test results (12 December 2026)

**G1 KILLED, so the candidate is dropped and frozen stays the default.** G2 HELD and C6 HELD; the uninformative clause
did not apply; R15 (mine) MISSED. The code is 32cc80b (with A2), run the same afternoon.

**The data.** 797,350 cells drawn: 45 types, 22 donors, 434 genes (A2). A2's check came back clean: no panel-only gene
has a nonzero count in any cell of the other panel. Each fold tests about 265,000 cells from 7 or 8 held-out donors;
the classifiers train on about 85,000.

**Balanced accuracy (LR, fold means; chance is 0.022 with 45 types):**

| Genes | candidate | frozen | hybrid | SepSolve | SpaPROS | mRMR | scGeneFit | markers | random |
|---|---|---|---|---|---|---|---|---|---|
| 8 | 0.179 | 0.181 | 0.179 | 0.190 | 0.176 | 0.174 | 0.181 | 0.119 | 0.071 |
| 16 | 0.305 | 0.307 | 0.305 | 0.310 | 0.293 | 0.268 | 0.282 | 0.210 | 0.109 |
| 32 | 0.440 | 0.440 | 0.450 | 0.451 | 0.451 | 0.382 | 0.357 | 0.401 | 0.180 |

**Verdicts:**
- **G1: KILLED.** Candidate - SepSolve: -0.0105 at 8 genes (folds -0.018, -0.016, +0.003) and -0.0045 at 16 (-0.014,
  -0.001, +0.001). The 8-gene result alone fails.
- **G2: HELD.** Candidate - frozen: -0.002 at 8 and at 16 genes (folds +0.000, -0.008, +0.003; -0.007, -0.000,
  +0.000).
- **C6: HELD.** 100.0% at 8 and 16 genes on every fold, on the LP bound. Each LP took under a second: the 990,000
  items merge to 387-971 patterns.
- **Uninformative: no.** One or two genes changed on each fold at 8 or 16 genes:
  - fold 0: 16 genes, G0S2 -> KLK7;
  - fold 1: 8 genes, C1R and IRF8 -> S100A8 and CD207; 16 genes, G0S2 -> CCR7;
  - fold 2: 8 genes, KRT75 -> KRT79.

  The 32-gene panels are frozen's on every fold.
- **R15 (mine): MISSED.** Frozen trails SepSolve by 0.002 at 16 genes, not by 0.02.

**Recorded, not decisive:**
- **RF and kNN.** Candidate - SepSolve: RF -0.004 at 8 genes and -0.007 at 16; kNN +0.002 and -0.004. Candidate -
  frozen stays within 0.003 either way under every classifier and size.
- **Stage A** ran through all 8 and all 16 picks on every fold (and 24-25 of the 32).
- **Where the default finishes.** Frozen's panels reach 100.0% of the default's LP bound at 8 and 16 genes on every
  fold, so the default greedy is provably optimal here. The candidate's panels reach 98.9-100%.
- **D1:** no pair at r >= 0.8 in any panel, for every method.
- **Cost.** Panels took about 30 s per fold; SpaPROS 32-43 min per run; scoring 37-42 min per fold at a peak of 9-10 GB
  (the random forests), so at most two folds were scored at a time.

**What it says:**
- **The kill is frozen's gap, not first cuts.** The candidate is within 0.002 of frozen here, and frozen itself trails
  SepSolve by 0.009 at 8 genes.
- **The registered caveat came true.** "The 8-gene loss may stand." On skin almost every item is cut by at most one or
  two genes (cover density 0.28-0.35%; 528-728 of the 1,980 ordered pairs are floor pairs). So the default's first
  picks are already first-cut picks, and the candidate changed one or two genes.
- **Skin's gap to SepSolve is small.** Frozen - SepSolve is -0.009, -0.002 and -0.011 at 8, 16 and 32 genes. On
  plaque it was -0.023, -0.062 and -0.022.
- **The task is hard.** The best 8-gene panel reaches 0.19 balanced accuracy over 45 detailed types.

**Next (as registered):** the candidate is dropped and frozen stays the default. `first_cuts=True` stays in 0.3.3 as
the tested code, marked as killed in the README and the docstring; whether to remove it is the author's call.

**The author's decision (12 December 2026, after the results):** remove it, as graded was removed. Done in 0.3.4: the
library code is line-for-line 0.3.1's again, and the tested code is the git tag `first-cuts-tested` (the commit
before the removal; its library differs from 32cc80b, where the skin test ran, only in docstrings and comments).
The scripts here that call the option (dev_firstcuts.py, lp_feasibility.py, skin_panels.py, and skin_lib.py's
default_lp_merged) run at that tag.
- **Not a claim: the development gain in cytometry.** On the development rerun (NR1, Levine_32dim) the candidate led
  frozen by +0.031, +0.039 and +0.075 at 4, 6 and 8 markers (0.000 at 12). That is development data and cannot be
  claimed. If first cuts are ever revisited, it is as a new registration on fresh cytometry data, not by reviving this
  one.

## Amendments

**A1 (12 December 2026): the author's decision on the fresh test.** The development kill condition showed on plaque
(above). The author decided, in chat, before any skin code was written or any skin expression value read: "yes, run
the fresh skin test". The verdicts, protocol and dataset are unchanged.

**A2 (12 December 2026): the candidate genes are the 434 measured in every cell.** Made while writing the loader,
from the file's metadata (`var['gene_panel']`, `obs['gene_panel']`), before any skin expression value was read and
before any skin accuracy existed. The author approved it in chat, also before any skin expression value was read:
"ok, go ahead with A2".
- **What the metadata shows.** The atlas was measured with two gene panels. 434 genes are on both. 62 are only on
  NSv1, the panel of 6 donors (382,605 kept cells); 66 are only on NSv2, the panel of the other 16 donors (703,207
  kept cells). No donor was measured with both.
- **Why it matters.** A gene a cell's panel did not measure reads as zero in that cell. The folds hold out donors of
  both panels, so such a gene could sort types by which donors carry them, in selection and in scoring alike. That
  would test the atlas's two panels, not the methods.
- **The change.** "Candidates: all 562 panel genes" becomes "the 434 genes on both panels". `normalize_total` runs
  on the same 434 genes, so every cell's total counts the same genes.
- **Unchanged.** The draw (it uses labels and donors only), the folds, the methods, the sizes, the scoring and every
  verdict.
- **A check, recorded when the data loads:** the number of nonzero counts each panel-only gene has in the other
  panel's drawn cells (expected: none).
- **The code**, committed with this amendment: `skin_lib.py` (loader; `--genes=all` keeps the 562 and is not the
  registered test), `skin_panels.py`, `skin_outside.py`, `skin_score.py`, `skin_summary.py`.
