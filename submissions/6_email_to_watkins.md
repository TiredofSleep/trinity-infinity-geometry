# Email to Mark Watkins: final draft

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Note added 2026-12-24, after drafting: two versions of Watkins's figures.**
- The figures this letter calls "your figures" (35.4, 9.4, 1.7 and 0.2% with y ≥ 2, 4, 8 and 16) are those of arXiv
  math/0608766v2, the version rounds 10 and 11 read.
- Mladenovski's census (Zenodo, doi:10.5281/zenodo.24484370, §4.3 and Figure 2) reports that Watkins's self-hosted
  copy prints 35.6, 9.7, 1.97 and 0.35%. The census noticed the difference first. That copy returned "not found" on
  2026-12-24, so it has not been checked here.
- Against the hosted figures, round 11's registered form sits +0.1, −0.2, −0.9, −2.3 and −2.7 standard errors away at
  y ≥ 1, 2, 4, 8 and 16. Against arXiv v2 it sits +0.1, +0.0, −0.2, −1.2 and −1.4.
  - Both are inside the three-standard-error margin registered for round 11.
  - Against the hosted figures, though, the far tail is looser than "within sampling error" suggests.
- Which version the journal printed is not known here. The distances from the hosted figures were worked out on
  2026-12-24 from round 11's committed log, and were not registered.

**Status:** ready for the author to send from the author's own email. Claude never sends it.
- Drafted 2026-12-23, at the author's request: "do watkins too, it's related to this zip".
- Updated the same day after round 11, which the author asked for ("chase the lead"). It was registered and pushed
  before the run (`4621405`).
- It rests on two registered rounds:
  - **Round 10** (`4ca6f7d` before the run, `d5bf7d5` after it, 24 November 2026). The true shapes of his population
    do not give his figures.
  - **Round 11** (23 December 2026). The same shapes, computed with heights used as lengths, give his figures.
- Every number below was checked against the committed logs on 2026-12-23.
- It links round 11's page, `lab/mordell_weil_shapes/registered/REGISTERED_2026-12-23_the_squared_lead.md`. That
  page holds the table, the predictions, the outcome, and links to round 10's page, the scripts and the logs.

**To:** Mark Watkins, Computational Algebra Group (the Magma group), School of Mathematics and Statistics, University
of Sydney. He wrote "Some heuristics about elliptic curves", *Experimental Mathematics* 17 (2008), 105–125
(doi 10.1080/10586458.2008.10129019; arXiv math/0608766).
- **The address is not settled yet.** On 2026-12-23:
  - his old home page (magma.maths.usyd.edu.au/~watkins/) and the University's staff page for him both returned
    "not found";
  - his name did not appear on the School's member list.
- Look for a current address on the Computational Algebra Group's members page, or in the University of Sydney's
  directory. Do not guess it.
- If no personal address can be found, the last resort is the Magma group's general address, on
  magma.maths.usyd.edu.au/magma/contact/, with a line asking that it be passed to him.

**Subject:** A question about the rank-2 shapes in §6.4 of "Some heuristics about elliptic curves"

---

Dear Dr Watkins,

I am an amateur who has been studying, with AI assistance, the shapes of the Mordell–Weil lattices of rank-2
elliptic curves. Section 6.4 of your "Some heuristics about elliptic curves" is the first place we found the question
asked. We set out to reproduce its figures on your own population, and we expected to. The true shapes do not give
them, but one slip in computing the shapes does, and I would be grateful to know whether that is what happened.

We drew 4,000 classes uniformly from the 2,143,079 of analytic rank 2 in the Stein–Watkins prime-conductor tables.
We found generators with PARI/GP (ellrank, then ellsaturation) and got two independent points for 3,968 of them. We
used your coordinates:
- the point of smallest height is the unit vector;
- the other generator is reduced into the fundamental domain with 0 ≤ x ≤ 1/2;
- the pairing is (ĥ(P+Q) − ĥ(P) − ĥ(Q))/2.

With y at least 1, 2, 4, 8 and 16 we find 89.1%, 9.2% (± 0.5%), 0.1%, 0 and 0. Your figures are 93.5%, 35.4%,
9.4%, 1.7% and 0.2%. The largest y among 5,957 curves in three bands between 10^7 and 10^10 is 5.95. In every band
we sampled, from below 5·10^5 to near 10^10, the share with y ≥ 2 is between 8% and 10%. If these numbers are
right, your conclusion that the lattices are rounder than the uniform law holds even more strongly.

Three checks:
- Below 5·10^5 the tables hold exactly the 1,052 rank-2 curves of prime conductor in Cremona's tables. Our shapes
  agree with those from his tabulated generators to 4·10^-16.
- With our regulators, the BSD formula gives an analytic order of Sha that is a perfect square for 220 of 220
  curves, with conductors up to 10^10.
- Doubling or halving the off-diagonal term gives 10.1% or 9.4% with y ≥ 2, so a factor of 2 there is not the cause.

The lean of x toward 1/2 in your Table 1 does appear in Cremona's tables over all conductors (the tenths rise from
0.087 to about 0.103), but not in our prime-conductor sample.

We then tested one guess, registered before the run. The guess is that the shapes were computed with the ratio of
heights ĥ(Q)/ĥ(P) where the ratio of lengths, its square root, belongs. Both forms of it that we registered give your
five figures within sampling error. The plainer form keeps x = b/a and takes y = √((c/a)² − x²) instead of
√(c/a − x²), for a reduced height matrix [[a, b], [b, c]]. On the same 3,968 curves it gives 93.8%, 36.2%, 9.5%,
1.5% and 0.1%. As we saw only after the run, it also gives the lean of x toward 1/2 in your Table 1 (a chi-square of
12.5 on 9 degrees of freedom), which the true shapes do not show.

We registered every prediction before computing. The whole case, with scripts and logs, is on one page. It was
drafted with AI help and has not been reviewed by anyone:
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/lab/mordell_weil_shapes/registered/REGISTERED_2026-12-23_the_squared_lead.md

Could you tell me whether this is what happened, or do you see a mistake on our side? Even a one-line answer would
help me a great deal.

With thanks and respect,
Brayden Ross Sanders
Hot Springs, Arkansas

---

**What each sentence rests on** (so you can answer a follow-up yourself):

| claim | status | where |
|---|---|---|
| his population is the 2 143 079 classes of analytic rank 2 in the Stein–Watkins prime tables | counted from the tables p.00 to p.99; the count equals his. Recounted on 23 December from a fresh download: the log is byte-identical | `watkins_sample.log`, `watkins_squared_sample.log` |
| 89.1%, 9.2% ± 0.5%, 0.1%, 0, 0 | measured: 4 000 classes drawn uniformly (seed 20261124), 3 968 with two independent points. If all 32 failures were thin, the share would be 9.9%. Round 11 reproduced every stratum exactly | `watkins_round.log` (W1 on line 10, the shares on line 29); `watkins_after.log` (y ≥ 1); `watkins_squared.log` (R0) |
| largest y 5.95 among 5 957 curves | measured in strata B, C and D (10⁷ to 10⁸, 9 × 10⁸ to 10⁹, 9.9 × 10⁹ to 10¹⁰) | round 10's page, Outcome |
| between 8% and 10% in every band | measured: A 10.1%, B 8.2%, C 8.7%, D 9.8% | `watkins_round.log`, lines 11–14 |
| exactly Cremona's 1 052 curves below 5 × 10⁵; shapes agree to 4 × 10⁻¹⁶ | check W0, passed (largest difference 4.44 × 10⁻¹⁶) | `watkins_round.log`, line 7 |
| BSD: a perfect square for 220 of 220 | measured: 200 at random from U (conductors 922 619 to 9 997 557 067), plus 10 at random and the 10 thinnest near 10¹⁰. A sublattice of index k would divide the value by k² | `watkins_bsd_check.log`, `watkins_after.log` |
| doubling or halving the off-diagonal: 10.1%, 9.4% | measured on U | `watkins_after.log` |
| the lean of x: in Cremona's tables, not in U | measured: Cremona, every conductor, 258 819 curves with y ≥ 1, 0.087 rising to about 0.103 (his 0.090 to 0.105); U runs 0.107 to 0.093, standard error about 0.005 | `watkins_compare.log`, `watkins_after.log` |
| the guess was registered before the run, in two forms | `4621405`, pushed before any shape was computed. The primary form, z′ = \|z\|·z (angle kept), carried the decisive criterion; the plainer form (x kept) was registered with no criterion | round 11's page, "Transforms" and "Predictions" |
| both forms give his five figures within sampling error | measured. Primary: 93.5%, 35.4%, 9.3%, 1.5%, 0.1% (at most 1.4 s.e. from his). Plainer: 93.8%, 36.2%, 9.5%, 1.5%, 0.1% (at most 1.2 s.e.) | `watkins_squared.log` |
| the plainer form also gives his Table 1 | **read after the run, not registered.** Chi-square 12.5 on 9 d.f. (p = 0.19); the true shapes give 22.9 (p = 0.006), and the primary form leans too far (113.6) | `watkins_squared.log`; round 11's page, "Read after the run" |
| his coordinates and his values for the uniform law (95.5% with y ≥ 1, a 1/Y tail) | read in §6.4 on 2026-11-24 | round 10's page, "Read after the run" |

**Before sending:**
- [ ] Read it aloud once and change anything that does not sound like you.
- [ ] Find his current address (see **To** above). Do not guess it.
- [ ] Open the link and check that the page displays.
- [ ] Keep it to one link, with no attachments.
- [ ] Order: it does not depend on the other emails, so it can go whenever you like.
- [ ] If a reply comes, save it (or a note of what he said) with the date. A reply from a named expert is one of the
      outside gates in the grounding rule.
