# Test-dataset search, 11-12 December 2026 (metadata only)

The registered rule (PREREG_2026-12-12_second_cut_cap.md, carried over unchanged into
PREREG_2026-12-12_graded_accumulation.md) was applied by a delegated search agent.
- **What it read:** repository pages, the APIs that return metadata, and papers.
- **What it did not do:** download any data file, log in anywhere, or submit any form.
- **Not stated counts as not passing,** because the rule forbids judging from a data file.

## The pick

**Human Skin MERFISH Atlas.** Restrepo et al., *Nat Genet* 58:903-915 (2026). Zenodo record
[16795569](https://zenodo.org/records/16795569) ("A single-cell spatial census of human skin anatomy"),
DOI 10.5281/zenodo.16795569.
- **Licence:** `cc-by-4.0`, open access.
- **File:** `merfish.integrated_annotated.h5ad`, 3,280,003,238 bytes, md5 `8d11329603920a3ec599a2bf6df3b9a6`. Verified
  against the record's own API on 12 December.
- **Contents, as documented in the record:**
  - donors: `obs['donor_id']`, 22 donors;
  - labels: `obs['cell_type.broad']` and `obs['cell_type.detailed']`;
  - raw counts: `layers['counts']` ("raw integer counts");
  - 1,201,886 cells.
- **Levels, per the paper:** 18 major populations (broad) and 45 cell types (detailed).
- **Lineages, as the paper names them; exact strings in the file not yet seen:**
  - fibroblasts: Papil Fib, Retic Fib I/II, Perivasc Fib I/II and others;
  - mural: Peri and SM;
  - myeloid: CD1C+, CLEC9A+ and CCR7+ DCs, Langerhans cells, monocytes and macrophages.

**What decides it.** Imaging comes first in the choice order, then donors.
- Skin's 22 donors are the most among imaging datasets confirmed to pass all seven requirements.
- **The runner-up** is multiple myeloma bone marrow, Xenium 5K ([23407085](https://zenodo.org/records/23407085)): 21
  individuals, CC BY 4.0. Its lineage condition holds only under the literal reading ("Macrophage", "Monocyte",
  "Dendritic cell").

## Judgement calls (recorded so the author can overrule them)

1. **Not stated means failed.**
   - HPV16 vulvar CosMx ([17696597](https://zenodo.org/records/17696597)) has 25 individuals and CC BY 4.0. Its
     labels include fibroblast states F_0-F_8 and macrophage states M_0-M_10.
   - But no page, paper or GEO entry states raw counts per cell (requirement 2) or a donor ID per cell (requirement 4).
   - Settling it would mean opening its 1.45 GB file, which the rule forbids. With both, it would rank first.
2. **GEO states no licence, so it fails requirement 5.**
   - GEO's disclaimer says submitters may claim copyright, so no CC0 or CC BY or public-domain grant is stated.
   - This removes Vannan et al.'s pulmonary fibrosis Xenium (GSE250346; 35 lungs). Its labels were not verified.
3. **The literal reading of requirement 3** (any two types of a listed lineage) was applied, and the strict reading
   was noted. It does not affect the pick, which passes both.
4. **Kidney biopsy and kidney-tumour sets** were flagged but not excluded: they are not the kidney atlas already used.
5. **Blood as tissue** matters only for the RNA-seq fallback below.

## Imaging candidates considered (first requirement failed)

| Dataset (record) | Assay | Donors | Licence | First failed |
|---|---|---|---|---|
| Synovial Xenium 5K (Zenodo 24033917) | Xenium 5K | 70 patients | cc-by-4.0, access **restricted** | 5 |
| Vannan pulmonary fibrosis (GEO GSE250346) | Xenium | 35 lungs | none stated (GEO) | 5 (judgement 2) |
| HPV16 vulvar (Zenodo 17696597) | CosMx 1K | 25 | cc-by-4.0 | 2 (not stated; 4 also) |
| **Skin MERFISH atlas (Zenodo 16795569)** | MERFISH | 22, `donor_id` | cc-by-4.0 | **passes all** |
| Multiple myeloma marrow (Zenodo 23407085) | Xenium 5K | 21, `sample_id` | cc-by-4.0 | passes (literal reading of 3) |
| Renal cell carcinoma (Zenodo 12730227) | CosMx | 21 tumours | cc-by-4.0 | 3 (author labels not in the deposit) |
| Acute interstitial nephritis (Zenodo 21793755) | Xenium 5K | 20 | cc-by-4.0 | 2 (not stated) |
| Dermatomyositis / lupus skin (Zenodo 20386623) | Xenium 5K | 19 biopsies | cc-by-4.0 | 2 (not stated) |
| Synovium RA/OA/healthy (Zenodo 23270996) | CosMx 1K | 12 | cc-by-4.0 | 3/4 (not stated) |
| Kidney, checkpoint-inhibitor nephritis (Zenodo 18225353) | Xenium 5K | 8 | cc-by-4.0 | 3 (not stated) |
| Liver MERFISH (Zenodo 10634153) | MERFISH | 6 | cc-zero | 3 (fewer than 12 types) |
| Alzheimer's cortex (Zenodo 8206638) | Xenium | 6 | cc-by-4.0 | 3 (not stated) |
| EGFR lung adenocarcinoma (Zenodo 22923703) | Xenium | 5 | cc-by-4.0 | 3 (not stated) |
| Human cortex, Fang 2022 (Zenodo 6819663) | MERFISH | 4 | cc-zero | 3 (no fibroblast or myeloid states) |
| Basal-cell carcinoma (Zenodo 14330691) | CosMx 6K | 4 | cc-by-4.0 | 3 (not stated) |
| Psoriasis (Zenodo 17197221) | CosMx | 4 | cc-by-4.0 | 3 (no labels) |
| Pancreatic cancer (Zenodo 25063596) | CosMx 1K | 4 | CC BY 4.0 | 3 (AtoMx clusters only) |
| Uterine carcinosarcoma (Zenodo 19828316) | CosMx | not stated | cc-by-4.0 | 3/4 (not stated) |
| Colorectal cancer, MSS (Zenodo 21061928) | CosMx + Xenium | not stated | cc-by-4.0 | 4 (not stated) |
| Melanoma brain metastasis (Zenodo 10712720) | Xenium | not stated | cc-by-4.0 | 2 (not stated) |
| Pulmonary fibrosis, Oxford (Zenodo 15220246) | Xenium | not stated | cc-by-4.0 | 2 (not stated) |
| Mononucleosis tonsil (Zenodo 15599329) | CosMx | not stated | cc-by-4.0 | 2 (not stated) |
| Skin cancer atlas (Zenodo 7373889) | CosMx | not stated | cc-by-4.0 | 2 (not stated) |
| Platform benchmark TMAs (Zenodo 16848917) | Xenium / MERSCOPE / CosMx | not stated | cc-by-4.0 | 3 (not stated) |
| Breast cancer lymphoid structures (Zenodo 18917100) | Xenium 5K | 6 samples | cc-by-4.0 | 2 (log1p only) |
| Lung cancer stem-immunity hubs (Zenodo 11198494) | MERFISH | 4 | cc-by-4.0 | 3 (no labels) |
| Human Skin Cell Atlas, Xenium (Zenodo 22706161) | Xenium | - | cc-by-4.0 | 7 (about 11 GB) |
| Postnatal lung (Zenodo 17155546) | Xenium | 5 | cc-by-4.0 | 7 |
| Lymph node lymphoma (Zenodo 18474620) | Xenium 5K | 2 | cc-by-4.0 | 4 |
| NanoString/Bruker NSCLC showcase | CosMx | 5 patients | website terms of use | 3 / 5 |
| Vizgen FFPE immuno-oncology release | MERSCOPE | - | registration form | 5 |
| 10x Genomics Xenium public datasets | Xenium | 1-2 samples each | CC BY 4.0 | 4 |
| Carotid plaque, Pauli 2025 (Zenodo 17526248) | Xenium | - | - | 6 (used) |

**Other imaging records that failed quickly:**
- **Requirement 4** (too few donors): 17781898, 17212542, 15597680, 23928600, 10420367, 20737136 and 19450420.
- **Requirement 1:** 21873496 (mouse) and 24451144 (Visium).
- **Requirement 3** (no labels): 8333281, 15059437, 20274921, 23269973 and 17953268.
- **Requirements 3 and 7:** 11108209, 15789780 and 20271646.
- **Requirement 5** (restricted or embargoed): 22332038, 20402498, 24890529, 21918000, 21570353, 18328035, 18244722,
  23987683, 24310609, 24116112, 25066163, 24888642 and 24206822.
- **Requirement 7:** 22489310 (a third-party copy of Vannan, 8.75 GB).
- **ArrayExpress E-MTAB-15458** (3 samples): requirement 3 not stated.

## RNA-seq candidates (CELLxGENE: CC BY 4.0, raw counts and `donor_id` required by its schema)

These come after any imaging dataset that passes, so none is chosen.
- **OneK1K:** 981 donors, 29 types. Passes if blood counts as tissue.
- **Gut myeloid atlas:** 223 donors. It may overlap the fetal gut atlas already used.
- **Indonesia PBMC:** 199 donors. Blood.
- **Checkpoint-blockade cancer:** 167 donors, 31 types. Passes.
- **Interstitial lung disease:** 119 donors, 33 types. Passes.

## Searches

- **CELLxGENE.** The curation API's dataset list (2,306 datasets), filtered locally:
  - Homo sapiens with RNA assays: 1,225;
  - at least 3 donors, at least 12 types and a lineage match: 357;
  - at most 5 GB: 295.
  - CELLxGENE holds no human imaging datasets.
- **Zenodo.** Record search for xenium, cosmx, merscope and merfish (660 unique records), and targeted queries
  combining those with human, fibroblast, macrophage, myeloid, patients and donors.
- **GEO and ArrayExpress.** Text views and supplementary-file listings only.
- **Europe PMC.** For the papers.
- **Blocked:**
  - 10x Genomics (HTTP 429);
  - bioRxiv, medRxiv and cell.com (403);
  - the NCBI GEO disclaimer page, which asked for a CAPTCHA (not attempted).
