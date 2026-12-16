# Head-to-head: orthojump vs SpaPROS vs markers (2026-12-04)

Data: Baron pancreas (CAME sample data). Human: 10 types (>=15 cells), 4 donors. Mouse: 8 types, 2 donors.
Protocol: leave one donor out. HVGs (2000), genes and all selection on training donors only; score = balanced
accuracy on the unseen donor, logistic regression (LR) and random forest (RF). SpaPROS 0.1.6, default settings
(numpy 2 shim: np.in1d -> np.isin). Preregistration: PREDICTIONS_headtohead.md.

## Accuracy (mean over held-out donors)
| Size | Classifier | SpaPROS | markers | orthojump hybrid | ck-tree |
|---|---|---|---|---|---|
| human 8  | LR | 0.715 | 0.694 | 0.655 | 0.558 |
| human 8  | RF | 0.692 | 0.717 | 0.627 | 0.564 |
| human 16 | LR | 0.824 | 0.852 | 0.865 (wins 4/4 donors vs SpaPROS) | 0.825 |
| human 16 | RF | 0.812 | 0.818 | 0.820 (2/4) | 0.807 |
| mouse 16 | LR | 0.862 | 0.885 | 0.871 (2/2) | 0.864 |
| mouse 16 | RF | 0.887 | 0.914 | 0.868 (0/2) | 0.863 |
Per-donor spread at 8 genes is large (SpaPROS minus hybrid: -0.20 to +0.25).

## Certificates
Exact ILP (k = 1, 2, 3 separators per pair, delta 0.7) solved to proven optimality on all 18 training folds
(status 0, gap 0). The LP bound alone was within 1 gene in 17/18.

## Dropout (H5, exploratory)
Human: k=2 hybrid has smaller worst single-gene loss than markers at 12/16/24 (0.079 vs 0.101, 0.078 vs 0.085,
0.038 vs 0.061). Mouse: the reverse at 12/16. Mixed; not an edge.

## Verdicts
- H1 (hybrid within 0.02 of SpaPROS at >= 16): PASS (better with LR, tie/loss with RF).
- H2 (orthojump/ck beats markers and SpaPROS at tight budget): FAIL. At 8 genes SpaPROS and markers win.
- H3 (ck-tree beats flat hybrid with >= 15 types): UNTESTED (10 types max). On 10 types ck-tree loses at most sizes; dropped per preregistered rule for this data.
- H4 (certificate within 1 gene): PASS (17/18), and the ILP itself is provably optimal.
- H5: mixed.
- Product kill condition (SpaPROS wins everywhere AND certificate loose): NOT triggered.

## Honest reading
No accuracy edge. orthojump is at parity with SpaPROS at moderate panel sizes and loses at tight budgets;
a careful marker baseline matches both. The real distinct asset is the certificate, but it certifies the
minimum size of a pair-separation cover, a proxy for classification, not classification accuracy itself.
Small donor counts (6 folds total); SpaPROS run at defaults only.

## Cell-level knife cover (added 2026-12-04, Addendum 2)
v1 degenerate (opponent side ignored), retracted. v2 (gene counts only if its cut truly splits the pair):
| Size | cell-cover v2 | hybrid | markers | SpaPROS |
|---|---|---|---|---|
| human 8 (LR)  | 0.725 | 0.655 | 0.694 | 0.715 |
| human 16 (LR) | 0.858 | 0.865 | 0.852 | 0.824 |
| mouse 8 (LR)  | 0.820 | 0.697 | 0.828 | — |
| mouse 16 (LR) | 0.902 | 0.871 | 0.885 | 0.862 |
Verdicts: H6 FAIL narrowly (beats markers +0.031, SpaPROS only +0.010 at human 8). H7 mixed (mouse yes, human −0.007).
Kill not triggered. Best or within 0.01 of best in all four cells; per-donor spread still large (−0.075 to +0.095 vs markers at 8).
Caveat: v2 designed after seeing v1 fail (logic fix, no knob tuned on test). Max-coverage ILP certificate not yet computed. LR only.

## Certificate for cell cover (LP relaxation over all 2,000 candidate genes)
Greedy value / LP bound: 4 genes 0.95-1.00, 8 genes 0.97-0.99, 12 genes >= 0.984, 16 genes >= 0.999 (all 6 folds).
Exact ILP at 8 genes (60 s): proven optimal on mouse, gap <= 2% on human. ILP panels scored higher held-out accuracy
than greedy (human 8 LR 0.749 vs 0.725; mouse 0.850 vs 0.820): objective is aligned with accuracy.

## Saturation seam and H8
v2 saturates near 16 genes and lost to markers at 24 (human 0.850 vs 0.876). Pure geometric gains fixed 24 on mouse but
cost 2-3 points at 8: H8 FAIL. Recipe frozen as "converge, then tighten" (Addendum 4) and tested only on fresh data.

## Frozen recipe on fresh data (H9) — scDeepSort mouse muscle (9 types), PBMC68k (8 types); stratified 5-fold
| | frozen | markers | hybrid | SpaPROS (folds 0-1) |
|---|---|---|---|---|
| muscle 8 (LR)   | 0.801 | 0.634 | 0.697 | 0.749 |
| muscle 16 (LR)  | 0.888 | 0.844 | 0.828 | 0.853 |
| pbmc68k 8 (LR)  | 0.677 | 0.624 | 0.673 | 0.655 |
| pbmc68k 16 (LR) | 0.713 | 0.684 | 0.663 | 0.615 |
Wins: vs markers 35/40 (mean +0.072); vs hybrid 30/40 (+0.043); vs SpaPROS 15/16 (+0.045) on the folds where it ran.
H9 PASS. Kill not triggered.
Caveats: fresh sets are random-fold splits, not held-out donors; SpaPROS on 2 of 5 folds, default settings; both sets
have <= 10 types; the >= 15-type atlas test (and CK-tree's real test) still needs a machine that can download one.

## Library
orthojump.CellCover (v0.2.0): select(n) returns the panel, coverage, value, and LP bound ("proven >= X% of optimal").
Reproduces the benchmark panels exactly (libcheck.py). tests/test_cellcover.py: 4 tests; suite 12/12 pass.

## Prior work (checked 2026-12-04)
Pair-separating selection is established: the classic test-cover problem; scGeneFit (Nat Commun 2021, LP);
G-PC (ILP set cover per cell type [corrected 15 December 2026: G-PC is a greedy
multiset multicover over pairs of cell types; see ../../REFERENCES.md]); SepSolve (Genome Res 2025, LP of c-separation). Our distinct pieces: per-pair
knife cuts, per-sample coverage with diminishing returns ("converge, then tighten"), exact small-budget ILP, and an
LP certificate on that accuracy-aligned objective. Claims must be "beats them", not "first to optimize".

## H10: vs SepSolve (HiGHS port, default and tuned via its own optimize_c) and scGeneFit — PASS
Same 4 gene dataset groups, 8 and 16 genes. CellCover >= both in 8/8 groups (LR).
Overall wins: vs SepSolve-tuned 39/64 (+0.018), SepSolve default 49/64 (+0.094), scGeneFit 59/64 (+0.121), markers 54/64 (+0.053).
Note: SepSolve's LP is degenerate at default c (many zero-violation optima); its Gurobi run could land on a different vertex.

## H11: many-class tabular (KEEL: letter, satimage, texture, segment, penbased, vowel) — FAIL
CellCover beats ANOVA, mRMR, MI on 5/6 [corrected 15 December 2026: against mRMR it is 6/6 with the
fixed vowel panel below (vowel +0.008); see ../../SCOREBOARD.md]; but only 3/6 vs RF importance and 3/6 vs SepSolve-tuned. Kill not triggered.
Bug found during this test: select(n) could return < n picks when the ILP saturated (few candidate features).
Fixed (pad with geometric continuation), regression test added (13/13 pass). Fix changed only vowel (0.656 -> 0.686);
verdict unchanged. Gene results unaffected (all 90 saved panels full size).
Reading: the edge is on high-dimensional, sparse, many-candidate data (genes); on 13-36 dense features it is top-tier, not best.

## Delta sensitivity (greedy, LR)
delta 0.5 clearly worse (up to -0.11 at 8 genes); 0.7 vs 0.8 close, 0.8 slightly better at 8 genes. The a priori 0.7
was not the best value; production should choose delta by inner CV on the reference.

## SpaPROS on all 5 fresh folds (completed 2026-12-05) — CORRECTS the 2-fold figure above
LR: muscle 8 0.801 vs 0.792; muscle 16 0.888 vs 0.876; pbmc68k 8 0.677 vs 0.677; pbmc68k 16 0.713 vs 0.647.
Frozen CellCover vs SpaPROS: 29/40 wins, mean +0.021 (the 2-fold 15/16, +0.045 was optimistic).

## Audit mode (orthojump.CellCover.audit)
Pancreas human1, 16 genes: markers proven 97.3% of best, SpaPROS 97.8%, CellCover 99.6%. Suggested swaps are
biologically sensible (SpaPROS weak on endothelial vs stellate -> add PLVAP; markers weak on stellate subtypes -> add PDGFRB).
Tests: 14/14 pass.

## Bottom line (2026-12-05)
- Single-cell panels: consistent, modest edge over the best published methods (SpaPROS +0.021, SepSolve-tuned +0.018,
  markers +0.053-0.072), larger at tight budgets; every panel ships with a proven optimality ratio and an audit.
- Generic low-dimensional tables: top tier, not best (H11 failed).
- Open: >= 15-type atlas with held-out donors; delta by inner CV; SpaPROS/SepSolve tuned beyond defaults.
