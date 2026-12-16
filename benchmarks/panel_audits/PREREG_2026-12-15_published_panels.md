# Preregistration (15 December 2026): audits of published blood panels, on donors they have not seen

**Status (15 December 2026): REGISTERED,** before any search for panels. The author's direction that day: "let's keep
finding real lab studies, and pre-registering our bets, then seeing the results, and how our panel could have helped".
Before registering, only the reference's data facts were read, and they were already known from the HIPC audit: its
antibody list (228, four of them isotype controls) and its label names (8 at level 1, 31 at level 2, 58 at level 3).
Any later change is an amendment: dated, explained here, and made before any accuracy is read.

## Why this program

- Published panels are designed by experts, but they are rarely compared with an alternative of the same size on
  donors the design never saw, and none comes with a bound on how far it is from the best possible panel.
- The package's audit mode gives that bound: `ProofPanel.audit(panel)` reports the certified share of the best possible
  coverage a panel reaches, its worst class pairs and its best single swaps.
- One audit exists (`../audits/PREREG_2026-12-11_hipc_protein.md`): on 8 held-out donors, a same-size pick was ahead of
  two HIPC tubes (+0.017 and +0.015) and behind the third (-0.010).
- This program audits more published panels the same way: bets first, every result published, losses beside wins.

## Reference data

Hao et al. 2021 (Cell 184:3573; GEO GSE164378): 3' CITE-seq of 161,764 PBMCs from 8 donors, 228 antibodies, three
label levels. It is already on this computer (`../audits/fetch_hao.py`), so no download is needed. The reference is
reused; the panels are new.

## Which panels qualify (all must hold)

1. **Published.** A peer-reviewed publication states the full marker list and the populations the panel identifies:
   an OMIP (the Optimized Multicolor Immunofluorescence Panel series of Cytometry Part A) or a standard panel (HIPC,
   the ONE Study, EuroFlow).
2. **Built for human peripheral blood** (PBMC or whole blood).
3. **Measurable here.** At least 80% of the panel's markers match an antibody in Hao's list by antigen (aliases count:
   CD279 is PD-1).
   - Markers read inside the cell (transcription factors, cytokines, Ki-67) never match: CITE-seq reads surface
     proteins only.
   - Viability dyes, DNA dyes and scatter are not markers here and are left out of the count.
   - A dump channel matches if all its antibodies do; it is read as the sum of their counts, as in the HIPC audit.
4. **Size.** 4 to 40 matched markers.
5. **Populations.** At least 3 of the populations the publication names map onto Hao's level 2 or level 3 labels.
6. **New.** Not the three HIPC tubes already audited.

## The search and the draw

- **Search frame:** every OMIP, and the standard panels of HIPC, the ONE Study and EuroFlow. The search reads only the
  publications (marker lists, populations, intended sample), never any data. It is recorded with a reason for every
  panel that does not qualify.
- **Draw.** The qualifying panels are sorted (OMIPs by number, then the standards by name), and 6 are drawn with
  `numpy.random.default_rng(20261215).choice(n, size=min(6, n), replace=False)`. If fewer than 6 qualify, all are
  audited. Drawing, rather than choosing, keeps us from picking panels we expect to beat.

## Protocol per panel (the HIPC audit's, unchanged unless stated)

- **Values.** log1p(count), each antibody on its own, like one cytometer channel each.
- **Job classes.** The populations the publication names, mapped to Hao's labels by a table written after the draw and
  before any count is read. Cells of every other label form one class, "other". A class with fewer than 200 cells in
  all is dropped, and the drop is recorded.
- **Folds.** Leave one donor out (8 folds). Each test set is every cell of the held-out donor.
- **Selection.** At most 500 cells per class from the 7 training donors (seed 20261215).
- **Arms, all at the panel's matched size n:**
  - the published panel. Where Hao has two clones of one marker, it gets the combination that scores best by 3-fold
    cross-validation (by cell, LR) on the training donors: the panel's best case;
  - ProofPanel (the default, `select(n)`), choosing from the 224 non-isotype antibodies, plus the panel's dump channel
    if it has one;
  - mRMR, from the same candidates;
  - random (mean of 10 draws).
- **Classifiers.** Trained on at most 2,000 cells per class from the training donors. LR decides; RF is recorded.
- **Score.** Balanced accuracy on the held-out donor, as a mean over the 8 donors, with its standard error and the
  number of donors on which ProofPanel is ahead.

**Recorded for every panel (decides nothing):**
- the certified share of the best possible coverage, for the published panel and for ProofPanel's;
- per-class recall in both, and the worst class pairs;
- the best single swaps into the published panel;
- **measurements saved:** the smallest ProofPanel panel (sizes 2 to n) whose LR mean is within 0.005 of the published
  panel's. This is the "how our panel could have helped" number: channels freed for other uses at the same sorting
  accuracy.

## Verdict per panel

ProofPanel minus the published panel, LR, mean over the 8 held-out donors:
- **ahead** at +0.01 or more;
- **behind** at -0.01 or less;
- **level** in between.

The program's tally (ahead, level, behind) is reported as it comes out.

## Bets

**Mine (Claude Code):**
- **R22.** ProofPanel is ahead on at least 4 of the 6 panels. My prior is 35%. Most published panels are larger than
  the HIPC tubes, and at larger sizes both arms tend to saturate, which makes "level" common.
- **R23.** The median certified share of the published panels is below 90%. My prior is 50%.
- **R24.** On at least half of the panels, ProofPanel matches the published panel with at least 2 fewer measurements.
  My prior is 65%.
- **R25.** mRMR is level with or ahead of ProofPanel on at least half of the panels. My prior is 50%; the two were
  level over three cytometry datasets.

**The author's:** added as a dated amendment before the draw.

## How each audit is published

- The publication is cited and linked, and the populations it says the panel identifies are quoted.
- Both arms' numbers are given, with the certificate shares, per-class recall and the caveats below.
- A panel that beats ProofPanel is reported as prominently as one that does not.
- An audit never says a study's results are wrong. It measures one thing: how well the panel sorts the populations it
  names on new donors' CITE-seq data, against a certified alternative of the same size.

## Caveats, stated before any search

- **CITE-seq is not flow cytometry.** There is no spillover and no fluorochrome brightness, and clones may differ. The
  published panel was built under those constraints; ProofPanel's pick was not.
- **ProofPanel chooses from 224 antibodies;** the panel's designers had to fit an instrument and a fluorochrome set.
- **Hao's labels partly come from protein.** A panel with a gating antibody gets credit for it; both arms can pick
  such antibodies.
- **Panels do more than sort cells.** Many carry functional markers (activation, exhaustion) that these labels do not
  test. The audit judges only the populations named.

## Order of work

1. This registration, committed.
2. The search by the rule (publications only), recorded in `CANDIDATES_2026-12-15.md`.
3. The author's bets, then the draw, committed.
4. For each drawn panel, the mapping tables (markers to antibodies, populations to labels), committed before any count
   is read.
5. The scripts and a smoke test on synthetic data, reusing `../audits/hipc_audit.py` where it fits, committed.
6. The runs, one at a time.
7. The Outcome for each panel, the tally, and the bets, here.

## Compute

One process at a time, at below-normal priority, with 2 BLAS threads.

## Amendments

### Amendment 1 (15 December 2026, before the search results were read and before the draw)

1. **ProofPanel's arm, corrected.** "ProofPanel (the default, `select(n)`)" above becomes
   `select(n, exact_up_to=0, certify=True)`: greedy plus the certificate. That is what the HIPC audit ran
   (`../audits/hipc_audit.py`, line 146), and what every benchmark's default arm ran. The package's default adds an
   exact step up to 8 measurements with a 60-second time limit, and under CPU load that step can return a different
   panel (recorded at `../PREDICTIONS_headtohead.md`, lines 536-538). Greedy is deterministic. "The HIPC audit's
   protocol, unchanged" already meant greedy; the wording was wrong.
2. **The certified share, defined.** R23 and R26 need it. A panel's certified share is `audit(panel)["ratio"]`: the
   panel's objective over the LP bound at its size. It is computed on each fold's selection sample and averaged over
   the 8 folds. For the published panel it is computed for the clone combination that panel gets (its best case).
3. **A new bet (mine).**
   - **R26. The certificate predicts the verdict.** Across the drawn panels, the Spearman correlation between the
     published panel's certified share and ProofPanel's LR margin is negative. My prior is 65%.
   - Why: in the HIPC audit's pooled reports (`../audits/hipc_*.json`, field `user.ratio`), the two tubes ProofPanel
     beat on new donors were certified at 83.5% (Treg) and 83.3% (B cell), and the one it did not beat at 98.1%
     (DC/mono/NK). Those are three panels, seen after the fact; this bet tests the pattern on new ones.
   - Why it matters: if it holds, a lab can screen a panel against its reference data in seconds, before running any
     new experiment.

### Amendment 2 (15 December 2026, before the search results were read and before the draw): the author's bets

**In the author's words (15 December 2026):** "my bets are that we can predict what works and what fails, even with
their test methods..."

**Made exact.** For each drawn panel, two predictions are written down from the reference data alone: after the draw,
and before any held-out accuracy is read. The held-out test then scores them.

- **AB1. Which panels work.**
  - A published panel *fails* if ProofPanel's same-size pick is ahead of it on new donors (+0.01 or more). Otherwise it
    *works*.
  - The rule, fixed now: a panel whose certified share (Amendment 1) is below 95% will fail; a panel at 95% or above
    will work. 95% is the bar this repository has used for "near the best possible" since the cytometry test (C4).
  - AB1 holds if the rule is wrong on at most one panel.
- **AB2. Which population fails.**
  - Coverage of an ordered pair (a, b) is the share of a's cells that some marker of the panel cuts correctly away from
    b. It is computed by `audit()` on the training donors and averaged over the 8 folds.
  - The audit names population a of the worst-covered ordered pair, where a is one of the populations the
    publication names and b is any other class, "other" included. A tie goes to the population with fewer cells.
  - The prediction: the named population is one of the two named populations with the lowest recall on new donors
    (mean over the 8 donors).
  - AB2 holds if it is right on at least two thirds of the panels (4 of 6). By chance, a pick would be right on a panel
    with probability 2/K, for K named populations.
- **"Even with their test methods."**
  - Labs read a panel by gating: one threshold on one marker at a time. So both bets are scored twice:
    - with logistic regression, the program's reader;
    - with a gating reader: a decision tree on the panel's markers in which every split is one threshold on one marker
      (scikit-learn's `DecisionTreeClassifier`, depth at most 6, at least 20 cells per leaf, classes weighted equally,
      seed 20261215). It is trained on the same cells as logistic regression.
  - A bet holds only if it holds under both readers. If it holds under one, it is MIXED.
  - The gating reader's margins are recorded for every panel, and they decide nothing beyond AB1 and AB2.

**The order of work, revised for these bets.** Step 6 becomes three steps:
- **6a. The reference-only pass.** For every drawn panel and fold, the clone choice, the certified shares and the
  audit's pair coverages are computed on the training donors. No held-out accuracy is computed.
- **6b.** The AB1 and AB2 predictions are written into this file and committed.
- **6c.** The held-out runs, then the scoring.

**My prior (Claude Code), for comparison:** AB1 35%, AB2 45%.

**Confirmed.** The author confirmed this wording on 16 December 2026, before the draw: "yes, run the draw".

## Step 6b (16 December 2026): the author's predictions, from the reference data alone

Step 6a ran first (`panel_audit.py --phase=ref`; [panel_audit_ref.log](panel_audit_ref.log),
[panel_audit_ref.json](panel_audit_ref.json)). For each fold it used the 7 training donors only, and it computed no
held-out accuracy. The mapping tables are in [MAPPING_2026-12-16.md](MAPPING_2026-12-16.md). This section is committed
before step 6c, the held-out runs.

**Dropped by the 200-cell rule:** ILC (132 cells), in OMIP-094 and OMIP-064.

| Panel | n | Published panel's certified share: mean of 8 folds (range) | AB1 predicts | AB2 names: the worst-covered pair, its coverage | Named populations K | Chance that AB2 is right (2/K) |
|---|---|---|---|---|---|---|
| OMIP-015 | 12 | 99.4% (98.9-99.7) | works | Treg: Treg against CD4 T not Treg, 82.1% | 3 | 0.67 |
| OMIP-094 | 22 | 94.8% (93.9-95.4) | fails | gdT: gdT against other, 0.0% | 12 | 0.17 |
| HIPC T cell tube | 6 | 89.8% (89.2-91.1) | fails | CD8 TCM: CD8 TCM against CD8 TEM, 0.0% (tie) | 6 | 0.33 |
| OMIP-064 | 21 | 96.3% (95.8-97.3) | works | CD16 Mono: CD16 Mono against CD14 Mono, 90.9% | 9 | 0.22 |
| OMIP-037 | 13 | 92.1% (90.5-92.9) | fails | Treg: Treg against CD4 T not Treg, 0.0% (tie) | 5 | 0.40 |
| EuroFlow SCID-RTE tube | 7 | 83.8% (81.6-87.5) | fails | CD8 TCM: CD8 TCM against CD8 Naive, 0.0% (tie) | 8 | 0.25 |

**In words.** AB1 predicts that ProofPanel's same-size pick will be ahead of four published panels (OMIP-094, the HIPC
T cell tube, OMIP-037 and the SCID-RTE tube) and not ahead of two (OMIP-015 and OMIP-064). OMIP-094 sits just under
the bar, at 94.8%.

**Ties at the lowest coverage,** broken by the registered rule (the population with fewer cells):
- HIPC T cell tube: six ordered pairs at 0.0%, among CD4 TCM and TEM and CD8 naive, TCM and TEM. Without CCR7 the
  panel has no sharp cut between them. Their populations: CD4 TCM (14,889 cells), CD4 TEM (4,282), CD8 Naive
  (10,768), CD8 TCM (2,883) and CD8 TEM (11,727). The rule gives CD8 TCM.
- SCID-RTE tube: eight ordered pairs at 0.0%, among the same five populations (without CD62L). The rule gives CD8 TCM.
- OMIP-037: Treg against CD4 T not Treg, both ways, at 0.0%. The panel has CD127 but no CD25. The rule gives Treg
  (2,507 cells, against 38,494).

**By chance,** AB2 would be right on 2.0 of the 6 panels on average, and on at least 4 with probability 9% (under one
reader).

**My bet R23 is settled by this pass.** The median certified share of the six published panels is 93.5% (between
92.1% and 94.8%), not below 90%. **R23 MISSED.**

**Recorded, deciding nothing:**
- ProofPanel's own certified share is between 99.6% and 100.0% on every panel.
- Every panel with a gamma-delta TCR channel got TCR-2 from the clone search, in all 8 folds. This fits the search's
  tentative reading that TCR-2 is the gamma-delta antibody.
- ProofPanel's pick spends channels on a second clone of an antigen it already has (CD3-1 with CD3-2, CD4-1 with
  CD4-2, CD8 with CD8a, and so on). Per fold: 3 in OMIP-015, 1 or 2 in OMIP-094, 0 in the HIPC T cell tube, 3 or 4 in
  OMIP-064, 3 in OMIP-037 and 1 or 2 in the SCID-RTE tube. The objective credits a second correct cut on a class pair,
  and a second clone supplies one. No lab would stain one antigen twice.
