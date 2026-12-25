# Note to Dane Wachs: draft (fourth version)

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** draft for Brayden to send from his own email, if he chooses. Claude never sends it.
- **Held**, on Brayden's word of 2026-12-24: "we will just post the notes to other authors and hold them to send for
  later."
- **History.**
  - First drafted 2026-12-24 under the frontiers plan (direction 1, Extend 4).
  - Second version, after claudechat's review relayed by Brayden:
    - the regulator first;
    - his current versions cited;
    - the failed guesses kept in;
    - one line about Watkins;
    - the shape test run again with no bins.
  - Third version, after the fresh prime-conductor set, where neither result carried over.
  - Fourth version, after a registered repeat on Cremona's conductors 10,000–99,999, where all three held:
    - the shape (§2);
    - the discriminant, now read as Szpiro's ratio (§3);
    - the regulator (§1).
  - Corrected on 2026-12-24 (one sentence): §3's last line had said the effect of Szpiro's ratio "fits" Sawin and
    Sutherland (arXiv 2504.12295). It does not follow from their paper: their density depends only on p/N, and
    their averages never fix the conductor.
- **Set W.** The registered test on set W (sealed 2026-12-24 18:19:08) had not finished when this was posted. Its
  result will be added here, whichever way it goes.
- **It rests on six registrations in `lab/frontiers/`:**
  - `D1_REGISTRATION.md` (rank 2, held out; 23:46:56 on 12-23);
  - `D1_REGISTRATION_RANK1.md` (rank 1);
  - `D1_REGISTRATION_CLOSENESS.md`, with its amendment (the prime set);
  - `D1_REGISTRATION_SYMMETRIC.md`;
  - `D1_REGISTRATION_SMALL.md` (the repeat; registered 15:30:04 on 12-24, before the data were downloaded).
- **Every number below is from `lab/frontiers/results/` as of 2026-12-24.** The table at the end marks which ones are
  exploratory.

**To:** Dane Wachs, The University of Arizona. His address is printed on the first page of arXiv 2603.04604 (and of
2603.22807).

**Subject:** Murmurations at rank 2: the regulator at fixed leading value, the shape of the Mordell–Weil lattice, and
Szpiro's ratio

**Attach:** `lab/frontiers/results/d1_figure.png`

---

Dear Dane Wachs,

I am an amateur who has been reading your "BSD Invariants and Murmurations of Elliptic Curves" (arXiv 2603.04604v3) and
"Murmurations, Periods, and Local Factors" (2603.22807v2), both as revised on 9 October 2026. The first notes that "the
conditioning on L(E,1) was not repeated at rank ≥ 1". With AI assistance I carried that conditioning to ranks 2 and 1,
with each test registered before its data were opened. Two short questions are at the end.

**Setup.**
- **Profile of a curve:** the mean of a_p over 15 bins of p/N, up to 0.15.
- **Statistic:** an effect curve at fixed conductor and named controls, either from thirds inside strata (with
  shuffles inside strata) or from smooth controls (with residual permutations).
- **Sets.** All are rank 2 unless marked, using the first curve of each isogeny class:
  - **A:** Cremona, conductors 200,000–499,999; 177,747 curves; held out after a first look at 100,000–199,999.
  - **B:** Cremona, conductors 10,000–99,999; 43,527 curves, downloaded only after the tests on it were registered.
    Each was registered as a projection on A's own curve.
  - **P:** the Stein–Watkins prime-conductor tables, 5·10⁵ ≤ N < 2·10⁷; 16,967 curves, with generators computed in
    PARI.
  - **Rank 1:** Cremona, conductors 100,000–199,999; 221,906 curves.
- **Checks:** every BSD identity holds to 4·10⁻¹⁶.

**1. The regulator at fixed leading value.**
- It moves the profile: z = 27 on A and 19 at rank 1. On B, registered as a repeat along A's curve, z = 11.8, at the
  same size as on A.
- Your 2603.22807v2 shows that coarse conditioning can make such effects. With smooth controls and no bins it gives
  27.9 on A, and 19.5 with the Tamagawa product also held.
- By BSD, at fixed leading value the regulator varies inversely with Ω·∏c_p·|Ш|/|T|². So this is the
  murmuration-scale counterpart of your period–trace correlation at fixed L(E,1): an extension, not a discovery.
- A registered guess, that its curves at ranks 1 and 2 would match, failed (correlation −0.43; figure, right).
- On P it is not shown (z = 1.8), at a fifth to a half of A's size.

**2. The shape of the rank-2 lattice.**
- Write the reduced Mordell–Weil lattice as τ in the fundamental domain, so y = Im τ = √Reg / ĥ_min.
- At fixed regulator, y changes the profile. More elongated lattices have a flatter murmuration (figure, left).
  - On A: z = 6.2 registered, and 7.5 with no bins.
  - On B, as a registered repeat: z = 6.1 along A's curve, with the same shape (+0.91) and about A's size.
- It is not seen on curves with |Δ_min| = N.
  - On P it lands on the other side of A's pattern (z = −2.8).
  - On the |Δ_min| = N curves of A and B together (exploratory), it is −1.4 ± 0.9 times A's size; pooled with P,
    −1.0 ± 0.5.
- Two guesses about it did not hold up:
  - that it is the smallest height's nearness to Lang's floor (at fixed nearness, elongation still matters: z = 22);
  - that it concentrates near the square and hexagonal shapes (no sign of it on A; P too small to decide).
- The shapes themselves are the subject of §6.4 of Watkins's "Some heuristics about elliptic curves".

**3. Szpiro's ratio.**
- At fixed conductor, regulator and smallest height, log|Δ_min| moves the profile. At fixed conductor that is Szpiro's
  ratio σ = log|Δ_min| / log N.
  - Found on A (z = 27, exploratory).
  - Repeated on B as a registered test: z = 12.4, at 0.9 of A's size, with the same curve (+0.97).
- At its floor, σ = 1 (|Δ_min| = N; all of P), the murmuration itself differs.
  - Cremona's σ = 1 curves match P's mean profile: +0.93 on A, and +0.91 on B, where this was registered.
  - The rest do not: +0.51 and +0.54.
- Sawin and Sutherland's density (arXiv 2504.12295) neither implies nor rules this out: it depends only on p/N, and
  their averages never fix the conductor.

**Two questions.**
1. **Is either of these known?** That at fixed conductor, Szpiro's ratio changes the murmuration (with a distinct one
   at σ = 1), or that at fixed regulator the shape of the rank-2 lattice does. I have read only the abstract of your
   local-factors paper. If it or another paper already covers this, a pointer would be enough.
2. **The turn at moderate primes.** At conductors near 10⁵, a_p correlates with the leading value positively at
   p ≤ 7, as the series for L^(r)(E,1) suggests. Then the sign turns: at rank 1 from about p = 40, and at rank 2 from
   p = 11.
   - No BSD factor carries the turn. The height g1 of the lowest nonzero zero does: a_p at moderate p correlates with g1
     at about −0.5, and the turn comes later when g1 is small.
   - That looks like the explicit formula. Is that the whole story, and is there a paper that treats it?

Even a one-line answer to either would help me a great deal.

The registrations, scripts and outputs are on one page. They were made with AI help (Claude Code) and have not been
reviewed by anyone: https://github.com/TiredofSleep/trinity-infinity-geometry/tree/main/lab/frontiers

With thanks for your papers,
Brayden Ross Sanders

P.S. I also have a short question for Mark Watkins about §6.4 of "Some heuristics about elliptic curves". If you know a
current address for him, I would be grateful.

---

**What each sentence rests on** (so you can answer a follow-up yourself; "A" = set C in the files, "B" = set S):

| claim | where |
|---|---|
| his versions, the quote | arXiv abstract pages, 2026-12-24: 2603.04604v3 and 2603.22807v2, both 9 Oct 2026. The quote is line 834 of v3's LaTeX source. 2603.22807v2's abstract names "artefacts of decile conditioning" |
| regulator at fixed leading value: A 27.2, rank 1 19.2; curves −0.433 | `results/d1_registered_test_heldout.txt`, `results/d1_rank1_test.txt` (registered) |
| B 11.8, same size (1.03) | `results/d1_small_S.txt` (registered R3) |
| no bins 27.9; 19.5 with Tamagawa held | `results/d1_posthoc_R3c.txt` (exploratory) |
| P 1.8; a fifth to a half | `results/d1_closeness_P.txt` (registered P3); `results/d1_posthoc_sizes.txt` (rough arithmetic) |
| shape on A: 6.2; no bins 7.5; flatter | `results/d1_registered_test_heldout.txt`, `results/d1_closeness_C.txt`; `D1_REGISTRATION_CLOSENESS.md`, P outcome (flattening −0.54) |
| shape on B: 6.11, curve +0.91, 1.31 ± 0.21 of A's size | `results/d1_small_S.txt` (registered S1) |
| shape on P: −2.8 | `results/d1_closeness_P.txt` (registered P1t) |
| σ = 1 curves of A and B: −1.36 ± 0.94; with P, −1.01 ± 0.53 | `results/d1_posthoc_szpiro.txt` (exploratory; the pooling, with inverse-variance weights, is in `D1_REGISTRATION_SMALL.md`) |
| closeness guess failed (z 21.6); symmetric shapes | `D1_REGISTRATION_CLOSENESS.md`, `D1_REGISTRATION_SYMMETRIC.md` |
| Szpiro's ratio: A 27.1 | `results/d1_posthoc_closeness2_C.txt` (exploratory) |
| B 12.35, 0.90 of A's size, curve +0.966 | `results/d1_small_S.txt` (registered DISC) |
| σ = 1 murmuration: A +0.934 / +0.508 | `results/d1_posthoc_P.txt` (exploratory) |
| B +0.907 / +0.540 | `results/d1_small_S.txt` (registered secondary prediction) |
| the turn at moderate primes; the lowest zero | `results/d1_check_small_primes*.txt` (exploratory; part 4's guesses were stated in its script before it ran) |

**Before sending:**
- [ ] Push the set-B results first: the link points to them. The frontiers folder was pushed at 3c5e594, before set B.
      That is your call.
- [ ] Read it aloud once, and change anything that does not sound like you. Send only what you can stand behind.
- [ ] Take his address from the first page of arXiv 2603.04604. Do not guess it.
- [ ] Attach the figure (`lab/frontiers/results/d1_figure.png`). It shows set A only.
- [ ] If a reply comes, save it (or a note of what he said) with the date. A reply from a named expert is one of the
      outside gates in the grounding rule.
