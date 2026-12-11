# Preregistration (11 December 2026): protein audit of three HIPC tubes on CITE-seq antibody counts, held-out donor

**Status: REGISTERED on 11 December 2026, before any accuracy was computed on these data.** The author said yes to the
download that day. Before registering, only data facts were read: the antibody list, the label names, and the label
counts per donor. Any later change is an amendment: dated, explained here, and made before any accuracy is read.

## Why this test

- Queue item 17, which is HOME_TODO item 1. A protein panel should be audited only on data that measures it.
- The file named first, pbmc_10k_protein_v3, measures 11 of the tubes' 23 markers (see
  [`HIPC_TUBES_COVERAGE_2026-12-11.md`](HIPC_TUBES_COVERAGE_2026-12-11.md)).
- The question: on donors it has not seen, does ProofPanel's 7-channel pick sort the populations a tube is built for at
  least as well as the tube? ProofPanel picks from the same antibody list, at the same budget.

## Data

- **Source.** Hao et al. 2021 (Cell 184:3573), GEO GSE164378, 3' CITE-seq of 161,764 PBMCs from 8 donors (P1-P8), each
  sampled at 3 time points.
- **Antibodies.** 228, four of them isotype controls. `fetch_hao.py` fetches only the antibody counts and the cell
  metadata, checks the file sizes against GEO's listing, and records SHA-256 hashes.
- **Labels.** Hao's three label levels (celltype.l1/l2/l3). They were made from RNA and protein together (weighted
  nearest neighbours).
- **Values.** log1p(count), each antibody on its own, like one cytometer channel each. No normalization across
  antibodies: CLR would mix unmeasured antibodies into every channel, which a 7-colour tube cannot do.
- **The dump channel.** For the DC/mono/NK tube it is log1p of the summed counts of CD3, CD19 and CD20, because one
  fluorochrome on three antibodies reads their sum.

## Tubes

Each tube's channels are listed in Finak et al. 2016 (Sci Rep 6:20686), Table 1.

| Tube | Audited? | Job classes (from Hao's labels) |
|---|---|---|
| Treg: CD25, CD4, CCR4, CD127, CD45RO, CD3, HLA-DR | yes, 7 of 7 measured | Treg naive (l3), Treg memory (l3), CD4 naive, CD4 memory (CD4 TCM + TEM + CTL), other (5 classes) |
| B cell: CD24, CD19, CD27, CD38, CD20, CD3, IgD | yes, 7 of 7 measured | B naive, B intermediate, B memory, Plasmablast, other (5 classes) |
| DC/mono/NK: CD56, CD123, CD11c, CD16, CD3+CD19+CD20 dump, CD14, HLA-DR | yes, 7 of 7 measured | CD14 Mono, CD16 Mono, cDC (cDC1 + cDC2), pDC, NK, NK CD56bright, Lineage+ (all T and B cells) (7 classes) |
| T cell: CCR7, CD4, CD45RA, CD38, CD8, CD3, HLA-DR | **no**: CCR7 is not in Hao's panel | n/a |
| Th1/2/17: CXCR3, CD4, CCR6, CD38, CD8, CD3, HLA-DR | **no**: CXCR3 is not in Hao's panel | n/a |

- **"other".** Every other cell except doublets, platelets and erythrocytes. The Treg tube's "other" also leaves out
  proliferating CD4 cells, which could be either Treg or conventional.
- **cDC.** cDC1 and cDC2 are merged because the tube's mDC gate (CD11c) does not split them.
- **Dropped from the DC/mono/NK tube.** ASDC, HSPC, ILC, proliferating NK cells, doublets, platelets and erythrocytes.
- **Clones.** Hao has two clones each of CD3, CD4, CD38 and CD56, and its clone identities were not downloaded. The
  tube gets whichever combination of clones scores best by 3-fold cross-validation (by cell, LR) on the training
  donors' classifier sample. That is the tube's best case.

## Protocol

- **Folds.** Leave one donor out, so 8 folds. Each test set is every job-class cell of the held-out donor.
- **ProofPanel.** The frozen recipe: CellCover, delta 0.7, `select(7, exact_up_to=0)`, with the LP certificate.
  - It runs on at most 500 cells per class from the 7 training donors (seed 20261211).
  - It chooses from 224 antibodies. For the DC/mono/NK tube there are also the two dump channels, one per CD3 clone, so
    every tube channel is among the candidates.
- **Classifiers.** Each trains on at most 2,000 cells per class from the training donors.
  - Logistic regression decides.
  - Random forest is recorded for the tube and for ProofPanel.
  - Markers and random panels (mean of 5) are recorded as references.
- **Score.** Balanced accuracy on the held-out donor.
- **Reports.** There is one product report per tube (`orthojump.report`), on at most 2,000 cells per class pooled over
  all 8 donors.
  - Its expected accuracy is 3-fold cross-validation by cell with donors pooled, and each report says so.
  - Its ProofPanel is the product default (exact ILP up to 8), so its panel can differ from the test's frozen panel.

## Predictions

- **A1 (per tube).** ProofPanel >= tube by LR, as a mean over the 8 held-out donors.
  - HELD: >= 0.
  - KILLED: <= -0.02.
  - MIXED: anything else.
  - The standard error, and the number of donors on which ProofPanel is ahead, are reported.
- **A2.** Every ProofPanel panel is proven >= 95% of optimal coverage.
- **R11 (Claude Code).** ProofPanel - tube >= +0.02 on the Treg tube.
  - Reason: the tube spends CCR4 and HLA-DR on activation states that Hao's labels do not separate, while ProofPanel
    can use antibodies such as TIGIT and CD45RA that do.
- **R12 (Claude Code).** |ProofPanel - tube| <= 0.02 on the B cell and DC/mono/NK tubes.
  - Reason: those tubes were designed for the very populations labelled here.

**Recorded, with no prediction:** RF; per-donor differences; the tube's clone variants; markers and random panels;
certificate ratios; each report's flagged blind spots.

## Caveats, stated before the run

- **The labels partly come from protein.** A panel that includes a gating antibody gets credit for it. Both arms can
  pick such antibodies, but only ProofPanel can pick from all 224.
- **Single antibodies only.** ProofPanel picks single antibodies; the only multi-antibody channels it can choose are
  the given dump channels. This audit ignores the fluorochrome and spillover limits that real panels face.
- **Narrow source.** One study and one chemistry (3' CITE-seq, TotalSeq-A). Flow cytometry intensities are not
  antibody counts.

## Compute

One process at below-normal priority with 2 BLAS threads. It runs alongside the cytometry test's SCMER arm.

## Scripts (written 11 December, before any accuracy)

- `fetch_hao.py`: download, size check, one-time conversion.
- `hipc_audit.py`: folds, panels, scores, verdicts and the three reports.
- `hipc_smoke_test.log`: the whole chain on synthetic data shaped like the real file. Every stage runs; the numbers
  mean nothing.

## Amendments

None.

## Outcome (11 December 2026, run 16:41-16:46)

The run took 4 minutes. Outputs:
- `hipc_audit.log` and `hipc_audit.json`: the numbers;
- `hipc_treg.html`, `hipc_bcell.html` and `hipc_dcmononk.html`: the three product reports (each with a `.json`).

All scores are LR balanced accuracy on the held-out donor, as a mean over 8 donors. SE is the standard error of the
mean difference.

| Tube | Tube | ProofPanel | ProofPanel - tube (SE) | ProofPanel ahead | A1 |
|---|---|---|---|---|---|
| Treg | 0.8266 | 0.8439 | +0.0173 (0.0099) | 5 of 8 donors | **HELD** |
| B cell | 0.8791 | 0.8944 | +0.0153 (0.0064) | 7 of 8 | **HELD** |
| DC/mono/NK | 0.9457 | 0.9354 | -0.0103 (0.0071) | 2 of 8 | **MIXED** |

- **A2 HELD.** The lowest certificate was 99.1%, and every Treg panel was proven at 100.0%.
- **R11 (mine) MISSED.** Treg came in at +0.0173, short of +0.02.
- **R12 (mine) HELD.** B cell +0.0153 and DC/mono/NK -0.0103, both within 0.02.
- **Recorded.**
  - RF points the same way: Treg +0.0096, B cell +0.0156, DC/mono/NK -0.0097.
  - The references, in the order Treg, B cell, DC/mono/NK: markers 0.8002, 0.8421 and 0.9387; random 0.3948, 0.4334
    and 0.5349.
  - The largest single DC/mono/NK loss is donor P8, at -0.055.

**What it says.**
- **The two lymphocyte tubes.** A same-size pick from the antibody list sorts Hao's labelled populations a little
  better on new donors, by +0.015 to +0.017. The gain is on the hardest classes. In the pooled reports, recall rose for
  Treg memory (0.66 to 0.72), Treg naive (0.80 to 0.84) and B intermediate (0.70 to 0.78).
- **The DC/mono/NK tube.** The classic design is slightly better. ProofPanel's frozen panels left out CD14 and HLA-DR
  and lost recall on CD14 monocytes (0.947 for the tube against 0.903 in the pooled report).
- **The margins are small.** None of the three differences reaches 0.02.

**A defect the audit exposed.** ProofPanel treats two clones of one target as two separate measurements.
- In every Treg fold it picked both CD4 clones (CD4-1 and CD4-2).
- The Treg report then suggests adding the second CD4 clone to the tube.
- With antibody counts, two clones average out counting noise. A real panel would not spend a channel that way.
- Product fix (queued): group clones by target and allow one per group. Nothing was changed here, because the run is
  registered.

**Caveats, as registered.**
- The labels partly come from protein.
- Single antibodies only; no fluorochrome or spillover limits.
- One study and one chemistry.
- The T cell and Th1/2/17 tubes are not audited (no CCR7 or CXCR3 in the panel).
