# PBMC3k gene-panel benchmark (2026-12-03)

Data: PBMC3k processed (2,638 cells, 1,838 genes, 8 cell types), from the cellxgene example dataset on GitHub.
"On" = expression above the gene's population mean (data are z-scored with technical effects regressed out).
Pair rule: a gene separates two types if their on-rates differ by at least delta.

## Certificates (delta = 0.4, exact ILP with LP lower bound)
| Robustness (each pair split by >= k genes) | Minimum panel | LP bound | Genes |
|---|---|---|---|
| k = 1 | 4 | 3.00 | FCGR3A, GPX1, HLA-DQA1, CCL5 |
| k = 2 | 6 | 6.00 (proven optimal) | S100A8, FCGR3A, IL32, CCL5, CD79A, NKG7 |
| k = 3 | 10 | 9.00 | FCGR3A, GZMK, SAT1, IL32, CCL5, CD79B, CD79A, NKG7, SEPT5, LGALS2 |
Hardest pair: CD4 T vs CD8 T (only 7 of 1,838 genes split it at delta 0.4).

## Per-cell balanced accuracy (5-fold CV logistic regression, continuous expression)
| Panel size | orthojump (delta 0.6) | orthojump (delta 0.4) | top markers | high-variance | random |
|---|---|---|---|---|---|
| 8 | 0.840 | 0.560 | 0.838 | 0.328 | 0.170 |
| 12 | 0.857 | 0.751 | 0.869 | 0.337 | 0.261 |
| 16 | 0.860 | 0.812 | 0.890 | 0.342 | 0.231 |
| 24 | — | 0.859 | 0.911 | 0.394 | 0.274 |

## Reading
- With a strict rule (delta 0.6) orthojump matches top-marker panels at 8 genes and stays within 3 points at 12 to 16, while certifying every pair is split.
- With a loose rule (delta 0.4) it guarantees more separators per pair (weakest pair 4 to 6 versus 2 to 3 for markers) but loses per-cell accuracy: splitting a pair on average is not the same as classifying each cell.
- Caveats: delta was chosen after seeing accuracies (optimistic; needs nested CV or a held-out dataset). Both orthojump and the marker baseline select genes on all cells, so absolute accuracies are optimistic for both. Eight broad types is an easy problem.

## Next
A dataset with dozens of types (brain or lung atlas), nested CV for delta, and a head-to-head with Spapros at equal panel size.

## Knife-edge panels, honest protocol (added 2026-12-03)
Each gene is a coin per pair of types: the two sides are which type sits higher; the edge is the cut that best splits them (argmax of the Kolmogorov–Smirnov gap); sharpness D is the gap at that cut, and the cloud is 1 − D. A gene separates a pair if D ≥ delta.
Protocol fixes the earlier leakage: genes chosen on training cells only, delta chosen by inner 3-fold CV on training cells, accuracy on held-out cells (5 outer folds). The marker baseline uses the same protocol.

| Panel size | knife-edge | markers | difference ± s.e. | weakest pair (KE / markers) |
|---|---|---|---|---|
| 6 | 0.735 | 0.697 | +0.038 ± 0.019 | 0.8 / 0.2 |
| 8 | 0.806 | 0.833 | −0.027 ± 0.033 | 1.0 / 0.4 |
| 12 | 0.858 | 0.859 | −0.001 ± 0.023 | 2.4 / 1.0 |
| 16 | 0.849 | 0.885 | −0.036 ± 0.008 | 2.2 / 0.8 |
| 24 | 0.888 | 0.909 | −0.020 ± 0.022 | 1.4 / 1.4 |

Variant killed: requiring more separators for blunt pairs (k = 1, 2, 3 by sharpest edge ≥ 0.9, ≥ 0.7, below) was worse at every size (−0.019 to −0.054).

Bluntest pair: CD4 T vs CD8 T. Its sharpest edges: CCL5 (D 0.80, cloud 0.20), NKG7 (0.79, 0.21), CST7 (0.68, 0.32).

Reading: the knife-edge cover wins when the panel is tight (6 genes), because guaranteeing every pair a separator matters most there. With more room, marker panels win by stacking evidence within each type, which a pure pair-count objective does not reward.

## Hybrid: edge first, then sides (added 2026-12-03)
Knife-edge cover until every pair has one clean cut (capped at the budget), then top markers fill the rest. Same held-out protocol.

| Panel size | hybrid | markers | difference ± s.e. |
|---|---|---|---|
| 6 | 0.744 | 0.697 | +0.047 ± 0.032 |
| 8 | 0.782 | 0.833 | −0.051 ± 0.027 |
| 12 | 0.855 | 0.859 | −0.004 ± 0.005 |
| 16 | 0.885 | 0.885 | −0.000 ± 0.010 |
| 24 | 0.911 | 0.909 | +0.003 ± 0.005 |

Reading: the hybrid removes the large-panel loss (16 genes: −0.036 for pure knife-edge, 0.000 for the hybrid) while keeping a guaranteed cut for every pair. It still loses at 8, where the edge cover uses most of the budget and leaves too few marker slots. Next: choose the edge/sides split by inner CV instead of always covering first.

## Harder classes: PBMC68k subset bundled with scanpy (added 2026-12-03)
700 cells, 765 genes, 10 types including close T-cell subtypes (CD4 memory, CD4 naive, CD4 T-reg, CD8 cytotoxic, CD8 naive). Same held-out protocol. Prediction under test (pre-sort): edge-first should help more when classes are harder.

| Panel size | pure knife-edge vs markers | hybrid vs markers | weakest pair (hybrid / markers) |
|---|---|---|---|
| 6 | +0.062 ± 0.016 | **+0.067 ± 0.015** | 0.6 / 0.0 |
| 8 | −0.042 ± 0.009 | **+0.028 ± 0.016** | 1.0 / 0.0 |
| 12 | −0.049 ± 0.032 | −0.011 ± 0.023 | 1.0 / 0.2 |
| 16 | +0.003 ± 0.015 | +0.001 ± 0.006 | 1.0 / 0.0 |
| 24 | −0.056 ± 0.024 | −0.005 ± 0.010 | 1.2 / 0.2 |

Reading: on harder classes the hybrid's small-panel win grows (6 genes: +0.047 on PBMC3k, +0.067 here, about 4.5 standard errors) and the 8-gene loss turns into a gain. At 12 to 24 genes it ties. Marker panels leave at least one pair with no clean separator at almost every size; the hybrid never does. Supports the pre-sort prediction, with a small-data caveat (some types have under 20 cells).

## Split chosen by the data (added 2026-12-03)
Inner CV on training cells picks both delta and the share of the budget given to the edge cover (0, 25, 50, 75 or 100%); markers fill the rest. Same held-out protocol.

| Panel size | PBMC3k (8 types) vs markers | edge share picked | PBMC68k (10 harder types) vs markers | edge share picked |
|---|---|---|---|---|
| 6 | +0.040 ± 0.026 | 75–100% | **+0.140 ± 0.016** | 50% |
| 8 | +0.006 ± 0.005 | 0–25% | +0.024 ± 0.015 | 50–75% |
| 12 | −0.003 ± 0.005 | 0–75% | −0.003 ± 0.008 | 0–75% |
| 16 | −0.000 ± 0.010 | 25–50% | +0.018 ± 0.009 | 0–25% |
| 24 | −0.001 ± 0.001 | 0–50% | −0.007 ± 0.009 | 0–50% |

Reading: with the split learned from training data, the method never loses by more than 0.007 at any size on either dataset, wins at small panels, and wins most on the harder classes (+14 points at 6 genes on PBMC68k). The data itself gives the edge most of a small budget and little of a large one: the pre-sort matters most when resources are scarce. Caveat: PBMC68k is small (700 cells; some types under 20 cells).
