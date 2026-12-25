# Predictions from chat, 25 December 2026, for the ledger
Each entry: the words, the kind of input, how it was made exact, and the outcome. Times are CST.

## Brayden's
| # | His words | Kind of input | Made exact as | Outcome |
|---|---|---|---|---|
| 1 | "Roundest and thinnest are two sides of the coin, with optimal being the edge.. extrapolate from there" (about 14:00) | own sentence, replying to three options Claude wrote | F1: the shape effect is strongest with the optimal curve's lattice. F2: roundest and thinnest weaken it equally. Rival: it follows one face. (family_test/FAMILY_REGISTRATION.md; the reading is Claude's) | **Not decided.** Low-power run on 5,996 classes: optimal z 1.8, roundest 0.5, thinnest 2.4. All within noise. For Claude Code to run at full size. |
| 2 | "Same rule: 90" (about 14:00) | yes to an option Claude wrote | At 9 levels the three-part code's zero-gap messages number 9 x 10 = 90 | **Died.** All 117 stabilizer states of a 9-level system have zero gap (108 on the 12 cyclic lines, 9 from the non-cyclic subgroup). A small search found no others: 13 of 14 runs reached zero, each at one of the 117; one stalled (triangle_coin/zoom9.txt). So the count found is 117 = 9 x 13, not 90. |
| 3 | "No simple rule" (about 14:00) | yes to an option Claude wrote | The square curve y^2 = x^3 - x has no simple rule for the primes where a_p = 0 | **Died.** a_p = 0 at 1,135 of 1,135 primes that are 3 mod 4 below 20,000, and at 0 of 1,125 that are 1 mod 4. A classical theorem. |
| 4 | "I meant the first one" (13:50), of two readings Claude offered for "sine waves are like flipping the coin back and forth, its the total integral" | choice between two readings | The wave is the coin's turning, not a running total of flips | A reading, not a test. It matches a_p = 2 sqrt(p) cos(theta). |
| 5 | "zero is never truly reached" (14:55), answering whether the edge is the peak or the zero crossing | own sentence | F3a: the roundest-based and thinnest-based difference curves have opposite signs. F3b: the optimal-based effect is the smallest of the three and not zero. (addendum in family_test/FAMILY_REGISTRATION.md; Claude's reading) | **Not decided.** Low-power run: the two faces' curves correlate +0.514, inside the shuffle range of -0.525 to +0.525. It leans against opposite signs and proves nothing. |
| 6 | "it seems like it is rising by some fraction of e" (14:55), for the count at 27 levels | own sentence | Not scorable as stated: it names no number. | The sampled check agrees with 1,080 (three states from each of the 40 subgroups all have zero gap; zoom27.txt). The counts 12, 117, 1,080 grow by factors 9.75 and 9.23, tending to 9. The formula is 3^n (3^(n+1) - 1)/2. No e appears. |
| 7 | "4 is 2 pairs plus one, every way u can slice it" (14:55), on the square coin | own sentence | Four things split into two pairs in exactly three ways. Those three ways are the three index-2 neighbours of a rank-2 lattice, the tree the family test walks. | A reading, not a test. True of pairings (all three give two pairs). Not true of a square's mirrors: the two diagonal mirrors give one swapped pair and two fixed corners. |

**Said, not scored.** "only the law of large numbers make the second one approach sine" (13:50). Not so: a regular
square wave summed twice is within about 1% of a sine because each running total divides the k-th overtone by k; no
averaging is involved. Random flips summed give a random walk and a bell curve, never a wave.

**Earlier this week (already with Claude Code):** the #101 four-point prediction (held as worded, no gain); shape is
closeness to the floor (died); effect concentrates at symmetric shapes (Claude's idea, adopted; failing).

## Claude's (chat)
| # | Prediction | Outcome |
|---|---|---|
| C1-C5 | Five on the two-value router's held-out test (router/REGISTRATION_v2.md) | Three held, one died (sine map: 5%, predicted at least 90%), one half died and half was not recorded by the script. The kill rule triggered. |
| C6 | Lattice shape would show no effect on held-out curves (23 December) | Died: it did (Claude Code's registered run, z 6.2). |
| C7 | About two to one that the shape effect is bad-prime structure seen through the lattice (24 December) | Against, on the old data; the fresh-curve result is with Claude Code. |

## A pattern worth one line in THE_METHOD.md
All three of Brayden's scored guesses today that had a known answer died (2 and 3, plus the law-of-large-numbers
remark). The direction they came from (the triangle coin) still produced the family test, which nobody had run.
That is the page's own finding again: the intuitions work as directions more than as predictions.
