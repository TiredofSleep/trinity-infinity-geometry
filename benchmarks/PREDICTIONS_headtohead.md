# Head-to-head preregistration (2026-12-04, written before any run)

Methods at equal panel size (genes chosen on training cells only, held-out cells scored, 5 outer folds):
- markers: top per-type t-statistic, round robin (standard baseline)
- spapros: SpaPROS selector (if it installs), default settings
- orthojump-hybrid: knife-edge pair cover then markers (existing)
- ck-tree: CK scaffold applied to panels. Build a cell-type tree by recursive knife splits
  (2-way at the root, then 3-way, alternating, from the cardinal-tree results), choose the genes
  that cut each node sharply, allocate the budget top-down, fill the rest with markers.

Score: balanced accuracy of logistic regression on held-out cells; also weakest-pair separators.

Predictions
- H1: orthojump-hybrid within 0.02 of spapros at sizes >= 16 (parity).
- H2: at tight budgets (<= 1 gene per cell type) orthojump-hybrid or ck-tree beats markers and spapros by >= 0.02.
- H3: ck-tree beats flat orthojump-hybrid on a dataset with >= 15 types (hierarchy matters when types nest).
- H4: the LP certificate gap (ILP optimum minus LP bound) is <= 1 gene on real data at k=1,2.

Kill conditions
- Product edge dies if spapros beats every orthojump/ck variant by >= 0.02 at all sizes AND the certificate is loose (H4 fails).
- ck-tree is dropped if it loses to flat hybrid on the many-type dataset.

## Addendum (2026-12-04, after seeing H2 fail on pancreas, before running this test)
Exploratory, not part of the original preregistration:
- H5 (dropout robustness): a k=2 orthojump panel (every pair split by >= 2 genes, then markers fill) loses less
  held-out accuracy than markers when 1 or 2 panel genes fail (removed, classifier retrained), measured as the
  worst-case drop over all single-gene failures and the mean drop over random 2-gene failures.

## Addendum 2 (2026-12-04, before running): cell-level knife cover
Sorting: item = (cell i of type A, other type B); gene g covers it if cell i lies on A's side of g's A|B knife cut.
Convergence: weighted max coverage (each ordered type pair weighs 1), first cover gain 1, second 0.5 (redundancy),
greedy to budget; ILP max-coverage bound reported as certificate. No marker fill.
- H6: cell-cover beats markers AND SpaPROS at 8 genes (human, LR, mean over donors) by >= 0.02.
- H7: cell-cover >= flat hybrid at 16 genes (human and mouse, LR).
- Kill: dropped if it loses to markers at both 8 and 16.
- v1 RESULT: degenerate (train coverage 1.0 at 8 genes; held-out 0.25-0.42). Rule ignored the opponent side:
  a cut with both types on one side "covered" all of A. Retracted.
- v2 fix (before running): item (i in A, B) counts gene g only if cell i is on A's side AND D_AB(g) >= min(0.7, max_g D_AB).
  Same H6/H7/kill.

## Addendum 3 (2026-12-04, before running): non-saturating convergence
Observed: cell-cover v2 saturates by ~16 genes and loses to markers at 24 (human 0.850 vs 0.876).
Change: item gain = w * 0.5**count (each extra correct cut halves the leftover cloud; never saturates).
- H8: geometric cover >= markers at 24 genes (human and mouse, LR), and within 0.01 of v2 at 8-16.

## Addendum 4 (2026-12-04, before running): FROZEN recipe on fresh data
Recipe "cell-cover frozen": coverage matrix as v2 (delta 0.7). Greedy on levels (1, 0.5, 0) until the best marginal
gain < 1% of total item weight ("converged"), then switch to geometric gains (0.5**count) for remaining genes.
For budgets <= 8, replace the greedy panel by the exact ILP panel (60 s limit) of the (1, 0.5) objective.
No parameter changes after this line. Fresh data never used for design: scDeepSort mouse muscle (types >= 15 cells),
scanpy pbmc68k_reduced (bulk_labels, from raw counts). Protocol: stratified 5-fold, genes from training folds only.
- H9: frozen recipe >= markers at 8 and 16 genes on both fresh sets (LR, mean over folds); wins vs hybrid on >= 3 of 4.
- Kill: if markers beat it by >= 0.02 at both sizes on both sets, the recipe is pancreas-overfit.
