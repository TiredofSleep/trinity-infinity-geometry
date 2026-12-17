# Protein audit of the five HIPC tubes: the named dataset cannot support it (11 December 2026)

Queue item 17; HOME_TODO item 1. **Not run.** No accuracy was computed. The only file read was the dataset's 1.5 KB
feature reference.

## The tubes

These are the HIPC / Stanford HIMC Lyoplate panels from Finak et al. 2016 (Sci Rep 6:20686, Table 1). Each tube also has
a dead-cell dye.

| Tube | Markers |
|---|---|
| T cell | CCR7, CD4, CD45RA, CD38, CD8, CD3, HLA-DR |
| Treg | CD25, CD4, CCR4, CD127, CD45RO, CD3, HLA-DR |
| B cell | CD24, CD19, CD27, CD38, CD20, CD3, IgD |
| DC/mono/NK | CD56, CD123, CD11c, CD16, CD3+CD19+CD20 (one dump channel), CD14, HLA-DR |
| Th1/2/17 | CXCR3, CD4, CCR6, CD38, CD8, CD3, HLA-DR |

## What 10x pbmc_10k_protein_v3 measures

The file has 17 antibody features: 14 targets plus 3 isotype controls. The targets are CD3, CD4, CD8a, CD14, CD15, CD16,
CD56, CD19, CD25, CD45RA, CD45RO, PD-1, TIGIT and CD127. The feature reference used was
`pbmc_10k_protein_v3_feature_ref.csv` from cf.10xgenomics.com.

| Tube | Measured | Missing |
|---|---|---|
| T cell | 4 of 7: CD3, CD4, CD8, CD45RA | CCR7, CD38, HLA-DR |
| Treg | 5 of 7: CD3, CD4, CD25, CD127, CD45RO | CCR4, HLA-DR |
| B cell | 2 of 7: CD3, CD19 | CD20, CD24, CD27, CD38, IgD |
| DC/mono/NK | 3 of 7: CD14, CD16, CD56; the dump channel only in part (CD3 and CD19, no CD20) | CD123, CD11c, HLA-DR |
| Th1/2/17 | 3 of 7: CD3, CD4, CD8 | CXCR3, CCR6, CD38, HLA-DR |

- The five tubes use 23 distinct markers, and the file measures 11 of them.
- HLA-DR, used in four of the five tubes, is absent, and so is CD38, used in three.
- No tube is complete.
- Scoring a tube on this file would repeat the PBMC3k mistake: the tube would be judged on data that doesn't measure
  it. The PBMC3k run failed because the RNA was barely detected; this one would fail because the antibodies are missing.

## A fair alternative (needs the author's yes before download)

The dataset is Hao et al. 2021 (Cell 184:3573; GEO GSE164378): 3' CITE-seq of PBMCs from 8 donors, 228 antibodies,
with expert labels at three levels of detail.

- **Download.** Only the antibody counts and the cell metadata are needed, about 109 MB in total; the RNA is not needed:
  - GSM5008738 matrix (104,745,344 bytes);
  - GSM5008738 barcodes (683,095 bytes) and features (1,373 bytes);
  - `GSE164378_sc.meta.data_3P.csv.gz` (3.0 MB).
- **Check.** The fetch script stops if any of the 23 tube markers is missing.
- **Folds.** Eight donors allow held-out-donor folds. A one-donor file allows only a split by cell.
- **Caveat.** The labels were made from RNA and protein together (weighted nearest neighbours), so they partly depend on
  antibodies. A panel that contains a gating antibody gets credit for it. The registration would say so.
