# Murmurations at rank 2: the regulator at fixed leading value, the shape of the Mordell–Weil lattice, and Szpiro's ratio

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-12-24 as a draft letter, never sent. Later that day it became this plain note, with no addressee.*

**History, dated.**
- **First version** (2026-12-24), under the frontiers plan (direction 1, Extend 4).
- **Second version,** after claudechat's review relayed by Brayden:
  - the regulator first;
  - the papers' current versions cited;
  - the failed guesses kept in;
  - one line about Watkins;
  - the shape test run again with no bins.
- **Third version,** after the fresh prime-conductor set, where neither result carried over.
- **Fourth version,** after a registered repeat on Cremona's conductors 10,000–99,999, where all three held:
  - the shape (§2);
  - the discriminant, now read as Szpiro's ratio (§3);
  - the regulator (§1).
- **Corrected on 2026-12-24 (one sentence).** §3's last line had said the effect of Szpiro's ratio "fits" Sawin and
  Sutherland (arXiv 2504.12295). It does not follow from their paper: their density depends only on p/N, and their
  averages never fix the conductor.
- **Corrected on 2026-12-24, on conversion to a plain note.** The first open question had said only the abstract of
  Wachs's local-factors paper (arXiv 2603.22807v2) had been read. The frontier list records that it was read from its
  LaTeX the same day: it is rank 0 only, with no regulator and no rank 2.
- **Fifth version, after the registered test on set W** (sealed 2026-12-24 18:19:08, run once at 23:43). Where the
  shape effect lives came out NOT DECIDED; §4 gives the outcome.
- **Sixth version, after two registered tests on 2026-12-25** (sealed 17:14:54, run at 17:58 and 21:43): §5.

**What it rests on.**
- **The registrations in `lab/frontiers/`:**
  - `D1_REGISTRATION.md` (rank 2, held out; 23:46:56 on 12-23);
  - `D1_REGISTRATION_RANK1.md` (rank 1);
  - `D1_REGISTRATION_CLOSENESS.md`, with its amendment (the prime set);
  - `D1_REGISTRATION_SYMMETRIC.md`;
  - `D1_REGISTRATION_SMALL.md` (the repeat; registered 15:30:04 on 12-24, before the data were downloaded);
  - `D1_REGISTRATION_BADPRIMES.md` (set W; sealed 18:19:08 on 12-24, before any trace of W).
- **Every number below is from `lab/frontiers/results/` as of 2026-12-24.** The table at the end marks which ones are
  exploratory.

---

**Where it starts.** This extends Dane Wachs's two papers, both as revised on 9 October 2026:
- "BSD Invariants and Murmurations of Elliptic Curves" (arXiv 2603.04604v3);
- "Murmurations, Periods, and Local Factors" (arXiv 2603.22807v2).

The first notes that "the conditioning on L(E,1) was not repeated at rank ≥ 1". With AI assistance, that conditioning
was carried here to ranks 2 and 1, with each test registered before its data were opened.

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
  - **W:** the Stein–Watkins tables a.005–a.019, composite conductors 5·10⁵ ≤ N < 2·10⁶; 571,279 curves, each basis
    proved to generate the group modulo torsion. A selected set: the tables come from a search, not a census like
    Cremona's.
  - **Rank 1:** Cremona, conductors 100,000–199,999; 221,906 curves.
- **Checks:** every BSD identity holds to 4·10⁻¹⁶.
- **Figure:** [`d1_figure.png`](../lab/frontiers/results/d1_figure.png), set A only.

**1. The regulator at fixed leading value.**
- It moves the profile: z = 27 on A and 19 at rank 1. On B, registered as a repeat along A's curve, z = 11.8, at the
  same size as on A.
- Wachs's 2603.22807v2 shows that coarse conditioning can make such effects. With smooth controls and no bins the
  regulator's effect gives 27.9 on A, and 19.5 with the Tamagawa product also held.
- By BSD, at fixed leading value the regulator varies inversely with Ω·∏c_p·|Ш|/|T|². So this is the
  murmuration-scale counterpart of Wachs's period–trace correlation at fixed L(E,1): an extension, not a discovery.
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

**4. Where the shape effect lives (set W, registered).**
- **The hypothesis** (sent by Brayden on 2026-12-24): the shape effect lives where a generator sits off the identity
  component at some bad prime.
- **The test.** On W: the shape effect where some generator sits off the identity components (G1, 540,167 curves)
  minus where none does (G0, 31,112). It was registered before any trace of W, with a minimum size of half A's effect.
- **NOT DECIDED.** The gap is +1.23 ± 0.45 (z 2.7): shown, but not shown to reach the minimum. That is the outcome;
  W cannot settle the question.
- On W, G0 shows no effect (+0.03 ± 0.44); the opened sets had given −2.28. On G1 the shape effect is 1.26 ± 0.08
  times A's (z 15.8; recorded, not tested).
- **The effect falls as the bad-prime corrections take more of the naive height** (registered, z −7.6). The
  prediction as sent, that it grows, died.
- **Stripped lattice or corrections.** With the Tamagawa product held, W puts part of the effect in each: +1.71 ± 0.20
  and +1.24 ± 0.10. The sets disagree on that split. W's stripped slope is 2.4 sd above A's, and 3.7 sd below that of
  the first look at 100,000–199,999. So which piece carries it stays open.
- **W is a selected set.** Effect sizes on it may differ from Cremona's for that reason alone.

**5. Which lattice carries it, and which statistic shows it (2026-12-25, registered).**
- **The family test.** In Cremona's rank-2 isogeny classes whose curves do not all share one shape (23,011 classes,
  profile of a_p/√p): z 4.62 for the optimal curve, 0.60 for the class's roundest lattice, 4.52 for its thinnest.
  - So the effect sits in the thin lattice and the optimal curve, not in the round one. Why the optimal curve
    carries as much as the thinnest is not tested.
  - Brayden's two sentences about it, each a reply to a question the chat wrote, were "Roundest and thinnest are
    two sides of the coin, with optimal being the edge" and "zero is never truly reached". As the chat made them
    exact, they did not hold: two readings died, one was not decided.
- **Which statistic.** On fresh Stein–Watkins curves (tables a.020–a.024, conductors 2 to 2.5 million, 174,449
  curves whose a_p had never been computed), the shape effect at fixed conductor and regulator is there with
  a_p/√p (z 10.66) and with raw a_p (z 5.93). Dividing by √p shows it more clearly, as registered.
  - Conductor and regulator are held only coarsely (deciles and quintiles), and the bad primes are in the profile.

**Open questions.**
1. **Is either of these known?**
   - That at fixed conductor, Szpiro's ratio changes the murmuration, with a distinct one at σ = 1.
   - That at fixed regulator, the shape of the rank-2 lattice does.
   - Wachs's 2603.22807v2, read from its LaTeX, is rank 0 only and has neither; another paper might.
2. **The turn at moderate primes.** At conductors near 10⁵, a_p correlates with the leading value positively at
   p ≤ 7, as the series for L^(r)(E,1) suggests. Then the sign turns: at rank 1 from about p = 40, and at rank 2 from
   p = 11.
   - No BSD factor carries the turn. The height g1 of the lowest nonzero zero does: a_p at moderate p correlates with g1
     at about −0.5, and the turn comes later when g1 is small.
   - That looks like the explicit formula. Is that the whole story, and is there a paper that treats it?

The registrations, scripts and outputs are in [`lab/frontiers/`](../lab/frontiers/).

---

**What each claim rests on** (paths in `lab/frontiers/`; "A" = set C in the files, "B" = set S):

| claim | where |
|---|---|
| the papers' versions, the quote | arXiv abstract pages, 2026-12-24: 2603.04604v3 and 2603.22807v2, both 9 Oct 2026. The quote is line 834 of v3's LaTeX source. 2603.22807v2's abstract names "artefacts of decile conditioning"; it was also read from its LaTeX (`FRONTIERS.md`, "Literature, rechecked 2026-12-24") |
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
| Sawin and Sutherland neither imply nor rule out the Szpiro effect | arXiv 2504.12295v2, read 2026-12-24; `FRONTIERS.md`, "Two outside works checked" |
| W: NOT DECIDED, gap +1.23 ± 0.45; G0 +0.03; G1 1.26, z 15.8; falls, z −7.6; pieces +1.71 ± 0.20, +1.24 ± 0.10 | `D1_REGISTRATION_BADPRIMES.md` (its Outcome section), `results/d1w_test.txt` (registered; G0, G1 and the pieces recorded, no decision) |
| family test: optimal 4.62, roundest 0.60, thinnest 4.52 (23,011 classes) | `D1_REGISTRATION_FAMILY.md` (Outcome of Part A), `results/d1_family_test.txt` (registered) |
| set X: a_p/√p z 10.66, raw a_p z 5.93 (174,449 curves) | `D1_REGISTRATION_FAMILY.md` (Outcome of Part B), `results/d1x_test.txt` (registered) |
| the turn at moderate primes; the lowest zero | `results/d1_check_small_primes*.txt` (exploratory; part 4's guesses were stated in its script before it ran) |
