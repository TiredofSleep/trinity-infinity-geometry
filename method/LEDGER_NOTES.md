# Ledger notes: `predictions_ledger.csv`

Built on 2026-12-24 by an AI agent (Claude, in Claude Code) in a read-only pass over this repository: HEAD
`270f68d` plus the uncommitted working tree of that evening. Nothing in the repository was edited, committed, pushed
or run during the pass; the repo scripts were not run, including `lab/predictions/ledger_math.py`, `test_ledger.py`
and `method/tally.py`. The only commands used on the repo were `git log`, `git show`, `git reflog`, `git status` and
`git diff`, plus reading files. The files were then copied into this folder unchanged, except this header, the file
list below, and the name of this file. `tally.py` was run afterwards; its output is `tally.log`.

## 1. What is here

| file (in `method/`) | what it is |
|---|---|
| `predictions_ledger.csv` | 456 rows, one per registered prediction or calibration. Columns as requested. UTF-8 without a BOM, RFC-4180 quoting, CRLF line ends |
| `registration_evidence.csv` | for every row: what git shows about when its registration became public (section 9) |
| `registration_commits_seven_levels.csv` | seven_levels, one row per round: the registration commit, the first scoring commit, push times, and edits since |
| `census/build_ledger.py` | builds the CSV from `chunks/`. It checks 10 fields, unique ids, allowed values, evidence of 20 words or fewer, an author tag on every author row, and that every outcome_line exists in the repo file. It then writes the CSV and reads it back |
| `census/chunks/c01..c12*.txt` | the rows as hand-read, one file per source group (fields separated by `¦`) |
| `census/`: `count_by_file.py`, `thread_check.py`, `word_check.py`, `sl_commits.py`, `sl_diff.py`, `push_times.py` (with its output `push_times.json`), `sl_push.py`, `evidence.py`, `sha_check*.py`, `sha_prefix.py` | the audit scripts behind sections 8 to 10 |

`outcome_line_check.txt` was not copied: `tally.py` re-reads every outcome line itself. Push times come from this
computer's git reflog, which is not public; the commit order and dates can be checked on GitHub.

**Line numbers** refer to the working tree as read on 2026-12-24 at about 23:00, as committed with this ledger. At
the earlier commit `270f68d`, LENS.7's outcome line 223 was line 222: a correction near line 110 of `THE_LENS.md`,
committed just before this ledger, added one line.

## Changes after the census (2026-12-24)

- **FR.D1.shape rescored from held to died** (section 7, call 4). Every count below includes the change.
- **`build/` renamed `census/`**, because the repository ignores folders named `build/`.
- **`tally.py`'s word lists** now include the repository's own words for each outcome (section 10), and "death".
- **The "44 of 71" pages were corrected** (section 8, item 1).
- **Set W's three predictions were scored after its run** (commit `7195d8c`): the primary not decided, the
  dose-response and the step died. Sections 2 and 9 still count them as unscored (class B); `tally.log` counts them
  as scored, with their registration pushed before the scoring commit (class A).
- **Round 12 of the shapes tower added six rows after its run** (registration `719cb2f`, pushed before set X was
  unpacked; outcome `437312b`): the primary, C, D and Brayden's sentence in three registered forms (E1–E3), all
  held. Sections 2 and 9 do not include them; `tally.log` does, as class A.
  - The three E rows are one sentence of Brayden's, from round 1. The ledger counts them as three rows, as it
    counts every part of a multi-part test; THE_METHOD.md gives the count both ways.
  - `census/evidence.py` now gives set W's rows class A as well, as the committed evidence file already did. Run
    again, it reproduces that file exactly.
- **The predictions of 25 December added nine rows** (the handoff's list from chat; Claude Code's record of it is
  `lab/frontiers/PREDICTIONS_2026-12-25.md`). Sections 2 and 9 do not include them; `tally.log` does, all as class E
  or E' (they entered git with their outcomes written).
  - **The kinds of input are kept apart.** "Same rule: 90" and "No simple rule" were yeses to options Claude (chat)
    wrote, so FR.P25.2 and FR.P25.3 are source ai with a "[mixed origin: ...]" tag, as FR.SYM.Q1 is. Both died.
  - FR.P25.6 is Brayden's own sentence ("rising by some fraction of e"). It names no number, so it is unscored.
  - FR.P25.C7 is the chat's odds of 24 December ("about two to one"), never registered as a test: unscored.
  - CR.P1–CR.P5 are the chat's five registered predictions for the router's held-out test, pointing at a copy of
    its registration in `lab/coherence_router/`. Three held and two died; Claude Code's re-run gives the same
    outcomes.
  - **Left out, with the reason:** "I meant the first one" and "4 is 2 pairs plus one" are readings, not tests; the
    law-of-large-numbers remark was said, not registered; the chat's C6 is already FR.D1.shape.
- **The family test (Part A of `lab/frontiers/D1_REGISTRATION_FAMILY.md`) added five rows after its run**
  (registration `3303742`, pushed at 17:57:12 before the run; outcome `2bb7bf0`). Sections 2 and 9 do not include
  them; `tally.log` does, as class A (`census/evidence.py` has the fixed entry).
  - F2, F3a and F3b are "[author: sentence made exact]", as the registration says: Brayden's two sentences, each a
    reply to a question the chat wrote, read exactly by the chat. F2 and F3b died; F3a was not decided.
  - The rival is the chat's (source ai): died.
  - F1 is recorded as withdrawn, the ledger's second withdrawn row: the chat's own addendum withdrew it before
    registration. It counts in no held/died total.
- **Part B of the same registration added two rows after its run** (run at 21:43:21, after the push at 17:57:12;
  outcome `0c5873a`). Sections 2 and 9 do not include them either; `tally.log` does, as class A (fixed entry
  `FR.FAM.B`).
  - B1 and B2 are Claude Code's rules (source ai), as the registration says. Both held: z 10.66 with a_p/√p, and
    4.73 above raw a_p's 5.93.

## 2. Totals (every count is a count of CSV rows)

| outcome | all rows | calibration rows | other rows |
|---|---|---|---|
| held | 315 | 93 | 222 |
| died | 99 | 5 | 94 |
| inconclusive | 7 | 0 | 7 |
| not_decided | 10 | 0 | 10 |
| unscored | 24 | 2 | 22 |
| withdrawn | 1 | 0 | 1 |
| **total** | **456** | **100** | **356** |

Source × outcome, all rows (held / died / inconclusive / not_decided / unscored / withdrawn):
- author 21 / 17 / 0 / 2 / 8 / 0 = 48. None of these rows is a calibration.
- ai 17 / 19 / 0 / 1 / 1 / 0 = 38. One is a calibration: FR.CL.S1c, held.
- unstated 277 / 63 / 7 / 7 / 15 / 1 = 370.

Source × outcome, calibrations left out: author 21/17/0/2/8/0 = 48; ai 16/19/0/1/1/0 = 37; unstated 185/58/7/7/13/1 =
271.
Scored predictions (held, died, inconclusive or not decided; calibrations left out) number 333: author 40, ai 36,
unstated 257.

| group | all rows (h/d/i/nd/u/w) | calibrations left out |
|---|---|---|
| seven_levels | 163/34/6/8/1/0 = 212 | 144/33/6/8/1/0 = 192 |
| binary_magic | 76/22/0/0/5/1 = 104 | 29/19/0/0/4/1 = 53 |
| kernel_ledger + planes | 32/11/0/0/2/0 = 45 | 16/10/0/0/2/0 = 28 |
| lab/frontiers | 10/5/1/1/3/0 = 20 | 9/5/1/1/3/0 = 19 |
| lab/mordell_weil_shapes | 15/11/0/1/4/0 = 31 | 12/11/0/1/4/0 = 28 |
| lab, other | 18/16/0/0/9/0 = 43 | 11/16/0/0/8/0 = 35 |
| THE_LENS | 1/0/0/0/0/0 = 1 | 1/0/0/0/0/0 = 1 |

Author rows by tag (held/died/not_decided/unscored):
- `[author: own prediction]` 5/9/1/8 = 23.
- `[author: rule made exact]` 10/6/1/0 = 17.
- `[author: sentence made exact]` 6/2/0/0 = 8.

Kind: structural 310, numeric 142, blank 4 (SL.R19.C3, BM.CL.V11, BM.VL.H4, KL.T2, all unscored non-predictions).
registered_date is filled on 388 rows. It is blank on 68, where the round headers state no date: code_lens 30,
magic_sets 20, void_lens 10, kernel_ledger 8. The commit dates in section 9 stand in for them.

## 3. Files read, with rows

| file | rows | held/died/other |
|---|---|---|
| towers/seven_levels/PREREG.md (rounds 1–33) | 212 | 163/34, inconclusive 6, not decided 8, unscored 1 |
| towers/binary_magic/code_lens/PREREG.md | 50 | 34/15, unscored 1 |
| towers/binary_magic/magic_sets/PREREG.md | 27 | 20/5, unscored 1, withdrawn 1 |
| towers/binary_magic/void_lens/PREREG.md | 21 | 16/2, unscored 3 |
| towers/binary_magic/void_lens/applications/PREREG.md | 6 | 6/0 (all calibration: "translation" checks) |
| towers/kernel_ledger/PREREG.md | 32 | 21/9, unscored 2 |
| towers/kernel_ledger/robustness/PREREG.md | 6 | 6/0 |
| towers/planes_and_mirrors/PREREG.md | 7 | 5/2 |
| lab/frontiers/FRONTIERS.md (outcomes of D1_REGISTRATION.md) | 3 | 3/0 |
| lab/frontiers/D1_REGISTRATION_RANK1.md | 3 | 1/2 |
| lab/frontiers/D1_REGISTRATION_CLOSENESS.md | 4 | 1/2, inconclusive 1 |
| lab/frontiers/D1_REGISTRATION_SYMMETRIC.md | 1 | not decided 1 |
| lab/frontiers/D1_REGISTRATION_SMALL.md | 5 | 5/0 |
| lab/frontiers/D1_REGISTRATION_BADPRIMES.md (set W) | 3 | unscored 3 (run not finished) |
| lab/frontiers/TWO_PAIRS_AND_ONE.md | 1 | 1/0 |
| lab/mordell_weil_shapes/registered/ (11 files, rounds 1–11) | 31 | 15/11, not decided 1, unscored 4 |
| lab/generation_loop/PREREG.md | 22 | 10/11, unscored 1 |
| lab/alpha_137/PREREG.md | 4 | 2/2 |
| lab/genetic_code/PREREG.md | 9 | 6/3 |
| lab/predictions/README.md | 8 | unscored 8 (dated bets on outside experiments) |
| THE_LENS.md §7 | 1 | 1/0 (then proved, line 257) |

**Read for context or cross-checks; no new rows:**
- FRONTIERS.md directions 2 to 5. Each holds only "Brayden's prediction (2026-12-23): passed" with the words
  "skip the predictions" (lines 325, 619, 749), so no prediction was made.
- The mordell_weil_shapes README ledger (lines 174–188), used to cross-check the eleven rounds.
- notes/*.md (summaries).
- base/SEVENTHS.md:262 (points to round 1), towers/THE_STAIRCASE.md:170 (alpha_137), and TORUS_MOMENTS:299 (round 15).
- COIN_AT_FIVE, QUDIT_NEGATIVITY_NOTE, CIRCLE_OPERATOR and LITERATURE_MAP (all point to seven_levels rounds).
- base/README and base/SYMMETRY_AND_ENERGY.md (point to LENS §7).
- binary_magic/STATUS.md, HOW_WE_WORK.md, CONTRIBUTIONS.md, kernel_ledger/A_LEDGER_OF_NOTHING.md and
  seven_levels/README.md (summary counts, checked in section 8).
- THE_METHOD.md, then uncommitted, which was only read:
  - its "9 of 9 held" (rounds 21–22) matches the ledger: K0–K3 and Q1, Q2, Q3, Q3′, Q4, with the control
    and the instrument left out;
  - its "7 registered predictions, 2 held" (round 10) matches the 7 rows of round 10.

## 4. Things that look like predictions but are not rows

- **lab/three_part_wholes/EXPECTATIONS_BEFORE_RUNNING.md: 10 expectations, E1–E10, by Claude Code.** Excluded.
  - The file says "None of this is a registered round", and it was not committed before the runs.
  - Its README (lines 221–230) scores them all as held or standing. E7 is "held in kind, with a correction", E9
    "stands", and E10 is "cannot", with a 60% lean.
  - If the write-up wants them, they are ten AI expectations that did not go through registration.
- **Data-quality gates that are described apart from the predictions**: the D1 BSD gates and the round-9 pipeline
  checks in mordell_weil_shapes. These are not rows. Gates listed among a round's tests are rows (see calibration
  below).
- **"Drafter's expectation" paragraphs.** They sit in a row's note, not in a row of their own. Examples:
  - alpha_137;
  - CLOSENESS, where P2's expectation was the opposite;
  - BADPRIMES, with Claude Code's guesses: PASSES 65%, FALLS 80%, REPEATS 35%;
  - round 22's guess Q3′.
- **Quantities recorded with no decision rule**: ρ in D1, and SYMMETRIC Q2 and Q3.
- **Alternatives named only in an expectation.** Round 22's Q(√−385) died but was never a registered row; it is
  noted on SL.R22.Q3prime.
- **Readings after a run marked "(not scores)"**: round 16's unregistered deaths, round 27's forced coin, and the
  seven_levels addenda.
- **magic_sets "the chat's next test"** (line 338), which was asked after the fact, and **L4's post-hoc calibration**.
- **generation_loop's "15 deg step"**, labeled "not registered as a bet".

## 5. Predictions whose scoring is unclear or incomplete

- **Set W (BADPRIMES).**
  - Sealed 2026-12-24 at 18:19:08, then committed and pushed (`6136c3a`, 18:36:20).
  - The traces had not finished, so FR.W.primary, FR.W.dose and FR.W.step are unscored. notes/7 line 25 says the same.
  - The file says "Brayden sent it as pasted text. It does not say who drafted it", so the source is unstated.
- **Mordell–Weil round 3** (honeycomb_limit). The fresh-data tests H1 and H2, and the AI rival, were registered and
  never run. The README ledger calls round 3 "not testable in range". All three rows are unscored.
- **lab/predictions/README.md, P1–P8.** These are dated bets on outside experiments: JUNO, Belle II, Euclid, the
  neutron beam, and others.
  - The README's status column says "consistent", "open" or "disfavored", and the note keeps it. Every outcome is
    unscored.
  - Source: the README says the author's own are P3 to P6 and P8's reading of 2/9 as a charge count, so P3–P6 and P8
    are author. P1, P2 and P7 (Koide and Brannen) are unstated.
- **Registered and never scored**:
  - magic_sets L0, a translation check with no score anywhere;
  - generation_loop G6c, a translation that is not among the README's "21 scored ids";
  - kernel_ledger K5b, unscored by its own rule;
  - void_lens Q1 and Q2 (the annealer found no pandiagonal 7×7 square);
  - Mordell–Weil round 5 T1, "untested, as registered";
  - the exploratory non-predictions code_lens V11, void_lens H4, kernel_ledger T2 and seven_levels round 19 C3.

## 6. Conventions

**source**
- `author`: the text gives the prediction, rule or sentence to the author. Every author row has exactly one tag in
  its note:
  - `[author: own prediction]`: the author made the prediction. Examples: "Round 6: the author's prediction", the
    author's 7-wheel, K10's verbatim question, "Brayden's prediction for #101", and the CLOSENESS words.
  - `[author: rule made exact]`: the author's rule, made precise and applied by the drafter. Examples: the coin, the
    edge, "3 at its square", the color principle (GL G7, G9), and the lens's coin (LENS.7).
  - `[author: sentence made exact]`: a sentence of the author's that predicts nothing by itself, turned into a test by
    Claude's reading. Examples: the Mordell–Weil rounds the README ledger marks "(the author's sentence)", GL G3b and
    G6a, and alpha_137 A1 and A2.
- `ai`: the text gives the item to Claude, the drafter or claudechat. Examples: "(Claude's reading)", "the drafter's
  version", "Predictions (mine…)", "The kill rules are claudechat's", "(Claude, two-sided)", and "my offer of a
  pre-registered search".
- `unstated`: everything else, including:
  - all rows in the thread folders binary_magic, kernel_ledger, planes_and_mirrors and generation_loop, unless a row
    is attributed by name. Their STATUS and README pages say a claude.ai chat proposed, Claude Code checked, and the
    author steered. A `[thread: …]` tag with that quote sits on the first row of each thread file;
  - null predictions inside author-sourced rounds (GL G3c, G4a, G6b);
  - rivals with no named owner, noted "rival (unattributed)": SL.R6.W2 died, SL.R7.X2 not decided, MW.R7.mundane
    died, MW.R11.R4 died.
- **Mixed origin.** FR.SYM.Q1 is "suggested by Claude in chat, adopted by Brayden". It is counted as ai and noted
  `[mixed origin …]`.

**outcome**

| the repo says | the ledger says |
|---|---|
| held, holds, pass, REPLICATES, SURVIVES, REOPENS (survived its kill test) | held |
| died, lost, failed, missed, misses, wrong, killed | died |
| partly held, mixed, "two of four held" | died; the note says which part held (10 rows: SL.R6.W1, SL.R10.V1, V2, V4, V6, SL.R19.C1, KL.T6, FR.CL.P3, MW.R5.T3, MW.R9.rival) |
| "held as computed; inconclusive by F6" | inconclusive |
| "not held" because too few signs or primes reached the bar | inconclusive |
| "not replicated at this power, which is not a kill" | inconclusive |
| void (its premise failed) | not_decided |
| "not decided" | not_decided |
| registered but never run, or exploratory and "not a prediction" | unscored; outcome_line is the registration row or the line saying so |
| withdrawn by the referee | withdrawn (magic_sets T6) |
| a precision bar "not met" | died, noted "calibration (precision check)" |

**calibration** (the word "calibration" appears in the note). It covers:
- translation checks, validations, instruments and controls;
- forced cross-checks such as alpha_137 A0 and genetic_code H4;
- sanity checks listed among a round's tests (MW R8.sanity);
- checks listed as predictions (MW R10.W0, R11.R0);
- claudechat's robustness check S1c.

Seven_levels "forced" items that the round counts as predictions are not calibrations.

**kind**: `numeric` for bars, tolerances, z thresholds and percentages; `structural` for exact identities, counts,
orderings, existence and signs; blank for unscored non-predictions.

## 7. Judgment calls, most consequential first

1. **The thread folders are "unstated".** That covers 159 rows in binary_magic, kernel_ledger, planes and
   generation_loop: 88 are not calibrations, and of those 81 are scored. Their pages say a claude.ai chat proposed the
   tests, so reading them as ai would move most of the ai counts. Exceptions:
   - KL.K10a and K10b are author rows (the user's verbatim question);
   - GL G3b, G6a, G7a/b and G9a/b/c are author rows (the user's sentences and color principle);
   - GL G10a/b/c are ai rows.
2. **Three kinds of author row.** "Rule made exact" (17) and "sentence made exact" (8) are the drafter's working
   versions of the author's words, not predictions the author wrote out. Only the 23 "own prediction" rows are
   predictions in the author's own words. The borderline rows are LENS.7, SL.R19.C1/C2 and GL G7/G9; GL G9a and G9b
   are also labeled "confirmation (not blind)".
3. **Partly held counts as died** (10 rows, listed in section 6). Counting them as held would add 10 to held.
4. **FR.D1.shape counts as died: the row is the drafter's call, which was wrong.** The census first scored it held:
   the shape claim "REOPENS" (z 6.2) and survived its kill test. But the drafter (claudechat) wrote that kill rule
   expecting the idea to die ("the death of this idea was expected"), and FRONTIERS line 66 had asked for "no shape
   effect at fixed regulator" to be registered. On 2026-12-24 the drafter named it as its own wrong call, so the row
   now scores that call: died. The claim itself survived. Scored held, it would add 1 to held and take 1 from died.
5. **Void counts as not decided, and too few signs as inconclusive.** Seven_levels round 23 S3–S7, S6 and S6′, round
   25 G1, and seven_levels round 7 X2 (31 run, 37 not run) are not counted as deaths.

Smaller calls:
- **CLOSENESS** is one author row. Both halves failed, and the P2 reading on set P is folded into its note because
  the repo counts one prediction. FR.CL.P1 is inconclusive: z 3.19 against the amended bar of 3.21. The script's own
  line printed REPLICATES on the old bar of 3.
- **RANK1 P2** is labeled "a sanity check", but FRONTIERS line 214 counts it as a directional prediction, so it is
  not a calibration.
- **magic_sets L3** was restated as L3-full before any n = 5 output, so the two are one row.
- **Mordell–Weil round 9** splits L3 into two rows, L3strict (died) and L3graded (held), as the file scores them.

## 8. Scoring inconsistencies found in the repo

1. **"44 of 71" is wrong by its own arithmetic.**
   - kernel_ledger/PREREG.md:267 gives a running record of **41 of 70**. robustness/PREREG.md:43 then adds "3 of 3
     real (R2, R3, R5)" and writes **44 of 71**. The sum is 44 of **73**.
   - "44 of 71" is repeated in HOW_WE_WORK.md:82, towers/binary_magic/STATUS.md:58,
     towers/kernel_ledger/A_LEDGER_OF_NOTHING.md:112 and its archive copy (:83). All but the archive copy, which is
     kept as history, were corrected on 2026-12-24 (commit `2e59e87`), with robustness/PREREG.md itself.
   - The record also counts magic_sets T6 as held, although the referee withdrew it, and it leaves out magic_sets
     round 11 (L3-full and L4, both held).
   - With those two changes the record is 45 of 74. That equals the ledger's thread count, calibrations left out:
     held 45, died 29, and besides those unscored 6 and withdrawn 1.
   - Every earlier step of the running record (21/39, 27/46, 29/49, 33/55 … 41/70) matches the per-round tables.
2. **magic_sets T6** is scored held at line 136 and counted in "4 of 8 held" (line 164), but the referee section
   (line 222) withdraws it.
3. **seven_levels round 17, "Six of seven held"** (PREREG.md:1551; README:844, :1209). F1, F2 and F5 are scored
   "held as computed; inconclusive by F6", and the precision bar F6 was "not met". The same line says the operator
   half is inconclusive by its own rule, but the headline counts it as held.
4. **Round summaries count in two ways.** Some include calibrations: round 8 "2 of 3", round 10 "Two of seven",
   round 11 "All five", round 12 "All six", and genetic_code "2 of 4" and "4 of 5". Others leave them out: round 13
   "Four held, two died" and round 29 "Five of six". None of these is wrong, but they cannot be added together.
5. **Overrides made in the open.** Round 5's V4b was printed held by the script and scored died by hand.
   CLOSENESS P1's printed "REPLICATES" (old bar) is overruled by amendment 1.
6. **Holds that say little.**
   - kernel_ledger K3c and T5 "held as registered", T5 "only nominally";
   - kernel_ledger T1 "held but vacuous", and GL G1b "held (vacuously)";
   - MW R11 R3 "holds, but too strongly".
7. **Losses from the registration's own scope, not from the mathematics**: planes S2 and code_lens O3 and V7.
   void_lens P4 was first run at 2,000 samples because of a typo and rerun at 20,000, which the file discloses.
8. **Registered, never scored**: magic_sets L0 and GL G6c (section 5).
9. **Header dates corrected after scoring.** The only edits to registration text after scoring are dates.
   - Seven_levels rounds 4, 5, 6 and 8, and both genetic_code parts, first said "registered 2026-11-09" or
     "2026-11-10"; they were later changed to 2026-11-08. Round 6's quote of the author was redated the same way.
   - The new dates match the commit dates (section 9), so the edits fixed the headers rather than moved them.

## 9. When each registration became public (git audit)

Method:
- For each round, the commit that first contains its registration and the commit that first carries an outcome.
- The time each commit first reached `origin/main`, from the remote-tracking reflog ("update by push", 233 entries,
  back to 2026-06-10). All 430 commits are mapped.
- Each sha256 seal written inside a registration file, recomputed.

Git can show that a registration was public before the scoring commit. It cannot show that no computation ran
before the registration.

**seven_levels, all 33 rounds.**
- Every round's registration commit comes before its first scoring commit.
- In 32 rounds the registration was pushed before the scoring commit was made.
- Round 21 is the exception. Its registration was committed at 21:03 (`1620be1`) but first pushed at 21:10, together
  with the scores (`c1dcfb4`).
- The registration text in the last commit before scoring matches HEAD line for line in 29 rounds (whitespace
  ignored). In rounds 4, 5, 6 and 8 only the header date changed (section 8, item 9).
- Round 9 says its pilots were seen first.
- Gaps between registration and scoring run from 6 minutes (rounds 18 and 19) to about 36 hours (round 7).

**Other files.**
- **Registration pushed before its scores:**
  - genetic_code: `d2485b4`→`46cd126` and `88440d4`→`32e5282`.
  - alpha_137: `8d54ab0` at 10:18:00, then `c8b7e1f` at 10:20:02, two minutes later.
  - THE_LENS §7: `0a74851`→`b9b35a6`.
  - Mordell–Weil round 9 `81297a4`→`bb96062`, round 10 `4ca6f7d`→`d5bf7d5`, and round 11 `4621405`→`e714480`.
  - magic_sets L3-full and L4: registered in `cd2b2d6`, scored in `ba146fa` and `fd3bab1`.
- **Imported with the outcome already written**, so git gives no evidence:
  - the rest of binary_magic (first commit `cd2b2d6` or `a6032bf`, 2026-10-24; code_lens round 7 arrived with its
    scores in `ba146fa`);
  - planes_and_mirrors;
  - kernel_ledger (`778ea16`; K10 arrived with its scores in `cf28e9f`) and robustness;
  - generation_loop (`cf28e9f`);
  - Mordell–Weil rounds 1–8, registered and run on 11-20 and first committed in `81297a4` on 11-21 with their
    outcomes. Round 1's file says "Written 2026-11-20, about 19:55 … file timestamp 19:52; data computed 19:56".
- **frontiers.** Every file except BADPRIMES was committed after its run, as the files themselves say ("no outside
  timestamp").
  - Five sha256 seals in four files match the current text:
    - CLOSENESS: the original seal `cd05f336…` matches lines 1–144, and the amendment-1 seal matches everything
      above line 232;
    - SYMMETRIC and SMALL match once the `---` line placed just above each seal line is left out;
    - BADPRIMES matches.
  - D1_REGISTRATION.md, RANK1 and TWO_PAIRS_AND_ONE have no seal.

Classes, from `registration_evidence.csv` (all rows / scored rows with calibrations left out):

| class | all rows | scored, calibrations left out |
|---|---|---|
| A: registration commit pushed before the scoring commit | 238 | 211 |
| A2: committed before the scoring commit, pushed with it (round 21) | 5 | 4 |
| B: registration committed and pushed; not yet scored (set W) | 3 | 0 |
| C: committed after its run; the sha256 seal matches | 10 | 9 |
| D: committed after its run; file time only | 7 | 7 |
| E: imported with the outcome already written | 173 | 102 |
| E′: imported, never scored | 11 | 0 |
| F: registered in the import commit, never scored (magic_sets L0) | 1 | 0 |
| P: dated bets committed in `cf28e9f`, outside outcomes pending | 8 | 0 |

Source × class, scored rows with calibrations left out (held/died/inconclusive/not_decided):
- **author**: A 8/7/0/2, A2 4/0/0/0, C 0/1/0/0, D 1/0/0/0, E 8/9/0/0. Total 40.
- **ai**: A 7/11/0/0, C 5/1/0/1, D 3/3/0/0, E 1/4/0/0. Total 36.
- **unstated**: A 136/27/6/7, C 0/0/1/0, E 49/31/0/0. Total 257.

## 10. Checking the rows against the word rule in `method/tally.py`

`word_check.py` re-implements the rule; it does not import or run the repo script. The rule asks whether lines n−2
to n+2 hold a word for the outcome. It would flag 21 rows. In each case the repo's own word is missing from the
script's word list, and the ledger row is not wrong.

| the repo's word | rows |
|---|---|
| "stands at 31" | SL.R7.X2 |
| "not met" | SL.R17.F6 |
| "void" | SL.R23.S3, S4, S5, S6, S6prime, S7 and SL.R25.G1 |
| "not held" (too few signs) | SL.R25.D2, SL.R26.Y2prime, SL.R26.W1 |
| "REOPENS" (before FR.D1.shape was rescored; its row now matches "death") | FR.D1.shape |
| "not replicated at this power" | FR.CL.P1 |
| "REPLICATES" | FR.SM.S1, DISC, R3 |
| "mixed" | MW.R5.T3 |
| "as they must" | MW.R8.sanity |
| "misses" (the rule matches only "miss" and "missed") | MW.R10.W1 |
| "as known" | MW.R11.R4 |

Adding these words would clear all 21: `void`, `not met`, `not held`, `reopens`, `replicat`, `stands`, `misses`,
`mixed`, `as they must`, `as known`. Rows such as `inconclusive: not held` and `not_decided: void` need a
per-outcome entry.

## 11. Ways to re-classify

- **The thread folders.** To read them as ai, filter `source == "unstated"` on files under `towers/binary_magic/`,
  `towers/kernel_ledger/`, `towers/planes_and_mirrors/` and `lab/generation_loop/`, and leave out the null
  predictions and the literature claims (GL G3c, G4a, G6b, G5a, G8a, G8b).
- **Author rows only.** Filter on the `[author: …]` tag. "Own prediction" alone gives 23 rows: 5 held, 9 died,
  1 not decided, 8 unscored.
- **Partly held as held.** The note says "partly held" on 10 rows.
- **Calibrations.** Filter on "calibration" in the note: 100 rows.
- **Rivals and mixed origin.** Filter on "rival (unattributed)" (4 rows) and "mixed origin" (1 row).
