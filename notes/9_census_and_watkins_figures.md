# Mladenovski's census and Watkins's §6.4 figures

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-12-24 as a draft letter, never sent. Later that day it became this plain note, with no addressee.*

**What it rests on.**
- **Rounds 10 and 11, both on GitHub:**
  - round 10 (`4ca6f7d` before the run, `d5bf7d5` after);
  - round 11 (`4621405` before the run, `e714480` after).
- **The census's §4.2, §4.3 and Figure 2.**
- **The distances from the hosted copy's figures** were worked out on 2026-12-24 from round 11's committed log. They
  were not registered.

---

**What the census found.** T. Mladenovski, "A Reproducible Census of Rank-Two Mordell–Weil Lattice Shapes for
Elliptic Curves of Conductor Below 50,000" (v0.3.4, Zenodo, 23 November 2026, doi:10.5281/zenodo.24484370). Its §4.3
notes three things:
- Watkins's tails are heavier than the census's own;
- Watkins's figures differ between arXiv v2 and the self-hosted copy;
- the differences cannot be pinned on any one cause.

**What was done here.** We recomputed the shapes on Watkins's own population, and a guess registered beforehand fits
Watkins's figures.
- **The sample.** We drew 4,000 classes uniformly from the 2,143,079 of analytic rank two in the Stein–Watkins
  prime-conductor tables. PARI/GP (ellrank, then ellsaturation) gave two independent points for 3,968 of them.
- **The coordinates** are Watkins's, which are also the census's.

**The fractions with y ≥ 1, 2, 4, 8 and 16:**
- true shapes: 89.1, 9.2, 0.1, 0 and 0%;
- Watkins, arXiv v2: 93.5, 35.4, 9.4, 1.7 and 0.2%;
- Watkins, hosted copy, as the census reports it: 93.5, 35.6, 9.7, 1.97 and 0.35%.

**The guess.** Before computing, we registered one guess: that the shapes were computed with the ratio of heights
where the ratio of lengths, its square root, belongs.
- The registered form replaces z by |z|·z, which keeps its angle and squares its length, and then reduces again.
- On the same curves it gives 93.5, 35.4, 9.3, 1.5 and 0.1%.

**How close.** In standard errors at Watkins's fractions, the guess is:
- +0.1, 0.0, −0.2, −1.2 and −1.4 from the arXiv v2 figures;
- +0.1, −0.2, −0.9, −2.3 and −2.7 from the hosted figures.

All ten distances are inside the three-standard-error margin we registered, which was set against the arXiv figures.
The far tail fits those better.

The true shapes are about 35 standard errors away at y ≥ 2, under either version. Only the program's author can say
what the program did.

**What follows for the census's Figure 2.**
- If this reading is right, the census's Figure 2 sets Watkins's figures against true shapes.
- On true shapes, Watkins's population is rounder than the census's: 9.2% with y ≥ 2, against the census's 21.0%
  (22.7% with one curve per class).
- The populations still differ: prime conductors below 10^10, against every conductor below 50,000. So this says
  nothing about which law either follows.

**Open question.** Which version of the figures did the journal print (*Experimental Mathematics* 17 (2008))? The
census leaves this open, and it decides which set of figures a comparison should use.

The registration, scripts and logs are on round 11's page:
[`REGISTERED_2026-12-23_the_squared_lead.md`](../lab/mordell_weil_shapes/registered/REGISTERED_2026-12-23_the_squared_lead.md).

---

**What each claim rests on:**

| claim | where |
|---|---|
| the census's §4.3: tails heavier than its own, the two versions differ, no single cause | census v0.3.4, §4.3 (page 6) and Figure 2 (page 5); read 2026-12-24 in the PDF on the Zenodo record |
| 4,000 classes from 2,143,079; 3,968 with two independent points | round 10, `watkins_round.log`; round 11, `watkins_squared.log` ("stratum U … n = 3968") |
| true shapes: 89.1, 9.2, 0.1, 0 and 0% | `watkins_squared.log`, row I. Round 11 reproduced round 10 exactly (check R0) |
| arXiv v2: 93.5, 35.4, 9.4, 1.7 and 0.2% | arXiv math/0608766, §6.4, the version rounds 10 and 11 read. The census gives the same figures for v2 |
| hosted copy: 93.5, 35.6, 9.7, 1.97 and 0.35% | **the census only** (Figure 2's labels, §4.3). The copy's address returned 404 on 2026-12-24, so we have not checked it |
| the guess and its form; 93.5, 35.4, 9.3, 1.5 and 0.1% | round 11's page ("Transforms", "Predictions"), pushed at `4621405` before any shape was computed; `watkins_squared.log`, row S |
| distances from arXiv v2: +0.1, 0.0, −0.2, −1.2, −1.4 | `watkins_squared.log`, row S |
| distances from the hosted figures: +0.1, −0.2, −0.9, −2.3, −2.7 | worked out 2026-12-24 from row S's fractions, which fix whole counts (3,711, 1,406, 369, 58 and 4 of 3,968). The same arithmetic gives the log's distances from arXiv v2 exactly. **Not registered** |
| the three-standard-error margin | round 11's page, R1 and R2 (set against the arXiv figures) |
| about 35 standard errors at y ≥ 2 | −34.5 from arXiv v2 (`watkins_squared.log`, row I); −34.8 from the hosted figures (same arithmetic, 2026-12-24) |
| 9.2% against 21.0% (22.7%) | ours: `watkins_squared.log`, row I. The census: §4.2 and Table 1 (20.9512% and 22.6729%) |
