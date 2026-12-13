# Third cytometry test: candidates, from metadata only (13 December 2026)

- **The rule and the order:** `PREREG_2026-12-13_size_switch.md`, registered in a6b2d98 before this search.
- **Metadata only.** No data file was downloaded and nothing was installed.
- **Who searched.** A background agent searched HDCytoData's documentation and FlowRepository pages. It screened
  about 60 Zenodo records carrying FlowJo workspaces and ran keyword searches on Zenodo, figshare, Dryad, Europe PMC
  and the cytometry benchmark papers.
- **What I checked myself.** The records that matter here, through Zenodo's API and Europe PMC's full text.

## Sites

- **FlowRepository.**
  - Its TLS certificate expired on 18 March 2023; plain HTTP answers.
  - A banner says new experiments are suspended for lack of space, which also affects downloads.
  - Its Terms of Use name no licence: ISAC places no restrictions but says it cannot grant unrestricted permission. So
    data hosted only there fail item 4.
- **Cytobank and Dryad.** Cytobank's experiment pages redirect to a login, and Dryad's downloads need one. Both fail
  item 1.

## Results

**HDCytoData** (10 datasets; licence MIT + file LICENSE, which passes item 4 for all of them)
- Levine_32dim, Levine_13dim, Samusik_01 and Samusik_all: excluded by item 5.
- Nilsson_rare and Mosmann_rare: one labelled population and one donor each, with 13 and 14 markers. Fail items 3 and
  6.
- Bodenmiller_BCR_XL: its labels come from experts merging FlowSOM clusters (8 populations). Fails items 2 and 3.
- Krieg_Anti_PD_1: no population labels. Fails item 2.
- Weber_AML_sim and Weber_BCR_XL_sim: simulated. Fail item 2.
- FlowCAP_ND and FlowCAP_WNV are not in HDCytoData. They sit on FlowRepository (FR-FCM-ZZPH): 7 and 4 populations,
  10 and 6 markers, no licence. Fail items 3, 4 and 6.

**Other benchmark datasets**
- Liu 2019 colon CyTOF (FR-FCM-Z27K): 19 markers and no licence. Fails items 4 and 6.
- Liu 2019 muscle and cell-cycle sets, and the Liu 2025 PBMC set: behind Cytobank's login. Fail item 1.
- Abdelaal 2019: its sets are Levine or Samusik data, or one subject. Fail items 5 or 3 and 6.
- Kimmey (FR-FCM-ZYR5): clustering labels. Fails item 2.
- Spitzer 2015 mouse immune reference: no deposit or licence found. It comes from the same lab and panel family as
  Samusik 2016. Not assessed further.

**Zenodo, figshare and Dryad.** Most records fail item 2: no expert gates or labels deposited, or only clustering or
automated labels. Others fail item 6: one individual, or fewer than 20 antibody markers. The Dryad datasets (CC0)
need a login.

### Passes all six on the documented facts

**ALS spectral flow: Zenodo 16749283** (DOI 10.5281/zenodo.16749283), "Autoimmune response to C9orf72 protein in
amyotrophic lateral sclerosis - Spectral data". The paper is in Nature, 2025 (PMC12657233).
- **What:** spectral flow (Cytek Aurora) on human PBMC.
- **Labels:** the authors' gates, in five FlowJo workspaces, one per experiment ("where the gating strategy can be
  found").
- **Populations:** the paper names at least 12 gated subsets: MAIT, NKT, CD4 and CD8 naive, TCM, TEM and TEMRA, TH1
  and TH1*. The number of end-point gates, and whether they are mutually exclusive, are not documented.
- **Individuals:** 39 FCS files.
  - Their names give 38 distinct donor numbers: 18 ALS and 20 controls.
  - Donor 6936 appears in two files (A1 and A2). The paper reports 19 ALS and 20 controls.
- **Markers:** 21 antibodies and a viability dye, from the paper. Item 6 passes narrowly.
- **Licence:** CC BY 4.0, the record's licence field. The article itself is CC BY-NC-ND, but that covers the article.
- **Files:** 44, 1,641.3 MB in all, with an MD5 for each file on the record.
  - Five workspaces of 2.2 to 3.4 MB (15.3 MB in all).
  - 39 FCS files of 7.6 to 91.9 MB.

### Unresolved: it could outrank the ALS set

**Malaria CD4 T cells: Zenodo 17567448.** The paper is in J Infect Dis, 2026 (PMC13127770).
- **Licence:** CC BY 4.0.
- **Files:** three FlowJo workspaces (2.9, 11.3 and 11.4 MB) and FCS archives; 3,603.4 MB in all.
- **Individuals:** the ex vivo panel covers 24 P. falciparum patients, 12 P. vivax patients and 8 controls, 44 in
  all. That is more individuals than the ALS set, so it would rank first if it passes.
- **Instruments:** a conventional (Gallios) subcohort and a spectral (Aurora) one.
- **What is not known:** the antibody counts are in the article's Supplementary Tables 4 and 5 (a Word file), and the
  gated populations are in the workspaces. Neither was read.
- **Its populations** are CD4 T-cell subsets, several of them defined by activation or proliferation states.

### Near-misses (one item fails)

- **EpiTOF 1-tube panel** (Zenodo 14920149): CyTOF, CC BY 4.0, 24 gated populations in one workspace, 1,546.7 MB.
  - Fails item 6: it has 18 surface antibodies, below the 20 that I added to that item (it also stains histone marks).
  - Which donors carry gates is unconfirmed; the layout shows gates on two pooled-run files.
- **OMIP 41-colour whole blood** (Zenodo 23950826, CC BY): fails item 2. Its gates exist only as SpectroFlo worksheets,
  and no reader for them is known.
- **OMIP-116 thymus** (Zenodo 20133311): fails item 6, with one individual per gating tree.
- **OMIP 25-marker whole blood** (Zenodo 21869988): fails item 6, with one stained sample.
- **OMIP 28-colour rhesus** (Zenodo 20532246): fails item 6. It appears to hold one animal (unconfirmed).
- **Fetal immune atlas** (figshare 34003890): fails item 1, embargoed until 2030.
- **Parkinson CyTOF and flow** (Zenodo 8382970, CC BY, 19.2 GB): fails item 2. The record describes raw FCS files and
  marker tables only, with no gates or labels.

### A scope question for the author: imaging mass cytometry

- **The question.** The rule says "mass or flow cytometry", and the search did not count imaging mass cytometry.
- **What it would change.** One such record would rank first, because it has per-cell labels: "Extended Gating of
  IMMUcan_2022_CancerExample dataset" (Zenodo 10124185, CC BY 4.0).
  - Its one file, `gated_cells.zip` (146.4 MB), holds "SingleCellExperiment objects storing cells that were manually
    gated based on their expression values to derive ground truth cell phenotype labels".
  - Its patients, markers and populations are unconfirmed.
- **My recommendation: do not count it.** The claim and the market are about suspension cytometry panels, and image
  segmentation adds errors of its own.

## The pick (provisional)

**By the rule: the ALS spectral flow set.** It stops being the pick if the author counts imaging mass cytometry, or if
the malaria set passes (it would rank first on individuals, 44 against 38).

**Before the pick is final:**
1. **The workspaces.** ALS 15.3 MB and malaria 25.6 MB; they need the author's yes. They give the end-point gates and
   the markers, and show whether the gates make at least 10 non-overlapping populations.
2. **A reader.** CytoML is R, which is not installed here. FlowKit (Python, BSD licence) reads FlowJo 10 workspaces
   and applies their gates. Installing it needs the author's yes, in an environment of its own.
3. **Two amendments, before any accuracy:**
   - **Labels:** how the gates become one label per cell.
   - **Folds:** the registered "halves in sorted order of sample id" would put mostly ALS patients on one side and
     controls on the other, and would split the five experiments unevenly. Proposed instead: folds balanced by
     diagnosis and experiment, fixed from the file names before any cell is read.

## The author's rulings (13 December 2026, before any workspace was read)

- **Imaging mass cytometry does not count** as mass cytometry for this test. The IMMUcan extended-gating set is out.
- **The gate files may be downloaded:** the five ALS workspaces and the three malaria workspaces, which hold no cell
  measurements. They are read to count the end-point gates and the antibodies, and to settle the pick.

## What the workspaces show (13 December 2026: gates and FlowJo's stored counts, no cell file)

- **Downloads.** All eight workspaces matched Zenodo's MD5s. They are in their own folders outside the repository.
- **The facts.** `workspaces.py` reproduces every fact below, and its output is kept in `workspaces.log`. Zenodo's file
  list for the ALS record, with MD5s, is in `als_zenodo_files.json`.

**The malaria set fails at every workspace.**
- **Ex vivo, spectral (25 samples):** seven gates with one end-point, non-naive CD4 T cells. Fails item 3. Its panel has
  19 antibody channels, one of them a CD14/CD19 dump, so it also fails item 6.
- **Stimulation, spectral (40 samples: 20 people, unstimulated and PMA):**
  - 47 end-points, all on CD4 T cells: cytokine gates, chemokine-receptor gates and 32 Boolean combinations of them,
    many empty.
  - These are functional readouts that overlap by design, not ten populations. Fails item 3.
  - It has 19 antibody channels, so it also fails item 6.
- **Tfreg, conventional (44 samples, Gallios):** ten fluorescence channels. Fails item 6.

**The ALS set passes all six items.**
- **Gates.** Five experiments, each with one gating tree that every sample in it shares.
  - Experiments 1 and 2: 61 gates, 39 end-points.
  - Experiments 3 to 5: 72 gates. The extra 11 are a "Memory" branch under CD4 T cells that repeats the helper split.
- **Donors.** 39 samples from 38 donors. Every Zenodo file name gives the diagnosis: 18 ALS donors (19 files; 6936 is in
  experiments 3 and 5) and 20 controls. (The names inside the workspaces of experiments 1 and 2 omit it.)
- **Markers.** The files carry no stain names. The paper's methods list the panel, one antibody per channel, and it
  matches the files' 21 antibody channels exactly:
  - CCR6, CD8, CD20, CD3, γδ TCR, CD14, CD45RA, CD19, CD161, CD25, CCR7, CD26, CD38, CXCR3, CD45, CD16, CD127, CCR4,
    CD56, HLA-DR and CD4.
  - Besides those: a viability dye (eFluor 506) and an autofluorescence channel. The paper writes CD20-BV563; the files'
    channel is BUV563.
- **Populations.** 30 under the label rule proposed in A1 of the registration. Each has at least 799 cells per fold by
  FlowJo's counts, against the 15 that the protocol needs.

**A problem in experiments 1 and 2.**
- **What the counts show.** In all 15 of their samples the CD4 memory gates put 0–7% of CD4 T cells in the naive gate
  and 0–1% in the central-memory gate. In experiments 3 to 5 the same gates hold 25–81% and 11–41%. One sample there
  (control 3551) also has 0% central memory, and its CD8 central and effector memory gates are empty.
- **Why it matters.** Adult blood never has close to no naive and central-memory CD4 T cells. So in experiments 1 and
  2, these gates and the eight helper gates under effector memory mean something other than in experiments 3 to 5, and
  a label learned in one would be wrong in the other. A likely cause is weak CCR7 staining with the gates left in place,
  but that is a guess.
- **My recommendation.** Use experiments 3 to 5 only: 24 files and 23 donors (11 ALS, 12 controls), 824.9 MB. The
  author decides. Control 3551 stays in, because dropping single samples by eye would invite cherry-picking.

## The pick (final by the rule, 13 December 2026)

**The ALS spectral flow set** (Zenodo 16749283, CC BY 4.0). Only it passes all six items. Amendment A1 in the
registration proposes:
- the files to use;
- a check that the reader reproduces FlowJo's counts;
- the label rule;
- the marker list;
- folds balanced by diagnosis and experiment.

It needs the author's yes, as do the reader's installation and the download.
