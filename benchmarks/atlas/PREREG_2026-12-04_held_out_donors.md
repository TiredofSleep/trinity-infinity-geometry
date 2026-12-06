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

## Outcome (5 December 2026)

Run 4–5 December. Logs: [`atlas_panels.log`](atlas_panels.log), [`atlas_spapros.log`](atlas_spapros.log),
[`atlas_score_kidney.log`](atlas_score_kidney.log), [`atlas_score_mouse_lung.log`](atlas_score_mouse_lung.log),
[`atlas_summary.log`](atlas_summary.log). Every method ran on all 10 folds, with 28 or 29 types per fold. SpaPROS ran 30
of 30, with no failure or timeout. Folds are numbered 0–4, as in the logs.

**Verdicts, as registered.** LR; frozen minus the other method (for D3, ck-tree minus hybrid); mean ± s.e. over the
5 held-out-donor folds.

| | kidney, 8 | kidney, 16 | mouse lung, 8 | mouse lung, 16 | Verdict |
|---|---|---|---|---|---|
| D1 frozen ≥ markers | +0.221 ± 0.026 | +0.235 ± 0.023 | +0.229 ± 0.063 | +0.237 ± 0.049 | **HELD** |
| D2 frozen ≥ SpaPROS | +0.151 ± 0.033 | +0.062 ± 0.026 | +0.148 ± 0.074 | +0.088 ± 0.019 | **HELD** |
| D3 ck-tree beats hybrid | −0.144 ± 0.028 | −0.141 ± 0.042 | −0.167 ± 0.044 | −0.159 ± 0.022 | **KILLED**: ck-tree is dropped |

- **C1 (certificate): HELD.** Every frozen panel is proven ≥ 98.3% of optimal at 8 genes and ≥ 98.8% at 16 (lowest:
  kidney|1, 8 genes). The 60 s exact ILP never beat greedy at 8 genes, on any fold.
- **Product kill: not triggered.** C1 held, and SpaPROS beat frozen at no size.
- **R1 (rival, mine): MISSED.** I predicted that donor shift would shrink the frozen-minus-markers gain at 8 genes below
  +0.04. It was +0.221 and +0.229, three times the +0.072 on random folds.
- **R2 (rival, mine): HELD.** At 8 genes, frozen − markers is positive under LR, RF and kNN on both atlases.
- Wins of frozen per (fold, size, classifier): 87/90 against markers, 67/90 against hybrid, 78/90 against SpaPROS.

**Recorded.**
- Balanced accuracy on the held-out donors, LR, mean over folds (RF and kNN in the summary log):

  | | frozen | hybrid | SpaPROS | ck-tree | markers | random |
  |---|---|---|---|---|---|---|
  | kidney, 8 | 0.467 | 0.449 | 0.316 | 0.305 | 0.246 | 0.073 |
  | kidney, 16 | 0.660 | 0.616 | 0.599 | 0.475 | 0.425 | 0.095 |
  | kidney, 32 | 0.765 | 0.714 | 0.721 | 0.739 | 0.633 | 0.165 |
  | mouse lung, 8 | 0.488 | 0.479 | 0.340 | 0.312 | 0.259 | 0.127 |
  | mouse lung, 16 | 0.667 | 0.665 | 0.579 | 0.506 | 0.430 | 0.236 |
  | mouse lung, 32 | 0.771 | 0.753 | 0.767 | 0.739 | 0.682 | 0.356 |

- Share of type pairs that no panel gene separates, at 8 genes: frozen 0.05, hybrid 0.04, ck-tree 0.19 (kidney) and
  0.16 (mouse lung), markers 0.49 and 0.44.
- Per-fold spread: one fold goes the other way. mouse_lung|0 holds out a single mouse, a 30-month-old male with 8,014
  cells, a third of the atlas. On it, frozen was the worst method at 8 genes: 0.229, against 0.374 for SpaPROS.
- Panel selection took 30–103 minutes per fold, with peak memory 5.7 GB. SpaPROS took 12–20 minutes per run.

**Honest reading.**
- The markers baseline is weak by construction here. One gene per type, round robin, reaches at most 8 of the 28–29
  types with 8 genes and 16 with 16. At 32 genes, more genes than types, the gap shrinks to +0.131 and +0.090. That,
  not robustness to donors, is most of why R1 missed.
- The bar that matters is SpaPROS, a published method. Frozen beat its default settings by 0.06–0.15 at 8 and 16 genes,
  on held-out donors, on both atlases, under all three classifiers. At 32 genes the gap closes: +0.044 (kidney),
  +0.005 (mouse lung).
- The hybrid (knife-edge pair cover, then markers; also orthojump) is close behind frozen at 8 and 16 genes: +0.018 and
  +0.044 (kidney), +0.009 and +0.003 (mouse lung).
- The certificate bounds the cover objective, not accuracy.

**Post hoc** (written after the verdicts; decides nothing).
- What the panels are made of ([`posthoc_descriptives.py`](posthoc_descriptives.py),
  [log](posthoc_descriptives.log)). The frozen panels use bright, widely expressed genes. At 8 genes the median frozen
  gene is detected in 37% of kidney cells (2.7 UMIs per cell, expression rank 168) and in 69% of mouse lung cells (13.5
  UMIs per cell, rank 70). Typical choices: IGFBP7, B2M, CD74, FCER1G, HLA-DRA; Cst3, Fth1, Cd74, Tmsb4x. Marker genes
  sit near rank 2,000–2,500 and SpaPROS genes near rank 400–600. Imaging-based spatial methods usually avoid genes this
  bright (optical crowding).
  - *Note added 5 December:* that last sentence was too strong. SpaPROS's own brightness limit (0.99 quantile of
    log1p counts per 10,000 ≤ 6) allows most of these genes. It removes MALAT1, B2M, Cd74, Tmsb4x, Fth1 and a few others:
    0–3 of the frozen 8-gene panel per fold (W1 in
    [`PREREG_2026-12-05_brightness_ceiling.md`](PREREG_2026-12-05_brightness_ceiling.md)).
- Trivial rankings ([`posthoc_baselines.py`](posthoc_baselines.py), [log](posthoc_baselines.log)): the brightest genes,
  the most variable genes, and scanpy's dispersion ranking, scored the same way.
  - Kidney: frozen beats the best of them by +0.152 ± 0.024, +0.177 ± 0.015 and +0.110 ± 0.014 at 8, 16 and 32 genes
    (LR), on 5 of 5 folds each. The cover recipe adds much more than brightness.
  - Mouse lung: simply taking the brightest genes comes close. Frozen leads by +0.067 ± 0.039, +0.029 ± 0.039 and
    +0.039 ± 0.020, on 4 of 5 folds. The brightest genes alone beat SpaPROS at 8 and 16 genes there (0.421 against
    0.340; 0.638 against 0.579).
  - So on these data small panels win with bright genes, and in mouse lung most of frozen's margin over SpaPROS is that.

**The standby, and what was done about it.** The PC entered Modern Standby at 01:16 on 5 December (Windows System log,
Kernel-Power 506) and stayed there until 09:00, freezing both jobs. At 09:05 both were restarted, with the Claude app
holding the PC awake. The units running at the time, panels for kidney|2 and SpaPROS for kidney|2 at 8 genes, were
recomputed from scratch, because the 8-gene ILP has a 60 s wall-clock limit. kidney|1 finished at 01:21, after standby
began; [`standby_check.py`](standby_check.py) recomputed it in a fresh process: identical panels and certificates at 8, 16 and 32 genes ([log](standby_check.log)). Runtimes recorded
for units finished before 01:16 or started after 09:05 are clean.

**Process change (no protocol change).** Scoring ran as two processes, one per atlas (`atlas_score.py kidney`,
`atlas_score.py mouse_lung`), within the registered limit of two workers. `atlas_summary.py` reads both files.

**What this does not show.**
- No comparison with scGeneFit (Dumitrascu et al., *Nat Commun* 2021: LP marker selection with pairwise separation),
  the closest prior art, or with other panel methods.
- Two atlases, both 10x 3' v2, chosen from metadata by Claude Code; dissociated cells, not spatial data.
- SpaPROS at default settings only.
- No brightness ceiling, which a real imaging panel would need.

**A next test, if wanted (not registered).** The same protocol with a brightness ceiling applied to every method, the
brightest-genes ranking as a registered baseline, scGeneFit added, and a third atlas chosen before looking.
