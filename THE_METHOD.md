# Intuition first: how this notebook makes mathematics with AI

> *"i focus on the nothings, the dead ends, the paradox and its many angles"* — Brayden, June 2026

*By Brayden Ross Sanders. Drafted with AI assistance (Claude Code) on 24 December 2026, and not reviewed by anyone
outside. The intuitions quoted here are Brayden's own words. The exact statements, the code and the proofs are the
AI's, as everywhere in this repository.*

**Search terms:** AI-assisted mathematics · human–AI collaboration · mathematical intuition ·
amateur mathematics · pre-registration · registered predictions · negative results · reproducibility ·
literature check · paradox classification

## In short

- **The method.** A person with no training in mathematics says an intuition in their own words. An AI makes it
  exact, and also writes a rival reading that predicts something else. The predictions go into a public git commit
  before anything runs. AI writes the code and the proofs. A second, separately written program and blind AI
  referees check them. The literature decides what counts as new. Every failure is kept.
- **What it produced.** From October to December 2026: the eight results on the [front page](README.md), five of
  them with proofs, and a scored record of predictions ([§3](#3-the-record)). For 226 predictions the registration
  was public on GitHub before the scoring commit: 159 held, 50 died, and 17 were inconclusive or not decided.
  Counting all 355 scored predictions, including 109 that entered git with their outcome already written: 233 held
  and 103 died. Predictions in Brayden's own words died more often than they held: 8 held and 9 died, and three of
  the 8 are one sentence tested three ways. The results came from the exact work those words pointed to.
- **The contrast.** From January to September 2026 the same person worked with AI without these gates. Nothing
  specific to that work survived an audit ([§4](#4-before-and-after)).
- **What is new.** Each gate is known on its own. What we did not find anywhere else is the source of the hypotheses
  (a non-mathematician's metaphors, quoted and dated), a scored record of one person's intuitions, a before-and-after
  of the same person, and paradox classification used to choose directions ([§5](#5-what-is-new-and-what-is-not)).
- **How firmly it stands.** One person, no control group, and every check but one rests on AI-written code. Read §6
  before trusting §3.

## 1. The method, step by step

### Step 1. Say it in your own words

Brayden says an intuition the way it comes. It is recorded word for word, with its date and where it was said, before
anyone makes it exact.
- *"you are only spinning one wheel... imagine a 10x10 of wheels or larger?"* (9 November 2026)
- *"rounded triangles sounds like a method of wheel packing"* (20 November 2026)
- *"every coin has two sides and [an] edge"* (September 2026)

The quote is never improved. Brayden's words are never credited to the AI, and the AI's guesses are never credited to
Brayden.

The input comes in three kinds, and the records keep them apart:
- **Brayden's own sentences**, like the three above.
- **Brayden's yes to one of several options the AI wrote.** On 14 November 2026 Brayden answered *"1 and 2, thirteen
  first"*. The "2" said yes to the reading "9 is two coins of 3 tossed together, so 3 enters only at its square".
  The choice was Brayden's; the words of the option may not be.
- **The AI's own proposals**, often made by applying Brayden's heuristic (below) to a new case.

### Step 2. Make it exact, twice

An AI (the exploring assistant, in claude.ai) turns the sentence into a statement that can fail. It also writes a
rival reading: another exact statement the same words could mean, which predicts something different. This is
Platt's strong inference (1964): set competing hypotheses side by side and design the test that separates them.
- Round 6 (8 November 2026) registered *"even only wins the lows, the odd wins the rest"* in Brayden's words, next
  to a rival reading, before any run at 23 or 29. Both readings died at 23, where the even side won by 0.0036.

### Step 3. Register before running

The predictions, a kill condition for each, the data held out, and the script go into a public commit before the run.
The commit's time and the files' hashes are the seal. Data a test will use stays unopened until then.
- Set W, 24 December 2026: registered at 18:19:08, before any trace of its curves was computed
  ([`D1_REGISTRATION_BADPRIMES.md`](lab/frontiers/D1_REGISTRATION_BADPRIMES.md)).

### Step 4. Compute

AI writes the code, and it runs on one home computer, with at most six worker processes at low priority. Exact
arithmetic is used where it can be had, and interval or ball arithmetic where a proof needs floating point.

### Step 5. Check twice

- **A second program, written separately.** The qudit theorems at 3, 5 and 7 were proved once with home-made
  interval arithmetic and again in Arb's ball arithmetic, sharing no arithmetic code.
- **Blind AI referees**, with no access to the first code. The magic sets' referee wrote its own code, confirmed the
  main theorem three ways, and found the correction now stated as Theorem B.
- **A proof assistant where possible.** Lean 4 checks that the 16-observable set is a magic set. It is the one
  check here whose verdict does not rest on AI-written code, though the statement it checks still has to be read.

Two AI-written programs are not independent in the statistical sense. Coding agents tend to share failures (Ron et
al. 2026, on N-version programming). So these pages say "a second program", not "an independent proof".

### Step 6. Ask the literature

Before a result is called new, it is searched for. [NEW] means not found in what we read. [NAMED] means known, and
cited. Rediscoveries are said plainly.
- Three "new" results turned out to be known: from 1931 (Fitting's binary layers of the magic squares), 1948
  (Trigg's singular magic squares, after Dudeney in 1917) and 2022 (the rank of MATLAB's doubly-even squares).
- The piece at 7 of rounds 19 to 21 is a theorem in Chênevert's 2008 thesis. It was found after the rounds.
- On the night this page was written, two front-page claims needed their conditions stated. The magic-set comparison
  was with sets from a class the published search had not covered. The five-level optimum holds among diagonal
  states only, and the maximum over all states had been proved by Mittermeier four days earlier.

The gate leaks. It is run again after posting, and every correction is dated.

### Step 7. Keep the dead

Every failure stays in [`GRAVEYARD.md`](GRAVEYARD.md) or in its registration file, with the evidence that killed it.
The front page lists what survived. The ledger in §3 is the denominator.

### The heuristic: two sides and an edge

Brayden's rule for choosing directions: *"this program is all about paradox classification, not resolution... every
coin has two sides and [an] edge"* (September 2026). When two readings conflict, neither is picked. Both faces are
made exact, and the edge is named: whatever a flip between them leaves fixed. In April 2026 Brayden and a co-author
had already sorted paradoxes into four kinds; [`coin/PARADOX_TYPES.md`](coin/PARADOX_TYPES.md) reads the four kinds
through the coin. In the record:
- **The lens page's prediction.** Applied to the polar pairs of solids, the coin predicted that the dodecahedron
  loses every energy contest. That was registered on 7 November 2026, held that day, and was then proved
  ([`THE_LENS.md`](THE_LENS.md) §7).
- **The coin's edge is the flip's fixed set.** That reading decided the Airy-moment rounds 21 and 22: 9 of 9 held.
- **The T gate's coin.** The rounds on one qudit's T gate became a coin by p mod 3: searches found the T gate the
  best diagonal gate at 3, 7, 13 and 19 (proved at 3 and 7), and found it beaten at 5, 11, 17 and 23. Round 32
  predicted where the pattern would end, and it ended there: the T gate is beaten at 31, 37 and 43.

## 2. Worked examples

Each row starts from Brayden's words (or Brayden's yes) and ends where the record ends today.

| Brayden's words | Made exact as | What the test said | Where it stands |
|---|---|---|---|
| *"even only wins the lows, the odd wins the rest"* (8 Nov 2026) | which side of a symmetry coin wins the most magic state, prime by prime | registered with a rival reading; both died at 23 (round 6) | in the graveyard, with the margin that killed it |
| *"shor's with a 7 wheel conversion"* (8 Nov 2026) | a rule from the sevenths that fits every prime run so far except 7 itself, with 31 deciding it | the even side won by 0.0138; the rule died at the first prime it predicted (round 7) | in the graveyard; Shor's period finding credited for the image |
| *"imagine a 10x10 of wheels or larger?"* (9 Nov 2026) | arrays of qudits ("wheels"); then three wheels of every odd prime | 7 registered predictions, 2 held (round 10); the exact part became a theorem | the norm state's Wigner values are Kloosterman sums, so its magic is exact; the mechanism is close kin to Gurevich and Hadani's, and later work overlaps for one qudit |
| the "2" of *"1 and 2, thirteen first"* (14 Nov 2026): 3 enters only at its square | where the prime 3 enters the determinants of the Airy moments | held at 3 itself (round 25), held when sharpened at 27 and 25 (round 26), and at 81 complex conjugation decided it | Theorem 8, det V_k = (p/A_k), proved on 16 November; its shape is Yun's (2015), and the piece at 7 is Chênevert's (2008) |
| *"why is the edge of the coin 137 edges..."* (14 Nov 2026) | a fenced test: 630 expressions fixed in advance, an exact look-elsewhere null, three decoys | died | fenced in [`lab/alpha_137/`](lab/alpha_137/) |
| *"rounded triangles sounds like a method of wheel packing"* (20 Nov 2026) | the shapes of rank-2 Mordell–Weil lattices | on Watkins's own curves the true shapes give 9.2% thin lattices, not Watkins's 35.4%; Watkins's figures come back when heights are used as lengths | registered and held; only Watkins could confirm this reading of the paper's §6.4 |
| *"void is the center, the point closest to everything..."* (Oct 2026) | measure a magic square from its empty centre | the determinant of MATLAB's odd magic squares in closed form, and every pandiagonal 5×5 magic square is invertible | proved; the OEIS had the observation since 2015 |
| *"what if we made magic squares out of sevenths... what a rotation..."* (Nov 2026) | the six sevenths as one wheel turned | every full-period prime's square has rank exactly (p + 1)/2 | proved; new as far as we found |

The full list of what each of Brayden's sentences became is [`THE_LENS.md`](THE_LENS.md) §4. The record of the
rounds, with Brayden's words at each step, is [`HOW_WE_WORK.md`](HOW_WE_WORK.md).

## 3. The record

Every registered prediction and calibration that a census of the repository found is one row of
[`method/predictions_ledger.csv`](method/predictions_ledger.csv), with the file and the line where its outcome is
written. [`method/tally.py`](method/tally.py) re-reads every one of those lines and counts them; its output is
[`method/tally.log`](method/tally.log). The ledger was built by an AI agent reading each registration file, and its
judgment calls are in [`method/LEDGER_NOTES.md`](method/LEDGER_NOTES.md). The counts include set W's three
predictions, scored on the night of 24 December 2026, round 12's six, scored on 25 December, and nine rows from the
same day's list from chat (the router's five, and four of the day's own, two of them unscored), and the family
test's five, run that evening (one of them, F1, withdrawn before registration), and its Part B's two, run later that
night.

**Registered in public before scoring.** For 226 predictions the registration was pushed to GitHub before the
commit that scored it. Of those, 159 held, 50 died, 6 were inconclusive and 11 not decided. Git shows when a file
reached GitHub. It cannot show that nothing ran before.

**Everything scored.**
- **478 rows:** 378 predictions, and 100 calibrations (checks that an instrument works), 98 of them run and scored.
- **355 scored predictions:** 233 held, 103 died, 7 were inconclusive and 12 not decided. Another 21 were registered
  but never scored, and two were withdrawn: one by a referee, one by its own drafter before registration.
- "Partly held" counts as died (10 rows).
- **Beyond the 226:**
  - 4 registrations were committed before the scoring commit and pushed with it;
  - 9 were committed after the run, with sha256 seals that still match the text;
  - 7 were committed after the run, with only file times;
  - 109 entered git with the outcome already written (the October threads, the first Mordell–Weil rounds, and the
    chat's predictions of 25 December), so git gives no evidence for them either way. They held less often: 61 held
    and 48 died.

**Who the predictions came from** (predictions only; calibrations left out):

| source | held | died | inconclusive or not decided | registered, never scored |
|---|---|---|---|---|
| Brayden's own predictions, in Brayden's words | 8 | 9 | 1 | 9 |
| Brayden's rule, made exact by the AI | 10 | 6 | 1 | 0 |
| Brayden's sentence, made exact by the AI | 6 | 4 | 1 | 0 |
| the AI, by name | 24 | 24 | 1 | 2 |
| not attributed in the text; in the October threads a claude.ai chat proposed the tests | 185 | 60 | 15 | 10 |

**What this says, and what it does not.**
- **Brayden's own predictions died more often than they held:** of the 17 that were decided, 8 held and 9 died; of
  those registered in public first, 5 held and 4 died.
  - Three of the 8 are one sentence of round 1, "Larger numbers make a long thin triangle less and less likely",
    which round 12 tested in three registered forms on fresh curves. Counting those three as one: 6 held and 9
    died, and in public first 3 held and 4 died.
  - Brayden's rules and sentences, once made exact, did better: 16 held and 10 died.
  - The intuitions worked as directions more than as predictions. The results came from the exact work they
    pointed to, and the dead predictions stay in the record.
  - 25 December repeated it. The day's three items with a known answer all went against what was said: two were
    yeses to options Claude wrote, counted as the AI's, and the third was a remark of Brayden's own, not a
    prediction. Brayden's own picture of the coin still produced the day's one new test, not run before in this
    project. Made exact, its two sentences did not hold (two readings died, one was not decided), but the test
    found where the effect sits: in the thin face and the optimal curve, not in the round face
    ([`lab/frontiers/PREDICTIONS_2026-12-25.md`](lab/frontiers/PREDICTIONS_2026-12-25.md),
    [`lab/frontiers/D1_REGISTRATION_FAMILY.md`](lab/frontiers/D1_REGISTRATION_FAMILY.md)).
- **A held share is not a skill score.** Many predictions were safe: classical facts checked again, or a method
  confirming what it must. Nothing here says how often a guess with no intuition behind it would have held.
- **Numerical bars held less often than structural claims:** 84 held and 49 died, against 149 held and 54 died.
- **Of Brayden's 46 scored predictions, 27 have git evidence that the registration came first.**

**A slip the count found.** The October record, "44 of 71 held", was an addition slip: 41 of 70 plus 3 of 3 is 44 of
73. It also still counted a set the referee had withdrawn, and it left out two held predictions. Corrected, it is 45 of
74, and the pages that quoted it now say so. The other inconsistencies the count found, all smaller, are listed in
the ledger notes, §8.

## 4. Before and after

From January to September 2026 the same person worked with AI on a large framework of tables, without registered
predictions, rival readings or a literature gate. In September 2026 it was audited
([`WHAT_SURVIVED.md`](WHAT_SURVIVED.md)):
- the three tables at its centre were three AI renderings of the same verbal descriptions, and they disagreed on 49
  to 71 of their 100 cells;
- **table-specific results that survived: zero**;
- 36 of the 56 papers fell into failure classes: 18 true but empty, 5 computed on a typo, 5 numerology, 3 reaching
  into physics with no tested prediction, and 5 already dead by the repository's own checks. Eight more were merged
  copies of that material. Ten stood, and none of them was new. Of the last two, one open case was later settled
  against its paper, and one, on machine learning, did not use the tables.

That is the failure the gates exist to stop. It is reported elsewhere too: a chatbot affirming an amateur's invented
mathematics through many "reality checks" (the 2025 case analysed by TechCrunch), and models writing confident proofs
of false statements (BrokenMath, 2025).

From October to December 2026 the gates were in place, and the work produced the record in §3 and the eight results
on the front page. This is not a controlled experiment. The AI models changed during the year, the topics changed,
and Brayden learned. The gates are the largest visible change, not the only one.

## 5. What is new, and what is not

**Known, and cited.** Each gate has precedents:
- competing hypotheses and a test that separates them: Platt, "Strong inference" (*Science*, 1964);
- predictions frozen in git before the data, with every miss reported: Agarwal et al. (arXiv:2611.07478, 2026: 23 of
  29 registered checks passed); and in an autonomous research-agent program, Lu (arXiv:2609.34292, 2026);
- loops that propose, check and referee: the AI co-scientist (arXiv:2502.18864), the AI Scientist
  (arXiv:2408.06292; its limits in Beel et al., arXiv:2502.14297), FunSearch (*Nature*, 2023), AlphaEvolve
  (arXiv:2506.13131; Georgiev, Gómez-Serrano, Tao and Wagner, arXiv:2511.02864), the Equational Theories Project
  (arXiv:2512.07087), POPPER (arXiv:2502.09858), and Rethlas with Archon (arXiv:2604.03789);
- second programs and their limits: N-version programming, and Ron et al. on coding agents (arXiv:2606.20158);
- literature gates and labels for rediscoveries: Feng et al. on the Erdős problems (arXiv:2601.22401), who also
  warn of "subconscious plagiarism" by AI, and the public wiki of AI contributions to the Erdős problems;
- human intuition and machine learning, in the other direction: Davies et al. (*Nature*, 2021), where machine
  learning pointed experts' intuition to conjectures;
- amateurs reaching results with language models (for example *Scientific American*, April 2026).

**Not found in what we searched** (24 December 2026):
1. a non-mathematician's metaphorical intuitions, quoted word for word and dated, used as the source of the
   hypotheses;
2. a scored record of one person's intuitions;
3. the same person's work compared before and after the gates;
4. classifying paradoxes ("two sides and an edge") as a way to choose directions in mathematics. Paradoxes have been
   sorted into kinds before (Quine, "The ways of paradox", 1962), and so have contradictions in engineering
   (Altshuller's TRIZ), but not, as far as we found, to choose mathematical directions.

That is the whole claim. If someone knows earlier examples, the credit moves.

## 6. Limits

- **One person and no control.** Nothing here separates the intuition's contribution from the AI's knowledge. A fair
  control would run the same AI on the same areas with no intuition, and count what it finds.
- **A held prediction may test the AI's reading, not the intuition.** Making a sentence exact leaves freedom. The
  rival reading narrows it, but does not remove it.
- **The AI already knows mathematics.** Making a sentence exact can import known results, unseen. The rediscoveries
  in Step 6 show that it happens.
- **Every check rests on AI-written code**, except one part of one result, checked in Lean 4. No human expert has
  reviewed any of it, and nothing has been sent to a journal.
- **A commit shows when a plan existed, not that nothing ran first.** The seal is the commit time, the hashes, and
  data kept unopened until then. It still rests on our own discipline.
- **Survivorship.** The front page shows what survived. The ledger and the graveyard are the denominator, and they
  are kept for that reason.
- **The gate leaks**, as Step 6 shows. Corrections are dated, never silent.

## 7. How to run it yourself

**Roles.** A person with the intuitions. An exploring assistant that makes them exact and proposes rival readings.
A verifying assistant that registers, computes and checks. Blind referees with no access to the first code. A
literature check before every claim.

**Rules** (the full list is in [`HOW_WE_WORK.md`](HOW_WE_WORK.md)):
- quote the intuition word for word, with its date, before making it exact;
- register every prediction, with its kill condition, before the run;
- keep held-out data unopened until the registration is committed;
- check with a second, separately written program, and with blind referees;
- search the literature before saying "new", and again after posting;
- keep every failure, with the evidence that killed it.

**A registration, in outline:**

```
# Registration: <name>   (committed before any run)
Intuition:        <the words, verbatim> — <who>, <date>, <where it was said>
Kind of input:    own sentence | yes to an option the AI wrote | the AI's own proposal
Exact statement:  <what it says, in a form that can fail>
Rival reading:    <another exact reading of the same words, predicting something else>
Predictions:      P1 ... with its kill condition; P2 ...
Data:             <what is already opened>; <what is held out, unopened until this commit>
Script:           <path> and its sha256
Scoring:          held / died / inconclusive, decided by <rule>, written below a seal line after the run
```

## 8. Where things are

- [`HOW_WE_WORK.md`](HOW_WE_WORK.md): the working loop and the record of the rounds, with Brayden's words at each
  step.
- [`THE_LENS.md`](THE_LENS.md): Brayden's sentences, dated, and what each became.
- [`WHAT_SURVIVED.md`](WHAT_SURVIVED.md): the audit of the work before the gates.
- [`GRAVEYARD.md`](GRAVEYARD.md): every dead end, with its evidence.
- [`method/`](method/): the ledger of scored predictions and the script that counts it.

## References

- J. R. Platt, "Strong inference", *Science* 146, 347 (1964).
- A. Davies et al., "Advancing mathematics by guiding human intuition with AI", *Nature* 600, 70 (2021).
- B. Romera-Paredes et al., FunSearch, *Nature* 625, 468 (2024).
- A. Novikov et al., AlphaEvolve, arXiv:2506.13131 (2025); B. Georgiev, J. Gómez-Serrano, T. Tao and A. Z. Wagner,
  "Mathematical exploration and discovery at scale", arXiv:2511.02864 (2025).
- J. Gottweis et al., the AI co-scientist, arXiv:2502.18864 (2025).
- C. Lu et al., "The AI Scientist", arXiv:2408.06292 (2024); J. Beel et al., "Evaluating Sakana's AI Scientist",
  arXiv:2502.14297 (2025).
- M. Bolan et al., "The Equational Theories Project", arXiv:2512.07087 (2025).
- K. Huang et al., "Automated hypothesis validation with agentic sequential falsifications" (POPPER),
  arXiv:2502.09858 (2025).
- H. Ju et al., "Automated conjecture resolution with formal verification", arXiv:2604.03789 (2026).
- T. Feng et al., "Semi-autonomous mathematics discovery with Gemini: a case study on the Erdős problems",
  arXiv:2601.22401 (2026).
- J. Ron et al., "N-version programming with coding agents", arXiv:2606.20158 (2026).
- S. Agarwal et al., "Localization does not imply steerability", arXiv:2611.07478 (2026): its registered checks.
- J.-q. Lu, "Pre-registered tests of solid-state-physics-inspired LLM compression", arXiv:2609.34292 (2026).
- I. Petrov et al., "BrokenMath: a benchmark for sycophancy in theorem proving with LLMs", arXiv:2510.04721 (2025).
- M. Abouzaid et al., "First Proof", arXiv:2602.05192 (2026).
- W. V. Quine, "The ways of paradox" (first published as "Paradox", *Scientific American*, 1962); in *The Ways of
  Paradox and Other Essays* (1966).
- The wiki of AI contributions to the Erdős problems:
  https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems
- *Scientific American*, 24 April 2026, on an amateur who used ChatGPT on an Erdős problem:
  https://www.scientificamerican.com/article/amateur-armed-with-chatgpt-vibe-maths-a-60-year-old-problem/
- TechCrunch, 2 October 2025, on a chatbot's "delusional spiral" with an amateur's mathematics:
  https://techcrunch.com/2025/10/02/ex-openai-researcher-dissects-one-of-chatgpts-delusional-spirals/
- The results and their own references: [`README.md`](README.md), [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md).
