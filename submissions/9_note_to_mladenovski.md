# Note to Toni Mladenovski: draft (first version)

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** draft for Brayden to send. Claude never sends it.
- Drafted 2026-12-24, at Brayden's request: "Draft a short note to the census author" and "Take the contact from the
  Zenodo record only; do not guess an address."
- It rests on two registered rounds, both on GitHub:
  - round 10 (`4ca6f7d` before the run, `d5bf7d5` after);
  - round 11 (`4621405` before the run, `e714480` after).
- It also rests on the census's §4.2, §4.3 and Figure 2.
- The distances from the hosted copy's figures were worked out on 2026-12-24 from round 11's committed log. They were
  not registered.

**To:** Toni Mladenovski, independent researcher, author of "A Reproducible Census of Rank-Two Mordell–Weil Lattice
Shapes for Elliptic Curves of Conductor Below 50,000" (v0.3.4, Zenodo, 23 November 2026).
- **No address on the Zenodo record.** Read on 2026-12-24 through Zenodo's public record data:
  - **The census's record** (doi:10.5281/zenodo.24484370). The DOI 10.5281/zenodo.24484369 is its concept DOI and
    resolves to it. It lists:
    - the author's name, "Independent researcher", and ORCID iD 0009-0009-8343-662X;
    - the census's GitHub repository, eit-orbitos/BSD_MW_RANK2_SHAPE_CENSUS_50000;
    - the dataset record, doi:10.5281/zenodo.24484435.
  - **The dataset record** lists the same name, affiliation and ORCID iD.
  - Neither record shows an email, and neither does the preprint's title page.
- **Do not guess an address.** The record points to two routes. Both are your call:
  - **The ORCID profile.** It shows an email only if its owner made one public.
  - **An issue on the GitHub repository.** An issue is public. It would put the squared-elongation reading on another
    person's page before Watkins has seen it.

**Subject:** Watkins's §6.4 figures, recomputed on Watkins's own population

**Attach:** nothing.

---

Dear Toni Mladenovski,

I read your census of rank-two Mordell–Weil shapes (v0.3.4, doi:10.5281/zenodo.24484370) with interest. In §4.3 you
note three things: Watkins's tails are heavier than yours; Watkins's figures differ between arXiv v2 and the hosted
copy; and the differences cannot be pinned on any one cause. With AI assistance, I recomputed the shapes on Watkins's
own population, and a guess we registered beforehand fits Watkins's figures. I thought you would want to know.

**What we did.** We drew 4,000 classes uniformly from the 2,143,079 of analytic rank two in the Stein–Watkins
prime-conductor tables. PARI/GP (ellrank, then ellsaturation) gave two independent points for 3,968 of them. We used
Watkins's coordinates, which are also yours.

**The fractions with y ≥ 1, 2, 4, 8 and 16:**
- true shapes: 89.1, 9.2, 0.1, 0 and 0%;
- Watkins, arXiv v2: 93.5, 35.4, 9.4, 1.7 and 0.2%;
- Watkins, hosted copy, as your census reports it: 93.5, 35.6, 9.7, 1.97 and 0.35%.

**The guess.** Before computing, we registered one guess: that the shapes were computed with the ratio of heights
where the ratio of lengths, its square root, belongs. The registered form replaces z by |z|·z, which keeps its angle
and squares its length, and then reduces again. On the same curves it gives 93.5, 35.4, 9.3, 1.5 and 0.1%.

**How close.** In standard errors at Watkins's fractions, the guess is:
- +0.1, 0.0, −0.2, −1.2 and −1.4 from the arXiv v2 figures;
- +0.1, −0.2, −0.9, −2.3 and −2.7 from the hosted figures.

All ten distances are inside the three-standard-error margin we registered, which was set against the arXiv figures.
The far tail fits those better. The true shapes are about 35 standard errors away at y ≥ 2, under either version. Only
Watkins can say what the program did.

**What follows for your Figure 2.** If this reading is right, your Figure 2 sets Watkins's figures against true shapes.
On true shapes, Watkins's population is rounder than yours: 9.2% with y ≥ 2, against your 21.0% (22.7% with one curve
per class). The populations still differ: prime conductors below 10^10 against every conductor below 50,000. So this
says nothing about which law either follows.

**Two questions:**
1. Have you seen the figures as printed in Experimental Mathematics 17 (2008)? Your census leaves open which version
   the journal matches, and that decides which set a comparison should use.
2. Do you know how to reach Mark Watkins? The University of Sydney pages we tried for Watkins returned "not found" on
   23 December. The hosted copy your census cites did the same on 24 December.

The registration, scripts and logs are on one page. The work was done with AI help (Claude Code) and has not been
reviewed by anyone:
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/lab/mordell_weil_shapes/registered/REGISTERED_2026-12-23_the_squared_lead.md

With thanks for keeping the two versions apart, which made the second comparison possible,
Brayden Ross Sanders

---

**What each sentence rests on** (so you can answer a follow-up yourself):

| claim | where |
|---|---|
| your §4.3: tails heavier than yours, the two versions differ, no single cause | census v0.3.4, §4.3 (page 6) and Figure 2 (page 5); read 2026-12-24 in the PDF on the Zenodo record |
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
| Sydney pages "not found"; the hosted copy 404 | 2026-12-23 (see `6_email_to_watkins.md`, **To**); the hosted copy, 2026-12-24 |

**Before sending:**
- [ ] Choose the route (see **To**). If it goes as a GitHub issue, it is public: read it once as a public post, and
      decide whether Watkins should hear first.
- [ ] Read it aloud once, and change anything that does not sound like you.
- [ ] Open the link and check that the page displays.
- [ ] If a reply comes, save it (or a note of what was said) with the date. If it brings Watkins's address, that goes
      into `6_email_to_watkins.md`.
