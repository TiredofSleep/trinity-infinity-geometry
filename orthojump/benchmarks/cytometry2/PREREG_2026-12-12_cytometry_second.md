# Preregistration (12 December 2026): a second fresh cytometry test

**Status (13 December 2026): DONE (see the Outcome). The SepSolve kill HELD (K = +0.059); the mRMR kill (A1) FIRED
(K_M = -0.009), so the cytometry claim narrows to "beats the published panel-design tools; level with mRMR".** Earlier:
registered; dataset picked by the rule (Samusik_all; see The pick); A1 added the mRMR kill and the author approved the
download; A2 recorded the scripts and their smoke test before the download; A3 the file and the marker names.

The design was written and committed (fbcfe7b) before:
- any licence, label or file page of a candidate dataset was read for this test;
- any file was fetched;
- any script for it was written.

What is already on record: the facts from 10 December in
[`../cytometry/CANDIDATES_2026-12-10.md`](../cytometry/CANDIDATES_2026-12-10.md). Samusik_all is 10 mice, 39 markers
and 24 populations, in a 192,164,364-byte file at ExperimentHub fetch/2246. No cell of it has been read here.

Any later change is an amendment: dated, explained here, and made before any accuracy is read. Stay-private hold
applies.

## Why this test

- **The author's reply of 12 December** (relayed from the claude.ai session), after the skin verdicts. Cytometry is now
  the lead product claim, and it rests on one dataset (Levine_32dim, `../cytometry/PREREG_2026-12-10_cytometry.md`).
  This test adds a second fresh dataset under the same protocol.
- **The question.** On individuals the panel was not chosen on, does the frozen ProofPanel sort the gated populations
  at least as well as SepSolve, averaged over the budgets? The rivals are those of the Levine test.

## The data rule (fixed now)

A dataset qualifies only if all six hold:
1. **Public cytometry.** Mass or flow cytometry, downloadable without a login or a form.
2. **Expert labels.** Per-cell population labels from manual gating by the data's authors. Clustering or automated
   labels fail.
3. **At least 10 labelled populations,** counted as the source documents them, without "unassigned" or ungated cells.
4. **An open licence.** The data's authors, or the distribution that hosts the file, state a licence that allows reuse,
   redistribution and commercial use.
   - The licence may be on the data itself or on its distribution, for example the License field of a Bioconductor
     data package.
   - Licences that qualify include CC0, CC BY, MIT, BSD, Apache and Artistic-2.0.
   - Non-commercial and no-derivatives licences fail, and so does no stated licence.
5. **Fresh.**
   - It is not from the Levine 2015 study (Levine_32dim, Levine_13dim).
   - No cell of it was read in this repository before the pick.
6. **The protocol can run.**
   - At least two donors or animals, so that selection and testing use different individuals.
   - A file that can be read without running R code.

**Order:**
1. **Samusik_all first.** Samusik et al. 2016 (Nature Methods), mouse bone marrow, mass cytometry. It is in HDCytoData
   on Bioconductor ExperimentHub (EH2246).
   - Samusik_01 (EH2244), the queue's optional second, is one of its 10 mice. Alone it fails item 6.
   - Taking Samusik_all keeps the Levine test's held-out-individual protocol.
2. **If Samusik_all fails, search FlowRepository.**
   - Search its public experiments for sets with per-cell manual gating labels, and list each candidate with its facts.
   - Propose to the author, before any download, the one that passes with the most labelled populations.
   - FlowRepository's TLS certificate had expired on 10 December; that is checked again.
3. **If none passes,** the test stops and the author decides.

**Recorded and committed before the author is asked to approve the download:**
- the pick;
- the facts behind it: licence text and where it is stated, label source, populations, individuals;
- the file: size and checksum.

## Protocol (the Levine test's, except where stated)

- **Values.** arcsinh(x / 5) of the dataset's type markers (39 for Samusik_all); ungated cells dropped.
- **Folds (Samusik_all).** The mice are ordered by sample number. Both folds decide.
  - Fold 0 selects and trains on mice 1-5 and tests on mice 6-10; fold 1 is the reverse.
  - Levine had one donor on each side; here each side is 5 mice.
  - For a fallback dataset, two folds by individuals, as halves in sorted order, fixed at the pick.
- **Populations.** A population is kept if it has at least 15 training cells; test cells are limited to kept
  populations.
- **Selection subsample.** At most 500 cells per population from the training side (seed 20261212), the same for every
  method.
- **Classifiers.**
  - The Levine code, unchanged (`../cytometry/cyto_lib.py`: `classifier`, `score`).
  - LR decides; RF and kNN are recorded. The score is balanced accuracy.
  - They train on at most 2,000 cells per population from the training side (seed 20261212).
  - They are tested on every gated cell of the held-out side that is in a kept population.
- **Budgets.** 4, 6, 8 and 12 markers.

## Methods

All choose from the same type markers and the same selection subsample. They are the Levine test's, with its
amendments A2-A4 carried over as the methods' definitions.

- **frozen (decides).** ProofPanel 0.3.4's default (the same default as 0.3.0-0.3.3), delta = 0.7,
  `select(n, exact_up_to=0)`.
- **hybrid (recorded only).** Knife-edge pair cover (PairCover, k = 1), then markers, as in the Levine test.
- **From `../cytometry/cyto_lib.py`, unchanged:**
  - markers;
  - random (mean of 5);
  - mRMR;
  - SepSolve, with its own c-tuning on a HiGHS port of its LP.
- **Published packages (as amended in the Levine test):**
  - **PhenotypeCover.** The body of `fit()` runs here (A2a). The coverage is the smallest integer c >= 1, up to 100, at
    which the uncapped greedy picks at least n markers; the panel is `select(c, max_iters=n)` (A2b).
  - **CellCover (Johns Hopkins).**
    - Its README pipeline, once per population: covering depth 3, alpha = 0.05.
    - The binarization threshold is chosen from 0.5 to 3 in steps of 0.5 by the inner 70/30 workflow, scored by
      macro-F1 of LR.
    - `top_num_gene` = min(6000, number of markers) (A3a).
    - A population with no solution contributes no markers, and this is recorded (A3b).
    - Gurobi uses 2 threads (A3c).
    - Its trial licence limits model size. One population is at most 500 cells x 39 markers, about 540 variables.
  - **SCMER.** `UmapL1.tune` over lasso [1e-8, 1] (A4).
    - With more than n nonzero weights, it takes `get_mask(target_n_features=n)`; with fewer, the panel is completed by
      markers.
    - It runs with n_threads = 1 and 4 torch threads.
- **Wrong-length panels.** A panel with fewer or more than n markers is completed or cut by the markers order, and this
  is recorded.
- **Not run:** MiniMarS and RECOMBINE. They need R, as in the Levine test.
- **Not in this test:** first cuts first, which was removed in 0.3.4.
  - After this test Samusik_all is no longer fresh.
  - Any later first-cuts registration would need another dataset.

## Verdicts

**The kill (decisive; the author's rule of 12 December):**
- K is the mean over the budgets 4, 6, 8 and 12 of frozen minus SepSolve. Each difference is a fold mean of LR
  balanced accuracy.
- If K < 0, the kill fires: cytometry stops being a lead claim.

**Recorded with the Levine test's verdict rule (not decisive here).** The rule uses LR, frozen minus the other method,
as a fold mean:
- HELD: >= 0 at every budget.
- KILLED: the other method is ahead by >= 0.02 at every budget.
- MIXED: anything else.

The comparisons are K1 markers, K2 SepSolve, K3 mRMR, K4 PhenotypeCover, K5 CellCover (Johns Hopkins) and K6 SCMER.

**C4 (certificate; a recorded check):** every frozen panel is proven at least 95% of optimal at every budget on both
folds.
- The bound is the default's LP with identical items merged. Merging leaves the optimum unchanged; it was checked when
  the same merge was used for the skin test.
- The package no longer carries the merge, so the scripts carry their own copy. The smoke test checks it against the
  package's own LP on toys.
- Each LP has a 60-minute limit. An LP that does not finish is recorded as not finished.

**Near-duplicate count (recorded; the author's addition).** For each panel, the number of marker pairs that are
near-duplicates:
- pairs correlating at Pearson r >= 0.8 on the selection subsample (arcsinh values);
- pairs that measure the same target.

It is reported per method and budget as a mean over folds, and each fold's pairs are listed.

**Rivals (Claude Code; recorded):**
- **R16. mRMR is ahead of frozen at 4 markers** (fold mean).
  - Reason: on Levine mRMR led at 4 markers (by 0.063) and at 6.
- **R17. K >= +0.10.**
  - Reason: on Levine, SepSolve's own tuning on arcsinh values fell below random at 12 markers, and K was +0.287. The
    same workflow runs here.
  - If R17 holds, the kill as registered sits far from its line.

**Recorded, with no prediction:**
- RF and kNN;
- per-fold differences;
- certificate ratios;
- SepSolve's tuned c and the Hopkins threshold;
- completed panels and unsolved populations;
- run times.

## What this will and will not show

- **It adds one dataset.** It is from a second lab, species and tissue preparation, with individuals held out. The
  modality is still mass cytometry of bone marrow.
- **The labels come from the data's own gating,** on these markers, as in Levine.
- **The kill names SepSolve only.** The other rivals are recorded, not decisive.

## Order of work

1. This registration, committed.
2. The pick by the rule: facts recorded and committed.
3. The author's yes to the download, naming the file, source and size.
4. Scripts written in this folder, reusing `../cytometry/` unchanged where possible.
   - They are smoke-tested on synthetic data shaped like the pick.
   - They are committed before any cell is read.
5. Download, size and checksum check, one-time conversion, and a check against the published shape.
6. Panels, then the published packages, then scoring and the summary.
   - The panels are committed before scoring starts.
   - Every log is scrubbed of personal paths.

## Compute

- One process at a time at below-normal priority, with 2 BLAS threads.
- Expected: panels and certificates under an hour, the published packages 1-3 hours (SCMER is the slowest), and scoring
  about an hour.
- The test sides hold about half the gated cells each.

## The pick (12 December 2026, from metadata only; recorded before the author is asked about the download)

**Samusik_all passes all six items, so the FlowRepository search is not needed.** Facts were read on 12 December from
HTTP headers, the Bioconductor package pages, the HDCytoData repository and the source paper. No data file was opened.

| Item | Finding | Where |
|---|---|---|
| 1 Public | ExperimentHub fetch/2246 redirects to Bioconductor's storage (mghp.osn.xsede.org) and serves the file with no login: `Samusik_all_SE.rda`, 192,164,364 bytes, ETag `6403bd4b17cfcfd4bb49d0f8376592d6` (the storage's MD5; Levine's ETag matched its MD5) | HTTP headers |
| 2 Expert labels | The 24 reference populations were "independently hand-gated by 3 cytometry experts"; the consensus is the reference. The gaters are authors of the paper. HDCytoData's labels (`population_id`) come from the authors' gating annotation file; "unassigned" means not assigned by manual gating | Samusik et al. 2016 (Nat Methods 13:493; PMC4896314); HDCytoData `inst/scripts/make-data-Samusik.R` |
| 3 Populations | 24 | both |
| 4 Licence | HDCytoData 1.34.0 (Bioconductor 3.24): License "MIT + file LICENSE", copyright 2019 Lukas M. Weber and Charlotte Soneson; Bioconductor's copy of the file and GitHub's are identical | Bioconductor package page and licence file |
| 5 Fresh | Not from the Levine study. No Samusik file or result in this repository, in the claude.ai bundles, or under ~/orthojump_data | search, 12 December |
| 6 Protocol | 10 mice ("10 total replicate mice"), one sample each (`sample_id`); the .rda is read with the rdata parser, as Levine's was, so no R code runs | paper; HDCytoData script |

**Caveat on item 4, for the author.**
- The MIT licence is the repackagers' (Weber and Soneson), and its text speaks of "software and associated
  documentation files".
- The data's own authors state no licence. The paper's "Code and data availability" gives a Stanford URL and no terms.
  The article is an author manuscript under Nature's terms for academic use.
- The rule counts a licence stated on the distribution, so the dataset qualifies as registered. Whether that is enough
  for a commercial claim is the author's call.

**Other facts:**
- The paper counts 38 antibodies against surface markers, while HDCytoData marks 39 channels (9-47) as "type". The
  likely 39th is Foxp3, which is intracellular. The conversion lists the 39 names. If any is not an antibody marker,
  the author is told before any accuracy is read.
- Labelled cells: 514,386, per the HDCytoData script after it drops one malformed line of the annotation file. The
  documents read give no total cell count; the conversion records it.
- **Shape check for the fetch script:** 514,386 labelled cells in 24 populations, 39 type markers, 10 samples.
- **Folds:** mice 01-05 against 06-10, by the sample number in `sample_id`.

## Amendments

**A1 (12 December 2026, before the download): a second kill, against mRMR (the author's decision).**
- **Why.** On Levine, mRMR led frozen at 4 and 6 markers (by 0.063 and 0.009). Across the budgets frozen's mean
  margin over mRMR was only +0.009, while SepSolve fell below random at 12 markers (K was +0.287). Claude Code raised
  this, and the author agreed in chat (the relayed reply of 12 December): "Yes, amend the kill before downloading."
- **The rule.** K_M is the mean over the budgets 4, 6, 8 and 12 of frozen minus mRMR. Each difference is a fold mean of
  LR balanced accuracy.
  - If K_M < 0, the mRMR kill fires.
  - The cytometry claim then narrows to "beats the published panel-design tools; level with mRMR."
- **The SepSolve kill is unchanged.** K < 0 still means cytometry stops being a lead claim. The two kills are read
  independently.
- **Reported.** Frozen minus mRMR at each budget, as a fold mean and for each fold. Levine was close at 4 and 6 markers.
- **Licence (the author's note, for the Outcome).** The rule passes as written. For commercial use, the Outcome will say
  that these are benchmark results on the data and that the data is not redistributed. The author will check this with
  counsel.
- **When it was made.** Before any file of Samusik_all was fetched, before any script for this test was written, and
  before any accuracy. In the same reply the author approved the download of `Samusik_all_SE.rda` into its own folder.

**A2 (12 December 2026, before any cell of Samusik_all was read): the scripts, and two clarifications.**
- **Scripts in this folder.**
  - `fetch_samusik.py`, `c2_lib.py`, `c2_panels.py`, `c2_outside.py`, `c2_score.py`, `c2_summary.py`, `c2_smoke.py`.
  - They import the Levine test's code unchanged: `cyto_lib` (fold_data, draw, mrmr, sepsolve, fill, classifier,
    score), `cyto_outside` (the three published methods, with A2-A4), and `fetch_levine` (the reader of R's
    serialization).
  - New code: the loader, the folds, the merged LP and the near-duplicate count.
- **Clarification 1: panels of the wrong length.** The Levine code (`cyto_lib.fill`) completes a short panel by the
  markers order. It cuts a long one to its first n markers in the method's own order.
  - The registration's "completed or cut by the markers order" copied the Levine registration's wording. The code is
    what runs, as it did on Levine.
  - No method can return a long panel here: PhenotypeCover and the Hopkins round-robin return at most n, and SCMER
    cuts itself.
- **Clarification 2: one seed, 20261212.** It is used for the selection subsample, the classifiers' training draw and
  the random panels, as Levine used one seed for all three.
- **The certificate's copy is checked.** The merged LP equals `ProofPanel._lp` on the smoke test's toys (3 toys x 4
  sizes).
- **The summary also lists every published-method panel that came back short or failed** (recorded only; it decides
  nothing).
- **Smoke test** (`c2_smoke.py`, 12 December 2026, on synthetic data shaped like Samusik_all: 24 populations, 39 type
  and 12 other channels, 10 mice, ungated cells): passed. Every step exited 0, and every kill, K line, C4, R16, R17 and
  recorded table printed.
  - **The first run stopped on a check of mine.** The same-target rule kept a metal tag such as "(Nd142)Di", so a
    marker and its tagged name did not match. Fixed: a name is cut at its first bracket.
  - **A display fix.** The panels log printed a proven bound of 94.997% as "proven >= 95.0%", while C4 correctly read
    it as below 95%. A lower bound is now rounded down, in the log and in the summary.
  - **SCMER returned no markers on fold 0 of the synthetic data at every budget.** Those panels were the markers order,
    by the rule above. On Levine it came back short twice (5 of 6, 10 of 12) and never empty.
  - **Timing.** SCMER took 7-8 minutes per budget on 5,800 selection cells; the published-method step took 61 minutes.
    Samusik's selection subsample will be about twice as large.

**A3 (12 December 2026, after the download and conversion, before any panel or accuracy): the file, and the marker
names.**
- **The file checked.** `Samusik_all_SE.rda`: 192,164,364 bytes, MD5 6403bd4b17cfcfd4bb49d0f8376592d6, as fixed at the
  pick.
  - The shape check passed: a matrix of 841,644 cells x 51 channels; 514,386 gated cells in 24 populations; 39 type
    markers; 10 samples.
  - The sample ids are "01" to "10", so the folds are mice 01-05 against 06-10, as registered.
- **The marker names (a change to `c2_lib.load`).** The converter, mirroring the Levine reader, put Samusik's channel
  names in its `markers` key. These are metal tags only, such as "(In113)Di", with no antibody name.
  - With them, the same-target rule would cut every name to an empty string and count every pair as a near-duplicate,
    and every panel would be listed by metal.
  - The antibody names are the assay's column names (the `channels` key). They were also the clean names on Levine.
  - `c2_lib.load` now takes the names from there.
  - Names are labels in our code: frozen, mRMR, SepSolve, the markers order and random all choose by column. The three
    published packages receive them as gene names, as any user of those packages would pass them.
- **The 39 type markers are all antibodies:** Ter119, CD45.2, Ly6G, IgD, CD11c, F480, CD3, NKp46, CD23, CD34, CD115,
  CD19, 120g8, CD8, Ly6C, CD4, CD11b, CD27, CD16_32, SiglecF, Foxp3, B220, CD5, FceR1a, TCRgd, CCR7, Sca1, CD49b,
  cKit, CD150, CD25, TCRb, CD43, CD64, CD138, CD103, IgM, CD44, MHCII.
  - Foxp3 is the 39th beyond the paper's 38 surface antibodies; 120g8 is the pDC antibody clone 120G8.
  - No non-antibody channel is among them. Their 39 targets are distinct, so the same-target rule finds no pair here;
    near-duplicates can come only from r >= 0.8.
- **The smallest populations.** HSC has 29 gated cells in all 10 mice. Gamma-delta T cells have 387, CLP 480.
  - HSC has 10 training cells in fold 0 and 19 in fold 1.
  - By the registered rule (at least 15 training cells), fold 0 decides on 23 populations and fold 1 on 24.
- **What was read to write this:** the file's channel names, the population and mouse counts, and the training counts
  of the three smallest populations. No panel had been computed and no accuracy read.

## Outcome (13 December 2026)

**The SepSolve kill HELD (K = +0.059). The mRMR kill (A1) FIRED (K_M = -0.009). By the author's rule, the cytometry
claim narrows to "beats the published panel-design tools; level with mRMR".**

- **Runs.** One process at a time, at below-normal priority.
  - The panels were committed before any scoring (316bd9f), and so were the published methods' panels (1aa21c9).
  - Scores and verdicts: `c2_scores.json`, `c2_score.log`, `c2_summary.json`, `c2_summary.log`.
- **Folds.**
  - Mice 01-05 to 06-10: 23 populations, 36,940 classifier training cells, 249,076 test cells.
  - Mice 06-10 to 01-05: 24 populations, 36,205 training cells, 265,291 test cells.

**LR balanced accuracy, mean over the two folds**

| Method | 4 | 6 | 8 | 12 |
|---|---|---|---|---|
| frozen | 0.495 | 0.660 | 0.787 | 0.911 |
| hybrid (recorded) | 0.537 | 0.677 | 0.786 | 0.892 |
| mRMR | 0.529 | 0.700 | 0.778 | 0.882 |
| SepSolve | 0.455 | 0.633 | 0.788 | 0.742 |
| PhenotypeCover | 0.456 | 0.613 | 0.729 | 0.822 |
| Hopkins CellCover | 0.338 | 0.469 | 0.617 | 0.827 |
| SCMER | 0.354 | 0.577 | 0.703 | 0.859 |
| markers | 0.281 | 0.430 | 0.565 | 0.717 |
| random (mean of 5) | 0.272 | 0.393 | 0.486 | 0.705 |

**The kills (frozen minus the other method, LR, fold means)**
- **SepSolve: HELD.** K = +0.059 (by budget: +0.040, +0.027, -0.000, +0.169 at 4, 6, 8, 12 markers).
  - Most of K comes from 12 markers, where SepSolve fell from 0.788 at 8 markers to 0.742. On Levine it fell below
    random at 12.
  - Over 4-8 markers alone the mean is +0.022. SepSolve was ahead on one fold at each of 4, 6 and 8 markers (by 0.020,
    0.005 and 0.004).
- **mRMR (A1): FIRED.** K_M = -0.009.
  - By budget, fold mean [per fold]: 4: -0.035 [-0.027, -0.042]; 6: -0.040 [-0.050, -0.031]; 8: +0.010 [-0.005,
    +0.024]; 12: +0.030 [+0.040, +0.019].
  - mRMR led at 4 and 6 markers on both folds; frozen led at 12 on both folds; 8 split.
  - RF and kNN agree. Frozen minus mRMR was -0.036, -0.033, +0.012, +0.028 with RF and -0.037, -0.043, +0.009,
    +0.033 with kNN.
  - **Consequence (the author's rule, A1):** the cytometry claim narrows to "beats the published panel-design tools;
    level with mRMR".

**Recorded with the Levine rule**
- K1 markers: HELD (+0.194 to +0.230).
- K2 SepSolve: MIXED (level at 8 markers, -0.0001).
- K3 mRMR: MIXED (above).
- K4 PhenotypeCover: HELD (+0.039 to +0.090).
- K5 Hopkins CellCover: HELD (+0.084 to +0.191). It left 7 to 18 populations unsolved per fold and budget (recorded,
  Levine's A3b).
- K6 SCMER: HELD (+0.052 to +0.141). SCMER came back short twice (2 of 4 markers on fold 0, 7 of 8 on fold 1); those
  panels were completed by the markers order.
- C4: HELD. Every LP finished, in about a second; the lowest certificate was 97.36% (fold 1, 4 markers).
- R16 (mine): HELD. mRMR was ahead at 4 markers (by 0.035).
- R17 (mine): MISSED. K = +0.059, not +0.10 or more.

**Recorded: the rest**
- **Hybrid minus frozen:** +0.043, +0.017, -0.002, -0.019 at 4, 6, 8, 12 markers.
  - At 4 markers the hybrid (0.537) was ahead of mRMR (0.529); at 6 mRMR still led it (0.700 against 0.677).
  - On Levine the hybrid trailed mRMR at 4 markers. Recorded only.
- **Near-duplicate count: 0 in every panel of every method, random included.**
  - No pair in the 39-marker pool reaches r >= 0.8 on the selection subsample. The highest are F4/80 with CD64 (0.78
    to 0.79), CD3 with CD5 (0.75) and CD3 with TCRb (0.70).
  - The 39 targets are distinct.
  - So on this panel the metric cannot tell the methods apart.

**Across the two cytometry tests (Levine, then Samusik; LR fold means)**
- **Frozen minus mRMR.**
  - Levine: -0.063, -0.009, +0.043, +0.066 (mean +0.009).
  - Samusik: -0.035, -0.040, +0.010, +0.030 (mean -0.009).
  - Level overall. mRMR was ahead at 4 and 6 markers on both datasets, and frozen at 8 and 12 on both (narrowly at 8
    on Samusik, split by fold).
- **Frozen minus SepSolve:** mean +0.287 on Levine and +0.059 on Samusik.
- **The other published tools:** frozen was ahead of PhenotypeCover, the Hopkins CellCover and SCMER at every budget
  on both datasets.

**What it means.**
- Cytometry stays a lead claim against the published panel-design tools, but not against mRMR. The claim is now
  "beats the published panel-design tools; level with mRMR".
- Against SepSolve, ProofPanel is ahead on average and level at 8 markers on Samusik.
- For the smallest panels (4 to 6 markers), mRMR was the better pick on both datasets.

**Licence (the author's note, 12 December 2026).**
- We report benchmark results on the data; we do not redistribute it.
- Samusik_all comes from HDCytoData (MIT + file LICENSE). The data's own authors state no licence.
- The author will check commercial use with counsel.
- This repository holds only the file's names and counts (`samusik_all_contents.json`), no cells.

**Compute.** Panels took 3 minutes. The published methods took 4.1 hours (SCMER 20-34 minutes per budget). Scoring
took 57 minutes (peak 2.9 GB).

## The author's decision (13 December 2026, after the results)

- **The narrowed claim is accepted as registered:** "beats the published panel-design tools; level with mRMR".
- **The module draft M1 is on hold.**
- **Next: a size switch,** registered before any new data is touched: mRMR at 6 markers or fewer, frozen above 6,
  with the certificate reported for whichever panel is chosen, and hybrid recorded as a second arm. It is tested on a
  third fresh cytometry dataset against frozen, mRMR and SepSolve, and killed if it does not beat both frozen and mRMR
  on average across 4, 6, 8 and 12 markers. See `../cytometry3/PREREG_2026-12-13_size_switch.md`.
- **Also requested:** the certificate ratio of mRMR's own stored panels on Levine and Samusik, with no new runs.
  Done the same day: `../cytometry3/CERT_STORED.md` (mRMR's panels certify at 96.1% to 99.0%).
