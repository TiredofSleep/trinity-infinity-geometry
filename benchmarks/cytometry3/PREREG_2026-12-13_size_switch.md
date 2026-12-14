# Preregistration (13 December 2026): a size switch for cytometry panels, on a third fresh dataset

**Status (13 December 2026): DONE (see the Outcome). KILL: SURVIVES (D_F = +0.0083, D_M = +0.0067), so frozen stays
the default and the author decides whether the switch becomes an option. R18 (mine) HELD; switch - SepSolve MIXED.**
Earlier: registered (a6b2d98); `CERT_STORED.md`; the pick, the ALS spectral flow set (`CANDIDATES_2026-12-13.md`); the
author's yes to A1, with experiments 3 to 5; the scripts and smoke test (A2); the download (24 files verified); the
first label run stopped at A1's count check, and the author chose A3 (a reader fix and 22 populations); A4, a crash
fix. This design was written and committed before:
- any licence, label or file page of a candidate dataset was read for this test;
- any file was fetched;
- any script for it was written;
- the certificate ratios of the stored mRMR panels (the author's other request of 13 December) were computed.

What is already on record: the two finished cytometry tests (`../cytometry/PREREG_2026-12-10_cytometry.md`,
Levine_32dim; `../cytometry2/PREREG_2026-12-12_cytometry_second.md`, Samusik_all) and the facts of 10 December in
`../cytometry/CANDIDATES_2026-12-10.md`, which name no dataset beyond those two.

Any later change is an amendment: dated, explained here, and made before any accuracy is read. Stay-private hold
applies.

## Why this test

- **The author's reply of 13 December** (relayed from the claude.ai session), after the second cytometry test: accept
  the narrowed claim ("beats the published panel-design tools; level with mRMR"); hold the module draft M1; register a
  size switch before touching any new data, and test it on a third fresh cytometry dataset.
- **The pattern it uses.** Frozen minus mRMR, LR balanced accuracy, fold means:

  | Markers | 4 | 6 | 8 | 12 | Mean |
  |---|---|---|---|---|---|
  | Levine_32dim | -0.063 | -0.009 | +0.043 | +0.066 | +0.009 |
  | Samusik_all | -0.035 | -0.040 | +0.010 | +0.030 | -0.009 |

  mRMR led at 4 and 6 markers on both datasets, and frozen at 8 and 12. The switch takes each where it led.
- **Why fresh data.** The threshold (6) was read off these two datasets, so they cannot test it.

## The switch (the candidate)

- **At a budget of 6 markers or fewer:** mRMR's panel (`../cytometry/cyto_lib.py`: `mrmr`, the Levine code, unchanged).
- **Above 6:** the frozen ProofPanel (0.3.4 default, `select(n, exact_up_to=0)`).
- **The certificate is reported for whichever panel is chosen.**
  - It is the panel's objective value divided by the LP bound at that size: `ProofPanel._value` over the merged LP of
    `../cytometry2/c2_lib.py`, which equals the package's own LP.
  - The package's `audit` reports the same ratio for any panel.
- **Where it lives.** A benchmark arm only. Nothing in the package changes, and frozen stays the default. If the switch
  survives, the author decides whether it becomes an option.

**Second arm (recorded only): hybrid.** Knife-edge pair cover (PairCover, k = 1), then the markers order, as in the
earlier tests (the package's `select(n, hybrid=True)`). The summary also reports a hybrid switch (hybrid at 6 markers or
fewer, frozen above), derived from the same panels. Neither decides anything.

**Rivals:** frozen, mRMR, SepSolve. **Reference rows (recorded):** the markers order and random panels (5 draws).

## The data rule (fixed now)

A dataset qualifies only if all six hold:
1. **Public cytometry.** Mass or flow cytometry, downloadable without a login or a form.
2. **Expert labels.** Per-cell population labels from manual gating by experts: the data's authors or gaters they name.
   - Clustering or automated labels fail.
   - Labels given as the experts' own gates (for example a FlowJo workspace or a Gating-ML file) qualify if a published
     reader can apply them unchanged. Per-cell labels are preferred (below).
3. **At least 10 labelled populations,** counted as the source documents them, without "unassigned" or ungated cells.
4. **An open licence,** as in the second test:
   - The data's authors, or the distribution that hosts the file, state a licence that allows reuse, redistribution and
     commercial use (for example CC0, CC BY, MIT, BSD, Apache or Artistic-2.0, on the data or on its distribution).
   - Non-commercial and no-derivatives licences fail, and so does no stated licence.
   - The author's note on the second test applies: we report benchmark results on the data and do not redistribute it;
     the author checks commercial use with counsel.
5. **Fresh.**
   - It is not from the Levine 2015 study (Levine_32dim, Levine_13dim) or the Samusik 2016 study (Samusik_01,
     Samusik_all).
   - No cell of it was read in this repository before the pick.
6. **The protocol can run.**
   - At least two donors or animals with labelled cells, so that selection and testing use different individuals.
   - At least 20 antibody markers (the type markers, if the source classes them), so that 12 markers is a real choice.
   - Files that can be read without running code from the download.

**Search order (metadata only):**
1. HDCytoData's other datasets, from its package documentation.
2. FlowRepository's public experiments. Its TLS certificate had expired on 10 December; that is checked again.
3. Zenodo and figshare, searched for cytometry data with manually gated per-cell labels.

**The pick.** Candidates are listed with their facts: licence and where it is stated, label source, populations,
individuals, markers, file sizes. Among those that pass, the pick goes by, in order:
1. per-cell labels over gates that must be applied;
2. the most individuals;
3. the most labelled populations;
4. the smallest download.

The pick and its facts are committed before the author is asked to approve the download. **If none passes, the test
stops and the author decides; the rule is not relaxed after looking.** Few public datasets may meet all six items.

## Protocol (the Levine and Samusik tests', except where stated)

- **Values.** arcsinh(x / 5) for mass cytometry and arcsinh(x / 150) for flow cytometry (the usual cofactors), of the
  antibody markers only.
  - The type markers, if the source classes its markers.
  - No scatter, DNA, viability, barcode, bead, time or event-length channel.
  - Ungated cells dropped.
- **Folds.** Two, by individuals; both decide.
  - With two individuals, one on each side, as on Levine.
  - With more, halves in sorted order of sample id, as on Samusik (with an odd number, the first half is the smaller).
- **Populations.** A population is kept if it has at least 15 training cells; test cells are limited to kept
  populations.
- **Selection subsample.** At most 500 cells per population from the training side (seed 20261213), the same for every
  method.
- **Classifiers.**
  - The Levine code, unchanged (`../cytometry/cyto_lib.py`: `classifier`, `score`), trained on at most 2,000 cells per
    population from the training side (seed 20261213).
  - Tested on every kept-population cell of the test individuals.
  - LR decides; RF and kNN are recorded. The score is balanced accuracy.
- **Budgets.** 4, 6, 8 and 12 markers.

## Verdicts

**KILL: the switch does not beat both frozen and mRMR on average across 4, 6, 8 and 12 markers.**
- D_F = the mean over the four budgets of (switch - frozen), and D_M = the same for (switch - mRMR). Both use LR
  balanced accuracy, fold means.
- **Killed if D_F <= 0 or D_M <= 0.** "Beat" means a mean difference above zero, with no margin, as the author wrote.
- **What it tests.** The switch is mRMR's panel at 4 and 6 markers and frozen's at 8 and 12.
  - So D_F is a quarter of the sum, at 4 and 6, of (mRMR - frozen).
  - D_M is a quarter of the sum, at 8 and 12, of (frozen - mRMR).
  - The test asks whether the crossover seen on Levine and Samusik recurs on fresh data.
- **If it survives:** the author decides whether the switch becomes an option; frozen stays the default until then.
- **If it is killed:** the switch is not adopted, and the claim stays "beats the published panel-design tools; level
  with mRMR".

**Recorded (decides nothing):**
- switch - SepSolve at every budget and on average, with the Levine rule (HELD: >= 0 at every budget; KILLED: SepSolve
  ahead by >= 0.02 at every budget; MIXED otherwise);
- per-fold numbers for every comparison;
- RF and kNN;
- the certificate of every arm at every budget (frozen, mRMR, SepSolve, hybrid, markers, random), with the switch's
  chosen panel marked;
- the hybrid arm, hybrid - frozen, and the hybrid switch;
- the near-duplicate count, as in the second test (pairs at r >= 0.8 on the selection subsample, or with the same
  target).

**Rival (Claude Code; recorded):**
- **R18. The switch survives the kill.** My prior is about 55%.
  - For: the crossover held in fold means on both datasets. On Samusik it held on both folds at 4, 6 and 12 markers.
  - Against: on Levine it came from different folds. mRMR's lead at 4 and 6 markers is all fold 0 (-0.127, -0.033;
    fold 1: +0.000, +0.014), and frozen's lead at 8 and 12 is all fold 1 (+0.085, +0.132; fold 0: -0.000, +0.000).
  - Against: its size varied. At 8 markers frozen's lead was 0.043 on Levine and 0.010 on Samusik.

## What this will and will not show

- **Will:** whether the size crossover recurs on a third fresh dataset, and whether the switch beats both of its parts
  on average there.
- **Will not:**
  - whether 6 is the best threshold (it is fixed, not tuned);
  - anything about budgets outside 4 to 12;
  - anything about spatial or single-cell data (the switch is for cytometry panels).

## Order of work

1. This registration, committed.
2. The certificate ratios of the stored panels on Levine and Samusik (old data only; the author's other request).
3. The search, by the rule (metadata only), recorded in a candidates file.
4. The pick and its facts, committed.
5. The author's yes to the download (file, source, size).
6. The scripts and a smoke test, committed.
7. The download, then the panels (committed before any scoring), the scores and the summary.
8. The Outcome, here.

## Compute

One process at a time, at below-normal priority, with 2 BLAS threads. PhenotypeCover, the Hopkins CellCover and SCMER
are not in this test, so a run should take one to two hours.

## Amendments

### A1 (13 December 2026, approved the same day, before any cell file was downloaded): the protocol on the ALS set

**The author's yes (13 December 2026, before any cell file was fetched):** "yes to all four, experiments 3–5 only".
That covers:
- this amendment as written;
- experiments 3 to 5 only (item 1): 24 files, 23 donors, 824.9 MB;
- installing FlowKit from PyPI in an environment of its own;
- downloading those 24 FCS files from Zenodo.

The pick, Zenodo 16749283, holds the experts' gates rather than per-cell labels. Its donor ids also run roughly by
diagnosis. The registered protocol does not say how gates become labels, so this amendment fills that gap. Its fold rule
changes a registered one, for this dataset only. It is written from the workspaces and Zenodo's file names alone
(`workspaces.py`, `workspaces.log`), and no cell file has been fetched.

1. **Files: the author decides.** The recommendation is experiments 3 to 5: 24 files, 23 donors, 824.9 MB.
   - In experiments 1 and 2, the CD4 memory gates hold almost no naive or central-memory cells
     (`CANDIDATES_2026-12-13.md`).
   - The alternative is all five experiments: 39 files, 38 donors, 1,626.0 MB.
2. **Reader.** FlowKit, pinned at install, in an environment of its own.
   - It applies each sample's own gates with the workspace's compensation and transforms.
   - **Check, before any label is used:** for every sample and every gate of the label tree, FlowKit's count must be
     within 1% or 20 events (whichever is larger) of the count FlowJo stored.
   - If FlowKit cannot apply a workspace, or any gate fails the check, the test stops and the author decides.
3. **Label tree.** The 61 gates that all five workspaces share. The "Memory" branch of experiments 3 to 5 repeats the
   helper split under a gate that overlaps Tcm and Tem, so it is not used.
4. **One label per cell.**
   - A cell's label is the end-point gate that holds it.
   - **Doublet gates** are not labels, and their cells are dropped: the CD3+ CD19+ quadrant, and the gates named B:NK,
     M:B and T:M.
   - **The six end-points under TCRgd+** come from two crossing splits, by CD56 and by CD4/CD8. They become one
     population, γδ T cells.
   - **Where splits cross, precedence is MAIT, then γδ T cells, then Tregs.** MAIT and γδ T cells also fall in the
     leaves of the CD3/CD56 split; Tregs also fall in the CD4 memory leaves.
   - **The same-named helper quadrants** are kept apart by their CCR6 parent.
   - **Cells left in no leaf, or in two,** are dropped, like Samusik's unassigned cells.
   - **Result: 30 populations.**
     - B cells: antibody-secreting, other.
     - Monocytes: classical, intermediate, non-classical, and the experts' "Monocyte Negative".
     - NK cells: CD56 high, CD56 intermediate.
     - Unconventional T cells: MAIT, γδ T, NKT CD3 high, NKT CD3 intermediate.
     - CD4 T cells: Tregs, Tn, Tcm, TEMRA, and the eight helper quadrants under Tem (CCR6+ and CCR6−, each split by CCR4
       and CXCR3).
     - CD8 T cells: Tn, Tcm, Tem, TEMRA.
     - Other T cells: CD4+ CD8+, and CD4− CD8−.
5. **Markers.** The 21 antibodies of the paper's panel, named as in `CANDIDATES_2026-12-13.md`; CD45 is one of them.
   - Not markers: viability, autofluorescence, scatter and time.
   - Values: compensated with the workspace's matrix (the values the gates used), then arcsinh(x / 150), as registered.
6. **Folds** (in place of "halves in sorted order of sample id", for this dataset only).
   - **Why.** 15 of the 20 controls have ids from 2008 to 4660, and every patient's id is 6910 or more. Sorted halves
     would put the patients on one side and the controls on the other. The experiments are also separate runs.
   - **Rule.**
     - Take the experiments in order. Within each, sort the files by diagnosis (ALS first), then by donor id.
     - Deal the files alternately to fold 0 and fold 1, starting with fold 0. The deal carries on across experiments.
     - A donor already dealt keeps its fold (6936).
   - **Result, experiments 3 to 5:**
     - Fold 0: 12 files, 11 donors (5 ALS, 6 controls).
     - Fold 1: 12 files, 12 donors (6 ALS, 6 controls).
     - The lists are in `workspaces.log`.
   - **Result, all five:**
     - Fold 0: 20 files, 20 donors (9 ALS, 11 controls).
     - Fold 1: 19 files, 18 donors (9 ALS, 9 controls).
7. **Everything else** as registered.

### A2 (13 December 2026, before the download): scripts and smoke test

Step 6 of the order of work.
- **Scripts.**
  - `fetch_als.py`: the 24 FCS files of experiments 3 to 5, each kept only if its size and MD5 match the record
    (`als_zenodo_files.json`).
  - `label_als.py`: runs in FlowKit's own environment (`flowkit_env.txt`).
    - It applies each sample's gates and runs A1's count check.
    - It gives one label per cell by A1's rule (`als_labels.py`) and keeps the compensated values of the 21 antibodies.
    - If FlowKit cannot apply a workspace, or any gate misses the check, it writes no labels and stops.
  - `c3_lib.py`, `c3_panels.py`, `c3_score.py`, `c3_summary.py`: the registered protocol, reusing the Levine and
    Samusik code unchanged (`cyto_lib`, `c2_lib`).
- **Two clarifications** (neither changes a registered rule):
  1. A SepSolve panel of the wrong size is completed by the markers order or cut (`cyto_lib.fill`), and that is
     recorded, as for the published packages in the second test.
  2. On top of A1's count check, each gate's membership array must sum to FlowKit's own count for that gate.
- **Environment.** FlowKit 1.3.2 needs flowio 1.4.0, which PyPI ships only as source (19.6 KB, pure Python, BSD
  3-Clause, by FlowKit's author). It was built from source; every other package was installed as a wheel.
- **Smoke test** (`c3_smoke.py`; its output is `smoke_test.log`): passed.
  - On experiment 3's real gate tree, the label rule gives A1's 30 populations. Toy events confirm each case:
    precedence, doublets, two leaves, no leaf.
  - The fold deal on the 24 files reproduces A1's lists, and the merged LP equals the package's LP. The switch takes
    mRMR at 4 and 6 markers and frozen at 8 and 12.
  - The whole chain ran on synthetic data shaped like the labelled set (29,689 cells). Its verdicts mean nothing.
- **Compute.** The held-out sets hold about 2.5 million labelled cells per fold, so scoring should take four to six
  hours, not the one to two registered for a smaller set. Scoring is resumable per fold and budget.

### A3 (13 December 2026, before any labels were made or used): the reader fix and 22 populations

The first label run stopped at A1's count check (`label_als_run1.log`). The diagnosis is in `FLOWKIT_CLIPPING.md`.
The author's reply: "Go with option 1." What changes:
1. **The reader.** FlowKit's FlowJo biex sets every value above the top of its lookup table to the top, for cells and
   gate vertices alike.
   - `label_als.py` now continues it past the top as a logarithm, with the table's slope at the top, as tested
     (`diag/biexfix.py`). The bottom of the table stays as FlowKit has it.
   - Checked on the CD45+ gate: 187,560 cells against FlowJo's 187,751 (-0.10%; experiment 5, donor 3417), and
     191,270 against 191,736 (-0.24%; experiment 4, donor 2238).
2. **The check is unchanged:** within max(20 events, 1%) of FlowJo's stored count, in all 24 samples.
   - It covers the 49 gates that the kept populations and the doublet rule rest on. Any miss among them still stops
     the test.
   - The other 12 lead only to dropped populations and are recorded, not checked: Tregs; MAIT and its parent gate
     (CD3+, TCRgd-); the B-cell branch (CD19+ CD14- CD56-, B Cells, antibody-secreting, Other B); and the CCR6+
     helper gate with its four subsets.
3. **Eight populations are dropped:** Tregs, MAIT, both B-cell groups (antibody-secreting and other B), and the four
   CCR6+ helper subsets.
   - These are the populations with a gate on their path that missed the check in some sample, with the reader fixed.
   - A1's rule still runs over all 30 populations. A cell whose label is a dropped population then gets no label, and
     is excluded from selection, training and scoring.
   - It is not merged into a parent gate, because that would change what the remaining classes mean. 22 populations
     remain.
4. **A side effect, to be reported.** Through A1's precedence, FlowKit's MAIT and Tregs gates still decide which cells
   leave the kept classes.
   - With the reader fixed, FlowKit's MAIT gate holds up to 31% more cells than FlowJo's in experiment 4 (donor 7182:
     9,390 against 7,173). So up to about 2,200 cells per sample that FlowJo's gates would not call MAIT are excluded;
     most would otherwise sit in kept T-cell classes.
   - FlowKit's Tregs gate differs from FlowJo's by 1 to 4%, either way.
   - The label run records these numbers, and the Outcome reports them.
5. **Possibly an easier task.** Most of the dropped populations are among the panel's finest splits: Tregs, MAIT,
   antibody-secreting B and the CCR6+ helper subsets (Other B is a broad lineage). So the 22 that remain may be an
   easier task than the 30. That applies equally to every method, but the Outcome must say it.
6. **The Outcome reports** the reader fix and its two CD45+ checks (-0.10%, -0.24%).
7. **Scripts.** The smoke test passed again (`smoke_test.log`).
   - `als_labels.py` gains the list of dropped populations, the exclusion and the check's scope.
   - `label_als.py` applies the reader fix and A3.
   - On experiment 3's real gate tree, the smoke test checks that 22 populations stay and that exactly the 49 gates
     on a kept or doublet leaf's path are checked. Toy events confirm each case of the exclusion.
8. **Everything else** as registered and in A1.

### A4 (13 December 2026, before any panel was saved or scored): a crash fix in `c3_panels.py`

- **The crash.** The first panel run stopped at fold 0, 12 markers, while building the hybrid (a recorded-only arm).
  - The code asks the markers order for n plus the hybrid's knife-edge markers, then keeps the first ones not
    already taken. With 12 markers and at least 10 knife-edge markers, that asks for more than the panel's 21
    antibodies (the earlier datasets had 32 and 39).
  - The same request appears where a SepSolve panel of the wrong size is completed.
- **The fix.** Both requests are capped at the 21 markers the panel has. The markers order is built one marker at a
  time, so its first k markers are the same for any longer request (checked on random data). The fix therefore
  changes no panel the old code could build.
- Nothing had been saved (the script saves per fold), and no panel had been scored.

## Outcome (13 December 2026)

**KILL: SURVIVES. D_F = +0.0083 and D_M = +0.0067, so the switch beat both frozen and mRMR on average over 4, 6, 8
and 12 markers. R18 (mine): HELD. By the registered rule, frozen stays the default, and the author decides whether
the switch becomes an option.**

- **Runs.** One process at a time, at below-normal priority.
  - Labels: 88d8cb1 (A3). The panels were committed before any scoring (037f523), after the A4 fix (f18b83a).
  - Scores and verdicts (78dfa0a): `c3_scores.json`, `c3_score.log`, `c3_summary.json`, `c3_summary.log`.
  - The panels took about 5.5 minutes per fold and the scoring 4.1 hours (peak memory 5.2 GB).
- **Data.** 4,014,915 labelled cells in 22 populations; 21 antibodies, 24 files, 23 donors.
- **Folds.** All 22 populations were kept on both. "Per fold" below lists fold 0, then fold 1.
  - Fold 0 trains on A1's fold 0 (11 donors) and tests on its fold 1 (12 donors): 42,581 classifier training cells,
    1,933,217 test cells.
  - Fold 1 is the reverse: 44,000 training cells, 2,081,698 test cells.

**LR balanced accuracy, mean over the two folds**

| Method | 4 | 6 | 8 | 12 |
|---|---|---|---|---|
| **switch** (mRMR at 6 or fewer, frozen above) | **0.501** | **0.709** | **0.772** | **0.881** |
| frozen | 0.468 | 0.709 | 0.772 | 0.881 |
| mRMR | 0.501 | 0.709 | 0.771 | 0.856 |
| SepSolve | 0.505 | 0.709 | 0.730 | 0.857 |
| hybrid (recorded) | 0.439 | 0.652 | 0.772 | 0.883 |
| hybrid switch (recorded) | 0.439 | 0.652 | 0.772 | 0.881 |
| markers | 0.330 | 0.483 | 0.634 | 0.702 |
| random (mean of 5) | 0.289 | 0.327 | 0.456 | 0.588 |

**The kill (LR, fold mean [per fold])**
- **D_F = +0.0083,** all of it from 4 markers: mRMR minus frozen = +0.033 [+0.026, +0.040].
  - At 6 markers, mRMR and frozen chose the same six antibodies in a different order (CD3, CD4, CD8, CD45RA, CD56,
    CCR7); the gap is 0.0001. SepSolve chose the same six too.
  - At 8 and 12 markers the switch is frozen.
- **D_M = +0.0067,** from 8 markers (frozen minus mRMR = +0.0015 [+0.001, +0.002]) and 12 (+0.025 [+0.028, +0.023]).
- **The crossover recurred, on both folds** at every budget where the panels differ: mRMR ahead at 4 markers, frozen
  at 8 and 12. On Levine it came from different folds.
- **It is small.** Both D's are under 0.01. At 8 markers frozen and mRMR are level (+0.0015, against +0.043 on Levine
  and +0.010 on Samusik).
- **RF agrees** (D_F +0.011, D_M +0.009). **kNN agrees in sign,** with D_M near zero (D_F +0.008, D_M +0.0004).
- Frozen minus mRMR, beside the two earlier datasets (LR, fold means):

  | Markers | 4 | 6 | 8 | 12 | Mean |
  |---|---|---|---|---|---|
  | Levine_32dim | -0.063 | -0.009 | +0.043 | +0.066 | +0.009 |
  | Samusik_all | -0.035 | -0.040 | +0.010 | +0.030 | -0.009 |
  | ALS (this test) | -0.033 | -0.000 | +0.002 | +0.025 | -0.002 |

  On all three, mRMR led at 4 markers and frozen at 8 and 12. Neither parent alone leads on average here (-0.002).

**The certificate the switch reports (recorded)**
- 97.1% at 4 markers (mRMR's panel; 96.7% and 97.4% by fold), and 100.0% at 6, 8 and 12.
- So at 4 markers the switch gives up 2.9% of the provable coverage and gains 0.033 in accuracy.
- Frozen's own certificate was 100.0% at every budget on both folds; the LPs were small (627 to 805 merged patterns).
- mRMR's certificates here (97.1% to 100.0%) are in line with its stored panels on Levine and Samusik (96.1% to
  99.0%, `CERT_STORED.md`).

| Certificate, mean over folds | 4 | 6 | 8 | 12 |
|---|---|---|---|---|
| frozen | 100.0% | 100.0% | 100.0% * | 100.0% * |
| mRMR | 97.1% * | 100.0% * | 97.6% | 97.4% |
| SepSolve | 94.1% | 100.0% | 93.3% | 98.9% |
| hybrid | 97.3% | 99.5% | 100.0% | 99.9% |
| markers | 74.4% | 82.8% | 88.3% | 91.8% |
| random (mean of 5) | 57.8% | 54.4% | 70.0% | 79.9% |

\* = the switch's chosen panel.

**Recorded with the Levine rule: switch minus SepSolve, MIXED** (+0.016 on average)
- By budget, fold mean [per fold]: 4: -0.004 [-0.004, -0.004]; 6: +0.000 (the same six); 8: +0.042 [+0.118, -0.034];
  12: +0.025 [+0.023, +0.026].
- SepSolve was ahead at 4 markers on both folds, and also with RF (-0.014) and kNN (-0.017).
- At 8 markers the folds split.
  - On fold 1 SepSolve's panel took CCR4 in place of frozen's gdTCR (0.803 against 0.769).
  - On fold 0 its panel lacked CD3 and CD8 (0.657).
- **For the standing claim** ("beats the published panel-design tools; level with mRMR"): it rests on Levine and
  Samusik. On this dataset SepSolve is level with the switch at 4 and 6 markers, frozen alone trails it at 4 (0.468
  against 0.505), and the lead at 8 rests on one fold.

**Recorded: the rest**
- **Hybrid** trailed frozen at 4 and 6 markers on fold 0 (-0.059, -0.115) and was level on fold 1. It was level at 8
  and 12 (+0.000, +0.002).
  - The hybrid switch lost to both frozen (-0.022) and mRMR (-0.023) on average.
  - On Samusik the hybrid led at 4 markers; here it trailed. Recorded only.
- **Near-duplicate count: 0** in every panel of every method, random included. No pair of the 21 antibodies reaches
  r >= 0.8 on either fold's selection subsample; the highest is CD3 with CD127 (0.52 and 0.53).
- **SepSolve** returned panels of the right size every time.

**The author's conditions in A3**
1. **The reader fix.** FlowKit 1.3.2 clips FlowJo's biex at the top of its lookup table, for cells and gate vertices
   alike (`FLOWKIT_CLIPPING.md`).
   - `label_als.py` continued it past the top as a logarithm, with the table's slope at the top.
   - On the CD45+ gate this gave 187,560 cells against FlowJo's 187,751 (-0.10%; experiment 5, donor 3417), and
     191,270 against 191,736 (-0.24%; experiment 4, donor 2238).
   - With the fix, all 24 samples passed the 1% check on the 49 gates that the kept populations and the doublet rule
     rest on (`label_als.log`).
2. **The side effect.** Through A1's precedence, FlowKit's MAIT and Tregs gates decide which cells leave the kept
   classes.
   - FlowKit's MAIT gate ranged from -208 cells (-2.7%, donor 3740) to +2,217 (+30.9%, donor 7182) against FlowJo's.
   - Its Tregs gate ranged from -120 (-2.3%, donor 4595) to +192 (+3.4%, donor 6807).
   - So up to about 2,200 cells in a sample that FlowJo's gates would not call MAIT were excluded from the kept
     T-cell classes.
3. **Possibly an easier task.** Most of the eight dropped populations are among the panel's finest splits: Tregs,
   MAIT, antibody-secreting B and the four CCR6+ helper subsets (Other B is a broad lineage).
   - So the 22 that remain may be an easier task than A1's 30. That applies to every method alike.
   - This test says nothing about those finer splits.
   - The drop also removes most of one sample: A3 excluded 30,778 of donor 6941's 42,295 CD45+ cells (mostly B
     cells), leaving 11,134 labelled.
4. **A4.** The first panel run crashed at fold 0, 12 markers, in the hybrid. The fix changed no panel: at 4, 6 and 8
   markers on fold 0, the rerun matches the crashed run in every certificate and SepSolve setting (only the timings
   differ).

**What this shows and does not show**
- **Shows:** on a third fresh dataset, picked by a rule fixed beforehand, the size crossover recurred on both folds.
  The switch beat both of its parts on average with LR and RF; with kNN it is level with mRMR.
- **Does not show:**
  - that 6 is the best threshold: 6 was a tie here, so any threshold from 4 to 7 gives the same result on these
    budgets;
  - that the margins are large: both are under 0.01;
  - anything about the finest splits, which A3 dropped.

## The author's decision (13 December 2026, after the results)

- **The switch becomes an option:** `select(n, small="mrmr", cutoff=6)`, in 0.3.5. Frozen stays the default.
  - Its docs say, as the author asked: "registered test survived, margins under 0.01; the cut-off of 6 isn't pinned down
    by the data (any value from 4 to 7 gave the same result)."
  - The certificate is always reported for whichever panel is returned, at any size (the LP over merged patterns, the
    same bound), and `certify=False` is refused.
  - `check_switch_flag.py` (log beside it): the option reproduces all 24 switch panels of the three cytometry tests,
    with their certificates.
- **The claim, corrected** (the author's words): "Across three cytometry datasets: consistently ahead of the Hopkins
  CellCover, PhenotypeCover and SCMER; ahead of or level with SepSolve (level on the third); level with mRMR. A size
  rule combining mRMR at small budgets with ProofPanel above it edged both on fresh data."
  - In the repository the first clause reads "(on the two that ran them)": those three tools were run on Levine and
    Samusik, not on this dataset.
- **Next:** finalize and run the steel follow-up (`../steelfix/`), with its fresh datasets picked by a rule fixed
  before anything is read.
- **The zip of 13 December** was imported after this test, as its own commit (20f634f).
