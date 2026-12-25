# Registration draft: which lattice in an isogeny class carries the murmuration shape effect?
Written 2026-12-25 13:57-14:05 CST by Claude (chat), before family_test_lowpower.py was run.

**Brayden's words** (answer to a three-way choice, typed by him, 2026-12-25): *"Roundest and thinnest are two sides of
the coin, with optimal being the edge.. extrapolate from there"*
Kind of input: his own sentence, in reply to options Claude wrote (roundest / optimal / thinnest).

**Made exact (Claude's reading, not his words).** In a class whose lattices differ, the flip is the swap of the
roundest and the thinnest lattice; the edge is what the flip leaves fixed, the optimal curve. So:
- F1. The shape effect is strongest when each class is represented by its optimal curve's lattice.
- F2. Representing each class by its roundest or by its thinnest lattice weakens it, and by about the same amount
  (the two faces are equivalent).
**Rival reading (Claude).** The effect follows one face: it is strongest for the roundest (or for the thinnest) and
weakest for the other, with the optimal curve in between.
**A fact already seen that bears on the reading** (class_shapes.py, before this file): in classes whose shapes differ the
optimal curve IS the roundest in 57.4% and the thinnest in 39.3%; it lies strictly between in only 3.4%. So "optimal is
the edge" cannot mean "optimal sits between the two"; it can only mean F1/F2.

**Statistic.** Classes of rank 2 whose curves do not all share one shape. Profile: mean of a_p/sqrt(p) in 15 bins of
p/N up to 0.15. For each representative (optimal, roundest, thinnest): thirds of that lattice's elongation inside
strata of conductor (5) x that lattice's own regulator (4); RMS over bins of top third minus bottom third; z against
2,000 shuffles inside strata.
**Scoring on a properly sized set:** F1 holds if z(optimal) exceeds both others by at least 2; F2 holds if
|z(roundest) - z(thinnest)| < 2. The rival holds if one face exceeds the other by at least 2 and the optimal is between.
**This run decides nothing.** It uses the opened 100,000-200,000 set, about 6,000 such classes, where the whole-set
effect was only z 3.1. Expected z values here are near zero. It is run to test the script. Claude Code should run the
registered version on every set it holds (about 850,000 classes, roughly one in ten usable).

---
## Addendum, 2026-12-25 14:56 CST: Brayden's answer on what "the edge" means
Asked whether "optimal being the edge" means the effect is strongest there or that it is the zero crossing with the
two faces showing opposite signs, he answered: *"zero is never truly reached"*.
**Made exact (Claude's reading):** the optimal curve is the crossing, not the peak, and the crossing is not exact.
- F3a. The two faces carry opposite signs: the top-minus-bottom difference curve built on the roundest lattices and
  the one built on the thinnest lattices are negatively correlated across the p/N bins.
- F3b. The effect built on the optimal curves is smaller in size than either face's, and is not zero.
F3 replaces F1 (it contradicts it). F2 stands. The rival is unchanged.
**Already seen before this addendum** (family_test_lowpower.txt): z 1.8 optimal, 0.5 roundest, 2.4 thinnest, at a
size where nothing is decided. So F3b has been glimpsed on this set and must be scored on other data. F3a has not been
looked at; family_test_signs.py computes it next, on the same low-power set, to test the script only.
**Scoring at full size:** F3a holds if the correlation is negative and below the 2.5% point of a label-shuffle null.
F3b holds if z(optimal) is below both faces' z by at least 2 and above 2 itself.
