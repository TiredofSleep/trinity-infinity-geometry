# DRAFT registration (Claude Code to finalize and commit before any code): why ProofPanel lost on steel plates

Context: H53 (Addendum 44) lost to mRMR by ~0.10 on steel-plate defects despite sharp single-feature splits (S 0.71); H51 won by 0.23 on Tennessee Eastman with lower sharpness. Two post hoc explanations, to be tested on data that did not suggest them.

Candidate A (catch-all classes): before selection, split any class whose training samples form >= 2 clear clusters (k-means k = 2..4 on standardized features, accept k if silhouette >= 0.25) into sub-classes; select with ProofPanel on the sub-classes; score on the original classes.
Candidate B (pair weighting): give each unordered class pair equal total weight in the objective (items of a pair share weight 1), so small, easily separated classes stop drawing early picks.

Diagnostic registered with the candidates: on each new dataset, report the share of classes with >= 2 clusters (A's trigger) and the class-size imbalance (B's trigger), computed on training data before any accuracy.

Development data (report, not decisive): steel plates, plaque, skin.
Fresh data: chosen by a rule fixed now (tabular, >= 6 classes, >= 20 features, open licence, held-out split by group or time where available), two datasets.
Rivals: frozen ProofPanel, mRMR, SFS-LDA. Budgets 4, 6, 8 (or up to a third of the features).
Kill per candidate: does not beat frozen by >= 0.01 on average on the fresh data, or falls more than 0.01 below frozen on the Levine cytometry rerun or the Tennessee Eastman rerun (non-regression).
Stay-private hold applies.
