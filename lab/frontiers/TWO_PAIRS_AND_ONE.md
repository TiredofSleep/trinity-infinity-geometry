# Two pairs and one: a reading of five Erdős problems

Brayden, 23 December 2026, verbatim:

> "376 503 and 406 101 and 588 may come from a unique new way of resolving 2 sets of 2 plus one... for one in 3..."

This page makes that reading exact where it can be. It restates and classifies the five problems; it resolves none
of them. The facts used are standard (sources at the end). Every number here is checked by
`scripts/two_pairs_and_one.py` (all checks pass; output in `results/two_pairs_and_one.txt`).

## The pattern

A flip that pairs things up and leaves one thing fixed: the coin of `coin/THE_COIN.md`, "two sides and an edge:
three things, seen as two". Read that way, "2 sets of 2 plus one" is five things under one flip, two pairs and one
fixed point. "One in 3" is the coin itself: of its three things, one is the edge.

## #376 and #406: digits (exact)

- Kummer (1852): a prime p divides C(2n, n) once for every carry made when n is doubled in base p. So p does not
  divide C(2n, n) exactly when every base-p digit d of n has 2d < p.
- The mirror d → −d (mod p) fixes 0 and pairs up the other digits. The digits that double without carrying are
  exactly 0 and the lower member of each pair.
  - Base 5: pairs {1, 4} and {2, 3}, with 0 fixed. That is two sets of two plus one, and the allowed digits are 0, 1, 2.
  - Base 3: one pair {1, 2}, with 0 fixed. That is one coin, and the forbidden digit 2 is one digit in three.
  - Base 7: three pairs plus 0.
- #376 asks whether infinitely many n keep every digit on the low side or at the edge in bases 3, 5 and 7 at once.
  Such n are listed past 10^99 (OEIS A030979). Settling the question is Ron Graham's $1000 problem.
  Erdős, Graham, Ruzsa and Straus (1975) proved the answer is yes for any two odd primes.
- #406 is the base-3 case at n = 2^k: 2^k uses only the digits 0 and 1 in base 3 exactly when 3 does not divide
  C(2^(k+1), 2^k). Up to k = 3000 this happens only at k = 0, 2 and 8.
- **The edge, heuristically.** Pomerance's exponent is standard and not proved. The expected count of such n up to x
  grows like x^e, where e is the sum of log((p+1)/2)/log p over the primes, minus one less than the number of primes:

  | primes | e |
  |---|---|
  | 3 | +0.631 |
  | 3, 5 | +0.314 |
  | 3, 5, 7 | +0.026 |
  | 3, 5, 7, 11 | −0.227 |

  So 3·5·7 sits just on the infinite side of the edge e = 0. Among the products 3, 3·5, 3·5·7, 3·5·7·11, … it is the
  last one on that side (sets of larger primes have larger e). #406's heuristic falls on the finite side: the chance
  that 2^k has only the digits 0 and 1 in base 3 is about (2/3)^(0.63k), which sums to a finite number, as Erdős expected.

## #503: isosceles sets (exact)

- An isosceles triangle is a coin. Its mirror swaps the two equal sides (the sides) and fixes the base (the edge), and
  the base is the one side in three.
- #503 asks for the largest set in which every three points make such a coin.
  - In the plane the answer is 6, the regular pentagon with its centre (Kelly 1947). Each of the pentagon's five
    mirrors fixes one vertex and swaps two pairs: two sets of two plus one.
  - In space the answer is 8 (Croft 1962).
  - Values are now known up to dimension 22 (OEIS A175769). The open question is the growth in general.

## #101 and #588: four on a line, never five (exact formulas, one open question)

**Two conics.** Put the points on two conics. A line meets each conic at most twice, so it holds at most two plus
two, and "no five on a line" holds automatically.

**The conditions.** A line holds two points of each conic exactly when two conditions hold:

| curves | conditions | one adds | one multiplies |
|---|---|---|---|
| y = x² and y = x² + c | x1 + x2 = x3 + x4 and (x3 − x1)(x4 − x1) = c | sums match | the gap is c |
| xy = 1 and xy = c | t1 + t2 = s1 + s2 and t1·t2 = c·s1·s2 | sums match | the ratio is c |

**Why three points is easier.** In the three-point case (the orchard problem, #669 with k = 3), three points of a cubic
curve lie on a line exactly when they add to zero in the curve's group. That is one condition, and it is how about
n²/6 three-point lines are reached (Burr, Grünbaum and Sloane 1974; Green and Tao 2013 found the exact maximum for
large n).

**Counts with whole-number positions.** I placed points at whole-number positions on the parabola pair:
- The best gap c is always a highly composite number (6, 12, 24, 120, 360, 840, 2520, 5040).
- At the sizes tried (n up to 2,560), the number of four-point lines grows like n^1.5 to n^1.6.
- A divisor bound shows this must slow to n^(1+o(1)), far below n².
- At n ≤ 20 the counts stay below the best known values (OEIS A006065).
- Better constructions already exist: Solymosi and Stojaković (2013) reach n^(2−o(1)) another way.

**The open question.** Is there a pair of conics, or a choice of points on them, where the adding condition and the
multiplying condition become a single condition in one group? If so, about n² four-point lines would follow, and
Erdős's guess in #101 and #588 (o(n²)) would fail. The sum-product principle is the usual reason to expect not. I have
not yet checked whether a published theorem covers this case.

### Brayden's prediction for #101 (23 December 2026, before any test)

> "The adding and multiplying conditions are the first and last of the four symmetric combinations of the four points
> (sum, pair-products, triple-products, product). I predict the two middle combinations tie them together, so that the
> four-point condition is one statement about the single quartic whose roots are the points. Test it in the two-conic
> setup and say plainly if it fails."

It replaces his earlier wording for #101.

**How it is tested.** Written down before the test script ran. (I worked the algebra for a candidate statement by hand
first; the script is the test.)
- The points are their x-coordinates, on both curve pairs in the table. Their quartic is
  Q(z) = (z − x1)(z − x2)(z − x3)(z − x4) = z⁴ − e1·z³ + e2·z² − e3·z + e4. Here e1 is the sum, e2 the pair-products,
  e3 the triple-products and e4 the product.
- **Test 1, one statement.** Find a property of Q alone (its coefficients and the curves' constant c) that holds exactly
  when the four points, two on each curve, lie on one line. Prove both directions symbolically, check it on random
  lines, and check that it fails when one point is moved slightly.
- **Test 2, the middle ties.** Write each condition in e1, …, e4 and record which combinations it uses. Check whether
  the sum e1 and the product e4 fix e2 and e3.
- **Test 3, the stake for #101.** One statement can still be several equations. Lines form a two-parameter family inside
  the four-parameter family of quartics, so the script computes how many equations the statement amounts to. It then
  counts four-point lines among whole-number points both ways. An exact statement gives equal counts, and the growth
  shows whether anything changed.
- **It fails if** either curve pair has no such property of Q, or if e1 and e4 do not fix e2 and e3.
- **Control, outside the prediction:** two circles, with the points as complex numbers x + iy, first with one centre,
  then with two different centres.

**Result (23 December 2026): it holds on both curve pairs. It does not turn the condition into a single equation.**
All checks in `scripts/two_pairs_quartic_test.py` pass (output in `results/two_pairs_quartic_test.txt`).

- **One statement about the quartic.** Four points, two on each curve, lie on one line exactly when Q plus a fixed
  amount is a perfect square.
  - Parabolas y = x² and y = x² + c: Q(z) + c²/4 = R(z)². Then Q = (R − c/2)(R + c/2). The roots of R − c/2 are the
    points on y = x², the roots of R + c/2 are the points on y = x² + c, and all four lie on y = −αz + c/2 − β, where
    R = z² + αz + β.
  - Hyperbolas xy = 1 and xy = c: Q(z) + ((1 − c)²/(4c))·e4 = R(z)², where e4 is the product of the four points. (The
    statement cannot tell which pair sits on which hyperbola; one of the two assignments always works.)
  - Both directions are proved symbolically. The statement holds on 2,000 random lines for each curve pair (worst error
    10⁻¹²), and it breaks when one point moves by 0.001.
- **The middle combinations tie the sum to the product.** In coefficients, with K the fixed amount above:
  - the adding condition is 8·e3 = e1·(4·e2 − e1²). It uses the sum, the pair-products and the triple-products.
  - the multiplying condition is (4·e2 − e1²)² = 64·(e4 + K). It uses the sum, the pair-products and the product.
  - So the sum e1 and the product e4 fix the two middle combinations, up to one sign. Each (sum, product) gives two
    quartics, and each splits 2 + 2 on one line (checked on 1,000 random choices). The pair-products e2 is the one
    combination that appears in both conditions.
- **What it does not do.** A perfect square is still two equations: lines form a two-parameter family inside the
  four-parameter family of quartics (rank 2 in the script). So the four-point condition becomes one statement about one
  object, but not one equation and not one group condition. Whole-number counts come out the same either way. With
  points at x = 1, …, 48 there are 45, 84, 116 and 132 lines on the parabolas for c = 2, 6, 12, 24, and 17, 12, 9 and 7
  on the hyperbolas for c = 2, 3, 4, 6. So the n^(1+o(1)) bound above is untouched, and so is Erdős's guess.
- **Control.** For two circles with one centre, with the points as complex numbers x + iy, the hyperbola statement holds
  with c = r². For two circles whose centres are d apart, it fails. The natural pairs' sums differ by 2d·|cos θ|, where θ
  is the angle between the line and the line of centres. On 2,000 random lines no pairing had equal sums, so no "Q plus
  a fixed amount" can be a square.
- **A slip on the way.** The first run flagged one check, and the check was at fault, not the algebra. It compared sorted
  roots, but all four roots share a real part whenever they are complex, so the sort paired the wrong roots. All 718
  flagged cases were of that kind. Comparing coefficients instead gives agreement to 10⁻¹⁴. The first output is kept in
  `results/two_pairs_quartic_test_first_run.txt`.
- **Not claimed as new.** "Q + K is a square" restates the two pair conditions. What the test found is its form: a fixed
  amount for the parabolas, and a fixed multiple of the product for the hyperbolas.

**Scoring (claudechat's review, relayed by Brayden, 23 December 2026):** "a hit on the wording and a miss on
usefulness. Both go in the slot." It also judges the identity "elementary enough that it is probably known".

## What this is

A classification by the coin, not a resolution. Kummer's theorem, the isosceles extremals and the conic facts are
standard. The coin reading and the two 2+2 formulas were set out and checked here; they are not claimed as new.

## Sources

- E. Kummer, Über die Ergänzungssätze zu den allgemeinen Reciprocitätsgesetzen, J. reine angew. Math. 44 (1852), 93–146.
- P. Erdős, R. L. Graham, I. Z. Ruzsa, E. G. Straus, On the prime factors of C(2n, n), Math. Comp. 29 (1975), 83–92,
  doi:10.1090/s0025-5718-1975-0369288-3.
- P. Erdős and L. M. Kelly, Amer. Math. Monthly (1947), 227–229 (solution E735).
- H. T. Croft, 9-point and 7-point configurations in 3-space, Proc. London Math. Soc. (3) 12 (1962), 400–424.
- S. A. Burr, B. Grünbaum, N. J. A. Sloane, The orchard problem, Geom. Dedicata 2 (1974), 397–424, doi:10.1007/bf00147569.
- B. Green and T. Tao, On sets defining few ordinary lines, Discrete Comput. Geom. 50 (2013), 409–468,
  doi:10.1007/s00454-013-9518-9.
- J. Solymosi and M. Stojaković, Many collinear k-tuples with no k+1 collinear points, Discrete Comput. Geom. 50
  (2013), 811–820, doi:10.1007/s00454-013-9526-9.
- OEIS A030979, A175769, A006065. Problem statements: github.com/google-deepmind/formal-conjectures (Lean docstrings);
  status: github.com/teorth/erdosproblems.
