# Trinity Infinity Geometry

**Search terms:** elliptic curves, murmurations, Mordell-Weil lattice, rank two, regulator, canonical height,
Birch and Swinnerton-Dyer (BSD), Szpiro ratio, Tamagawa numbers, Cremona tables, Stein-Watkins database, LMFDB,
PARI/GP, exponential sums, Kloosterman sums, Airy moments, Sato-Tate, modular forms, Galois representations,
magic squares, OEIS, Steiner systems, magic sets, qudit magic states, T gate, Wigner negativity, Erdős problems,
flow cytometry panel design, pre-registration, negative results, reproducible research, paradoxes, mathematics
education.

**One result, in standard terms.** For odd n, the determinant of the n × n magic square returned by MATLAB's
`magic(n)` (de la Loubère's siamese square) is

    det magic(n) = (−1)^((n−1)/2) · n^(n−1) · (n² + 1)/2 · ∏_O (n^|O| − (−1)^|O|),

where O runs over the orbits of k ↦ 2k on the nonzero residues mod n. So magic(n) is never singular for odd n, and
n^(n−1) divides its determinant, which OEIS A160523 records as observed in 2015. The proof is a page of Fourier
analysis ([the note](towers/binary_magic/void_lens/paper/magic_det.tex)), and a script checks the formula exactly for
every odd n up to 101. It was not found in what we could read, and four papers on regular magic squares of odd order
are still unread ([`NOVELTY.md`](towers/binary_magic/NOVELTY.md)). No one outside the loop that produced it has
reviewed it yet.

## Results

Eight results. Each has a proof or an exhaustive computation and a script that re-checks it, and most were checked
twice, by independent code. Every check so far has been made by an AI or a script, with one exception: the Lean 4
kernel accepts a formal proof that the 16-observable set below is a magic set
([`C5MagicSet.lean`](towers/binary_magic/magic_sets/lean/C5MagicSet.lean)); its genuineness and minimality are
not formalized. No result has yet passed a human expert. [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) records who has
reviewed each one.

- **Small genuine magic sets for every odd number of qubits.** At five qubits that is 16 observables,
  against a published record of 26 ([quantum contextuality](towers/binary_magic/magic_sets/THEOREM.md)).
- **16 is the minimum at five qubits** among genuine sets that hide no smaller contradiction. Four lemmas
  reduce the question to three cases, and a computer search shows that all three are empty
  ([the lower bound](towers/binary_magic/magic_sets/LOWER_BOUND.md)).
- **The determinant of MATLAB's odd magic squares, in closed form.** It shows that they are never singular,
  and it proves an observation recorded on OEIS in 2015: n^(n−1) divides the determinant
  ([linear algebra](towers/binary_magic/void_lens/README.md)).
- **Every pandiagonal 5×5 magic square is invertible,** by a theorem about prime order
  ([combinatorics and number theory](towers/binary_magic/void_lens/README.md)).
- **The magic of a cubic-phase qudit state is the L1 norm of a Walsh spectrum.** So no magic state of a
  third-level diagonal gate ever reaches the Wigner-negativity ceiling. On three qudits of 3, 5 and 7 levels the
  norm state of the field with p³ elements is the most magic of them, and from 11 on elliptic-curve states beat it
  ([quantum information · finite fields](towers/seven_levels/README.md#14-round-13-cubic-magic-forced-measured-named-cui-gottesman-and-krishna-howard-and-vala-mesnager-özbudak-and-sınak)).
- **The norm state's Wigner values are Kloosterman sums,** on three qudits of every odd prime, so its
  negativity is known in closed form and tends to 8/(3π) of the ceiling, Sato–Tate's value
  ([number theory · magic states](towers/seven_levels/NORM_STATE.md)).
- **The oscillator states' magic follows the Sato–Tate law,** and averaged over a torus's eigenbasis the
  third and fourth moments of their Wigner values are exact: the skew tapers as −1/√p, and the fourth-moment
  ratio is 2p/(p + 1). In every moment only the non-crossing pairings survive, as in free probability, and the
  corrections are free too. The sixth moment is exact and carries the weight-4, level-6 newform of Kloosterman's
  sixth moment; the fourth free cumulant is proved, and carries the Gaussian integers' η(4τ)⁶. The fifth moments
  are exact too. One carries an elliptic curve of conductor 150. The other carries the weight-4 newform of level 10,
  through a double octic built on Clebsch's diagonal cubic surface
  ([quantum chaos · magic states](towers/seven_levels/TORUS_MOMENTS.md)).
- **The cubics {x₁ + ⋯ + x_n = x₁³ + ⋯ + x_n³ = 0}: exact point counts, what their pieces are, and one rule for
  their determinants** ([number theory · algebraic geometry](towers/seven_levels/COIN_AT_FIVE.md),
  [the proof](towers/seven_levels/DETERMINANTS.md)).
  - *The statement.* For odd n the cubic's middle cohomology splits into pieces V_k, one for each odd k ≤ n: the
    classical parts of the symmetric powers of the Airy sheaf. The piece at 7 is LMFDB's weight-3 newform 35.3.c.b,
    with complex multiplication by Q(√−35); Chênevert proved this in 2008, on the cubics Livné introduced in 1987.
    The pieces at 11 and 15 have complex multiplication by
    Q(√−1155) and Q(√−3003), and those at 13, 17 and 21 are twisted symmetric squares. Theorem 8: every V_k has
    determinant (p/A_k), where A_k is the product of the odd numbers up to k, each multiple of 3 divided by 3 once.
    That is the shape Yun proved for the Kloosterman moments, (p/d!!), with the cube's 3 taken out. The same count
    of nodes gives each piece's conductor: 35, 1155 and 3·5²·7·11·13 at 7, 11 and 15.
  - *The evidence.* Exact point counts at every prime up to 601 in seven and nine variables, and predictions
    registered before each count that held blind (rounds 19 to 28). The identification at 7 is Chênevert's
    theorem, rediscovered here. With Theorem 8's determinant and its conductor, Livné's 1995 criterion proves the
    pieces at 7, 11 and 15 to be CM newforms (Theorem 9), and the one-dimensional pieces at 5 and 9 equal their
    determinants; those at 13, 17 and 21 are measured, not proved. Theorem 8's proof (ordinary double points, Picard–Lefschetz, class field theory) is written out step
    by step, and a script checks each computable step; its local input at primes from 5 up is in Chuang's 2026
    thesis. At 11 and 15 the L-functions satisfy their functional equations at those conductors, and every rival
    level fails. No one outside the loop has reviewed the proof or the identifications.
  - *The reading, fenced.* The author reads these cubics through the coin. The fifth moment's double octic is
    branched along five planes and Clebsch's cubic surface, which meet in 15 lines, and the author's coin at 5
    calls them the solid face, the flat face and the edge. Those lines are classical, and any branch locus with two
    components has two faces and an edge, so the dictionary is a reading, not a result. The author's "3 enters only
    at its square" is exact, though: it is where the cubic's good model at 3 pinches. With Theorem 8 every prime's
    coins are decided: 3 enters at 9 and 81 but not at 27, and 5 at 5, 15 and 125 but not at 25.

There are also about a dozen smaller results, and the teaching frame itself, each labelled by how firmly it
stands: [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md).

**Find it by field:**

| field | where |
|---|---|
| quantum information: magic states, Wigner negativity, qudits | [`towers/seven_levels/`](towers/seven_levels/README.md), [`NORM_STATE.md`](towers/seven_levels/NORM_STATE.md), [`TORUS_MOMENTS.md`](towers/seven_levels/TORUS_MOMENTS.md) |
| quantum contextuality: magic sets of observables | [`towers/binary_magic/magic_sets/`](towers/binary_magic/magic_sets/THEOREM.md) |
| number theory: Kloosterman sums, Sato–Tate, repeating decimals | [`towers/seven_levels/NORM_STATE.md`](towers/seven_levels/NORM_STATE.md), [`base/SEVENTHS.md`](base/SEVENTHS.md) |
| number theory: primes, the sieve, Mertens' theorem, the explicit formula, Frobenius angles | [`towers/THE_STAIRCASE.md`](towers/THE_STAIRCASE.md) |
| quantum chaos and the Weil representation | [`towers/seven_levels/TORUS_MOMENTS.md`](towers/seven_levels/TORUS_MOMENTS.md), seven levels §9 and §13 |
| finite fields and signal design: Walsh spectra, bent functions, cubic forms | seven levels §14, [`cubic_magic.py`](towers/seven_levels/cubic_magic.py) |
| linear algebra: determinants of magic squares | [`towers/binary_magic/void_lens/`](towers/binary_magic/void_lens/README.md) |
| universal algebra: equational laws, Steiner triple systems | [`towers/laws_of_a_table/`](towers/laws_of_a_table/README.md) |
| geometry: energy, the Platonic solids, the dodecahedron | [`THE_LENS.md`](THE_LENS.md), [`base/SYMMETRY_AND_ENERGY.md`](base/SYMMETRY_AND_ENERGY.md) |
| mathematics education: the base, the towers, the coin | [`base/`](base/README.md), [`towers/`](towers/README.md), [`coin/`](coin/README.md) |
| elliptic curves: the shapes of Mordell–Weil lattices, registered rounds (lab) | [`lab/mordell_weil_shapes/`](lab/mordell_weil_shapes/README.md) |
| fenced: physics and biology readings, each with its test | [`lab/FENCED_READINGS.md`](lab/FENCED_READINGS.md), [`lab/genetic_code/`](lab/genetic_code/README.md) |

**How the work keeps producing, and stays honest:** [`HOW_WE_WORK.md`](HOW_WE_WORK.md).
- One loop: an intuition, predictions written before anything runs, a second independent check, a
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
[`orthojump/`](orthojump/LICENSE) (all rights reserved)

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

[`lab/`](lab/) — authorship and collaboration policy, and
[fenced physics readings](lab/FENCED_READINGS.md) from October 2026: each with the exact piece
inside it, checked, and the test that would decide it. None is a premise. Also there: the author's
[prediction ledger](lab/predictions/README.md), eight dated bets on experiments, each with what would kill it;
and the [generation loop](lab/generation_loop/README.md), ten pre-registered rounds testing Koide's lepton-mass
relation against the cube.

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

See [`CITATION.cff`](CITATION.cff). The project DOI
[10.5281/zenodo.18852047](https://doi.org/10.5281/zenodo.18852047) is the umbrella for all
versions; the v1.0.0 DOI (10.5281/zenodo.20149181) is a snapshot of the earlier, archived program.
