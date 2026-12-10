# Cytometry test: data and rivals, from metadata only (10 December 2026)

Nothing below was downloaded or installed. Facts come from the hosts' metadata (HTTP headers, PyPI's JSON API, GitHub
pages) on 10 December 2026.

## Data

| | Levine_32dim (required) | Samusik_all (optional) | Samusik_01 (queue's optional) |
|---|---|---|---|
| What | human bone marrow, mass cytometry, 2 healthy donors (H1, H2) | mouse bone marrow, 10 mice | one of those mice |
| Markers / populations | 32 surface markers, 14 manually gated populations | 39 markers, 24 populations | 39 markers, 24 populations |
| Cells | 265,627, of which 104,184 gated and 161,443 ungated | not checked | not checked |
| Source | Levine et al. 2015 (Cell 162:184), via HDCytoData | Samusik et al. 2016, via HDCytoData | same |
| File | `Levine_32dim_SE.rda`, 44,173,817 bytes, MD5 (storage ETag) 5ca702a1ea5097786bbcd3a12db9e3fa | `Samusik_all_SE.rda`, 192,164,364 bytes | `Samusik_01_SE.rda`, 19,851,527 bytes |
| URL | https://experimenthub.bioconductor.org/fetch/2240 (redirects to Bioconductor's storage at mghp.osn.xsede.org) | .../fetch/2246 | .../fetch/2244 |

- FlowRepository (FR-FCM-ZZPH), where the FCS files of the clustering benchmarks live, serves an expired TLS
  certificate (checked with curl: SEC_E_CERT_EXPIRED). It is not used.
- Cytobank (experiment 46102) needs a login. It is not used.
- The ExperimentHub file is R's serialization of a SummarizedExperiment. It is read with the `rdata` package's parser
  (pure Python; no R code runs). `fetch_levine.py` converts it once to an `.npz` and checks the published shape.
- Samusik_01 is a single mouse, so it cannot hold out an animal. Samusik_all can (10 mice); it is listed here as the
  stronger optional second, for the author to choose.

## Rivals

| Rival | Language | Install | Status here |
|---|---|---|---|
| markers, random, mRMR | Python (this repo) | none | ready |
| SepSolve | Python (this repo: HiGHS port of its LP and its own c-tuning, used in the H-series) | none | ready |
| PhenotypeCover (Hasanaj et al. 2022) | Python | `phenotype-cover` 0.9 (MIT, 0.01 MB, pure Python) + `multiset-multicover` 1.0 (MIT, C++). No Python 3.12 Windows wheel, so it is built from source; Visual Studio 2022 with the C++ tools is installed here | needs the author's yes |
| CellCover, Johns Hopkins (Ji et al., eLife 2025) | Python (also R) | `CellCover` 0.1.9 (no license stated) + `gurobipy` 14.0.0 (10.4 MB, proprietary; its bundled trial license only solves small models, about 2,000 variables and constraints). One covering problem per population with up to 500 cells and 32 markers is about 532 variables, so it fits | needs the author's yes |
| SCMER (Liang et al. 2021) | Python | `scmer` 0.1.3 (MIT, 0.02 MB) + `torch` (2.15.0 wheel 126.7 MB) | needs the author's yes |
| MiniMarS (bioRxiv 2025) | R | R plus Bioconductor packages; R is not installed here | needs an R install; proposed to skip |
| RECOMBINE (Genome Research, May 2026) | R (github.com/korkutlab/recombine; license field NOASSERTION) | `devtools::install_github`, with Seurat and tidyverse | needs an R install; proposed to skip |

- Reader for the data: `rdata` 1.1.0 (0.29 MB; it needs `xarray`, 1.5 MB, not yet installed).
- SCMER lists `torch` as a hard requirement (its requirements.txt).
- The Hopkins package's source could not be read before install (PyPI's inspector shows a bot check). Its calls in
  `cyto_outside.py` follow its PyPI README; they are checked on install.
- RECOMBINE and SCMER choose markers without labels. The others use the population labels.
