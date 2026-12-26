# Trinity Infinity Geometry

**Search terms:** elliptic curves, murmurations, Mordell-Weil lattice, rank two, regulator, canonical height,
Birch and Swinnerton-Dyer (BSD), Szpiro ratio, Tamagawa numbers, Cremona tables, Stein-Watkins database, LMFDB,
PARI/GP, exponential sums, Kloosterman sums, Airy moments, Sato-Tate, modular forms, Galois representations,
magic squares, OEIS, Steiner systems, magic sets, qudit magic states, T gate, Wigner negativity, Erdős problems,
flow cytometry panel design, pre-registration, negative results, reproducible research, paradoxes, mathematics
education.

**What this is.** An open notebook of mathematics made with AI. Brayden Ross Sanders steered the work. AI assistants
(Claude, in claude.ai and in Claude Code) wrote the proofs, the code and most of the text, and AI-written scripts
re-check every claim.
- **No human expert has reviewed any of it, and none of it has been sent to a journal.**
- **The one outside check is a proof checker:** the Lean 4 kernel accepts that the 16-observable set below is a
  magic set.
- **"New" means not found in the literature we could read.** Some results we found turned out to be known; they are
  credited.
- **What came before.** Before September 2026 this repository held two years of AI-assisted work on three
  composition tables. An audit found that none of its specific results survived, and it is archived with the evidence
  ([`WHAT_SURVIVED.md`](WHAT_SURVIVED.md)).
- **The rules since:** predictions committed before each run, a second, separately written check, and every
  failure kept.
- **The method is the main thing we have to offer.** A non-mathematician's intuitions, quoted and dated, are made
  exact by AI and held to registered tests: [`THE_METHOD.md`](THE_METHOD.md), with its scored record, what in it is
  known and what we did not find elsewhere, and its limits.

## Results made with AI, listed honestly

Eight results: five with proofs, two measurements on data, and one check of another project's proofs. Each links to
its proof or its registered test, and to a script that re-checks it.

1. **Small genuine magic sets for every odd number of qubits** (quantum contextuality).
   - On n qubits they use 3n + 1 observables. At five qubits that is 16, fewer than any five-qubit set listed by
     Trandafir, Lisoněk and Cabello (*PRL* 129, 200401, 2022), whose smallest have 26, or 27 among vertex-transitive
     sets.
   - That compares listed examples, not proven minima. Their exhaustive search covered only sets in which every
     observable lies in four contexts of four or five observables. The graph star lies outside that class: its
     observables lie in two or four contexts, and its contexts have six. It is not vertex-transitive either, which
     is what their closing challenge asks for, so it does not answer that challenge.
   - Among genuine sets that hide no smaller contradiction, 16 is the minimum at five qubits (our own search).
   - *Status:* proved; the minimum is computer-assisted. The Lean 4 kernel checks that the 16-observable set is a
     magic set.
   - [The theorem](towers/binary_magic/magic_sets/THEOREM.md) · [the lower bound](towers/binary_magic/magic_sets/LOWER_BOUND.md)
2. **The determinant of MATLAB's odd magic squares, in closed form** (linear algebra).
   - For odd n, det magic(n) = (−1)^((n−1)/2) · n^(n−1) · (n² + 1)/2 · ∏_O (n^|O| − (−1)^|O|). Here O runs over the
     orbits of k ↦ 2k on the nonzero residues mod n.
   - So magic(n) is never singular, and n^(n−1) divides its determinant, as OEIS A160523 records was observed in 2015.
   - Also: every pandiagonal 5 × 5 magic square is invertible.
   - *Status:* proved, and checked exactly for every odd n up to 101. Four papers on regular magic squares of odd
     order are still unread.
   - [The note](towers/binary_magic/void_lens/paper/magic_det.tex) · [`NOVELTY.md`](towers/binary_magic/NOVELTY.md)
3. **The best diagonal magic states of one qudit, at 5 and 7 levels** (qudit quantum computing).
   - At 7 levels the T gate's state has the largest Wigner negativity of all diagonal states. That answers Feng and
     Luo's open question there.
   - At 5 levels the optimum is one orbit of 500 states, the states Feng and Luo found.
   - These are optima among diagonal states only. The most magic five-level state of all is not diagonal: it is
     Jain and Prakash's (mana 0.7483, against 0.6819 for the diagonal optimum). Mittermeier proved it the maximum
     over all states, pure or mixed (Zenodo, 20 December 2026). That maximum is also attained by exactly 500
     states; they are not these.
   - At 5, 11, 17, 23, 29, 31, 37 and 43, explicit diagonal states beat the T gate. At 13 and 19 searches found none.
   - *Status:* computer-assisted proofs at 5 and 7, each done twice by separately written programs: one with its own
     interval arithmetic, one in Arb's ball arithmetic. Both reproduce Li and Luo's theorem at 3.
   - [Rounds 29 to 33](towers/seven_levels/PREREG.md) · [the program](towers/seven_levels/diagonal_optimum/)
4. **The exact magic of algebraic qudit states** (magic-state resource theory, number theory).
   - A cubic-phase state's Wigner function is a Walsh spectrum, so no cubic-phase state reaches the negativity
     ceiling.
   - On three qudits the norm state's Wigner values are Kloosterman sums. So its negativity is exact, and it tends to
     8/(3π) of the ceiling.
   - The oscillator states' magic follows the Sato–Tate law, with exact moments that carry modular forms.
   - *Status:* proved, except one count in a fifth moment, which is measured.
     - The flat profile was known (Alltop 1980; Damski et al. 2026). The mechanism is close kin to Gurevich and
       Hadani's.
     - Later, Mittermeier (Zenodo, 20 December 2026) proved, for one qudit's torus-fixed states, the law measured
       here in November: Kloosterman Wigner values, the semicircle law by Katz's theorem, and the 8/(3π) limit.
     - A draft paper, not submitted, is in [`towers/seven_levels/paper/`](towers/seven_levels/paper/README.md).
   - [The norm state](towers/seven_levels/NORM_STATE.md) · [the torus moments](towers/seven_levels/TORUS_MOMENTS.md)
5. **The determinants of the Airy moments** (arithmetic geometry).
   - For odd n the cubic {x₁ + ⋯ + x_n = x₁³ + ⋯ + x_n³ = 0} splits into pieces V_k, one for each odd k ≤ n.
   - **Theorem 8:** det V_k = (p/A_k). Here A_k is the product of the odd numbers up to k, with each multiple of 3
     divided by 3 once. That is the shape Yun proved for the Kloosterman moments, with the 3 taken out.
   - The same count of nodes gives the conductors. With Livné's criterion, the pieces at 11 and 15 are CM newforms of
     levels 1155 and 3003.
   - *Status:* proved, and each computable step is checked; no one outside has read the proof.
     - The piece at 7 is Chênevert's 2008 theorem, which we rediscovered, on cubics Livné introduced in 1987.
     - The local input at primes from 5 up is in Chuang's 2026 thesis.
   - [The proof](towers/seven_levels/DETERMINANTS.md) · [the counts](towers/seven_levels/COIN_AT_FIVE.md)
6. **Watkins's figures for the shapes of rank-2 Mordell–Weil lattices** (elliptic curves).
   - On Watkins's own population, the true shapes give 9.2% of lattices with elongation y ≥ 2. §6.4 of Watkins's
     "Some heuristics about elliptic curves" prints 35.4%.
   - Computing the shapes with canonical heights used as lengths reproduces the five figures printed in the paper's
     arXiv version, to within 1.4 standard errors.
   - *Status:* a prediction registered before any shape was computed, and it held. Only Watkins could confirm what the
     original program did. Mladenovski's 2026 census saw the difference and named no cause.
   - [Rounds 10 and 11](lab/mordell_weil_shapes/README.md) · [the note](notes/6_watkins_6_4_figures.md)
7. **Rank-2 murmurations depend on more than the conductor** (elliptic curves).
   - At fixed conductor and regulator, the shape of the Mordell–Weil lattice changes the murmuration profile.
   - At fixed conductor, Szpiro's ratio changes it too.
   - Both held again, registered in advance, on a second range of Cremona's tables.
   - *Status:* measured, not proved, and limited.
     - On the Stein–Watkins prime-conductor curves the shape effect went the other way.
     - On fresh Stein–Watkins curves of composite conductor the shape effect was present on one set (recorded, not
       tested). On another, at conductors 2 to 2.5 million, it held when registered in advance, with each a_p divided
       by √p. A registered test of where the effect lives came out not decided.
     - It may be known. The regulator's effect extends Wachs's work and is not claimed as new.
   - [The registrations](lab/frontiers/FRONTIERS.md) · [the note](notes/7_rank2_murmurations.md)
8. **A check of someone else's result: Erdős problem #1186** (combinatorics).
   - An independent re-check of the Theorem B certificates in Quana Labs' project (Chandler Snively), for L = 32 to
     512. It was written from the manuscript's text alone.
   - All pass.
   - *Status:* the checker is also a Claude model, and no human has checked it.
   - [The note](notes/8_erdos_1186_recheck.md)

About a dozen smaller results are in [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md), each labelled by how firmly it stands,
with the known results we re-derived and credited. Every failure is in [`GRAVEYARD.md`](GRAVEYARD.md).

**If you can use any of this,** use it.
- Text is under CC BY-SA 4.0 and code under GPL-3.0-or-later ([`LICENSE`](LICENSE)). Both need attribution.
- The exceptions are [`orthojump/`](orthojump/README.md), whose rights are all reserved, and
  [`lab/coherence_router/`](lab/coherence_router/README.md), which is non-commercial.
- Errors can be reported as GitHub issues. Corrections are kept and dated.

**Where things are:**

| folder | what it holds |
|---|---|
| [`towers/`](towers/README.md) | most of the results above, each floor starting from the base |
| [`base/`](base/README.md), [`coin/`](coin/README.md) | the teaching frame: the integers 0–9 as shapes, and paradoxes as coins |
| [`lab/`](lab/) | registered tests on elliptic-curve data, side strands, and fenced readings (its `coherence_router/` folder is non-commercial) |
| [`notes/`](notes/README.md) | plain notes on other authors' work, never sent |
| [`orthojump/`](orthojump/README.md) | a closed side project on flow cytometry panels, all rights reserved |
| [`GRAVEYARD.md`](GRAVEYARD.md), [`graveyard/`](graveyard/) | what failed, with the evidence that killed it |
| [`THE_METHOD.md`](THE_METHOD.md), [`method/`](method/) | the method, and the ledger of every scored prediction |
| [`docs/`](docs/) | the website |

**Find it by field:**

| field | where |
|---|---|
| quantum contextuality: magic sets of observables | [`towers/binary_magic/magic_sets/`](towers/binary_magic/magic_sets/THEOREM.md) |
| quantum information: magic states, Wigner negativity, qudits, the qudit T gate | [`towers/seven_levels/`](towers/seven_levels/README.md), [`NORM_STATE.md`](towers/seven_levels/NORM_STATE.md), [`TORUS_MOMENTS.md`](towers/seven_levels/TORUS_MOMENTS.md), [`PREREG.md`](towers/seven_levels/PREREG.md) (rounds 29 to 33) |
| arithmetic geometry: the Airy moments, their Galois representations, CM newforms | [`DETERMINANTS.md`](towers/seven_levels/DETERMINANTS.md), [`COIN_AT_FIVE.md`](towers/seven_levels/COIN_AT_FIVE.md) |
| elliptic curves: Mordell–Weil lattice shapes, Watkins's figures, rank-2 murmurations | [`lab/mordell_weil_shapes/`](lab/mordell_weil_shapes/README.md), [`lab/frontiers/`](lab/frontiers/FRONTIERS.md) |
| number theory: Kloosterman sums, Sato–Tate, repeating decimals | [`towers/seven_levels/NORM_STATE.md`](towers/seven_levels/NORM_STATE.md), [`base/SEVENTHS.md`](base/SEVENTHS.md) |
| number theory: primes, the sieve, Mertens' theorem, the explicit formula, Frobenius angles | [`towers/THE_STAIRCASE.md`](towers/THE_STAIRCASE.md) |
| quantum chaos and the Weil representation | [`towers/seven_levels/TORUS_MOMENTS.md`](towers/seven_levels/TORUS_MOMENTS.md), seven levels §9 and §13 |
| finite fields and signal design: Walsh spectra, bent functions, cubic forms | seven levels §14, [`cubic_magic.py`](towers/seven_levels/cubic_magic.py) |
| linear algebra: determinants of magic squares | [`towers/binary_magic/void_lens/`](towers/binary_magic/void_lens/README.md) |
| universal algebra: equational laws, Steiner triple systems | [`towers/laws_of_a_table/`](towers/laws_of_a_table/README.md) |
| combinatorics: Erdős problem #1186, a check of another project's certificates | [`notes/8_erdos_1186_recheck.md`](notes/8_erdos_1186_recheck.md) |
| geometry: energy, the Platonic solids, the dodecahedron | [`THE_LENS.md`](THE_LENS.md), [`base/SYMMETRY_AND_ENERGY.md`](base/SYMMETRY_AND_ENERGY.md) |
| flow cytometry and single-cell panel design (closed side project) | [`orthojump/`](orthojump/README.md) |
| dynamical systems: telling chaos from oscillation in a time series (a teaching tool; its classifier test failed) | [`lab/coherence_router/`](lab/coherence_router/README.md) |
| mathematics education: the base, the towers, the coin | [`base/`](base/README.md), [`towers/`](towers/README.md), [`coin/`](coin/README.md) |
| fenced: physics and biology readings, each with its test | [`lab/FENCED_READINGS.md`](lab/FENCED_READINGS.md), [`lab/genetic_code/`](lab/genetic_code/README.md) |

**How the work keeps producing, and stays honest:** [`HOW_WE_WORK.md`](HOW_WE_WORK.md). The method as a whole,
with its record and its limits: [`THE_METHOD.md`](THE_METHOD.md).
- One loop: an intuition, predictions written before anything runs, a second, separately written check, a
  literature gate, and a graveyard for what fails.
- It runs from a child's hands to the research frontier, and across about a dozen fields.
- It runs on its own past too. The archived J series was read again on 2026-10-25. Nine pages came into
  the towers and the coin, two of them small new results, and every error found is kept with its
  counterexample ([`graveyard/j_series_reread/`](graveyard/j_series_reread/README.md)).

---

## The idea

> *Theory of Nothing is the closest there will ever be to Theory of Everything.* — Brayden Sanders, March 2026

**A new way to teach higher mathematics — by classifying its paradoxes, not resolving them.** The
base is the integers 0–9 read as shapes — the premise of the book
*[The Shape of Understanding](https://github.com/TiredofSleep/shape-of-understanding)*. Every shape of
the base points toward a **tower** of higher mathematics, climbing from something a child can build
with gumdrops and toothpicks to what a graduate student studies. And every shape, and every floor of
every tower, is a **coin**, with two sides and an edge.

![The base: the integers 0 to 9 as the shapes they are forced to take. 0 the void, 1 a point, 2 a segment, 3 a triangle, 4 a tetrahedron, 5 a tetrahedron with its centre, 6 an octahedron, 7 an octahedron with its centre, 8 a cube, 9 a cube with its centre.](figures/the_base.svg)

**The Theory of Nothing** is the author's own idea: *"you can't know everything, but what's missing looks the
same for every whole"* (June 2026). The work follows the author's focus, *"the nothings, the dead ends, the
paradox and its many angles"* (June 2026):
- **the nothings:** the void, 0, and the centres that 5, 7 and 9 are forced to fill
  ([`base/SEVEN_AND_NINE.md`](base/SEVEN_AND_NINE.md)); and the zeros, each paid for by a count or bought by a
  coincidence ([*A Ledger of Nothing*](towers/kernel_ledger/A_LEDGER_OF_NOTHING.md));
- **the dead ends:** every one kept, with the evidence that killed it ([`GRAVEYARD.md`](GRAVEYARD.md));
- **the paradox and its many angles:** the coin, two sides and an edge, with the paradoxes on the edges that
  are missing, √2 and *i* ([`coin/THE_COIN.md`](coin/THE_COIN.md)).

The whole lens, part by part, in the author's words: [`THE_LENS.md`](THE_LENS.md).

**Where to start**
- **The book** for learners: *[The Shape of Understanding](https://github.com/TiredofSleep/shape-of-understanding)*,
  and its companion unit on flips and paradoxes, *[Two Sides and an Edge](https://github.com/TiredofSleep/shape-of-understanding/blob/main/two_sides_and_an_edge.md)*.
- **The lens**: the author's lens in the author's own words, worked once on Dürer's magic square, and
  traced part by part to what it became: [`THE_LENS.md`](THE_LENS.md).
- **The coin**, the idea that runs through everything here: [`coin/THE_COIN.md`](coin/THE_COIN.md).
- **The towers**, floor by floor: [`towers/THE_TOWERS.md`](towers/THE_TOWERS.md).
- **What survived** when two years of AI-assisted research were audited — an essay:
  [`WHAT_SURVIVED.md`](WHAT_SURVIVED.md).
- **A Ledger of Nothing** — the Theory of Nothing applied to zeros: an essay on where they come from, paid for
  by a count or bought by a coincidence, from magic squares to molecules, with what is new fenced off from what
  is known: [`towers/kernel_ledger/A_LEDGER_OF_NOTHING.md`](towers/kernel_ledger/A_LEDGER_OF_NOTHING.md).

**Author:** Brayden Ross Sanders / 7SiTe LLC · Hot Springs, Arkansas ·
**License:** [CC BY-SA 4.0](LICENSE) for content, [GPL-3.0-or-later](LICENSE) for code, except
[`orthojump/`](orthojump/LICENSE) (all rights reserved) and [`lab/coherence_router/`](lab/coherence_router/LICENSE)
(non-commercial)

### Why towers on one base

Higher mathematics is usually met as a stack of separate courses — linear algebra, group theory,
topology, analysis — each with its own language, joined by nothing a student can see. Here it is
met as **towers standing on one base**. The base is small enough to hold in one hand. Each tower
starts on it, and a learner who can stand on the base can see where every tower goes.

It is seen through **two lenses**. The towers are the climb. The **coin** is what every floor turns
over. A *flip* is a move that, done twice, changes nothing: its two sides are what it swaps, and its
edge is what it leaves in place. The paradoxes live on the edges — √2, which no fraction reaches, and
*i*, which no real number is — and mathematics did not resolve them. It named them and classified
them. That is the method here.

## The coin — [`coin/`](coin/README.md)

The name is the author's own idea of a coin: *"every one is three. It is three as two"* — the
founding definition of Trinity Infinity Geometry (January 2026). A coin is two sides and an edge:
three things, seen as two.

![The coin: the numbers 0, ∞, 1, −1, i and −i at the six corners of an octahedron on the sphere of numbers. Three half-turns: z → −z keeps 0 and ∞ and swaps positive with negative; z → 1/z keeps 1 and −1 and swaps finite with infinite; z → −1/z does both at once and keeps i and −i. The centre, kept by all three, is not a number.](figures/the_coin.svg)

- **Three coins, one sphere.** The author's three coins — positive and negative, finite and
  infinite, real and imaginary — are the three half-turns of the sphere of numbers about the axes of
  one octahedron, whose corners are 0, ∞, 1, −1, *i* and −*i*. The first half-turn swaps positive and
  negative, and the second swaps finite and infinite. The third does both at once, and it keeps no
  real number: its edge is *i*, the edge the real line is missing.
- **Every flip splits things in two.** A flip that respects adding splits each thing into an edge
  part and a side part: real + imaginary, cos θ + *i* sin θ, symmetric + skew.
- **Missing edges are where the paradoxes live.** The book's keystone — *point toward it, measure off
  it, never stand on it* — holds there exactly.
- **Four kinds of paradox.** The author's own classification of paradoxes, with Ben Mayes (April
  2026), is read through the coin in [`coin/PARADOX_TYPES.md`](coin/PARADOX_TYPES.md). Insufficient
  coverage calls for a second lens, a missing invariant is a missing edge, and a self-referential
  paradox is a flip with no edge — the Liar, Russell and Cantor are one diagonal.

Start with [`coin/THE_COIN.md`](coin/THE_COIN.md).

## The base — [`base/`](base/README.md)

Read an integer as a configuration of points, and ask what shape it is forced to take. One rule —
the book's own, *the most symmetric arrangement* — realizes every integer from 0 to 9, each
uniquely: the void, a point, a segment, a triangle, a tetrahedron, a tetrahedron with its centre, an
octahedron, an octahedron with its centre, a cube, and a cube with its centre (pictured at the top of
this page).

From 4 on, each integer is a coin with a **flat face** (the most symmetric arrangement in the
plane: the square, the pentagon, …) and a **solid face** (the table). At 5, 7 and 9 the coin is
whether the centre is inhabited. Every solid symmetry group has only even orbits besides the centre,
so an odd count in a solid must stand on its centre. The flat face never does. Both faces are kept:
the book's 5 is the flat pentagon, the "break". Start with
[`base/THE_INTEGERS.md`](base/THE_INTEGERS.md), then [`base/SEVEN_AND_NINE.md`](base/SEVEN_AND_NINE.md).

## The towers — [`towers/`](towers/README.md)

| from the base | the tower | where it reaches | its coin: sides · **edge** |
|---|---|---|---|
| 1–4, the simplices | the **simplex tower** | probability; algebraic topology | cube · cross-polytope · **the simplex, its own dual** |
| 8, the cube · 6, the octahedron | the **cube** and **cross-polytope towers** — with the simplex, the only regular shapes in every dimension | binary codes; sparsity; regular polytopes | (the same coin: duality) |
| 8, the cube's algebra Cl(3) | the **Clifford tower** | spinors; Bott's eight-step clock | odd · even · **the even half, ℍ** |
| turning, *i* | the **number tower** ℝ → ℂ → ℍ → 𝕆 | Hurwitz: division ends at 𝕆 | ± imaginary · **the reals** |
| the most symmetric arrangement; the break at 5 | the **symmetry tower** | A₅ and the unsolvable quintic; the quaternions over the rotations; Lie groups | left · right · **the Platonic solids**; *q* · −*q* · **no edge** |
| 5, 7, 9 — the centred shapes | the **lattice tower** | Kepler's packing; E₈ and the Leech lattice | face-centred · body-centred · **the self-dual: ℤⁿ, E₈** |
| the tetrahedron's 1/3 | the **harmonic tower** | spherical harmonics; the shapes of atomic orbitals | + lobe · − lobe · **the node (the magic angle)** |
| counting versus measuring, √2 | the **real-number tower** | the real line; transcendence of *e* and π | below √2 · above · **√2, missing** |
| growing, *e* | the **growth tower** | the exponential map from Lie algebras to Lie groups | growing · shrinking · **pure turning, the circle** |

The map, floor by floor: [`towers/THE_TOWERS.md`](towers/THE_TOWERS.md). The base does not prove
the towers; it points at them. For a learner, the book's last chapter, [*Where the towers go*](https://github.com/TiredofSleep/shape-of-understanding/blob/main/the_shape_of_understanding_BOOK.md#chapter-18--where-the-towers-go), points up each
one in plain words; this repository carries the detail and the checks.

## Check it

```
pip install numpy
cd base
python verify_integers.py
python verify_one_rule.py
python verify_forced_chain.py
python verify_symmetry_and_energy.py   # pip install scipy
python verify_dodecahedron.py          # exact, in Q(sqrt5): the contests the dodecahedron and the cube lose
python verify_sevenths.py              # the sevenths: wheel, square, rank, and what is unique to 7
cd ../coin
python verify_coins.py
python verify_paradox_types.py
python verify_transpose_coin.py
python verify_two_readings.py
python verify_mirror.py
python verify_polar_coin.py           # pip install scipy
python verify_lens.py                 # the lens's glue and its worked square (pip install scipy)
cd ../towers
python verify_towers.py
python verify_two_builds.py
python verify_one_third_fold.py
python bott_verify.py
python verify_spinor_floor.py
python verify_two_faces_of_s4.py
python verify_balance_point.py   # pip install sympy
python verify_staircase.py       # the interleave staircase (pip install mpmath)
python seven_levels/verify_seven_levels.py   # the sevenths on seven quantum levels (pip install scipy)
cd binary_magic
python run_all.py          # the cube's corners in binary: the 880 magic squares (pip install sympy scipy)
cd magic_sets && python run_all.py && cd ..   # graph-star magic sets
lean magic_sets/lean/C5MagicSet.lean          # the C5 set is a magic set, in Lean 4 (install Lean with elan)
cd ../planes_and_mirrors && python run_all.py # octonions, mirrors, why 16 breaks
cd ../kernel_ledger && python run_all.py       # forced vs accidental zeros (pip install networkx)
cd ../laws_of_a_table                          # the laws a table obeys, counted with the ETP's 4,694
python verify_zn_laws.py && python verify_steiner.py && python verify_eight_specimens.py && python independent_check.py
```

Every claim tagged **[FORCED]** has a line in one of these scripts; theorems at the tops of the
towers are cited.

## What was archived, and why

Until 2026-09-23 this repository held a much larger program built on three 10×10 composition
tables that AI had constructed from verbal descriptions of ten operators — 56 manuscripts, a
canon of results, and readings of those tables as physics, cosmology and biology. An audit found
that the three tables disagree on half their cells, and that none of the results specific to them
survived testing: each was generic, a restatement of how the tables were built, numerology, or
computed on a transcription error. The author has no ties to the tables, and all of it was
archived — unchanged, at the tag
[`archive-2026-09-24`](https://github.com/TiredofSleep/trinity-infinity-geometry/tree/archive-2026-09-24).
[`GRAVEYARD.md`](GRAVEYARD.md) records what was archived and the evidence for it. The story of the audit
— the three gates, what the census found, what survived, and what we would tell anyone doing research
with AI — is the essay [`WHAT_SURVIVED.md`](WHAT_SURVIVED.md).

## Lab

[`lab/`](lab/) holds work that tests ideas against data, each test registered before it ran.
- [`mordell_weil_shapes/`](lab/mordell_weil_shapes/README.md): the shapes of rank-2 Mordell–Weil lattices, with
  rounds 10 and 11 on Watkins's figures (result 6 above). In round 12 a registered model of the share of thin
  lattices, from the bad-prime structure, held on 981,796 fresh curves; no novelty is claimed.
- [`frontiers/`](lab/frontiers/FRONTIERS.md): the directions opened in December 2026, with every registration and
  every failure. Among them are the rank-2 murmurations (result 7) and the re-check of Erdős #1186 (result 8).
- [`three_part_wholes/`](lab/three_part_wholes/README.md): a three-qutrit erasure code under loss and heat, and
  three-body chaos.
  - It is mostly published physics, restated.
  - The code loses when the heat gives no flag.
- [`coherence_router/`](lab/coherence_router/README.md): a small teaching tool that fits "the next value is a
  quadratic function of the last two" to a series and says how that rule behaves.
  - Its registered held-out test went against it as a classifier: a textbook baseline did better, 72% to 61%.
  - Carried forward on 25 December from the archived All-or-Nothing-E repository.
- [Fenced physics readings](lab/FENCED_READINGS.md) from October 2026. Each comes with the exact piece inside it,
  checked, and the test that would decide it. None is a premise.
- Fenced tests that died or stay open:
  - [the edge at 137](lab/alpha_137/README.md);
  - [the electron clock](lab/clock_and_paradox/README.md);
  - [the genetic code](lab/genetic_code/README.md).
- The author's [prediction ledger](lab/predictions/README.md): eight dated bets on experiments, each with what would
  kill it.
- The [generation loop](lab/generation_loop/README.md): ten pre-registered rounds testing Koide's lepton-mass
  relation against the cube.
- The [authorship and collaboration policy](lab/AUTHORSHIP_RULES_FOR_COLLABORATORS.md).

## orthojump — [`orthojump/`](orthojump/README.md)

A side project, closed on 16 December 2026, under its own license: all rights reserved
([`orthojump/LICENSE`](orthojump/LICENSE)). It picks the fewest (or cheapest) measurements that tell states apart
and shows exactly what is still confused. Its ProofPanel picks gene and antibody panels with a certificate: how close
each panel comes to the best possible coverage. Every test on its [scoreboard](orthojump/SCOREBOARD.md) was
preregistered, and the losses are reported beside the wins. It was tested against
[SepSolve](https://github.com/bborozan/SepSolve), [PhenotypeCover](https://github.com/euxhenh/phenotype-cover),
[scGeneFit](https://github.com/solevillar/scGeneFit-python), [SCMER](https://github.com/KChen-lab/SCMER),
[SpaPROS](https://github.com/theislab/spapros), the Johns Hopkins [CellCover](https://pypi.org/project/CellCover/)
and mRMR, and against six published blood panels: OMIP-015, OMIP-037, OMIP-064, OMIP-094, the HIPC T cell tube and
the EuroFlow SCID-RTE tube. Its full history is merged in, so the commits its registrations cite are in this
repository's log.

## Citation

See [`CITATION.cff`](CITATION.cff).
- **This repository's DOI for all its versions on Zenodo** is
  [10.5281/zenodo.20149180](https://doi.org/10.5281/zenodo.20149180). It resolves to the latest version.
- **v2.0.1** (25 December 2026; corrections, the method page and the set W result):
  [10.5281/zenodo.25626325](https://doi.org/10.5281/zenodo.25626325).
- **v2.0.0** (24 December 2026; the results listed above, before those corrections):
  [10.5281/zenodo.25620406](https://doi.org/10.5281/zenodo.25620406).
- **v1.0.0** (May 2026): [10.5281/zenodo.20149181](https://doi.org/10.5281/zenodo.20149181), a snapshot of the
  earlier, archived program.
- For work added after v2.0.1, cite this repository and the commit.
- **A correction.** Until 2026-12-24 this page gave 10.5281/zenodo.18852047 as the umbrella DOI. That record is a
  release of a different repository.
