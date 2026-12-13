# DRAFT registration (for Claude Code to finalize and commit before any code): ProofPanel as a module inside a larger system

Framing (author, 2026-12-12): ProofPanel is not stretched to new problems. A larger system divides the problem, hands ProofPanel only the sub-problems it is good at, and treats its output (picks, certificate, blind spots) as suggestions the outer system weighs.

Prior tests that bound this (do not repeat): H24 pre-sort (ProofPanel picks as a candidate pool for another selector) failed; H38/H39 consensus and stability selection failed; H44 blind-spot fixes beat random but tied a simple pair contrast.

## M1 (primary; NOTE: the cloud stand-in H50 was killed on 9-16 class data, see Addendum 41): split-then-pick for large panels
- Data: whole-brain MERFISH (Zhang 2023), same 3 held-out-mouse folds as the spatial test; WMB taxonomy class -> subclass.
- Outer system (fixed now): level 1 = ProofPanel panel on the 34 classes; level 2 = for each class with >= 2 subclasses, ProofPanel on that class's subclasses using its cells only. Budget split: level 1 gets 8 genes; the rest is divided across classes in proportion to (number of subclasses - 1), rounded, minimum 2. Union of picks; if duplicates, the outer system fills to budget with the next best level-2 gains.
- Classifier: hierarchical (class model, then within-class subclass model) and flat; LR primary. Metric: balanced accuracy over subclasses on held-out mice.
- Budgets: 32, 64, 128.
- Rivals: flat frozen ProofPanel at the same budget, SpaPROS (defaults), SepSolve.
- Kill: split-then-pick does not beat SpaPROS at 32 AND 64. Pass: beats SpaPROS and flat ProofPanel at 32 and 64 by >= 0.01, positive on >= 2 of 3 folds.
- Report each sub-panel's certificate.

## M2 (secondary): ProofPanel as advisor to a rival's panel
- Take SpaPROS's and SepSolve's panels at 16 and 32 genes (spatial test folds). ProofPanel audits each and suggests its top s swaps (s = 1, 2, 4). The outer system accepts a swap only if inner cross-validation on training mice improves.
- Pass: accepted swaps improve held-out accuracy by >= 0.01 on average versus the rival's original panel, and beat the same number of swaps chosen by a simple pair-contrast rule (the H44 comparator).
- Kill: no better than the pair-contrast swaps (then ProofPanel's advice adds nothing beyond a simple rule).

Stay-private hold applies.
