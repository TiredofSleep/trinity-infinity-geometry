# Scoreboard

ProofPanel against every method it has been tested against, as of 16 December 2026. Every number here is recorded in
this repository, and each test links the file it comes from. Full citations for every method and dataset are in
[REFERENCES.md](REFERENCES.md).

**How to read it**
- A margin is ProofPanel's balanced accuracy minus the other method's, on samples that neither panel saw during
  selection: held-out donors, mice or patients, unless a row says otherwise. A margin of +0.010 means ProofPanel is
  one percentage point ahead.
- Every test was preregistered: its predictions and kill rules were committed before any accuracy was read, and the
  commit history shows the order.
- Losses are reported in the same detail as wins (sections 2 to 4).

## 1. The proof: a certificate on every panel

ProofPanel chooses the measurements that best cover the class pairs a classifier has to tell apart, then proves how
close that choice is to the best possible. A linear-programming bound caps the coverage that any panel of the same size
could reach on the reference data. The certificate is the panel's share of that cap.

| Test | Lowest certificate among ProofPanel's panels |
|---|---|
| Kidney and lung atlases, held-out donors (8 and 16 genes) | 98.3% |
| Three atlases under brightness ceilings | 97.3% |
| Mouse brain MERFISH (8 and 16 genes) | 99.4% |
| Carotid plaque Xenium (8 and 16 genes) | 99.8% |
| Human skin MERFISH (8 and 16 genes) | 100.0% |
| Three HIPC tubes, CITE-seq antibodies | 99.1% |
| Levine_32dim mass cytometry | 97.9% |
| Samusik_all mass cytometry | 97.4% |
| ALS spectral flow cytometry | 100.0% |
| Six published blood panels, CITE-seq antibodies | 99.0% |

- In every preregistered test, every certified panel was proven within 2.7% of the best possible coverage.
- None of the other methods comes with a bound. ProofPanel's audit mode computes one for any panel:
  - mRMR's panels on the two mass cytometry datasets certify at 96.1% to 99.0%
    ([CERT_STORED.md](benchmarks/cytometry3/CERT_STORED.md)).
  - In the HIPC audit's pooled reports (`benchmarks/audits/hipc_*.json`), the Treg and B cell tubes certify at 83.5%
    and 83.3%, and ProofPanel's same-size picks at 100.0% (those reports ran the exact step; greedy's picks in the
    held-out test certified at 99.1% or more). On new donors, ProofPanel beat those two tubes. The DC/mono/NK tube
    certifies at 98.1%, and it is the one ProofPanel did not beat.
  - On six published blood panels drawn at random, the panels themselves certify at 83.8% to 99.4% (means over 8
    folds). Before the held-out test, the author bet that a share below 95% marks a panel that a same-size pick will
    beat. The bet held: it was wrong on one panel under logistic regression and on one under a gating tree. The lower
    the share, the larger the gain (Spearman −0.89). See [the audits](benchmarks/panel_audits/AUDITS_2026-12-16.md).
- The certificate proves coverage of the reference data. Accuracy on new samples is a separate question, measured
  below.

## 2. Against published panel-design methods

There are seventeen preregistered comparisons: twelve of gene panels for single-cell and spatial data, three of
cytometry panels and two of antibody panels. Logistic regression decides. Each margin is the mean over the sizes tested:
- 8, 16 and 32 genes, where 32 was recorded but did not decide;
- 4, 6, 8 and 12 cytometry markers;
- 7 antibodies for the HIPC tubes;
- each published panel's own size, 6 to 22 antibodies, for the six published blood panels.

### By method

| Method | Comparisons | ProofPanel ahead on average | Margins | Where ProofPanel was behind |
|---|---|---|---|---|
| scGeneFit | 12 | 12 | +0.036 to +0.158 | nowhere (level at 8 genes on skin) |
| Brightest genes (top mean) | 11 | 11 | +0.045 to +0.169 | nowhere |
| Johns Hopkins CellCover | 3 | 3 | +0.074 to +0.151 | nowhere |
| PhenotypeCover | 3 | 3 | +0.059 to +0.105 | nowhere |
| SCMER | 2 | 2 | +0.090 and +0.097 | nowhere |
| Top markers per type (round robin) | 16 | 16 | +0.031 to +0.245 | at one size each: plaque at 16 genes (−0.007), and the DC/mono/NK tube's populations (−0.003) |
| SpaPROS | 12 | 11 | −0.016 to +0.095 | carotid plaque (behind at 16 and 32 genes); at one size each on fetal gut under the two ceilings (−0.004, −0.013) and on skin (−0.011 at 32 genes) |
| SepSolve | 5 | 3 | −0.036 to +0.287 | carotid plaque (−0.036, which killed the claim there) and human skin (−0.007); at 4 markers on ALS (−0.037) |
| mRMR | 6 | 3, and level on 3 | −0.009 to +0.045 | level on the three cytometry datasets: mRMR leads at 4 and 6 markers, ProofPanel at 8 and 12 |
| HIPC standard tubes | 3 | 2 | −0.010 to +0.017 | the DC/mono/NK tube (−0.010) |
| Published blood panels, drawn at random | 6 | 3, and level on 1 | −0.016 to +0.104 | OMIP-015 (−0.016) and OMIP-094 (−0.013); level with OMIP-064 (−0.001) |

### By test

| Test | Markers | Top mean | scGeneFit | SpaPROS | SepSolve | mRMR | PhenotypeCover | JH CellCover | SCMER | Random |
|---|---|---|---|---|---|---|---|---|---|---|
| Kidney atlas, 13 donors | +0.196 | +0.154 | +0.095 | +0.086 | | | | | | +0.520 |
| Lung atlas, 16 mice | +0.185 | +0.045 | +0.122 | +0.080 | | | | | | +0.403 |
| Fetal gut, 9 donors (blind replication) | +0.107 | +0.138 | +0.089 | +0.064 | | | | | | +0.376 |
| Kidney, brightness ceiling | +0.191 | +0.163 | +0.090 | +0.072 | | | | | | +0.513 |
| Lung, brightness ceiling | +0.180 | +0.054 | +0.116 | +0.065 | | | | | | +0.396 |
| Fetal gut, brightness ceiling | +0.107 | +0.126 | +0.085 | +0.061 | | | | | | +0.382 |
| Kidney, strict ceiling | +0.112 | +0.169 | +0.158 | +0.065 | | | | | | +0.435 |
| Lung, strict ceiling | +0.152 | +0.135 | +0.132 | +0.078 | | | | | | +0.367 |
| Fetal gut, strict ceiling | +0.034 | +0.065 | +0.036 | +0.019 | | | | | | +0.316 |
| Mouse brain MERFISH, 3 mice | +0.245 | +0.168 | +0.057 | +0.095 | | | | | | +0.397 |
| Carotid plaque Xenium, 12 patients | +0.034 | +0.129 | +0.046 | −0.016 | −0.036 | +0.044 | +0.083 | +0.088 | | +0.322 |
| Human skin MERFISH, 22 donors | +0.066 | | +0.036 | +0.003 | −0.007 | +0.035 | | | | +0.189 |
| Levine_32dim, 2 donors | +0.168 | | | | +0.287 | +0.009 | +0.105 | +0.074 | +0.097 | +0.381 |
| Samusik_all, 10 mice | +0.215 | | | | +0.059 | −0.009 | +0.059 | +0.151 | +0.090 | +0.249 |
| ALS spectral flow, 23 donors | +0.171 | | | | +0.007 | −0.002 | | | | +0.293 |
| HIPC tubes, Hao CITE-seq, 8 donors | +0.031 | | | | | | | | | +0.437 |
| Six published blood panels, Hao CITE-seq, 8 donors | | | | | | +0.045 | | | | +0.345 |

On the HIPC tubes, the published tube itself is the main rival. ProofPanel was ahead of the Treg tube by +0.017 and
of the B cell tube by +0.015, and behind the DC/mono/NK tube by 0.010.

On the six published blood panels, too, the published panel is the main rival. ProofPanel's same-size pick was ahead
of the HIPC T cell tube (+0.104), the EuroFlow SCID-RTE tube (+0.033) and OMIP-037 (+0.014), level with OMIP-064
(−0.001), and behind OMIP-015 (−0.016) and OMIP-094 (−0.013). The first two tubes lack a marker they need in this data
(CCR7 and CD62L).

**Sources**
- Kidney and lung atlases:
  [PREREG_2026-12-04_held_out_donors.md](benchmarks/atlas/PREREG_2026-12-04_held_out_donors.md).
- Brightness ceilings (fetal gut is the blind replication):
  [PREREG_2026-12-05_brightness_ceiling.md](benchmarks/atlas/PREREG_2026-12-05_brightness_ceiling.md).
- Mouse brain MERFISH: [PREREG_2026-12-08_spatial_heldout.md](benchmarks/spatial/PREREG_2026-12-08_spatial_heldout.md).
- Carotid plaque:
  [PREREG_2026-12-11_human_spatial.md](benchmarks/spatial_human/PREREG_2026-12-11_human_spatial.md).
- Human skin: [PREREG_2026-12-12_first_cuts_first.md](benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md).
- HIPC tubes: [PREREG_2026-12-11_hipc_protein.md](benchmarks/audits/PREREG_2026-12-11_hipc_protein.md).
- Six published blood panels:
  [PREREG_2026-12-15_published_panels.md](benchmarks/panel_audits/PREREG_2026-12-15_published_panels.md), with a
  write-up per study in [AUDITS_2026-12-16.md](benchmarks/panel_audits/AUDITS_2026-12-16.md).
- Levine_32dim: [PREREG_2026-12-10_cytometry.md](benchmarks/cytometry/PREREG_2026-12-10_cytometry.md).
- Samusik_all: [PREREG_2026-12-12_cytometry_second.md](benchmarks/cytometry2/PREREG_2026-12-12_cytometry_second.md).
- ALS spectral flow: [PREREG_2026-12-13_size_switch.md](benchmarks/cytometry3/PREREG_2026-12-13_size_switch.md).

Most figures are printed in each test's summary log, or are the difference of two printed means. A few are averages of
the per-fold rows in that test's results file: skin (except SepSolve), Levine's and Samusik's random arms, and ALS's
SepSolve, markers and random arms. The six published panels' mRMR and random columns are means over the six panels.

## 3. The earlier head-to-heads, H9 to H53

Each was registered in [PREDICTIONS_headtohead.md](benchmarks/PREDICTIONS_headtohead.md) before it ran. Some results
are also in [headtohead/RESULTS.md](benchmarks/headtohead/RESULTS.md). The method was called CellCover then. Many
of these tests used random splits rather than held-out donors, and through H42 the recipe included an exact step at up
to 8 genes (section 5).

**Where it led**
- **Single-cell gene panels (H9, H10, H24).** These margins are pooled over logistic regression and random forests.
  - In H10, ProofPanel was ahead of:
    - tuned SepSolve by 0.018 (39 of 64 comparisons);
    - SepSolve at its default setting by 0.094 (49 of 64);
    - scGeneFit by 0.121 (59 of 64);
    - top markers by 0.053 (54 of 64).
  - In H9 it was ahead of SpaPROS by 0.021 (29 of 40), and in H24 ahead of mRMR by 0.10 to 0.26 on each dataset.
- **Neuron panels (H19).** Choosing 4 to 16 of an MLP's 256 hidden units as a readout, ProofPanel was ahead of
  SepSolve, RF importance, mutual information, ANOVA F and random on all three datasets. It was ahead of mRMR on two and
  tied on the third.
- **Tennessee Eastman process faults (H51).** Ahead of mRMR by 0.296, of mutual information by 0.300 and of ANOVA F by
  0.263 (random forest).
- **Hyperspectral band selection (H45).** Ahead of mRMR, mutual information, ANOVA F, random and uniform spacing on all
  three scenes (support vector machine).
- **Simulated gamma spectra (H28).** Ahead of every method compared.

**Where it did not**
- **H11, KEEL tables.** Failed, not killed. ProofPanel was top-tier, not best: RF importance and tuned SepSolve were
  ahead on 3 of 6 tables.
- **H20, language families (ASJP).** Killed on that dataset: tuned SepSolve scored 0.307 against ProofPanel's 0.300.
- **H29, simulated MRI.** Killed: mRMR was ahead in both conditions.
- **H35, simulated robot.** Failed, not killed: mRMR led under the shift, by 0.049.
- **H37, simulated calorimeter.** Failed narrowly: SepSolve and uniform spacing were ahead by 0.004 and 0.001.
- **H47, qubit readout (simulated).** Killed: matched filters, which use the whole signal, read the qubit far better
  than any panel.
- **H48, gas-sensor drift and human activity.** Passed on human activity and failed the rest; SFS-LDA was ahead by
  0.022.
- **H53, steel plate faults.** Killed: mRMR was ahead by 0.103 (random forest). The steel follow-up tested two fixes
  and killed both ([PREREG_2026-12-13_steel_followup.md](benchmarks/steelfix/PREREG_2026-12-13_steel_followup.md)).
  On its two fresh datasets, ProofPanel was ahead of mRMR (+0.068 and +0.058) and of every other filter.
- **SFS-LDA**, a wrapper that fits a classifier while it chooses, was ahead on 9 of the 11 tabular and signal datasets
  where it ran:
  - two of the three hyperspectral scenes;
  - gas drift and human activity;
  - both qubit scenarios;
  - steel, Mice Protein and RT-IoT2022.

  ProofPanel led on Salinas and Tennessee Eastman.

## 4. What ProofPanel does not beat

1. **SepSolve on human tissue with graded cell states.**
   - Carotid plaque killed the claim there: ProofPanel was behind by 0.023 at 8 genes and by 0.063 at 16.
   - On human skin it was behind by 0.002 to 0.011.
2. **mRMR at small budgets.**
   - On three cytometry datasets, mRMR leads at 4 and 6 markers and ProofPanel at 8 and 12. Over all sizes the two are
     level.
   - On steel plate faults, mRMR led by 0.103.
3. **Wrapper selection on tabular and signal data.** SFS-LDA led on 9 of 11 datasets.
4. **Two of six published blood panels, and one of three HIPC tubes.** ProofPanel's same-size pick was behind
   OMIP-015 by 0.016 (mostly in Tregs; its pick lacked the panel's CD127) and OMIP-094 by 0.013, level with OMIP-064,
   and behind the HIPC DC/mono/NK tube by 0.010.
5. **Signals with a known optimal reader**, such as qubit readout.

Candidate changes to the default that were tested and failed are listed in the [README](README.md) (the second-cut
cap, graded accumulation, first cuts first) and in the steel follow-up (two fixes).

## 5. Corrections found while compiling this page

Recomputing every margin from the raw result files found two summaries that disagree with their own rows, and one
reproducibility issue, since fixed. Neither summary error changes a verdict, and both understate ProofPanel.

1. **H11.** [RESULTS.md](benchmarks/headtohead/RESULTS.md) (line 90) says ProofPanel beat mRMR on 5 of 6 KEEL tables.
   With the fixed vowel panel, which that file says replaced the original, it is 6 of 6: on vowel the margin is
   +0.008, not −0.022 (`benchmarks/keel/keelfix_vowel.json`). A dated note in RESULTS.md now says so.
2. **H26.** [PREDICTIONS_headtohead.md](benchmarks/PREDICTIONS_headtohead.md) (line 279) says top markers were best in
   3 of 4 cells under angle A6 (the brightest 5% of genes removed). The rows give 2 of 4. Markers were best on mouse at
   8 and 16 genes, ProofPanel on human at 8, and SepSolve on human at 16 (`benchmarks/angles/angles_*.json` and
   `sp_scores.json`).
3. **The exact step's time limit.**
   - ProofPanel's score on human pancreas at 8 genes differs between head-to-head files, from 0.716 to 0.779, with
     the same data and seeds.
   - The cause: the exact step stops after 60 seconds, so under CPU load it can return a different panel. This was
     recorded in PREDICTIONS_headtohead.md (lines 536-538) with "Fix before shipping: deterministic stopping".
   - Fixed in 0.3.6 (15 December 2026): `select(n)` is now greedy at every size, and the exact step is an option
     (`exact_up_to`).
   - The preregistered tests in section 2 are not affected:
     - From the mouse MERFISH test on, they ran greedy (`exact_up_to=0`).
     - In the two atlas tests, which called the package default, every 8-gene panel came from greedy.
     - When the exact step was solved again for the 35 brightness-ceiling panels, its best panel reached at most 86% of
       greedy's value, or the solver found none.
