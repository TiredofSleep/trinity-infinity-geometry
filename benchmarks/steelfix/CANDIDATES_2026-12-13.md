# The steel follow-up's fresh data: the search and the pick (13 December 2026)

Steps 2 and 3 of `PREREG_2026-12-13_steel_followup.md` (registered ab10afe). **Metadata only:**
- UCI's dataset list, each dataset's metadata (its API) and the dataset pages of the 81 that pass the metadata items;
- header-only requests to confirm the download links of the two picks and steel plates (status 200, no body read);
- GitHub's file listing for the Tennessee Eastman copy.

No data file was fetched or read. This file and the pick were committed before the author is asked to approve the
downloads.

Script, log and facts: `search_uci.py`, `search_uci.log`, `search_uci.json`.

## The search (UCI first, as registered)

UCI lists 690 datasets; metadata was read for all of them. The filters, in order, leave:

| filter | left |
|---|---|
| classification | 526 |
| tabular or multivariate | 424 |
| 20 to 500 features | 108 |
| 180 to 200,000 rows (180 = 6 classes of 30) | 85 |
| not used here before (item 6) | 81 |

**Removed as used here before:**
- Optical Recognition of Handwritten Digits (scikit-learn's digits is a copy of it);
- Statlog (Landsat Satellite);
- Steel Plates Faults;
- Gas Sensor Array Drift at Different Concentrations (the same recordings as the drift data used before, with
  concentrations added).

The repository was searched for the names of the datasets that pass below and of those discussed under the judgment
calls (Mice Protein, Data_Cortex, Higuera, RT-IoT, codon, cardiotocography). There are no hits outside this folder.

**Not returned.** UCI records no feature count for 80 classification datasets in the row range, so its feature filter,
the registered search, does not return them. They were not considered. Some might otherwise qualify (for example Anuran
Calls (MFCCs) and Sensorless Drive Diagnosis). All 80 are listed in `search_uci.log`.

## The rule's other items, from the documentation

**Reading of item 2.** A dataset passes item 2 only if its documentation shows at least 6 classes with at least 30
samples each, either stated or derivable. Mice Protein is derivable: mice per class times 15 measurements. Where class
sizes are not documented, item 2 is not shown, and the dataset is listed below but not picked.

### The two that pass all seven items

| | Mice Protein Expression (UCI 342) | RT-IoT2022 (UCI 942) |
|---|---|---|
| licence (UCI page) | CC BY 4.0 | CC BY 4.0 |
| label | `class`: 8 groups of mice | `Attack_type`: 12 traffic types in the file |
| class sizes as documented | 7-10 mice per class x 15 = 105-150 samples | 37 to 94,659 flows (below) |
| classes with >= 30 | **8** | **11** (NMAP_FIN_SCAN, 28 flows, dropped) |
| measurements | 77 protein expression levels | 83 features minus 2 port numbers and 1 or 2 categories: 79-80 |
| rows | 1,080 | 123,117 |
| groups or time order | **MouseID: 72 mice, 15 measurements each** | none documented |
| missing values | yes (the read check applies) | no |
| download | 1.6 MB zip (an .xls), or UCI's CSV copy | 3.3 MB zip (one CSV of 52.2 MB) |

**Mice Protein Expression.**
- **What it is:** protein levels in the nuclear fraction of the cortex. Control and trisomic (Down syndrome) mice, with
  or without memantine, each either stimulated to learn or not.
- **Classes,** documented by mice per class:
  - c-CS-s 9, c-CS-m 10, c-SC-s 9, c-SC-m 10;
  - t-CS-s 7, t-CS-m 9, t-SC-s 9, t-SC-m 9.
  - So 135, 150, 135, 150, 105, 135, 135 and 135 samples, which sum to 1,080.
- **Columns that do not count:**
  - Genotype, Treatment and Behavior make up the class, so they are derived from the label;
  - MouseID is an ID.
- The documentation states its aim: "to identify subsets of proteins that are discriminant between the classes".

**RT-IoT2022.**
- **What it is:** network flows from an IoT testbed, with each flow's statistics as columns.
- **Documented counts:**
  - attacks: DOS_SYN_Hping 94,659, ARP_poisioning 7,750, NMAP_UDP_SCAN 2,590, NMAP_XMAS_TREE_SCAN 2,010,
    NMAP_OS_DETECTION 2,000, NMAP_TCP_scan 1,002, DDOS_Slowloris 534, Metasploit_Brute_Force_SSH 37,
    NMAP_FIN_SCAN 28;
  - normal: MQTT 8,108, Thing_speak 4,146, Wipro_bulb 253.
- **Amazon-Alexa is not in the file.** It is listed under normal patterns with 86,842 flows, but the twelve counts above
  sum to exactly the 123,117 rows.
- **Columns that do not count:**
  - the two port numbers (`id.orig_p`, `id.resp_p`), as identifiers;
  - `proto`, a category;
  - `service` is typed continuous but named like a category. Whether it counts is checked at read.

### The pick

1. **A column of groups or a time order:** Mice Protein has one (MouseID), RT-IoT2022 does not.
2. Only these two pass, so the second criterion (most classes) and the third (smallest download) are not needed.

**Picked: Mice Protein Expression and RT-IoT2022.**

**Their protocol, as registered:**
- **Mice Protein:**
  - 3 folds by mouse: mice sorted by id, then dealt in turn to folds 0, 1 and 2.
  - If MouseID turns out to identify rows rather than mice, the mouse is read from it, and the read check records how.
  - About 70 to 100 training samples per class, so the cap of 300 does not bind.
- **RT-IoT2022:** 5 seeded stratified 50/50 splits, with at most 300 flows per class for selection and training.
- **Both:**
  - budgets 4, 6 and 8;
  - the read check (missing values; at least 20 measurements and 6 classes of 30 must remain).

**Risks seen before reading** (recorded; they change nothing):
- **RT-IoT2022 may sit at the ceiling.** It is testbed traffic, and flows within one attack are probably near-copies. So
  random halves may put every method near the ceiling, leaving little room for any Δ there.
- **Mice Protein may be hard.** Each class is 7 to 10 mice and the test mice are unseen, so accuracy may be low.
- **Candidate A may split classes by mouse.** Mouse-to-mouse differences inside a class may be what its k-means finds,
  rather than any catch-all structure.

### The other 79, and why they fail

**Fewer than 6 classes** (item 2):
- **2 classes:** Breast Cancer Wisconsin (Prognostic, Diagnostic), Chess (KR vs KP), Cylinder Bands, Horse Colic,
  Ionosphere, Mushroom, Musk (1, 2), Spambase, SPECT, SPECTF, German Credit, Sonar, Ozone, Parkinsons, Chronic Kidney
  Disease, Default of Credit Card Clients, Polish Companies Bankruptcy, Dota2, Cervical Cancer (four yes/no targets),
  Autistic Spectrum Disorder (children), APS Failure, South German Credit (twice), Bone Marrow Transplant, Refractive
  Errors, Taiwanese Bankruptcy, In-Vehicle Coupon, NATICUSdroid, Glioma Grading, TUANDROMD, Secondary Mushroom, Risk
  Factor Prediction of CKD, UR3 CobotOps, Drug Induced Autoimmunity, Gallstone, Neurofibromatosis Type 1, PIRvision,
  Phishing Websites (phishing or not).
- **Or a numeric outcome:** Online News Popularity.
- **3 or 4 classes:** Connect-4, Waveform (version 1), Diabetes 130-US Hospitals, Forest Type Mapping, Students'
  Dropout, Turkish Music Emotion, Firm-Teacher Clave.
- **Sizes documented, fewer than 6 classes of 30:**
  - Arrhythmia: only classes 01 (245), 02 (44) and 10 (50) reach 30;
  - Myocardial Infarction Complications: the lethal-outcome causes 0, 1 and 3 reach 30, and every other label is
    binary.

**Classes not described, or their sizes not documented** (item 2 not shown):
- Cardiotocography (10 pattern classes, 2,126 rows);
- Codon Usage (11 kingdom codes; see the judgment calls);
- Dermatology (6 classes, 366 rows);
- Annealing (classes 1-5 and U);
- Audiology (Standardized; 24 classes, 226 rows);
- Soybean (Large; 19 classes, 307 rows);
- Flags (religion or landmass, 194 rows);
- Student Performance (grades 0-20, documented as binary, five-level or regression);
- UAV Intrusion Detection (a label column, classes not described);
- Paddy (its "class labels" are categorical inputs, with no sizes);
- Hepatitis C (Egyptian; the staging label is named, its classes are not described).

**No class label documented:**
- Geographical Origin of Music (its labels are latitude and longitude);
- Geo-Magnetic Field and WLAN (localisation; no variables documented);
- Cargo 2000;
- Dynamic Features of VirusShare Executables;
- Student Academics Performance;
- Travel Review Ratings;
- Amphibians (presence of each species);
- Apartment for Rent;
- TUNADROMD (malware detection; its label is not described).

**Not measurements (item 4):**
- Low Resolution Spectrometer: 93 flux channels of one spectrum;
- Robot Execution Failures: force and torque samples over time;
- NoisyOffice and Folio: images;
- Crowdsourced Mapping: one index (NDVI) at 28 dates;
- Detect Malware Types: sequences of API calls;
- Codon Usage (see the judgment calls).

**Mostly categorical rather than numeric** (items 1 and 3; several also fail above): Audiology, Chess, Connect-4,
Mushroom, Soybean, Student Academics Performance, Student Performance, Flags.

**No licence stated on the page** (item 5): SUPPORT2, AIDS Clinical Trials Group Study 175, Regensburg Pediatric
Appendicitis.

## Judgment calls that could change the pick

1. **Item 2 "as documented"** (above).
   - Under a looser reading (classes stated, sizes left to the read check), Cardiotocography (10 classes, no groups)
     would still rank below RT-IoT2022 (11).
   - Codon Usage would rank first: it has groups (SpeciesID, an organism's several DNA entries) and 11 kingdom codes.
     But it fails item 4.
2. **Item 4 for Codon Usage.**
   - Its 64 columns are the relative counts of the 64 three-letter codons in each organism's coding DNA. Those are token
     counts of a sequence, the case item 4 names ("text tokens"), not distinct measurements as a panel's are. So it
     fails item 4.
   - **The pick changes only if both calls go the other way.** It would then be Codon Usage and Mice Protein instead of
     Mice Protein and RT-IoT2022.
3. **The 80 datasets with no recorded feature count** (above). These were not considered, as registered.

## Downloads to approve (each into its own new folder; read with Python in isolated mode)

**Fresh data:**
- **Mice Protein Expression:** UCI's CSV copy, `data.csv` from archive.ics.uci.edu (dataset 342).
  - UCI does not show its size; it is roughly 1 MB, going by its 1,080 rows and 82 columns.
  - The original zip (1.6 MB) holds an .xls file, which needs a package (xlrd) not installed here.
- **RT-IoT2022:** `rt-iot2022.zip` from archive.ics.uci.edu (dataset 942), 3.3 MB (one CSV, 52.2 MB unpacked).

**Development: Steel Plates Faults.**
- `steel+plates+faults.zip` from archive.ics.uci.edu (dataset 198), 98.5 KB (`Faults.NNA`, 292.5 KB).
- H53 used a GitHub copy (`steel.csv`, SamLsam/Steel-Plates-Faults-Classification) with the same 27 measurements and
  7 fault columns. The development run records whether H53's numbers reproduce.

**Non-regression: Tennessee Eastman.**
- The 44 run files `d00.dat` to `d21.dat` and `d00_te.dat` to `d21_te.dat`, 26.4 MB in all.
- Source: the GitHub repository RamanHacks/Fault-Diagnosis, the copy H51 used. It states no licence. The runs are the
  Braatz group's public simulation data, used here only for the rerun; results are reported and the data are not
  redistributed.

Levine, plaque and skin are already on this machine.
