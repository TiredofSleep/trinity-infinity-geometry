# Registered before any run: a brightness ceiling for every method, scGeneFit, and a third atlas (2026-12-05)

Written 5 December 2026, after the held-out-donor test ([`PREREG_2026-12-04_held_out_donors.md`](PREREG_2026-12-04_held_out_donors.md))
and its post hoc look. So far:
- No panel has been chosen under a ceiling.
- No scGeneFit panel has been made.
- Nothing from the third atlas has been read, not even its metadata.

One check, W1 below, ran before this was written. It computes no accuracy.

**The author's instruction (5 December 2026):** "register the brightness ceiling test". That test is the 4 December
outcome's "A next test, if wanted": the same protocol with a brightness ceiling on every method, the brightest-genes
ranking as a registered baseline, scGeneFit added, and a third atlas chosen before looking.

## Why this test

The frozen cell-cover recipe beat markers and SpaPROS on held-out donors, on both atlases. Three things limit that:
- **Bright genes.** Its panels lean on bright, widely expressed genes (IGFBP7, B2M, CD74; Cst3, Fth1, Tmsb4x). In mouse
  lung, simply taking the brightest genes came within +0.03 to +0.07 of it.
- **Closest prior art missing.** There was no comparison with scGeneFit (Dumitrascu et al., *Nat Commun* 2021).
- **Atlas choice.** Both atlases were chosen by Claude Code, and both are 10x 3' v2.

Questions:
- **Q1.** Under a ceiling on gene brightness, applied to every method, does frozen still beat SpaPROS?
- **Q2.** Does frozen beat simply taking the brightest genes the ceiling allows?
- **Q3.** Does frozen beat scGeneFit?
- **Q4.** On a third atlas chosen by a fixed rule, does the 4 December result replicate without a ceiling?

## The ceilings (fixed now)

**Statistic.** For each gene, take its 0.99 quantile over the fold's selection subsample (at most 500 training cells per
type, seed 20261204, the cells every method sees). Expression is log1p of counts normalized to 10,000 per cell, as
`atlas_lib.load_atlas` already computes.

**Ceiling P (SpaPROS's own).** Eligible if the 0.99 quantile is ≤ 6.
- Source: spapros 0.1.6, `selection/selection.py`, `run_selection`. It sets thresholds lower = 2 and upper = 6 for log1p
  of counts normalized to 10,000. A code comment says they come from "experimental partners". It applies them to
  `quantile_0.99` through a plateau penalty.
- Our normalization is exactly the one those thresholds are stated for, so 6 applies with no transfer. We use it as a
  hard limit.
- In words: in the brightest 1% of cells, the gene makes up at most expm1(6) ≈ 402 counts per 10,000 (about 4%).

**Ceiling S (a stress test; mine).** Eligible if the 0.99 quantile is ≤ 4.
- That is the middle of SpaPROS's 2–6 window, at most 54 counts per 10,000 (0.5%) in the brightest 1% of cells.
- It was chosen **after** W1 showed that ceiling P barely bites in kidney. It has no outside source.

**How a ceiling is applied.**
- It is a hard filter on the fold's 2,000 training HVGs, applied before every selection method, so all methods choose from
  the same pool.
- The pool is not refilled. The lower threshold (2) is not used, because the question is brightness.
- SpaPROS's soft penalty is not used either. SpaPROS runs at its defaults on the filtered pool.
- Classifiers, folds and scoring are unchanged.

## Check before registering (done; not a prediction)

**W1** ([`w1_ceiling_bite.py`](w1_ceiling_bite.py), [log](w1_ceiling_bite.log)) applied the ceilings to the 4 December
folds and to the panels already chosen there. No accuracy was computed.

| | HVGs above 6 (P), per fold | frozen 8-gene genes above 6 | above 5 | HVGs above 4 (S) |
|---|---|---|---|---|
| kidney | 0–3 (MALAT1 in 4 folds; FTL, B2M, MT-CO1 once) | 0–2 of 8 | HVGs 12–14; frozen 3–5 of 8 | 61–72 |
| mouse lung | 8–11 (Cd74, S100a8, S100a9, Mgp, Malat1, Ccl5, Sftpc, Retnlg, Actb, Gsn, Tmsb4x, Fth1) | 1–3 of 8 | HVGs 18–22; frozen 4–5 of 8 | 65–68 |

At 8 genes, SpaPROS panels had 0–4 genes above 6, and the brightest-genes ranking had 0–4.

**Reading.**
- By SpaPROS's own limit, most of the bright genes the post hoc flagged are allowed.
- My post hoc line, "imaging-based spatial methods usually avoid genes this bright", was stronger than that limit
  supports. A note now points here from the 4 December outcome.
- So ceiling P tests the published limit, and ceiling S tests whether the recipe needs bright genes at all.

## The third atlas: rule (fixed now, before the listing is read)

Taken from the CELLxGENE Discover curation API listing, metadata only, by [`atlas3_select.py`](atlas3_select.py). The
script is committed with this file, and runs after the commit. A dataset passes if it has:
- one organism; disease "normal" only; suspension type "cell" only (dissociated cells, like the first two atlases);
- one assay for every cell, 10x 3' v3. Only if no dataset passes everything else, 10x 3' v2. Holding out a donor must not
  hold out a technology, and v3 extends past the first two atlases;
- at least 10 donors, 20–35 cell types ("unknown" not counted), and 20,000–100,000 cells, all primary data;
- an H5AD file of at most 1.5 GB;
- no tissue label containing "kidney", "renal" or "lung", and no dataset from the first two atlases' collections.

Ranking: most donors, then most cell types, then fewest cells. The first is chosen.

After download, a structural check runs: integer counts, `donor_id` and `cell_type` present, and at least 20 types with
≥ 15 training cells in every fold. It reads no accuracy. If the chosen dataset fails it, the next in the ranking is
taken, and the reason is recorded.

**Amendment (5 December, after the rule selected nothing).**
- Run on the listing, the rule passed 0 of 2,302 datasets, for 10x 3' v3 and for 10x 3' v2 alike.
- A count of failures per criterion showed the fields were read correctly. The window of 20–35 cell types binds hardest.
  Only counts were seen, no dataset names.
- So the thresholds are relaxed in this order, written before the second run. The script stops at the first step where
  a dataset passes, trying 10x 3' v3 before v2 within each step. Nothing else changes.
  1. cell types 15–35 (the handoff's own floor, "≥ 15-type atlas");
  2. and at least 8 donors;
  3. and at least 10,000 cells.
- The structural check's floor follows the step used: at least 15 types with ≥ 15 training cells in every fold, from
  step 1 on.
- The upper limits stay, to keep memory inside what this PC can spare beside games: 35 types, 100,000 cells and 1.5 GB.

**Atlas C, as chosen (5 December, [`atlas3_select.log`](atlas3_select.log)).**
- The registered rule and amendment 1 passed nothing, for v3 and for v2.
- At amendment 2, one dataset passed, a 10x 3' v2 one. No 10x 3' v3 dataset passed at any step.

| | Atlas | Source | Cells | Donors | Cell types | Assay | File |
|---|---|---|---|---|---|---|---|
| C | Human fetal gut, "Fetal Human Gut (6-11 PCW)" (colon, duodeno-jejunal junction, ileum) | Elmentaite et al., *Dev Cell* 2020, doi 10.1016/j.devcel.2020.11.010 | 62,849 | 9 | 21 | 10x 3' v2 | CELLxGENE f3e9fca9-….h5ad, 898 MB |

What this choice brings:
- **Still v2.** The hope of reaching 10x 3' v3 failed. All three atlases are 10x 3' v2.
- **Each donor is one point in development.** The stages run from Carnegie stage 17 to the 11th week. A held-out donor
  is therefore also a held-out stage, a harder shift than on 4 December.
- **Its 21 types include coarse developmental labels.** Examples are "progenitor cell", "stem cell", "mesodermal cell"
  and "epithelial cell".
- **Nine donors.** `GroupKFold(5)` gives folds of 1–2 test donors.
- **Fewer types than before.** With 21 types, one marker per type reaches 8 of 21 types at 8 genes and 16 of 21 at 16.
  Markers are less handicapped than at 28–29 types.

## Arms

| Arm | Ceiling | Atlases | Purpose |
|---|---|---|---|
| U | none | the third atlas ("atlas C") | blind replication of 4 December (A1, A2) |
| P | SpaPROS's (q99 ≤ 6) | kidney, mouse lung, atlas C | Q1–Q3 under the published limit |
| S | stress (q99 ≤ 4) | kidney, mouse lung, atlas C | Q1–Q3 without bright genes |

Kidney and mouse lung without a ceiling: the 4 December panels and scores stand. scGeneFit and the brightest-genes
ranking are added there, recorded only.

## Protocol (as 4 December, except where stated)

- **Same as 4 December:**
  - counts, gene filter and normalization;
  - `GroupKFold(5)` on donors;
  - types kept with ≥ 15 training cells;
  - 2,000 training HVGs;
  - the shared ≤ 500-per-type selection subsample (seed 20261204);
  - panel sizes 8 and 16 decide, 32 is recorded;
  - balanced accuracy on held-out donors, LR deciding, RF and kNN recorded;
  - mean ± s.e. over 5 folds.
- **New: the ceiling filter** (arms P and S), applied to the HVG pool.
- **Methods**, all at equal size, all choosing from the arm's pool:
  - **frozen:** `orthojump.CellCover(delta=0.7).select(n)`, frozen defaults: greedy, then an exact ILP for n ≤ 8 with a
    60 s limit, and the LP certificate.
  - **hybrid, markers, random (5 panels):** as on 4 December.
  - **spapros:** SpaPROS 0.1.6, default `ProbesetSelector(n=n, celltype_key, n_jobs=2)`, given the subsample restricted
    to the pool.
  - **top_mean (registered baseline):** the n pool genes with the highest mean log-normalized expression on the
    subsample. Under a ceiling, these are the brightest genes the ceiling allows.
  - **scgenefit:** scGeneFit 1.0.2 (the authors' package, PyPI). The call is
    `get_markers(X, y, n, method='centers', redundancy=0.25)`, the README's first flat example; other arguments stay at
    their defaults (epsilon 1). `np.random.seed(20261204)` runs before each call, since the package draws from numpy's
    global generator. X is the subsample on the pool, log1p of counts normalized to 10,000.
  - **scgenefit_pw (recorded):** `method='pairwise', sampling_rate=0.1, n_neighbors=3, epsilon=1,
    max_constraints=1000`, the README's pairwise example.
  - ck-tree is dropped (D3 killed it on 4 December).
- **scGeneFit install:** `pip install --no-deps scGeneFit==1.0.2`. Its declared dependency `sklearn` is the retired
  PyPI alias, and scikit-learn is already installed. Its code is not changed.
  - It calls `scipy.optimize.linprog` with the default method, which is HiGHS in scipy 1.18.1, not the 2020 default.
  - Ties in the LP solution can therefore pick different genes than in 2020. This is noted, not corrected.

## Check before the run (not a prediction)

- **W2, scGeneFit works here.** The README's CITE-seq example (`method='centers'`, `redundancy=0.25`, seed 0, 25 markers)
  must run and report the README's LP size: 500 variables and 45 constraints.
- Its training-set nearest-centroid accuracy is recorded next to the README's 0.786.
- If W2 errors, nothing runs until the cause is found and reported.

## Predictions

Verdict rule for arms P and S (three atlases), LR, frozen minus the other method:
- **HELD:** ≥ 0 at both 8 and 16 genes on all three atlases.
- **KILLED:** the other method beats frozen by ≥ 0.02 at both sizes on at least two atlases.
- **MIXED:** anything else, reported atlas by atlas.

**Replication on atlas C, arm U** (one atlas; HELD if ≥ 0 at both sizes; KILLED if the other beats frozen by ≥ 0.02 at
both sizes; else MIXED):
- **A1 (= D1).** frozen ≥ markers at 8 and 16 genes.
- **A2 (= D2).** frozen ≥ SpaPROS at 8 and 16 genes.

**Under ceiling P:**
- **P1.** frozen ≥ SpaPROS.
- **P2.** frozen ≥ top_mean, the brightest allowed genes.
- **P3.** frozen ≥ scGeneFit.

**Under ceiling S:**
- **S1.** frozen ≥ SpaPROS.
- **S2.** frozen ≥ top_mean.
- **S3.** frozen ≥ scGeneFit.

**Certificate and product kill:**
- **C2 (certificate).** The frozen panel is proven ≥ 95% of optimal at 8 and 16 genes on every fold of every arm.
  - **Miss:** below 95% anywhere.
- **Product kill (the handoff's rule, under ceiling P).** SpaPROS beats both orthojump variants (frozen and hybrid) by
  ≥ 0.02 at 8, 16 and 32 genes on at least two atlases, AND C2 misses.

Rivals (Claude Code):
- **R3 (brightness carries the margin).** Under ceiling S, frozen − SpaPROS at 8 genes, LR, is below +0.05 on at least
  two of the three atlases. Without a ceiling it was +0.151 (kidney) and +0.148 (mouse lung).
  - **Miss:** ≥ +0.05 on two or more atlases.
- **R4 (the cover adds more than brightness).** Under ceiling S, frozen − top_mean at 8 genes, LR, is larger than without
  a ceiling on both kidney and mouse lung (post hoc: +0.152 and +0.067).
  - **Miss:** smaller on either.
- **R5 (classifiers agree).** Under ceiling P, at 8 genes, frozen − SpaPROS has the same sign under LR, RF and kNN on each
  atlas.
  - **Miss:** any classifier flips the sign.

**Recorded, with no prediction.**
- hybrid, markers, random and scgenefit_pw in every arm.
- HVGs removed by each ceiling, per fold.
- Each method's panel brightness: median 0.99 quantile, and raw counts per cell.
- Weakest-pair separators.
- Per-fold spread.
- ILP status and certificate ratio.
- Run time, peak memory and failures.

## Compute

- As 4 December: background, below-normal priority, at most 2 worker processes with 2 BLAS threads each.
- A SpaPROS run that fails or passes 3 hours, or a scGeneFit run that fails or passes 1 hour, is recorded as missing. Its
  comparisons use the folds where it ran.
- **Size.** 35 fold-arms. Each needs about 45 minutes of panel selection (mostly the frozen LP certificate) and about 45
  minutes of SpaPROS, run side by side. That makes about 30 hours with scGeneFit and scoring.
- **Stages.** Atlas C first (the blind part), then kidney and mouse lung. Each stage stays inside the Claude app's
  12-hour keep-awake hold, and the hold is requested before each launch. The 60 s ILP limit is wall-clock time, so a
  sleeping PC could change a panel.
- **Scripts** are committed before any run, as on 4 December.

## Needs the author's yes before anything runs

Downloads:
- `f3e9fca9-ae11-42fa-a081-8ab3ad796367.h5ad` from datasets.cellxgene.cziscience.com (898 MB), into the data folder
  outside OneDrive;
- `scGeneFit-1.0.2-py3-none-any.whl` from PyPI (13.2 MB), into the orthojump environment.

**Given 5 December 2026:** "yes, download both".

## Before the run (5 December, after the downloads; no panel made, no accuracy read on any atlas)

**Downloads.**
- The atlas file is 898,093,319 bytes, the size the server reported. SHA-256:
  `2cc8b4ecbfd75a4e00ca78373d50d55ce9c038032fa45af576d5ad72d510dd6c`.
- The scGeneFit wheel's SHA-256, `f5a2d64183caa59a105b3eeb228d524881c57d687afa8871ff207fc54461f723`, equals PyPI's.
  Its code was read before it was installed (`pip install --no-deps --no-index` from the checked file).

**W2 passes** ([`w2_scgenefit.py`](w2_scgenefit.py), [log](w2_scgenefit.log)).
- The README's CITE-seq example gives an LP of 500 variables and 45 constraints, as the README prints.
- Accuracy with the 25 markers is 0.7864 and with all 500 genes 0.8661, both equal to the README to four decimals. So
  HiGHS picked the same panel as the 2020 solver on this example.
- Pairwise, recorded: an LP of 500 variables and 1000 constraints, as printed; accuracy 0.7669 against the README's
  0.7710, from a different random draw.

**The structural check passes** ([`atlas_c_structure.py`](atlas_c_structure.py), [log](atlas_c_structure.log)).
- The counts in `raw.X` are integers (all 189,758,637 stored values).
- `donor_id` and `cell_type` are present, and there is no "unknown" label.
- All 21 types have ≥ 15 training cells in every fold; no type is dropped anywhere.

**Two corrections to "What this choice brings" above.**
- The stages run from Carnegie stage 17 to the **10th** week after fertilization, not the 11th. The 11th came from the
  dataset's title, "6-11 PCW".
- **Four of the nine donors are at Carnegie stage 23.** A held-out donor is a held-out stage only for the other five
  (stages 17, 18, 19, 22 and the 10th week). Fold 0 tests one stage-23 donor, so it holds out no stage. Folds 1–3 each
  test one stage-23 donor and one held-out stage. Fold 4 tests stages 17 and 18.

**Read in scGeneFit's code before any run** (nothing changed).
- With `method='centers'`, the constraints ask that the class centres of *consecutive* labels be separated:
  consecutive in the iteration order of `set(labels)`, closing a cycle.
- The `redundancy` draws add more copies of those same consecutive pairs. The code takes the pair (j, j+1), not (i, j).
  So no other pair of classes is ever constrained, although the README says that with redundancy 1 "all constraints
  between pairs of centers are considered". With 21 types that is 21 of the 210 pairs.
- So P3 and S3 test the package's default method as shipped. That is what was registered, and it runs unchanged.
- The pairwise method constrains cells against their nearest cells in every other class, and is the stronger form. The
  summary applies the same verdict arithmetic to frozen − scgenefit_pw, marked as recorded, not a prediction.
- Labels are passed as integer codes, in sorted order of the type names. For strings, the order of `set(labels)`
  changes with Python's hash seed from run to run, and for small integers it does not. The constrained pairs are
  therefore alphabetical neighbours, plus the last and first.

**Implementation** (committed with this note, before any run).
- `atlas_lib.py`:
  - atlas C sits in its own dict, since the 4 December scripts loop over the old one;
  - the ceilings, the arms, `ceiling_pool` and `panel_brightness` are added;
  - `load_atlas` also stores each cell's total count (after the gene filter, before normalization), so raw counts per
    cell can be recovered for the brightness record. Nothing else changes.
- [`ceil_panels.py`](ceil_panels.py): frozen, hybrid, markers, random and top_mean, chosen from each arm's pool.
- [`ceil_outside.py`](ceil_outside.py): SpaPROS through the unchanged 4 December job (3-hour limit), and scGeneFit
  through [`scgenefit_job.py`](scgenefit_job.py) (1-hour limit).
- [`ceil_score.py`](ceil_score.py) and [`ceil_summary.py`](ceil_summary.py): scores, verdicts and the recorded tables.
- A smoke test ran the whole pipeline on a synthetic atlas in a scratch folder (6 types, 6 donors, 2 folds, sizes 8
  and 16). None of the three atlases was touched.
  - It found one fault: a summary line assumed a 32-gene panel. That is fixed.
  - On the same synthetic data, the 4 December scripts and the new uncapped arm gave identical panels: frozen, markers,
    hybrid, random and SpaPROS, 20 of 20.

## During the run (5 December; no accuracy read on any atlas)

**Stage 1 stopped at 21:32 because of CPU faults** ([evidence](hardware_faults_2026-12-05.log)).
- In the first hour (from 20:23), the panel job crashed and three of the first six SpaPROS runs died:
  - `ceil_panels.py` stopped on an access violation at 21:26, just after fold U|0;
  - two SpaPROS worker processes were killed (fetal_gut|U|0|16 and |P|0|16);
  - one SpaPROS run stopped on a cell-type label made of garbage bytes (|P|0|8).
- Windows logged a corrected hardware error from the same P-core at 20:47:54 and again at 21:26:23: an instruction-TLB
  machine check. The second came in the minute the panel job died. None had been logged in the previous 60 days.
- On 2 December this PC had a blue screen whose two addresses differ in one bit. On 3 December it rebooted without
  warning.
- None of the failures repeats: the same inputs finished cleanly at the other panel sizes. Memory was not short.
- Reading: the i9-14900KF faults at full boost, although its BIOS and microcode are current. No method under test
  caused the failures.

**Decided before anything else ran.**
- The first hour's output is kept as evidence (`ceil_*_faulty_2026-12-05.*`) and none of it is used. Every key is
  computed again from scratch, and the two copies are compared where both exist.
- **Amended rule.** A run that fails is run again, up to 3 attempts in all. It is missing only if all 3 fail.
  - The registered rule ("a run that fails … is recorded as missing") was meant for a method that fails, and a CPU fault
    is not one.
  - A run that passes its time limit is still missing, without a retry.
  - This is fixed before any accuracy is read.
- **Integrity checks.**
  - Each result now records the window in which its fold's data and its panel were made.
  - [`integrity_check.py`](integrity_check.py) lists every corrected hardware error Windows logs, and every result
    made in a window containing one. Those results are computed again and must match.
  - Results files are written atomically, so a crash mid-write cannot lose earlier results. A launcher restarts a
    crashed script, and each script resumes by key.
- **Recompute check, chosen now.** At the end, fold 0 of arm P on each of the three atlases is computed a second time
  into a check file (`--out=`): every panel, and the SpaPROS and scGeneFit runs. It must match the main run key for key.
- The smoke test on the synthetic atlas passed:
  - a failed run was retried and matched the reference;
  - a timed-out run was not retried;
  - recomputed panels were identical (10 of 10), and so were the outside runs (35 of 35).

**The processor: the author's choice (6 December): "1, cap at 5.0 and resume".**
- Windows' maximum processor frequency for the P-cores (`PROCFREQMAX1`) is set to 5000 MHz on the Balanced plan. A busy
  P-core then measured 4.8 GHz: Windows rounds the limit down.
- The cap lowers the clock (and with it the voltage) at which the errors appeared. It changes no method.
- The ILP limit is 60 s of wall-clock time, so the ILP now gets about 15% fewer cycles. On 4 December it never beat
  greedy.
- The scripts now also stop cleanly before a new key in two cases:
  - at a time budget of 10 hours per launch, inside the app's 12-hour keep-awake hold;
  - with exit 3, when Windows logs a corrected hardware error during the run.

  A launcher restarts a crashed script, up to 5 times. The smoke test passed: the time budget, options in any order,
  and the hardware-error stop.
- **Found while deciding.** Windows recorded 7 unclean restarts since its log began on 29 July. Five of them happened
  in sleep (Modern Standby), including 6 December at 05:29, when nothing of this run was running. So the instability is
  older than the 30 November power-plan change, and its cause is not proven
  ([evidence](hardware_faults_2026-12-05.log), addendum).

**scGeneFit's label order: a recorded check added (6 December, evening; no accuracy read on any atlas).**
- The claude.ai session that wrote the handoff read scGeneFit's code on its own and confirmed the finding above: only
  consecutive pairs are constrained, and redundancy adds copies of them, never new pairs. It also found that with string
  labels the order follows Python's hash seed: with numpy's seed fixed, hash seeds 1–4 gave four different 8-gene panels
  on scikit-learn's digits. It recommended reporting scGeneFit as the mean over at least 5 hash seeds, as a deviation
  from this registration.
- **This run does not depend on the hash seed.** It passes integer codes, as registered above. Checked today:
  - every job here runs under `python -I`, which ignores `PYTHONHASHSEED`: with it set to 0, string hashes still change
    from run to run;
  - a set of integer codes iterates in increasing order on every run.

  So the registered panels are reproducible as they stand.
- The order is still an arbitrary choice: another order constrains another cycle of k pairs.
- **Added, recorded, not a prediction:** scGeneFit 'centers' under five more label orders.
  - Order s = 1–5 puts the sorted type names in the order `np.random.default_rng(s).permutation(k)` and codes them in
    that order. Everything else is the registered call, on the same subsample and pool.
  - Scripts: [`scgenefit_orders_job.py`](scgenefit_orders_job.py) and [`ceil_orders.py`](ceil_orders.py), which writes
    `ceil_orders.json`. They run after the registered runs, so that at most two processes run at once. They follow the
    same rules: the 1-hour limit, the retry rule, the time budget and the hardware-error stop.
  - Each job also recomputes the registered order (order 0), which must reproduce the registered panel.
    [`integrity_check.py`](integrity_check.py) compares the two key by key.
  - [`ceil_score.py`](ceil_score.py) scores the five orders like random: `scgenefit_orders` is the mean of the five,
    and each order is also scored alone (`scgenefit_o1` … `scgenefit_o5`).
  - [`ceil_summary.py`](ceil_summary.py) applies the P3/S3 arithmetic to the mean and to each order alone. It also
    prints frozen − scGeneFit for the registered order, for the mean, and the range over the five orders.
- **P3 and S3 stay as registered,** on the registered order. The recommended deviation (the mean as the verdict) is not
  taken: the registered order is deterministic here, and the mean is reported next to it. If the two disagree, the
  report says so first.
- **The author's choice (6 December, before any score was read):** "Option A (their recommendation): the official
  scGeneFit score uses the order written down in advance, with the five-order average shown beside it." So P3 and S3
  are scored on the registered order, and the five-order mean is recorded beside them, as above.
- **Smoke test on the synthetic atlas** (no real atlas touched):
  - order 0 reproduced the registered panel at 11 of 11 keys (the twelfth registered run was the planted timeout);
  - the five orders gave five different panels at every key, sharing 0–5 of 8 genes with order 0;
  - on that synthetic data, the order alone moved scGeneFit's balanced accuracy at 8 genes from 0.49 to 0.97 within one
    fold (LR). So the order can matter a lot; on the real atlases it is measured, not assumed.
- **Cost.** Each LP has about 2,000 variables and at most a few hundred constraints, and solves in under a second. The
  whole check takes well under an hour.

**Two more processes (7 December, morning; no accuracy read on any atlas).**
- The author asked whether the run could go faster. It was using about 2 of the PC's 32 threads, because each process
  spends its time in single-threaded steps (the panel process used 0.99 of a core, SpaPROS 0.96). More BLAS threads
  would not help, and SpaPROS's settings and the ILP limit stay as registered.
- Three options were offered: two more processes (recommended), one more, or none. The author left the choice to the
  drafter: "whatever you need to do".
- **What changes.** Under Compute, "at most 2 worker processes" becomes at most 4. From 7 December:
  - a third process makes kidney's panels: `ceil_panels.py --out=ceil_panels_kidney.json kidney`;
  - a fourth runs mouse lung's SpaPROS and scGeneFit: `ceil_outside.py --out=ceil_outside_lung.json mouse_lung`. It
    starts once the main outside process has finished loading kidney, so the two loads don't overlap in memory;
  - the main processes do the rest: panels for fetal gut, then mouse lung; SpaPROS and scGeneFit for fetal gut, then
    kidney.

  All four run at below-normal priority with 2 BLAS threads each, under the same time budget and hardware-error stop.
- **What does not change.** Every key is made by the same code, from the same data, with the same seeds, whichever
  process makes it: the subsample's seed, `default_rng(0)` for the random panels, SpaPROS's default seed 0, and numpy's
  seed before scGeneFit. The atlases split cleanly, so no key is made twice. Each process writes its own file, and the
  temporary files were already named by atlas.
- **The one clock-dependent step** is the 60 s ILP at 8 genes, and each process has a core to itself. In all 27 frozen
  panels so far (and all 30 of 4 December) greedy was kept: the ILP never beat it. The recompute check at the end covers
  fold 0, arm P of each atlas.
- **Stages.** Atlas C no longer runs entirely first: kidney and mouse lung start while it finishes. No accuracy is read
  until every panel is made, so the blind part is unchanged. The label-order check still runs after the registered runs.
- **Merging.** Once every process has ended, [`ceil_merge.py`](ceil_merge.py) adds the two files' keys to
  `ceil_panels.json` and `ceil_outside.json`. If a key is in two files with different records, it stops and writes
  nothing. It runs before `integrity_check.py` and `ceil_score.py`, and the two files and their logs are kept. Its smoke
  test on copies passed: a merge, a repeated merge, a conflicting key (nothing written) and a missing file.
- **Memory.** Before the start, 8.5 GB of 31.7 GB was available, and Windows manages the page file. The main processes'
  atlases sit idle between folds, so Windows can page them out. A new process peaks near 6 GB while loading (4 December
  logs).
- **Expected:** every panel made by about 8 pm on 7 December, instead of about 5 am on 8 December.

**The recompute check, run as slots free up (7 December, about 4:30 pm; no accuracy read).**
- The estimate above was too early. Fetal gut's last panel finishes about 4:30 pm, not noon, and mouse lung's ten
  panels run on one process. Every panel is now expected by about 3 am on 8 December.
- So the recompute check runs in the slots the registered processes free this evening, not all at the end. Each
  atlas's check of one kind starts once that atlas's registered runs of that kind have ended. Mouse lung's panel
  check is the exception: it waits only until `mouse_lung|P|0` is made. At most 4 processes still run at once.
  Unchanged: what the check computes (fold 0 of arm P on each atlas: every panel, and the SpaPROS and scGeneFit runs)
  and how `integrity_check.py` compares it, after the merge.
- [`ceil_recompute.py`](ceil_recompute.py) makes the check runs compute exactly those keys:
  - outside: it copies the atlas's other keys into `ceil_outside_check.json`, so `ceil_outside.py --out=` makes only
    the nine runs of fold 0, arm P;
  - panels: each check runs with `--hours=0.5`, which stops it before its second key. Every panel key of this run has
    taken 38 to 152 minutes (fold 0, arm P: 110 for fetal gut, 64 for kidney). Fetal gut's arm U comes first, so
    `fetal_gut|U|0` is copied in beforehand. If a check stops before its key, it is run again with a longer budget;
  - afterwards it removes the copies, so the check files hold only keys made twice. It first checks that each key it
    keeps was made again (a new `t_fold`), and stops if one was not.

  Its smoke test on synthetic files passed: an unfinished atlas refused, a conflicting record refused, a copied key
  posing as a recomputed one refused, and a key computed beyond fold 0, arm P removed and named.
- The label-order check still runs after every registered run.

**Mouse lung's panels split across processes (7 December, about 9 pm; no accuracy read).**
- Mouse lung's ten panels run on one process. Its second key, `mouse_lung|S|0`, has run almost 4 hours (every other
  panel key of this run took 38 to 152 minutes), so the last panel would come about 8 to 9 am on 8 December, or later.
  Offered a split across 2 or 3 processes overnight, the author chose it: "Split it overnight".
- `ceil_panels.py` computes, in order, every key missing from its output file. [`ceil_split.py`](ceil_split.py) gives
  each extra process its own file, holding a placeholder for every mouse lung key except the ones left to it, so the
  unchanged script (`--out=`) computes exactly those:
  - `ceil_panels_lung2.json`: `mouse_lung|S|2` and `mouse_lung|S|4`. It starts once the outside recompute check has
    ended;
  - `ceil_panels_lung3.json`: `mouse_lung|P|3`, `mouse_lung|S|3` and `mouse_lung|P|4`. It starts once the panel
    recompute checks have ended (fetal gut's needs about 8 GB);
  - the main process goes on in order (`P|1`, `S|1`, `P|2`, ...) until its time budget.

  Each extra process also waits for at least 7 GB of free memory and for no new hardware error, and runs under the same
  time budget, priority and hardware-error stop. At most 4 processes run at once.
- **What does not change.** Every key is made by the same code, from the same data, with the same seeds, whichever
  process makes it. The subsample makes a fresh generator from its seed at every call, the random panels use
  `default_rng(0)` per key, and a fold's data are made the same way whichever of its arms is computed. The one
  clock-dependent step is still the 60 s ILP at 8 genes: greedy was kept in all 26 frozen panels of this run so far,
  and in the recompute of `mouse_lung|P|0`.
- **Folding.** Once every process writing panels has ended, `ceil_split.py fold` copies the extra files' computed
  records, never a placeholder, into `ceil_panels.json`. It runs before `ceil_merge.py`. If the main process also made
  a key left to an extra file (it may reach one before its budget ends), the main file's record is kept, and the two are
  compared as the recompute check is (panels and certificate); the comparison goes in the Outcome. It stops, writing
  nothing, if a record is neither a placeholder nor complete, if two extra files made the same key, if the main file
  holds a placeholder, or if a process writing panels is still running. The extra files and their logs are kept.
- **Smoke test** on the synthetic atlas, with the real `ceil_panels.py` and the ILP switched off in the copy, so that
  every panel is deterministic. One process made all 10 keys. Split across a main file (folds 0 and 1) and two extra
  files, the folded records equalled the one-process records at all 10 keys, in every field but the timings. That
  includes an S key made without its fold's P key in the same process, and a key made twice, compared and found
  identical. Every refusal held: a key already made, a key already left to another file, an existing file, an unknown
  key, an incomplete record, a placeholder in the main file, a key made in two extra files, a changed record with the
  same `t_fold`, and a panel process still running (in this folder; nothing written).
- **Expected:** mouse lung's last panel between about 2 and 6 am on 8 December, depending on how long its S keys take.
- **Changed before lung3 started (7 December, 22:27; no accuracy read).** The author closed a game that held about
  6 GB, leaving 13 GB free. `ceil_panels_lung3.json`, which no process had opened, was seeded again with
  `mouse_lung|P|3` and `mouse_lung|S|3` only, and started at once (four processes: the main one, lung2, fetal gut's
  recompute check and lung3). `mouse_lung|P|4` went to a new `ceil_panels_lung4.json`, which starts once fewer than 4
  panel processes run (when lung2 or the fetal gut check ends), with the same memory and hardware-error waits. Still at
  most 4 processes; nothing else changes. If, once every key is made, the main process is making a key already made
  elsewhere, it is stopped there (nothing it has saved is lost), so that the fold need not wait for a duplicate.
  Now expected: the last panel about 1 to 3 am, if keys take 1 to 1.5 hours as most have.

**CellCover's exact step, reported for every panel (7 December, about 10 pm; a reporting addition; no accuracy read).**
- The claude.ai session found a reproducibility seam: CellCover's ILP stops on a 60 s wall-clock limit, so under CPU load
  it can return a different incumbent (identical data and seeds gave two different results on Baron human there). It
  asked that the summary say, for every frozen panel, whether the ILP or greedy was kept, with the ILP's status and gap,
  and that any panel which kept the ILP be flagged as load-dependent and its recompute checked. The run is unchanged.
- **A correction, recorded with it.** `CellCover.select` keeps the ILP's panel when its value is at least greedy's, so a
  tie goes to the ILP. A panel kept by greedy is timing-independent only while the 60 s ILP cannot reach greedy's value.
- The run records which panel was kept and the LP certificate, not the ILP's status. So [`ceil_ilp.py`](ceil_ilp.py)
  solves it again. For every key it rebuilds the same CellCover input as `ceil_panels.py` and runs greedy again (when
  greedy was kept, it must reproduce the recorded panel and value). It then runs the 60 s ILP through CellCover's own
  `_lp`, capturing scipy's `milp` result: status and message, the incumbent's value against greedy's, the dual bound,
  the MIP gap, the node count, the solve time, and whether the ILP would have been kept. A second solve shows what a
  60 s solve does under its own conditions; the registered solve's status cannot be recovered.
- It runs once an atlas's panels are all made (mouse lung's after `ceil_split.py fold`), in a free slot (at most 4
  processes) or after the main results, and its table goes in the summary.
- So far greedy was kept in all 26 frozen panels and in the recompute of `mouse_lung|P|0`, with certified ratios of
  98.1 to 99.3% at 8 genes. The ILP has about 2,000 binary and 325,000 to 443,000 continuous variables (two per item:
  subsample cell × other type), and as many constraints.
- A key whose second ILP would be kept (its incumbent reaches greedy's value) is flagged as load-dependent; for fold 0
  of arm P its recompute is compared as well.
- The summary separates the keys where the second ILP returned no incumbent from those where it returned a worse one
  (asked for by the session, which accepted the correction above). If it returns none at this size, the exact step is
  inert on these atlases, and the LP certificate is what carries the proof claim.
- **Smoke test** on the synthetic atlas, on split_smoke's one-process records, with a 10 s limit. Greedy reproduced the
  recorded panel and value at all 10 keys. Status, incumbent, dual bound and gap were captured at every key. The ILP
  stopped on its time limit at every key and would have been kept at 2 of the 10 (incumbent above greedy's value),
  which shows the seam on a small problem. An atlas with a panel key missing was refused, and a second run skipped
  every key.

**The label-order check moves into a free slot (7 December, 23:35; no accuracy read).**
- `ceil_orders.py` was to run after the registered runs "so that at most two processes of this test run at once". That
  limit became 4 on 7 December. The check re-makes scGeneFit panels only (about 5 s each). It reads no panel of
  `ceil_panels.py`, and every registered SpaPROS and scGeneFit run has ended. So it starts in the next free slot, not
  after mouse lung's last panel, and should be done before it.
- Then the ILP report for fetal gut and kidney (all their panels made) takes the next free slot. Both are started by
  one queue, so that two waiting jobs can't take the same slot. Each waits, like the others, for at least 7 GB free and
  no new hardware error. Still at most 4 processes.
- Unchanged: what each script computes, its files, and the order of the end: fold, merge, strip, integrity check,
  scoring, summary.
- The panel recompute checks have all ended: `mouse_lung|P|0`, `kidney|P|0` and `fetal_gut|P|0` each match the run
  in every panel and in the certificate (method, value, bound), greedy kept at 8, 16 and 32 genes. The outside
  recompute (27 runs) matched earlier. The Outcome reports them in full.

## What this will not show

- **Still dissociated cells, not spatial data.**
- **A limit on single genes, not a total brightness budget for the panel.**
- **SpaPROS and scGeneFit at their documented settings only:**
  - no tuning of scGeneFit's epsilon, which its README calls the most important parameter;
  - no SpaPROS soft penalty.
- **Three atlases.** Two of them have been looked at closely already; only atlas C is blind.

## Outcome (8 December 2026)

Run from 19:52 on 6 December to 02:18 on 8 December, after the faulty hour of 5 December (kept as evidence, not used);
scoring and summary until 06:07. Every key was made: 35 panel keys (fetal gut 15, kidney 10, mouse lung 10), 105
SpaPROS runs, 135 scGeneFit runs and 135 pairwise ones. No run failed, timed out or needed a second attempt. Logs:
[`ceil_panels.log`](ceil_panels.log), [`ceil_panels_kidney.log`](ceil_panels_kidney.log),
[`ceil_panels_lung2.log`](ceil_panels_lung2.log), [`ceil_panels_lung3.log`](ceil_panels_lung3.log),
[`ceil_panels_lung4.log`](ceil_panels_lung4.log), [`ceil_outside.log`](ceil_outside.log),
[`ceil_outside_lung.log`](ceil_outside_lung.log), [`ceil_panels_check.log`](ceil_panels_check.log),
[`ceil_outside_check.log`](ceil_outside_check.log), [`ceil_orders.log`](ceil_orders.log), [`ceil_ilp.log`](ceil_ilp.log),
[`integrity_check.log`](integrity_check.log), [`ceil_score_fetal_gut.log`](ceil_score_fetal_gut.log),
[`ceil_score_kidney.log`](ceil_score_kidney.log), [`ceil_score_mouse_lung.log`](ceil_score_mouse_lung.log),
[`ceil_summary.log`](ceil_summary.log). Folds are numbered 0–4, as in the logs.

**Verdicts, as registered.** LR; frozen minus the other method; mean ± s.e. over the 5 held-out-donor folds.

| | kidney, 8 | kidney, 16 | mouse lung, 8 | mouse lung, 16 | fetal gut, 8 | fetal gut, 16 | Verdict |
|---|---|---|---|---|---|---|---|
| A1 frozen ≥ markers, no ceiling | — | — | — | — | +0.182 ± 0.023 | +0.097 ± 0.014 | **HELD** |
| A2 frozen ≥ SpaPROS, no ceiling | — | — | — | — | +0.147 ± 0.018 | +0.028 ± 0.019 | **HELD** |
| P1 frozen ≥ SpaPROS | +0.131 ± 0.031 | +0.059 ± 0.017 | +0.146 ± 0.032 | +0.023 ± 0.047 | +0.152 ± 0.013 | +0.036 ± 0.014 | **HELD** |
| P2 frozen ≥ top_mean | +0.180 ± 0.015 | +0.179 ± 0.015 | +0.049 ± 0.014 | +0.072 ± 0.024 | +0.206 ± 0.013 | +0.102 ± 0.022 | **HELD** |
| P3 frozen ≥ scGeneFit | +0.098 ± 0.025 | +0.083 ± 0.008 | +0.099 ± 0.017 | +0.111 ± 0.030 | +0.141 ± 0.010 | +0.042 ± 0.012 | **HELD** |
| S1 frozen ≥ SpaPROS | +0.088 ± 0.032 | +0.065 ± 0.023 | +0.146 ± 0.020 | +0.070 ± 0.018 | +0.052 ± 0.024 | −0.013 ± 0.017 | **MIXED** |
| S2 frozen ≥ top_mean | +0.169 ± 0.017 | +0.165 ± 0.023 | +0.175 ± 0.009 | +0.132 ± 0.021 | +0.056 ± 0.034 | +0.051 ± 0.020 | **HELD** |
| S3 frozen ≥ scGeneFit | +0.074 ± 0.044 | +0.132 ± 0.019 | +0.097 ± 0.011 | +0.139 ± 0.012 | +0.046 ± 0.010 | +0.004 ± 0.017 | **HELD** |

- **S1, atlas by atlas** (as the rule asks for MIXED):
  - HELD on kidney and on mouse lung.
  - On fetal gut frozen leads at 8 genes. At 16, SpaPROS leads by 0.013 ± 0.017: on 2 of the 5 folds (by 0.075 on
    fold 0, by 0.021 on fold 3), with frozen ahead by 0.003–0.022 on the other three.
  - That is less than the 0.02 that would count toward KILLED, and it happens on one atlas.
- **C2 (certificate): HELD.** Every frozen panel is proven ≥ 97.3% of optimal at 8 genes (lowest: mouse_lung|P|3 and
  mouse_lung|S|1) and ≥ 98.3% at 16, on all 35 fold-arms. Greedy was kept in all 105 frozen panels, and in the 9 of the
  recompute check.
- **Product kill: not triggered.** C2 held, and SpaPROS beat both frozen and hybrid at every size on no atlas.
- **R3 (rival, mine): MISSED.** I predicted that under ceiling S, frozen − SpaPROS at 8 genes would fall below +0.05 on
  at least two atlases. It was +0.088 (kidney), +0.146 (mouse lung) and +0.052 (fetal gut).
- **R4 (rival, mine): HELD.** Under ceiling S, frozen − top_mean at 8 genes grew: +0.169 against +0.152 without a
  ceiling on kidney, and +0.175 against +0.067 on mouse lung.
- **R5 (rival, mine): HELD.** Under ceiling P at 8 genes, frozen − SpaPROS is positive under LR, RF and kNN on every
  atlas (+0.124 to +0.165).
- **scGeneFit's label order** (recorded; the author's Option A).
  - P3 and S3 also hold on each of the five other orders alone and on their mean, so the registered order and the mean
    agree on both verdicts.
  - The order matters within a cell. At S, kidney, 32 genes, frozen − scGeneFit is +0.065 to +0.249 over the five
    orders and +0.269 with the registered one. At S, fetal gut, 16 genes, the registered order is the least favourable
    to frozen (+0.004, against +0.007 to +0.085).
  - Order 0 reproduced the registered panel at 135 of 135 keys.
- **Wins of frozen** per (atlas, fold, size, classifier), 135 cells per arm, under P and then S:

  | against | SpaPROS | top_mean | scGeneFit | hybrid |
  |---|---|---|---|---|
  | P | 114 | 132 | 132 | 83 |
  | S | 109 | 128 | 124 | 75 |

**Recorded.**
- Balanced accuracy on the held-out donors under ceiling S, LR, mean over folds (arms U and P, RF and kNN in the summary
  log):

  | | frozen | hybrid | SpaPROS | scGeneFit | top_mean | markers | random |
  |---|---|---|---|---|---|---|---|
  | kidney, 8 | 0.353 | 0.351 | 0.265 | 0.279 | 0.184 | 0.226 | 0.062 |
  | kidney, 16 | 0.545 | 0.532 | 0.481 | 0.414 | 0.381 | 0.421 | 0.092 |
  | mouse lung, 8 | 0.431 | 0.415 | 0.285 | 0.334 | 0.256 | 0.250 | 0.134 |
  | mouse lung, 16 | 0.619 | 0.564 | 0.550 | 0.481 | 0.488 | 0.416 | 0.220 |
  | fetal gut, 8 | 0.385 | 0.416 | 0.333 | 0.339 | 0.329 | 0.324 | 0.135 |
  | fetal gut, 16 | 0.554 | 0.604 | 0.567 | 0.550 | 0.502 | 0.533 | 0.215 |

- What each ceiling removes, of the 2,000 HVGs per fold:

  | ceiling | kidney | mouse lung | fetal gut |
  |---|---|---|---|
  | P | 0–3 (MALAT1 in 4 folds) | 8–11 | 4–6 (hemoglobins and MALAT1) |
  | S | 61–72 | 65–68 | 29–38 |

  On fetal gut, P changed none of the frozen or hybrid panels: all 15 equal arm U's.
- At 8 genes under S (kidney, mouse lung, fetal gut):

  | | raw counts per cell from the panel's genes | share of type pairs no panel gene separates |
  |---|---|---|
  | frozen | 16, 14, 27 | 0.09, 0.09, 0.10 |
  | SpaPROS | 11, 7, 16 | 0.30, 0.29, 0.30 |
  | scGeneFit | 14, 12, 45 | 0.19, 0.16, 0.16 |
  | top_mean | 21, 23, 56 | 0.40, 0.31, 0.23 |
- Panel keys took 38–152 minutes each; the exception was mouse_lung|S|0, at 4.6 hours. Peak memory was 4.8–10.4 GB.
  SpaPROS runs took 18 minutes on average, scGeneFit's 4–7 s.

**Checks.**
- **Recompute check** (fold 0 of arm P on each atlas, made a second time):
  - panels: identical at 3 of 3 keys, in every panel and in the certificate;
  - SpaPROS and scGeneFit: identical at 27 of 27 runs.
- **The faulty hour.** Its one finished panel key (fetal_gut|U|0) matches the clean run. Of its 19 outside runs, 16
  match; the other 3 had failed then, so they can't be compared.
- **Hardware errors.** Windows logged no corrected hardware error after the two of 5 December, and no result's window
  contains one.
- No panel has fewer genes than its size.
- **The end, in the registered order:**
  - fold: 5 records added; no key had been made twice, so none was compared;
  - merge, strip and integrity check;
  - scoring, as three processes, one per atlas, within the limit of four;
  - summary.

  Mouse lung's ILP report ran after the fold, beside scoring (four processes).

**CellCover's exact step (the ILP report).** The 60 s ILP at 8 genes was solved again for all 35 keys. Greedy, run again,
reproduced the recorded panel and value at every key. The solver stopped on its time limit at every key. No key's ILP
reached greedy's value, so none would have been kept, and no panel is load-dependent.

| | keys | what the 60 s ILP returned | its genes' cover value, against greedy's | the call returned after |
|---|---|---|---|---|
| fetal gut | 15 | no incumbent, no bound | — | 100–173 s |
| kidney | 10 | a worse incumbent | 59–86% | 62–63 s |
| mouse lung | 10 | no incumbent, no bound | — | 107–177 s |

- **Kidney's bound.** HiGHS explored 0 nodes. Its dual bound (1121–1210) is 8–20% above the LP certificate's bound, so it
  is weaker than the bound the certificate already uses.
- **The gap is meaningless here.** HiGHS's reported gap (692 to 27,804) is relative to its own objective for the
  incumbent (0.04 to 1.74), not to the cover value of the incumbent's genes (557 to 928). It says nothing about the
  panel.
- **So at this size the exact step is inert on all three atlases.** It never finds a panel as good as greedy's, and on
  two atlases no panel at all. What carries the proof claim is the LP certificate: 97.3–99.6% at 8, 16 and 32 genes.

**A fifth process (found 8 December, 02:19).**
- **How it started.** At 22:25 on 7 December, the first launcher for lung3 was stopped so that lung3 could start at once
  (the 22:27 note above). It was still waiting for the recompute checks. The stop ended its wrapper but not the script's
  own bash process. When the checks ended, at 23:32, that script started a second
  `ceil_panels.py --out=ceil_panels_lung3.json mouse_lung`, with the same arguments as the lung3 run already going.
- **What it broke.**
  - Two processes wrote `ceil_panels_lung3.json`.
  - Five runs of this test were going, one over the limit of four: 23:32–00:59, 01:06–01:20 and 01:21–01:55.
  - The slot counters missed it. They counted runs by distinct arguments, and the two lung3 runs had the same ones.
    That is also why lung4, the label-order check and the ILP report each started.
- **How it was found and stopped.** At 02:19, from a garbled line in lung3's output and the doubled `mouse_lung|P|3`
  line in [`ceil_panels_lung3.log`](ceil_panels_lung3.log). The script's bash was stopped first, then its run. The main
  process, by then making `mouse_lung|S|2` a second time, was stopped too, before it saved anything.
- **Effect on the results: none found.**
  - The second run made `mouse_lung|P|3` again. Its log line equals the first in every field but the time: pool 1989,
    28 types, proven ≥ 97.3%, 16: 98.8%.
  - It saved at about 01:04, over the first record. lung3's own save at 01:55 put back its `P|3`, along with `S|3`.
  - Both folded records carry lung3's fold time (22:27:06) and its timings, so each key was made by one process. The
    second run's full record was overwritten, so it could not be compared.
  - Panels are deterministic apart from the 60 s ILP, which never returned anything on mouse lung (above). No hardware
    error was logged.
- **For later runs:** after stopping a launcher, check by process ID that its script and children are gone, and count
  runs by process, not by arguments.

**Honest reading.**
- **Atlas C, the blind one, replicated 4 December.** Frozen beat markers and SpaPROS at 8 and 16 genes without a
  ceiling (A1, A2), though only by +0.028 ± 0.019 against SpaPROS at 16.
- **Ceiling P, SpaPROS's own limit, barely binds on these atlases:** at most 11 of 2,000 HVGs, and on fetal gut no
  frozen panel changed. So P1–P3 mostly repeat the no-ceiling comparison, against baselines re-run under the limit. The
  informative arm is S.
- **Under S, frozen loses 0.06–0.12 at 8 genes, and its lead over SpaPROS shrinks unevenly:**

  | | frozen − SpaPROS at 8 genes, no ceiling → S | lead kept |
  |---|---|---|
  | mouse lung | +0.148 → +0.146 | all |
  | kidney | +0.151 → +0.088 | about 60% |
  | fetal gut | +0.147 → +0.052 | about a third |

  At 16 genes on fetal gut none of the lead is left. So brightness carries part of the margin on two atlases, though
  not enough of it for R3.
- **R4: the brightest allowed genes fall further behind.** On kidney and mouse lung they fall further behind frozen
  under S. Fetal gut, which R4 did not cover, goes the other way: frozen − top_mean at 8 genes is +0.225 without a
  ceiling and +0.056 under S.
- **Where frozen slips, the hybrid holds.** The hybrid is also orthojump (knife-edge pair cover, then markers). Under S
  on fetal gut it beats frozen on 5 of 5 folds at 8 and at 16 genes (by 0.031 ± 0.008 and 0.050 ± 0.014), and beats
  SpaPROS by +0.083 and +0.037.
- **Brightness within a ceiling.** Frozen still uses brighter genes than SpaPROS, but top_mean's are brighter still and
  score far lower. The ceiling caps single genes, not a panel's total brightness.
- **What the certificate covers.** It bounds the cover objective, not accuracy, and at this size the exact step adds
  nothing to it.
