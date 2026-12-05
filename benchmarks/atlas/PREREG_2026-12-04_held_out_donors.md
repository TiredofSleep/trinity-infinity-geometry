# Registered before any data: held-out donors on atlases with 29–30 cell types (2026-12-04)

Written 2026-12-04, before either dataset was downloaded. Only their CELLxGENE metadata has been read (cell, donor and
cell-type counts, assays). No panel, accuracy or certificate on these data has been computed.

**The author's instruction (4 December 2026):** "a first, private local folder", then "1, cap at 500". Task 1 of the
handoff's 4 December update: "Held-out-donor test on a >= 15-type atlas … vs SpaPROS (all folds) and markers.
Preregister first." Tasks 2 (CK-tree on many types) and 3 (SpaPROS on all folds; random forest and kNN) are folded in.

## Why this test

The frozen cell-cover recipe won on two fresh datasets ([`../headtohead/RESULTS.md`](../headtohead/RESULTS.md), H9):
markers 35/40, SpaPROS 15/16. Those splits were random folds, both datasets had at most 10 cell types, and SpaPROS ran on
2 of 5 folds. On held-out pancreas donors the earlier methods only tied at 16 genes and lost at 8. Held-out donors and
many types are the conditions a real panel faces.

## Data (chosen from metadata only)

| | Atlas | Source | Cells | Donors | Cell types | Assay | File |
|---|---|---|---|---|---|---|---|
| A | Human kidney, "Mature kidney dataset: full" | Stewart et al., *Science* 2019, doi 10.1126/science.aat5031 | 40,268 | 13 | 29 | 10x 3' v2 | CELLxGENE 38c99c2a-….h5ad, 192 MB |
| B | Mouse lung, Tabula Muris Senis 10x | *Nature* 2020, doi 10.1038/s41586-020-2496-1 | 24,540 | 16 mice | 30 | 10x 3' v2 | CELLxGENE e67a08e2-….h5ad, 302 MB |

A human bone-marrow set (38 types, 17 donors) was considered and dropped before download: it mixes four assays across
donors, so holding out a donor would also hold out a technology.

## Protocol (fixed now)

- **Counts.** Raw counts from `.raw.X` when present, else `.X` (checked to be integers). Labels `obs.cell_type`,
  donors `obs.donor_id`. Genes with counts in fewer than 3 cells dropped. Then `normalize_total(1e4)` and `log1p`.
- **Folds.** `GroupKFold(5)` on donors: each fold's test donors are never seen in training.
- **Cell types.** In each fold, a type is kept only if it has at least 15 training cells. Test cells of dropped types are
  not scored.
- **Genes.** 2,000 highly variable genes from the fold's training cells (scanpy default), as in the handoff.
- **The cap (the author's choice).** Every selection method sees the same random subsample of at most 500 training cells
  per type (seed 20261204). The classifiers train on all training cells of the kept types.
- **Panel sizes:** 8 and 16 genes (decision sizes, as in H9); 32 recorded.
- **Methods**, all at equal size:
  - **frozen:** `orthojump.CellCover(delta=0.7).select(n)` with the frozen defaults (greedy, then an exact ILP for n ≤ 8
    with a 60 s limit; certificate by LP bound). No parameter changes.
  - **markers:** top per-type t-statistic, round robin (`panels.py marker_order`).
  - **hybrid:** knife-edge pair cover (k = 1, delta 0.7), then markers (`panels.py`).
  - **ck-tree:** the CK scaffold (`panels.py ck_tree`).
  - **spapros:** SpaPROS 0.1.6, default `ProbesetSelector(n=n, celltype_key, n_jobs=2)` (shim `np.in1d = np.isin`).
  - **random:** 5 random panels, as a floor.
- **Scoring.** Balanced accuracy on the held-out donors' cells.
  - **LR:** `StandardScaler` + `LogisticRegression(max_iter=3000)`.
  - **RF:** `RandomForestClassifier(300, random_state=0)`.
  - **kNN:** `StandardScaler` + `KNeighborsClassifier(15)`.
  - The decision classifier is LR, as in H9. RF and kNN are recorded.
- **Statistics.** Mean over the 5 folds with the standard error over folds. "Beats by ≥ 0.02" means the mean difference
  is at least 0.02. Wins are counted per (fold, size, classifier).
- **Compute.** Background, below-normal priority, at most 2 worker processes. A SpaPROS run that fails or passes 3 hours is
  recorded as missing, and its comparisons use the folds where it ran.

## Check before the run (not a prediction)

- **W0, reproduction.** On scanpy's bundled `pbmc68k_reduced`, with the handoff's stratified 5-fold split, the library's
  frozen recipe must reproduce the frozen panels in `../headtohead/fresh_sel.json` at 8 and 16 genes.
- Any difference must be explained before the atlas run, for example highly variable genes changing with the scanpy
  version.

**W0 outcome (2026-12-04, before the atlas run): passed, by a substitute route.**
- [`w0_reproduce.py`](w0_reproduce.py) stops at once: scanpy 1.12.6 bundles a `pbmc68k_reduced` without the
  `counts` layer the handoff read. Its log values are not exact rescaled counts (521 of 700 cells are off by up to 0.11).
- [`w0b_equivalence.py`](w0b_equivalence.py) recovers the counts approximately: expm1 of the raw values, divided by each
  cell's smallest nonzero value, then rounded.
  - On that data, the library's frozen recipe and the handoff's own `frozen()` code (copied unchanged from `fresh.py`)
    gave identical panels, 10 of 10 (5 folds × 8 and 16 genes).
  - Both match the handoff's saved panels in `fresh_sel.json` exactly, 10 of 10
    ([`w0b_equivalence.log`](w0b_equivalence.log)).
- The library's own tests pass, 12 of 12, in the new environment: scanpy 1.12.6, scipy 1.18.1, numpy 2.5.5,
  SpaPROS 0.1.6.

## Predictions

From the handoff (the author's claude.ai session, `PREDICTIONS_headtohead.md` and START_HERE), carried to held-out donors:
- **D1 (H9 at donors).** frozen ≥ markers at 8 and 16 genes, LR, on both atlases.
  - **Kill (the recipe overfit easy data):** markers beat frozen by ≥ 0.02 at both sizes on both atlases.
- **D2 (vs SpaPROS, all folds).** frozen ≥ SpaPROS at 8 and 16 genes, LR, on both atlases.
  - **Kill:** SpaPROS beats frozen by ≥ 0.02 at both sizes on both atlases.
- **D3 (H3, hierarchy).** ck-tree beats flat hybrid on these many-type atlases.
  - **Kill (ck-tree dropped, as the handoff ruled):** it loses to hybrid at both 8 and 16 on both atlases. Mixed results
    leave it undecided.
- **C1 (certificate).** The frozen panel is proven ≥ 95% of optimal (value / LP bound) at 8 and 16 genes on every fold.
  - **Miss:** below 95% on any fold.
- **Product kill (the handoff's rule).** SpaPROS beats every orthojump/ck variant by ≥ 0.02 at all sizes AND the
  certificate is loose (C1 misses).

Rivals (Claude Code):
- **R1 (donor shift).** The frozen-minus-markers gain at 8 genes, LR, is below +0.04 on both atlases. On random folds
  it averaged +0.072.
  - **Miss:** ≥ +0.04 on either atlas.
- **R2 (classifiers agree).** At 8 genes, frozen − markers has the same sign under LR, RF and kNN on each atlas.
  - **Miss:** any classifier flips the sign.

**Recorded, with no prediction.**
- Weakest-pair separators and the share of type pairs with no separator, per method (the handoff's PR4).
- Per-fold spread.
- ILP status and the certificate ratio.
- Run time, peak memory and SpaPROS failures.
