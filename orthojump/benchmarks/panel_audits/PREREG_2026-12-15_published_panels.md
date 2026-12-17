# Preregistration (15 December 2026): audits of published blood panels, on donors they have not seen

**Status (16 December 2026): DONE (see the Outcome). A same-size ProofPanel pick was ahead of 3 panels, level with 1 and
behind 2. The author's AB1 HELD and AB2 MISSED. Mine: R22 MISSED, R23 MISSED, R24 HELD, R25 MISSED, R26 HELD.**
Registered on 15 December 2026, before any search for panels. The author's direction that day: "let's keep finding real
lab studies, and pre-registering our bets, then seeing the results, and how our panel could have helped". Before
registering, only the reference's data facts were read, and they were already known from the HIPC audit: its antibody
list (228, four of them isotype controls) and its label names (8 at level 1, 31 at level 2, 58 at level 3). Any later
change is an amendment: dated, explained here, and made before any accuracy is read.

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

## Outcome (16 December 2026)

**The author's bet AB1 HELD: from the reference data alone, the certificate told which published panels a same-size
ProofPanel pick would beat on new donors. It was wrong on one of the six under each reader. AB2 MISSED. ProofPanel's
pick was ahead of 3 panels, level with 1 and behind 2. Mine: R22 MISSED, R23 MISSED, R24 HELD, R25 MISSED, R26 HELD.**

- **Runs.** One process at a time, at below-normal priority.
  - Step 6a (the reference-only pass, 21 minutes) and the predictions (6b) were committed together in 3a99faf, before
    any held-out accuracy was computed.
  - Step 6c (10 minutes): [panel_audit.log](panel_audit.log) and [panel_audit.json](panel_audit.json). It checked that
    the classes, the classes kept in each fold and ProofPanel's picks were the same as in 6a.
- **The write-up per study,** with the citations, the populations, per-class recall and the caveats:
  [AUDITS_2026-12-16.md](AUDITS_2026-12-16.md). It is written by `write_audits.py` from the two results files.

### Verdicts per panel

| Panel | n | Published (LR) | ProofPanel (LR) | Margin (SE) | Donors ahead | Verdict | Random forest margin | Gating tree margin | ProofPanel minus mRMR | Random (LR) | Saved |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OMIP-015 | 12 | 0.966 | 0.950 | -0.016 (0.005) | 1 of 8 | **behind** | -0.019 | -0.011 | +0.001 | 0.605 | 0 |
| OMIP-094 | 22 | 0.938 | 0.925 | -0.013 (0.003) | 1 of 8 | **behind** | -0.010 | +0.121 | +0.045 | 0.686 | 0 |
| HIPC T cell tube | 6 | 0.668 | 0.772 | +0.104 (0.008) | 8 of 8 | **ahead** | +0.100 | +0.093 | +0.074 | 0.351 | 2 |
| OMIP-064 | 21 | 0.948 | 0.947 | -0.001 (0.001) | 3 of 8 | **level** | -0.005 | +0.079 | +0.035 | 0.690 | 2 |
| OMIP-037 | 13 | 0.936 | 0.950 | +0.014 (0.008) | 5 of 8 | **ahead** | +0.017 | +0.022 | +0.016 | 0.564 | 7 |
| EuroFlow SCID-RTE tube | 7 | 0.682 | 0.715 | +0.033 (0.010) | 7 of 8 | **ahead** | +0.033 | +0.064 | +0.095 | 0.295 | 0 |

**Tally:** ahead 3 (HIPC T cell tube, OMIP-037, EuroFlow SCID-RTE tube); level 1 (OMIP-064); behind 2 (OMIP-015,
OMIP-094).

### The bets

| Bet | Whose | Prior | Result | Why |
|---|---|---|---|---|
| R22: ProofPanel ahead on at least 4 of 6 | mine | 35% | **MISSED** | ahead on 3 |
| R23: the median certified share below 90% | mine | 50% | **MISSED** | 93.5%, settled at step 6b |
| R24: at least 2 measurements saved on at least half | mine | 65% | **HELD** | on 3 of 6, exactly half: HIPC T cell tube (2), OMIP-064 (2), OMIP-037 (7) |
| R25: mRMR level with or ahead of ProofPanel on at least half | mine | 50% | **MISSED** | on 1 of 6 (OMIP-015, +0.001); ProofPanel was ahead of mRMR on the other five, by +0.016 to +0.095 |
| R26: Spearman(certified share, LR margin) below 0 | mine | 65% | **HELD** | -0.886 |
| AB1: a certified share below 95% fails | the author's | mine was 35% | **HELD** | wrong on 1 panel under each reader: OMIP-094 under LR, OMIP-064 under the gating tree |
| AB2: the worst-covered population is among the 2 sorted worst | the author's | mine was 45% | **MISSED** | right on 2 of 6 under LR and 2 of 6 under the gating tree (OMIP-015, OMIP-037); 2.0 expected by chance |

**AB1 and AB2, panel by panel** ("fails": ProofPanel's same-size pick ahead by 0.01 or more; recalls are means over the
8 held-out donors):

| Panel | Certified share | AB1 predicts | LR | Gating tree | AB2 names | Two lowest recalls, LR | Two lowest recalls, gating tree |
|---|---|---|---|---|---|---|---|
| OMIP-015 | 99.4% | works | works (-0.016) | works (-0.011) | Treg | Treg 0.931, CD4 T, not Treg 0.944 (right) | Treg 0.883, CD4 T, not Treg 0.941 (right) |
| OMIP-094 | 94.8% | fails | works (-0.013), **wrong** | fails (+0.121) | gdT | MAIT 0.909, mDC 0.917 (wrong) | Plasmablast 0.123, CD14 Mono 0.277 (wrong) |
| HIPC T cell tube | 89.8% | fails | fails (+0.104) | fails (+0.093) | CD8 TCM | CD8 TEM 0.323, CD4 TCM 0.468 (wrong) | CD4 TCM 0.147, CD8 TEM 0.246 (wrong) |
| OMIP-064 | 96.3% | works | works (-0.001) | fails (+0.079), **wrong** | CD16 Mono | NK CD56bright 0.901, MAIT 0.914 (wrong) | NK CD56dim 0.786, NK CD56bright 0.831 (wrong) |
| OMIP-037 | 92.1% | fails | fails (+0.014) | fails (+0.022) | Treg | CD4 T, not Treg 0.831, Treg 0.866 (right) | CD4 T, not Treg 0.759, Treg 0.867 (right) |
| EuroFlow SCID-RTE tube | 83.8% | fails | fails (+0.033) | fails (+0.064) | CD8 TCM | CD8 TEM 0.426, CD4 TCM 0.476 (wrong) | CD8 TEM 0.363, CD4 TCM 0.378 (wrong) |

### Found after the scoring (no verdict changes)

- **How strong R26 is.** With six panels, a Spearman correlation of -0.886 or lower comes up in 12 of the 720 orderings
  (one-sided p = 0.017).
- **Where AB1 was wrong.**
  - OMIP-094 under LR. Its share, 94.8%, is just under the bar. About half of the published panel's lead (0.006 of
    0.013) came from the small "other" class: stem and progenitor cells and double-negative T cells, about 86 test cells
    per donor.
  - OMIP-064 under the gating tree. Of ProofPanel's +0.079, 0.065 came from "other" (dendritic cells, stem and
    progenitor cells, double-negative T cells), which the published panel's tree almost never recognized (recall 0.085,
    against 0.733). The panel removes dendritic cells with CD33, which Hao lacks, and names no gate for them.
- **Base rates.** Under the gating tree, ProofPanel's pick was ahead on 5 of 6 panels, so calling every panel "fails"
  would also have been wrong on only one. Under LR it was ahead on 3, and AB1 was right on 5.
- **AB2's ties.** In the HIPC T cell tube and the SCID-RTE tube, the worst coverage was a tie at 0.0% among five
  populations: CD4 TCM and TEM, and CD8 naive, TCM and TEM. Both of the two worst-sorted populations (CD8 TEM and CD4
  TCM, under both readers) were among them. The registered tie rule (fewer cells) chose CD8 TCM. A later registration
  could predict the tied set and score it against its own chance rate. AB2 stays MISSED.
- **Where the coverage measure missed.**
  - OMIP-015 certified at 99.4% and ProofPanel's pick at 100%, yet the published panel sorted Tregs better on new donors
    (recall 0.931 against 0.882).
  - The audit's best single swaps would take out CD127 (3 of 8 folds), and ProofPanel's pick never had it. The coverage
    measure did not credit what CD127 adds for a linear reader separating Tregs from conventional CD4 T cells.
- **The two largest wins are on tubes missing a marker they need here:** the HIPC T cell tube (CCR7) and the SCID-RTE
  tube (CD62L). They measure the tubes as Hao's antibodies can, not as designed.
- **Second clones.** ProofPanel's picks spent up to 4 channels per panel on second clones of one antigen (recorded at
  6b). In OMIP-094 the pick also held both versions of the stacked CD8 channel. The numbers are for the picks as made.

### What this test supports

- On six published blood panels drawn at random, a same-size ProofPanel pick was ahead of three on held-out donors,
  level with one and behind two (OMIP-015 and OMIP-094).
- The certificate, computed from the reference data alone, called in advance which panels a same-size pick would beat
  (right on 5 of 6 under logistic regression, and on 5 of 6 under a gating tree). It also ranked them: the lower the
  certificate, the larger the gain (Spearman -0.886).
- It did not tell which population a panel would sort worst (AB2).
- Any wording for the README or the scoreboard is the author's call.
