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

## Addendum 5 (2026-12-04, before running): vs the closest prior methods
Competitors: SepSolve (Genome Res 2025; LP relaxation, c = 0.4 default; ported from gurobipy to HiGHS with identical
constraints/objective/ranking) and scGeneFit (Nat Commun 2021; default method 'centers').
Data/protocol unchanged: pancreas human (4 held-out donors), mouse (2), muscle + pbmc68k (stratified 5-fold).
Ours: orthojump.CellCover frozen recipe (select(n)).
- H10: CellCover >= SepSolve and >= scGeneFit (mean LR balanced accuracy) at 8 and 16 genes in >= 3 of 4 dataset groups.
- Kill: SepSolve beats CellCover by >= 0.02 in >= 3 of 4 groups at both sizes -> no advance over state of the art.

## Addendum 6 (2026-12-04, before running): many-class, non-biology (KEEL via PyPI keel-ds 0.2.5)
Datasets: letter (26 cl.), satimage (6), texture (11), segment (7), penbased (10), vowel (11). optdigits excluded
(sklearn digits, used earlier, is drawn from it). Stratified subsample to <= 3000 samples (seed 0) for runtime.
Protocol: stratified 5-fold; selection on training folds only; budgets n = 4, 6, 8; LR and RF balanced accuracy.
Baselines: ANOVA F, mutual information, RF importance, mRMR (MI relevance minus mean |corr| redundancy), SepSolve-tuned.
Ours: CellCover.select(n), frozen recipe, no changes.
- H11: CellCover's mean (over sizes, folds, both classifiers) beats EACH baseline on >= 4 of 6 datasets.
- Kill: any single baseline beats CellCover on >= 4 of 6 datasets.

## Addendum 7 (2026-12-05, before running): adaptive knife tree vs fixed panel (the CK half)
Tree: at each node, split the classes present into 2 groups (k-means on standardized class centroids, training data),
pick m measurements with CellCover.select(m) on the group labels, route by logistic regression on them; recurse to
single classes. Per-sample cost = measurements taken along its path (m x depth). m in {1, 2, 3}.
Fixed: CellCover.select(c) panel. Compare accuracy at equal mean per-sample cost (fixed curve at c = 2..24, linear
interpolation). Data: pancreas human/mouse (held-out donors), muscle, pbmc68k (5-fold), KEEL letter (26 cl.) and penbased.
- H12: the tree beats the fixed panel at equal mean cost on >= 4 of 6 datasets (mean over m and folds).
- Kill: the tree loses on >= 4 of 6 -> adaptivity buys nothing here.

## Addendum 8 (2026-12-05, before running): the inversion — ping the cuts, detect the unknown
Leave one cell type out of training entirely. Build all real knife cuts (delta 0.7) for every ordered pair of KNOWN
types over all candidate genes. Ping score of a sample for type A = mean over B != A of the share of real A|B cuts
that put the sample on A's side. Fit = max over A; novelty = 1 - fit.
Variants: ping over all genes; ping restricted to the CellCover 16-gene panel.
Baselines: 1 - max class probability of logistic regression (all genes; 16-gene panel); mean distance to 10 nearest
training cells in 50-PC space.
Task: on test cells (held-out donor / fold), positives = the hidden type, negatives = known types. Score = AUROC.
Data: pancreas human/mouse (held-out donors), muscle, pbmc68k (5-fold); hide each type with >= 20 test cells.
- H13: ping (all genes) has higher mean AUROC than every baseline on >= 3 of 4 datasets.
- Kill: kNN distance or LR max-prob beats it on >= 3 of 4.

## H13 RESULT: PASS. Mean AUROC ping_all: human 0.890, mouse 0.928, muscle 0.701, pbmc68k 0.846; beats every
baseline on 3/4 (muscle lost to LR 0.864). Beats kNN distance 4/4.

## Addendum 9 (2026-12-05, before running): plastic open-world organizer (no labels)
Stream training cells (shuffled, batches of 200, 1000 HVGs). Start: k-means(2) on the first batch seeds 2 categories.
Each batch: (1) recompute all real cuts (delta 0.7) from current members; (2) re-sort EVERY seen cell by ping fit
(argmax; fit < tau = 0.7 -> unknown pool); (3) merge any two categories with no real cut between them in either
direction (max gap < delta); (4) if pool >= 50: k-means(2) on the pool in 30-PC space, the larger cluster becomes a
new category if >= 30 cells. Static control: same, but steps (2)-(3) never move a placed cell (new cells only).
End: label test cells by ping argmax (fit < tau -> 'unknown'); ARI vs true types (unknown counted as one label).
Baselines: Leiden (scanpy defaults, resolution 1) and k-means with the TRUE number of types (oracle), 30-PC space.
Data: pancreas human/mouse (one held-out donor each: human1, mouse1), muscle and pbmc68k (fold 0 of 5).
- H14a: plastic ARI > static ARI on >= 3 of 4.   - H14b: plastic ARI >= Leiden on >= 2 of 4.
- Kill: plastic < static on >= 3 of 4 (plasticity hurts).

## H14 RESULT: FAIL, kill triggered. Organizer stuck at 2-3 categories (truth 8-10). Plastic > static only on human
(ARI 0.173 vs 0.062); static >= plastic on pbmc68k, muscle, mouse (by <= 0.02). Leiden beat both on 4/4.
Diagnosis: the ping is purely contrastive ("more A than B"); with few categories nothing fails to fit, so no new
categories are born. Discrimination is not recognition.

## Addendum 10 (2026-12-05, before running): organizer v2 = edge AND cloud
Fit_A(x) = min(contrast ping_A(x), typicality_A(x)). typicality_A(x) = share of A's 20 signature genes (largest mean
real-cut gap in A's favour over the other categories; with one category: highest mean) where x lies inside A's
5th-95th percentile range. Everything else as Addendum 9 (tau 0.7, merges, pool rule, static control, baselines).
- H15a: plastic v2 ARI > static v2 on >= 3 of 4.  - H15b: plastic v2 ARI >= Leiden on >= 2 of 4.
- H15c: plastic v2 ARI > plastic v1 on >= 3 of 4.  - Kill: plastic v2 < Leiden by >= 0.1 on all 4.

## H15 RESULT: FAIL, kill triggered (v2 below Leiden by >= 0.1 on all 4). Still 2-3 categories.
Diagnosis: the 2 seed categories are mixtures; a mixture's cloud is wide, absorbs everything; nothing splits it.

## Addendum 11 (2026-12-05, before running): organizer v3 = merge AND knife split
v1 (contrast ping, no cloud) + a split step each batch (plastic mode only): for each category with >= 60 members,
k-means(2) on its members in 30-PC space; if both halves have >= 30 members and some gene has a real cut between them
(max gap >= delta 0.7), split it. Merge step runs after splits. Static control keeps v1 static (nothing moves).
- H16a: plastic v3 ARI > static on >= 3 of 4.  - H16b: plastic v3 ARI >= Leiden on >= 2 of 4.
- H16c: plastic v3 n_categories within 50% of the true number on >= 3 of 4.
- Kill: plastic v3 < Leiden by >= 0.1 on all 4.

## H12 RESULT: FAIL, kill triggered (tree beat fixed at equal cost on 2/6). Wins at 3-5 measurements; hard-routing
errors compound deeper.

## Addendum 12 (2026-12-05, before running): soft (multi-path) routing — the ping inside the tree
Same trees as Addendum 7 (rebuilt identically, seed 0). At each node the router gives P(child). If max P >= 0.8,
follow the top child only; otherwise follow both. Keep at most 3 live paths (highest path probability = product of
P along the path). Prediction = leaf with the highest path probability. Cost per sample = distinct measurements
taken across every node visited on every explored path. Fixed curve and interpolation as Addendum 7.
- H17: soft-routing tree beats the fixed panel at equal mean cost on >= 4 of 6 datasets (mean over m and folds).
- H17b: soft beats hard routing (same trees) at equal mean cost on >= 4 of 6 (interpolating each on the fixed curve).
- Kill: soft loses to fixed on >= 4 of 6.

## Addendum 13 (2026-12-05, before running): true open world (organizer v3)
Stream training cells so types arrive over time: the 3 largest types first, then one new type every 2 batches
(batch 200; a new type's cells are spread over the remaining stream, mixed with old types). After each batch,
a type counts as DETECTED when some category has >= 60% purity for it and holds >= 50% of that type's cells seen so
far. Lag = batches from the type's first appearance to detection. Types with < 40 cells excluded.
Reference: Leiden on all cells seen so far, re-run every batch (same detection rule).
- H18: organizer v3 detects >= 60% of introduced types within 3 batches on >= 3 of 4 datasets.
- H18b (reported, no bar): v3 lag vs per-batch Leiden lag.
- Kill: v3 detects < 30% of introduced types (ever) on >= 3 of 4.

## Exploratory (2026-12-05, not preregistered): is the recursive knife tree fractal?
Real PBMC: balanced tree depth 3 (1,2,4,2 nodes), gap decays 0.98 -> 0.74; human depth 4. Finite hierarchy at the
cell-type level, not scale-invariant. NULL (genes shuffled independently): pbmc 1 split; human a 7-level peeling
chain with gaps 0.71-0.99 -> the in-sample split test is CIRCULAR (k-means picks halves, the driving gene then shows
a big gap). Organizer v3's split rule must be validated out of sample (split on half the cells, confirm the cut on
the other half) before its category counts are trusted. Logged as a seam; fix = organizer v4.

## H17 RESULT: FAIL, kill triggered. Soft routing beat fixed on 1/6 (pbmc68k +0.006) and hard routing on 0/6;
accuracy +~0.005 vs hard while costing more measurements. Diagnosis: misrouting is not the main loss; the tree is
capacity-limited (each node decides on its own m genes, discarding ancestors' evidence; human m=2 0.755 vs m=3 0.742).
Next candidate (not yet run): accumulate evidence along the path (leaf decision uses all measurements taken).

## H18 RESULT: FAIL (1/4 datasets reach >= 60% within 3 batches); kill not triggered (ever-detected 0.33-1.0).
v3 within-3: human 0.50, mouse 1.00, pbmc68k 0.50, muscle 0.33. Leiden re-run per batch: 1.00, 1.00, 0.50, 0.67.
Low power: 1-4 introduced types per dataset.

## Addendum 14 (2026-12-05, before running): two new fits
A) Neuron panels ("CK uses panels"): train an MLP (1 hidden layer, 256 ReLU units, sklearn, seed 0) on the training
fold; candidates = the 256 hidden activations; choose k neurons; linear/RF probe on those k reads the class.
Data: KEEL letter (26 cl.), penbased (10), sklearn digits (10). B) Language families: ASJP (local CLDF) doculects;
class = family with >= 40 doculects (one doculect per glottocode); features = presence of the 400 most frequent
sound bigrams across the 40-item list.
Protocol both: stratified 5-fold, selection on training folds only, k = 4, 8, 16; LR and RF balanced accuracy.
Methods: CellCover (frozen recipe), ANOVA, MI, RF importance, mRMR, SepSolve-tuned, random (mean of 5).
- H19 (neurons): CellCover's mean beats EACH baseline on >= 2 of 3 datasets.
- H20 (languages): CellCover's mean beats EACH baseline.
- Kill: any one baseline beats CellCover on all datasets of that fit.
- Runtime note (before running): ASJP families capped at 300 doculects each (seed 0); n candidates = 400 bigrams.

## H19 RESULT (neurons): PASS. Mean bacc digits 0.836 / letter 0.599 / penbased 0.824; beats SepSolve, RF, MI,
ANOVA, random 3/3; mRMR 2/3 (letter tie 0.599). LR at 4 neurons: digits 0.700 vs random 0.555.
## H20 RESULT (ASJP language families, 20 families, 400 binary bigrams): FAIL, kill (single dataset).
SepSolve-tuned 0.307 vs CellCover 0.300 (SepSolve wins at 4, CellCover at 8, tie at 16); both > mRMR 0.277, RF 0.271.
Likely cause: binary features leave knife cuts nowhere to go but present/absent.
## Deferred: hyperspectral band selection (Indian Pines, Salinas, Pavia; 200 bands, 9-16 classes) — data blocked
here (ehu.eus); preregister and run in Claude Code with the same harness (fits.py / bench_keel.py).

## Addendum 15 (2026-12-05, before running): pushing neuron panels
Trunk: MLP, 1 hidden layer of 256 ReLU units (sklearn, seed 0), trained on the training fold. H = hidden activations.
Data: KEEL letter (26), texture (11), penbased (10), sklearn digits (10). Stratified folds as stated.
A) Panel routing (5-fold). Classes grouped into E = 4 experts (k-means on standardized class centroids of H).
Router reads k neurons (k = 2, 4, 8) chosen by CellCover on group labels | mRMR | ANOVA | random (mean of 5),
or all 256 (dense). Experts = logistic regression on full H within each group. Score = balanced accuracy.
- H21a: CellCover router at k = 8 within 0.01 of the dense router on >= 3 of 4 datasets.
- H21b: CellCover router beats mRMR, ANOVA and random routers at k = 4 on >= 3 of 4.
B) Unfamiliar inputs (3-fold; hold out each of the first 8 classes in turn, trunk trained without it).
Scores: 1 - max softmax of the trunk (MSP, standard), ping over all 256 neurons, ping over a 16-neuron CellCover
panel, mean distance to 10 nearest training points in H. AUROC, positives = held-out class.
- H22a: ping (all neurons) beats MSP on >= 3 of 4 datasets.  - H22b: ping (16-neuron panel) within 0.03 of ping (all).
- Kill: MSP beats ping (all) on all 4.

## H21/H22 RESULTS (2026-12-05)
H21a FAIL: CellCover 8-neuron router vs dense 256: digits -0.073, letter -0.080, penbased -0.098, texture -0.051.
H21b PASS: best small router at k=4 on 3/4 (mRMR wins letter; mRMR best at k=2 on 4/4).
H22a PASS (3/4; digits exact tie 0.912; penbased lost 0.788 vs 0.864). H22b FAIL (panel16 4-8 points below ping_all).
Reference kNN distance beat all scores on 4/4 (0.952 / 0.793 / 0.921 / 0.885). Kill not triggered.
Reading: CellCover is the best way to pick a FEW neurons, but a few neurons are not enough to match reading all;
in neuron space nearest-neighbour distance is the stronger novelty signal. Next: the k needed to close the router gap.

## Addendum 16 (2026-12-05, before running): how many neurons does a panel router need?
Same trunk, groups, experts and folds as Addendum 15 (A). Router reads k = 8, 16, 32, 64, 128 neurons chosen by
CellCover | mRMR | random (mean of 3), vs dense (all). Gap = dense - router (balanced accuracy, mean over folds).
k* = smallest k with gap <= 0.01.
- H23: CellCover k* <= 32 on >= 3 of 4 datasets (reading <= 1/8 of the layer).
- H23b (reported): CellCover k* vs mRMR k* vs random k*.
- Kill: CellCover k* >= 128 (or never) on >= 3 of 4 -> no meaningful saving.

## H23 RESULT: FAIL, kill triggered. CellCover k* = 128 on digits/penbased/texture, never on letter (gap 0.011 at
128). mRMR and random reach parity at similar k; random catches up by k = 32. Neuron selection helps only at k <= 8.

## Addendum 17 (2026-12-05, before running): CellCover as a PRE-SORT, then theirs to dial it in
Stage 1: CellCover picks a pool of 3n candidates (select(3n)). Stage 2: the competitor picks the final n from that
pool only. Compared with each method alone at n.
Genes: pancreas human/mouse (held-out donors), muscle, pbmc68k (5-fold); n = 8, 16; competitors SepSolve-tuned, mRMR.
Neurons: H19 setting (digits, letter, penbased; 5-fold); n = 4, 8, 16; competitors mRMR, SepSolve-tuned.
Score: balanced accuracy, LR and RF, mean over n, folds, classifiers.
- H24 (genes): CellCover->SepSolve beats BOTH CellCover alone and SepSolve alone on >= 3 of 4 datasets.
- H24b (neurons): CellCover->mRMR beats BOTH CellCover alone and mRMR alone on >= 2 of 3.
- Kill: every hybrid loses to the better of its two parents on every dataset.

## H24 RESULT: FAIL (0/4). CellCover->SepSolve below both parents on every gene set (human 0.625 vs CellCover 0.809;
mouse 0.626 vs 0.872). H24b: FAIL (1/3; letter +0.011). Kill not triggered (letter).
Reading: CellCover's pool is a team built to cover each other's gaps; a second selector picking n of it breaks the
cover. Pre-sort helps mRMR on genes (+0.07/+0.08) but stays far below CellCover alone. The accuracy boost belongs at
the classifier stage (a stronger model on CellCover's panel), not a second selection stage.

## Addendum 18 (2026-12-06, before running): the accuracy boost at the classifier stage
Panels (8 and 16 genes): CellCover (frozen recipe), SepSolve-tuned, markers, SpaPROS where stored (pancreas human 8/16,
mouse 16; muscle/pbmc68k all 5 folds). Data/splits as before (pancreas held-out donors; muscle, pbmc68k 5-fold).
Readers: logistic regression (reference), histogram gradient boosting (seed 0), MLP (64 hidden, seed 0), kNN (k=15).
- H25a: CellCover's panel beats EACH competitor's panel under gradient boosting AND under MLP (mean over n, folds)
  on >= 3 of 4 datasets.
- H25b: the best strong reader on CellCover's panel beats LR on the same panel by >= 0.01 on >= 3 of 4 (a boost exists).
- Kill: SepSolve's panel beats CellCover's under both strong readers on >= 3 of 4 (the lead was an LR artifact).

## H25 RESULTS (2026-12-06)
H25a FAIL (2/4): CellCover's panel beats every competitor's under both gradient boosting and MLP on human and mouse
(held-out donors); not on muscle (SepSolve 0.843 vs 0.837 HGB, 0.833 vs 0.826 MLP) or pbmc68k (SpaPROS 0.651 vs
0.650 HGB). H25b FAIL (0/4): best strong reader minus LR on CellCover's panel = human -0.010, mouse +0.009,
muscle -0.008, pbmc68k -0.013. Kill not triggered (SepSolve wins under both strong readers only on muscle).
Reading: on 8-16 genes plain logistic regression is the best reader; no classifier-stage boost exists here.

## Audit note (2026-12-06): scGeneFit 1.0.2 'centers' (used in H10 here and in the local P1 follow-up)
Read and tested __select_constraints_summarized: constrains only the k cyclic consecutive pairs in Python set order
(6 of 15 pairs for 6 classes); redundancy=1.0 adds duplicates of those same pairs, never new ones (docstring says
all pairs). Set order of string labels follows hash randomization, so the panel changes with PYTHONHASHSEED
(digits, 8 markers, np seed fixed: 4 seeds -> 4 different panels). H10's scGeneFit numbers are one arbitrary draw.

## Addendum 19 (2026-12-07, before running): one angle or many? (the scorecard gap)
Methods: CellCover (frozen), SepSolve-tuned, scGeneFit (centers, labels as integer codes in sorted name order),
markers, top_mean (brightest genes), random (mean of 5). SpaPROS excluded for runtime (stated here, before running).
Data: pancreas human (4 donors), mouse (2 donors); panels of 8 and 16 genes; reader = logistic regression.
Angles: A1 random 5-fold cell split (same donors in train and test, the common scorecard); A2 leave-one-donor-out;
A3 = A2 with imaging-style dropout at test (30% of nonzero values zeroed, seed 0); A4 = A2 scored by worst single
cell-type recall; A5 = A2 scored only on rare types (< 5% of cells); A6 = A2 with the brightest 5% of genes (by
training mean) removed from candidates before selection.
- H26a (inflation): A1 balanced accuracy exceeds A2 by >= 0.03 on average across methods.
- H26b (rank instability): the method ranking under A1 has Kendall tau < 0.8 with the ranking under at least
  2 of A2-A6 (mean over datasets and sizes).
- H26c (reported): which method is top under each angle.
- Kill: rankings agree across all angles (tau >= 0.8 for every A2-A6) and inflation < 0.01 -> one angle is enough.

## H26 RESULTS (2026-12-07)
H26a PASS: random-cell split (A1) exceeds held-out donor (A2) by 0.052 on average (up to 0.112).
H26b PASS: Kendall tau vs A1: A2 0.90, A3 0.80, A4 (worst type) 0.62, A5 (rare) 0.83, A6 (bright ceiling) 0.73.
Top method changes with angle; human 16 genes has four different winners across six angles. Markers at human 8 genes:
A2 0.694 but worst-type recall 0.000. CellCover top under A2 in 4/4; under A6 (brightest 5% removed) markers top 3/4,
consistent with the local bright-gene caveat. Kill not triggered.

## Addendum 20 (2026-12-07, before running): new species as an angle + SpaPROS
A7 (cross-species): select and train on all cells of one species, test on the other (Baron mouse <-> human),
8 shared types, genes matched by upper-case symbol, 2000 HVGs from the training species. Both directions, n = 8, 16,
all Addendum-19 methods. SpaPROS added at n = 16 only (runtime, stated before running) under A1, A2-A5 (reusing the
stored held-out-donor panels, same gene universe), A6 and A7.
- H27a: every method loses >= 0.10 balanced accuracy from A2 to A7 (new species is a harder angle than new donor).
- H27b: with SpaPROS and A7 added, Kendall tau vs A1 is < 0.8 for >= 2 of A2-A7 (n = 16).
- H27c (reported): top method under A7 per direction and size.
- Kill: A7 within 0.03 of A2 for every method (species shift adds nothing).

## Addendum 21 (2026-12-07, before running): radiation sensors — isotope ID from a few energy windows (SIMULATED)
Simulated NaI-like gamma spectra, 512 channels over 0-3000 keV: textbook photopeak energies for 14 sources (Am-241,
Ba-133, Co-57, Tc-99m, I-131, Cs-137, Co-60, Na-22, Ir-192, Ra-226/Bi-214, Th-232/Tl-208, K-40, U-235, Eu-152) plus
background-only = 15 classes; resolution 7% FWHM at 662 keV scaling as sqrt(E); crude Compton continuum to each edge;
background continuum + K-40 and Bi-214 lines; Poisson counts. Features: log1p(1000 x channel / total counts).
Train: shielding 0-2 units, gain drift +/-1%, 2-20k counts. Tests: in-distribution (same) and SHIFTED (shielding 2-4,
gain drift +/-3%, 1-5k counts). 300 spectra per class for training, 100 per class per test. Seeds fixed.
Choose k = 4, 8, 16 channels with: CellCover (frozen), ANOVA, MI, mRMR, SepSolve-tuned, top_mean, uniform (evenly
spaced channels, the simple-detector default), random (mean of 5). Reader: logistic regression.
- H28a: CellCover's mean balanced accuracy on the SHIFTED test (over k) beats every other method.
- H28b: CellCover beats uniform windows by >= 0.05 at k = 8 on the shifted test.
- Kill: any single method beats CellCover on both test conditions (mean over k).
Caveat fixed in advance: a simulation tests the selection logic, not a real detector.

## H28 RESULTS (2026-12-07, simulated gamma spectra)
H28a PASS: shifted-test mean bacc CellCover 0.877 vs mRMR 0.829, SepSolve 0.723, MI 0.670, top_mean 0.632,
uniform 0.629, ANOVA 0.536, random 0.468. H28b PASS: k=8 shifted 0.875 vs uniform 0.620 (+0.255). Kill: none.
Seam found: 3 of 8 CellCover windows sat at 3-15 keV, below a real detector's threshold. Post-hoc check with
channels < 30 keV removed: CellCover still best on both conditions (in 0.975, shifted 0.863 vs mRMR 0.942/0.832);
k=8 windows land on physical lines (~126, 331-372, 589, 1310 keV). Simulation only; real spectra needed next.

## Addendum 22 (2026-12-07, before running): MRI protocol design (SIMULATED)
Spin-echo signal S = PD * (1 - exp(-TR/T1)) * exp(-TE/T2) * gain, magnitude with Rician noise. Candidates = 400
settings (20 TR log-spaced 100-6000 ms x 20 TE log-spaced 5-300 ms). 9 tissue classes with approximate 3T values
(T1, T2 ms; PD): white matter (830, 80, .70), grey matter (1330, 110, .80), CSF (4000, 2000, 1.0), fat (380, 130,
.90), muscle (1410, 50, .70), blood (1650, 275, .85), lesion (1200, 120, .80), edema (1500, 150, .90), tumor (1500,
100, .85). Per-voxel biological spread: T1, T2 +/-10%, PD +/-5% (uniform). Train: gain 0.8-1.2, noise sd 0.02.
Tests: in-distribution; SHIFTED "other scanner": gain 0.6-1.4, T1 +8%, noise sd 0.03. 400 voxels/class train,
150/class per test; seeds fixed. Choose k = 2, 3, 4, 6 settings with the same 8 methods as Addendum 21
(uniform = evenly spaced on the 400-setting list). Reader: logistic regression.
- H29a: CellCover's shifted-test mean (over k) beats every other method.
- Kill: any single method beats CellCover on both test conditions (mean over k).
Caveat fixed in advance: simulation tests selection logic only; real protocols include more sequence types.

## H29 RESULT (2026-12-07, simulated MRI): FAIL, kill triggered. mRMR beats CellCover on both conditions (in 0.810 vs
0.774; shifted 0.675 vs 0.576); CellCover below uniform on shifted (0.588). Diagnosis: per-voxel gain x PD scales
every setting together, so information lives in ratios between settings; single-measurement knife cuts cannot see
ratios, and CellCover picked near-duplicate settings (TR 4837 with TE 157 and 195). Boundary: CellCover fits
measurements meaningful on their own (genes, energy windows, neurons), not relative ones, unless ratio-transformed first.

## H27 RESULTS (2026-12-07)
H27a FAIL as written: most methods lose >= 0.10 from A2 to A7, but not all (markers -0.05 mouse->human n=8;
scGeneFit -0.03 human->mouse n=8; random small). Markers tie CellCover at n=8 and win at n=16 cross-species.
H27b PASS: with SpaPROS (n=16), Kendall tau vs A1: A2 0.86, A3 0.71, A4 0.57, A5 0.71, A6 0.43, A7 0.48 (5 of 6 < 0.8).
Human, 16 genes: five different winners across seven angles (CellCover A1/A2, markers A3/A5, scGeneFit A4,
SepSolve A6, SpaPROS A7). Kill not triggered. Note: SpaPROS A3 used its own dropout mask (stated in code).

## Addendum 23 (2026-12-07, before running): relational selection for MRI
Same simulation as Addendum 22 but on a 10 x 10 grid (TR 100-6000, TE 5-300 ms, log-spaced) = 100 settings (memory),
and ALL readers use log signals (ratios become differences). Training subsample for selection: 150 voxels/class.
Methods (budget = number of settings, k = 2, 3, 4, 6):
- cc_ratio: CellCover cuts on log-ratio features log S_i - log S_j; settings added greedily, each new setting's gain =
  coverage gained by its pairs with the settings already chosen (frozen value: 1, 0.5, then halving); first setting by
  plain CellCover on log signal.
- cc_tree: the Addendum-7 knife tree on log signals, one setting per node (m=1); cost = mean distinct settings per voxel.
- cc_plain (CellCover on log signal), mRMR, SepSolve-tuned, ANOVA, MI, uniform, random — all read log signals.
- H30a: cc_ratio's shifted-test mean (over k) beats mRMR and cc_plain.
- H30b (reported): cc_tree accuracy vs fixed methods at its mean cost.
- Kill: mRMR beats cc_ratio on both conditions.

## H30 RESULTS (2026-12-07, simulated MRI, log readers)
H30a PASS: cc_ratio shifted mean 0.719 vs mRMR 0.696, cc_plain 0.598, uniform 0.589, SepSolve 0.565; in-distribution
0.860 vs 0.823. Best at every k (k=2 tie 0.647 vs 0.646). At k=3 cc_ratio chose (TR 3807, TE 190), (617, 8),
(6000, 8) = T2-, T1- and PD-weighted: the classic clinical contrasts. Kill not triggered.
H30b: cc_tree 0.745 in / 0.536 shifted at ~3.8 settings per voxel, well below fixed relational panels at k=4.
Reading: relational knife cuts (on ratios) extend CellCover to relative measurements; the tree still fails.

## Addendum 24 (2026-12-07, before running): CellCover v0.3 "stable cuts" (one change from the frozen recipe)
Change: a gene's A|B cut counts only if its sharpness D >= delta (0.7) in the pooled training data AND within every
training group that has >= 5 cells of both A and B. Groups = training donors when >= 2 exist, else two random halves
(seed 0). If no group qualifies for a pair, the pooled rule applies. Everything else frozen (greedy, ILP n <= 8, phases).
Tests (LR reader, n = 8, 16): pancreas human/mouse held-out donor (A2), bright ceiling (A6, top 5% by mean removed),
cross-species (A7, groups = donors of the training species); muscle and pbmc68k stratified 5-fold (random halves).
Comparators: v0.2 frozen, markers, mRMR, SepSolve-tuned.
- H31a: v0.3 beats v0.2 by >= 0.02 on the mean of A6 and A7 (both species, both n).
- H31b: v0.3 loses no more than 0.01 to v0.2 on A2 and on the 5-fold sets.
- H31c (reported): whether v0.3 closes the gap to markers on A6/A7.
- Kill: v0.3 below v0.2 on both A2 and A7.
- Implementation note (before running): if the group rule leaves a pair with zero qualifying genes, that pair keeps its pooled cuts.

## H31 RESULTS (2026-12-07): v0.3 stable cuts
H31a FAIL: mean gain over v0.2 on A6+A7 = +0.014 (bar 0.02). A7 +0.035 (human->mouse n=8: 0.789 vs 0.655, beats
markers 0.655); A6 -0.007. H31b PASS: A2 +0.004, 5-fold +0.008. Kill not triggered.
Pattern: gains at n=8 on 7 of 8 settings (muscle +0.047, mouse A2 +0.036, human A6 +0.037); losses at n=16 on 6 of 8
(human A2 -0.021, A6 -0.023/-0.024, mouse->human -0.030). The strict group filter helps tight budgets and starves
larger ones. v0.3 vs markers: A2 +0.038, A7 +0.017, A6 -0.019. Kept as an option (groups=...), default unchanged.

## Addendum 25 (2026-12-07, before running): add-on mode and cost-aware mode
Data: pancreas human/mouse held-out donor (A2); muscle, pbmc68k stratified 5-fold. Reader: logistic regression.
ADD-ON. Base panel = the 16 highest-variance training genes (a generic, untailored panel). Add a = 4 and 8 genes.
Add-on selectors (base fixed in all): CellCover (greedy continues from base; ILP with base forced on when total <= 8 is
not reached here, so greedy), markers (round robin skipping base), mRMR (greedy continues from base), SepSolve-tuned
(LP with base alpha fixed to 1). Also reported: base alone.
- H32: CellCover add-on beats every other add-on (mean over a, folds) on >= 3 of 4 datasets.
COST-AWARE. Gene cost = 1 + 4 x (training mean-expression percentile among candidates): bright genes cost up to 5.
Budgets B = 8 and 16 cost units. CellCover cost-aware: greedy by coverage gain per unit cost (also compares the best
single affordable gene) until the budget is spent. Comparators take their usual order and stop when the next gene
would exceed the budget: CellCover-plain, markers, mRMR, SepSolve-tuned; plus CellCover on a hard ceiling (top 5% by
mean removed, unit costs, then truncated to budget).
- H33: cost-aware CellCover beats every comparator at equal budget (mean over B, folds) on >= 3 of 4 datasets.
- Kill (each): any single comparator beats CellCover's mode on all 4 datasets.

## H32/H33 RESULTS (2026-12-07)
H32 add-on FAIL (1/4, mouse only). Base (16 highest-variance genes) alone: human 0.594, mouse 0.725, muscle 0.491,
pbmc68k 0.631. +8 genes: CellCover human 0.817 (SepSolve 0.825, markers 0.845), mouse 0.905 (markers 0.902), muscle
0.858 (SepSolve 0.862), pbmc68k 0.717 (SepSolve 0.716). At +4 CellCover wins mouse (0.903 vs 0.851) and muscle
(0.780 vs 0.775); SepSolve wins human (0.774 vs 0.723). Kill not triggered. All add-ons lift the base by 0.09-0.37.
H33 cost-aware PASS (3/4: human, mouse, pbmc68k; muscle lost to the hard ceiling and to plain). Cost-aware buys more
genes for the money (4.3 vs ~3.0-3.8 at B = 16). SEAM: the registered cost scale (1 + 4 x percentile) made budgets
buy only 2-4 genes (accuracies 0.15-0.62), unrealistically small; a realistic-budget rerun needs a new registration.
Kill not triggered.

## Addendum 26 (2026-12-07, before running): CK internal lookups — CellCover cuts as hash keys
Features = hidden activations of a trained MLP (256 ReLU units, sklearn, seed 0; fit on the training fold).
Data: digits, KEEL letter, penbased, texture; stratified 3-fold. Key length b = 8, 16, 32 bits.
Keys: (1) CellCover: select(b) features; each bit = feature above its best global knife (threshold maximizing the
sum over class pairs of |P(x>t|A) - P(x>t|B)| on a 32-quantile grid). (2) SimHash: signs of b random hyperplanes
on standardized activations (mean of 3 seeds). (3) PCA signs: signs of the top-b principal components.
(4) Random features cut at their medians (mean of 3 seeds).
Lookup: each test item retrieves its 10 nearest training items by Hamming distance (ties broken at random, seed 0).
Score = precision@10 (share of retrieved items with the query's class).
- H34: CellCover keys beat SimHash and PCA signs (mean over b) on >= 3 of 4 datasets.
- Kill: SimHash or PCA signs beat CellCover keys on all 4.

## H34 RESULT (2026-12-07): FAIL, kill triggered. PCA sign bits beat CellCover keys on all 4 (mean p@10: digits 0.806
vs 0.772, letter 0.433 vs 0.426, penbased 0.807 vs 0.723, texture 0.798 vs 0.736). CellCover beats SimHash on 3/4
(penbased tie 0.723 vs 0.722) and PCA at 32 bits on digits and letter. Reason: CellCover bits read one neuron each,
PCA bits blend all 256. CellCover keys are sparse (read b of 256 neurons) — useful only where reading is costly.
Verdict: CK lookups -> dense hashing; CellCover's CK role = senses (few-neuron reading, novelty ping, audit).

## Addendum 27 (2026-12-07, before running): robotics — terrain ID from a few vibration bands (SIMULATED)
Body-vertical acceleration power spectrum, 256 bins over 0.5-200 Hz, log power. 9 terrains (concrete, asphalt, tile,
grass, gravel, sand, mud, carpet, ice), each = broadband level and 1/f^alpha slope + gait harmonics (step frequency =
2 x speed Hz, up to 40 harmonics, decaying with terrain damping) + terrain texture features (asphalt bump ~60 Hz;
tile grout line at speed/0.3 m Hz; mud sink bump ~5 Hz; ice slip bursts = random broadband spikes), times a robot
body resonance (Gaussian), times spectral-estimate noise Gamma(8)/8. Per-sample spread: level +/-15%, alpha +/-0.1.
Train: speed 0.5-1.0 m/s, body resonance 45 Hz, gain 0.9-1.1. Tests: in-distribution; SHIFTED "other robot, faster":
speed 1.0-1.5 m/s, body resonance 55 Hz, gain 0.7-1.3. 300 train / 100 per test per terrain. Seeds fixed.
Choose k = 4, 8, 16 bands: CellCover (frozen), mRMR, SepSolve-tuned, ANOVA, MI, top_mean, uniform, random. LR reader.
- H35: CellCover's shifted-test mean (over k) beats every other method.
- Kill: one method beats CellCover on both conditions.
Caveat fixed in advance: simulated physics; real IMU recordings are the next step.

## H35 RESULT: FAIL. In-distribution CellCover best (0.823 vs uniform 0.813, SepSolve 0.807); shifted mRMR best
(0.756 vs CellCover 0.707). Kill not triggered. Diagnosis: the gain change shifts every log band together (as in MRI).

## Addendum 28 (2026-12-07, before running): relational mode on the robot test (prediction from H30)
Same simulation and seeds as Addendum 27, bands decimated to 128 (every other bin; memory) for ALL methods.
cc_ratio exactly as Addendum 23 (cuts on log-band differences; greedy by pair coverage; selection subsample
150/class). Comparators rerun on the same 128 bands: CellCover plain, mRMR, SepSolve-tuned, uniform, random.
- H36: cc_ratio's shifted-test mean (over k = 4, 8, 16) beats mRMR and CellCover plain.
- Kill: mRMR beats cc_ratio on both conditions.

## H36 RESULT: FAIL. Shifted: cc_ratio 0.730 vs mRMR 0.757, cc_plain 0.716, SepSolve 0.705, uniform 0.694. In-dist:
uniform 0.817, SepSolve 0.808, cc_plain 0.797, cc_ratio 0.787, mRMR 0.776. Kill not triggered. Diagnosis: the robot
shift moves frequencies (body resonance 45 -> 55 Hz; gait harmonics with speed), which ratios cannot cancel; mRMR's
high broadband bands (~135-180 Hz) sit away from moving features. Robotics (simulated): CellCover competitive in
familiar conditions, not robust to a new robot. Open idea (not run): penalize bands near features that move with
speed/body (requires knowing the nuisance), or train on multiple robots/speeds (stable-cut groups).

## Addendum 29 (2026-12-07, before running): CERN-style particle ID from a few calorimeter cells (SIMULATED)
Calorimeter: 5 longitudinal layers (ECAL 0-6, 6-16, 16-25 X0; HCAL two layers of 1 lambda each) x 7x7 lateral cells
= 245 cells, plus one tracker feature (E/p; 0 if no track) = 246 candidates. Classes: electron, photon, charged pion,
muon, neutral hadron. EM showers: longitudinal Gamma profile (b = 0.5, a from ln(E/Ec), photons start after an
exponential conversion depth), narrow lateral core. Hadrons: exponential first-interaction depth (lambda = 17 X0,
MIP before it), random EM fraction, wide lateral spread, large fluctuations. Muons: MIP deposits along the centre
column. Pile-up = diffuse random energy in all cells. Features: log1p(100 x cell energy / total) and E/p.
Train: E 10-50 GeV, pile-up mean 0.2 GeV per cell-layer unit, calibration 1.0. Tests: in-distribution; SHIFTED:
E 50-100 GeV, pile-up x3, calibration drift +/-5% per layer. 400 train / 150 per test per class. Seeds fixed.
k = 4, 8, 16; methods: CellCover (frozen), mRMR, SepSolve-tuned, ANOVA, MI, top_mean, uniform, random; LR reader.
- H37: CellCover's shifted-test mean (over k) beats every other method.
- Kill: one method beats CellCover on both conditions.
Caveat fixed in advance: toy physics, not GEANT; real showers (CaloChallenge, JetNet) are the next step.

## H37 RESULT (2026-12-07, toy calorimeter): FAIL narrowly. Shifted mean: SepSolve 0.954, uniform 0.951, CellCover
0.950 (tie within noise); CellCover best at k=4 shifted (0.964 vs 0.955 / 0.935) and best in-distribution (0.992).
Kill not triggered. Picks are physical (E/p + central deep HCAL cells). Toy too easy (all decent methods > 0.95):
cannot separate methods; real GEANT showers needed.

## Addendum 30 (2026-12-07, before running): consensus of methods ("convergence of the three")
Consensus at budget k: take the top-k sets of CellCover, SepSolve-tuned and mRMR; score each candidate = (number of
methods choosing it) x 1000 - (mean rank among the methods that chose it); keep the top k. Equal budget to each method.
Datasets/conditions exactly as before, same seeds: calo (in, shifted; k 4/8/16), robot 256 bands (in, shifted;
k 4/8/16), radiation, channels >= 30 keV (in, shifted; k 4/8/16), pancreas human and mouse held-out donor (k 8/16).
Score = mean balanced accuracy (LR) over k and conditions (and folds for pancreas).
- H38: consensus >= the best of its three parents on >= 3 of 5 datasets.
- H38b (reported): consensus vs the worst parent; fold spread on pancreas (std across held-out donors).
- Kill: consensus below the worst parent on >= 3 of 5.

## H38 RESULT (2026-12-07): FAIL. Consensus ranked 3rd of 4 on every dataset: never >= best parent (0/5), never below
worst (0/5). Means: calo CC 0.971 / cons 0.964; human 0.813 / 0.766; mouse 0.880 / 0.830; rad 0.919 / 0.841;
robot CC = mRMR 0.765 / cons 0.754. Fold spread not reduced (human std CC 0.049 vs cons 0.077; mouse 0.065 vs 0.040).
Kill not triggered. Reading: voting keeps genes every method likes (often redundant) and breaks complementary teams.
Untested alternative: stability selection (the SAME method over data resamples), which targets variance directly.
(Note: workspace restarted mid-run; rad and mouse rerun from scratch with the same seeds.)

## Addendum 31 (2026-12-07, before running): stability selection for CellCover (Meinshausen & Buhlmann 2010 idea)
For each training set: 20 stratified subsamples of 80% (seeds 0-19); run CellCover greedy (frozen phases) at budget k
on each; selection frequency per candidate; final panel = top k by frequency (ties: lower mean greedy rank).
Compared with single CellCover (frozen select, ILP for k <= 8) on the Addendum-30 datasets, conditions, seeds.
- H39a: stability CellCover >= single CellCover (mean balanced accuracy) on >= 3 of 5 datasets.
- H39b: lower fold std than single CellCover on both pancreas sets.
- Kill: stability below single on >= 4 of 5.

## H39 RESULT (2026-12-07): FAIL, kill triggered (stability below single on 4/5; only rad 0.923 vs 0.919).
Means single/stability: calo 0.971/0.953, human 0.817/0.775, mouse 0.880/0.871, robot 0.765/0.762. Fold std: human
0.044 -> 0.059, mouse 0.065 -> 0.038 (H39b fail). Confound: single uses the exact ILP at k <= 8, resamples used greedy;
largest losses at k = 8 (human 0.779 vs 0.710); near-ties at k = 16. Lesson (3rd time: pre-sort, voting, resampling):
panels assembled from individually popular picks lose the coordinated team that CellCover builds.

## Addendum 32 (2026-12-07, before running): per-problem settings (delta chosen on training data only)
For each training set, choose delta in {0.5, 0.6, 0.7, 0.8, 0.9} by inner validation using training data only:
pancreas human = inner leave-one-donor-out over its 3 training donors; mouse (1 training donor) and the simulations =
two stratified halves of the training set (seed 0), each half scoring the other. Inner score = LR balanced accuracy of
the greedy panel at the same k. Final panel = CellCover select(k) with the chosen delta on the full training set.
Compared with frozen delta = 0.7 on the Addendum-30 datasets, conditions, seeds.
- H40: tuned-delta CellCover >= frozen on >= 3 of 5 datasets, and higher on the overall mean.
- Kill: tuned below frozen on >= 4 of 5.
- Addendum 32 WITHDRAWN before any result was read (author redirected: wanted stability across parameter
  combinations, not per-problem delta tuning). Any partial output in /home/claude/tune is unread and discarded.

## Addendum 33 (2026-12-07, before running): converge across parameter combinations (author's idea) + delta tuning
Datasets/conditions/seeds as Addendum 30 (calo, robot 256 bands, radiation >= 30 keV, pancreas human and mouse held-out
donor). Baseline = frozen CellCover select(k). Per family, 4 parameters each with an alternative value; configurations =
every subset of size 2, 3 and 4 switched to the alternative (11). Each configuration yields a k-panel.
F1 settings: delta 0.8 (vs 0.7); second-cut credit 0.75 (vs 0.5); conv_frac 0.05 (vs 0.01); n_cuts 16 (vs 32).
F2 building blocks: stable cuts on (groups = donors, else two random halves); exact ILP off (greedy only); halving
phase off (conv_frac 0); second-cut credit 0.
F3 measurement groups: candidates split into 4 groups (genes: training-mean quartiles; simulations: 4 contiguous
blocks of channels); a configuration = CellCover run only on the union of its chosen groups.
Configurations use greedy unless the ILP is part of the config (F2: ILP on unless switched off; F1, F3: greedy).
Converge rules (per family): (a) FREQ: top k by selection frequency across the 11 panels (ties: mean rank);
(b) WEIGHTED: frozen CellCover greedy with each candidate's gain multiplied by (0.25 + frequency).
Plus T: delta chosen in {0.5..0.9} by inner validation on training data only (rule as in withdrawn Addendum 32).
- H41 (for each family x rule, 6 tests): converged panel >= frozen on >= 3 of 5 datasets.
- H42: T >= frozen on >= 3 of 5.
- Kill (each): below frozen on >= 4 of 5.

## H41/H42 RESULTS (2026-12-07; workspace restarted once, all runs relaunched from scratch with the same seeds)
Mean diff vs frozen (>= on / below on, of 5): F1 settings freq -0.015 (1/4, KILL), weighted -0.009 (1/4, KILL);
F2 blocks freq -0.003 (2/3, fail), weighted +0.000 (3/2, pass); F3 groups freq -0.005 (3/2, pass), weighted -0.005
(3/2, pass); T delta-tuning +0.001 (3/2, pass). Every difference is within about 0.02: passes are ties, not gains.
Reading: CellCover's accuracy is flat across its own parameters; the frozen defaults sit near the top of that plateau.
Tuned delta varied widely (calo 0.9, robot 0.5-0.6, human 0.6-0.9) with no accuracy change.
SEAM: frozen human here 0.785 vs 0.813 in Addendum 30 with identical data and seeds. Likely cause: the ILP's 60 s time
limit under CPU load returns different incumbents. Fix before shipping: deterministic stopping (node or gap limit),
and record solver status/gap with every panel.
