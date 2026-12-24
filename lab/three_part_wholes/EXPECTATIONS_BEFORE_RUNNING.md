# What I expected before running T3, T4 and T5

Written by Claude Code on 2026-12-23, after T1 and T2 had run and before any T3, T4 or T5 script existed.
It was **not committed before the runs** (it was first committed with the results), so nothing outside this
machine dates it to before them; the file's own time stamps are the only evidence. None of this is a
registered round (see `lab/mordell_weil_shapes/README.md` for those). The outcomes are scored at the end
of [`README.md`](README.md).

## T3. Unlocated thermal noise

Each part, instead of being lost with a flag, is replaced with probability λ by a thermal state (or damped
toward one), and nobody is told which part was hit.

- **E1.** One part alone: the best one-shot recovery fidelity is 1 − 8λ/9 at every temperature (exact: a
  replaced qutrit contributes 1/9 whatever it was replaced by).
- **E2.** The three-part code with the best possible recovery is **worse** than one part alone at small λ,
  at every temperature. At infinite temperature, to first order, 1 − 16λ/9 against 1 − 8λ/9. Reason: the
  code has distance 2. It sees that one part was hit but not which one, and guessing among three is right
  one time in three.
- **E3.** The information measures (B4's mutual-information share, and the coherent information) can still
  **favour** the code at small λ, because the syndrome narrows an invisible error down to one of three. If
  this holds, "does the code help?" has two honest answers, depending on whether you must read the message
  back once (no) or can spend many copies (yes, in principle).
- **E4.** As a detector the code works: accepted runs keep fidelity 1 − O(λ²), at the cost of discarding
  roughly 3λ·(8/9) of the runs.

## T4. Three bodies, an ensemble without softening

- **E5.** Most equal-mass free-fall triples break into a pair plus one within 100 crossing times. A small
  but nonzero fraction is still intact at the end of the run (the lifetimes have a long tail).
- **E6.** The growth rate of small differences during the three-body phase is positive in nearly every
  run, with a spread of about a factor of two between quartiles. Two bodies show no exponential growth:
  ln(growth)/t falls toward zero.
- **E7.** Without softening, the single B5 run changes in detail (it is chaotic) but not in kind.

## T5. Paths built from two-part interactions

- **E8.** One circuit of two-part gates reaches the code in four steps: pair B with C, add A into B, add
  2A into C, then remove the copy of the message left in A. Fragility (the share lost if B or C alone is
  lost) is exactly zero during the first three steps and positive during the fourth.
- **E9.** If, in the last step, B acts only as a control (its basis states are not rotated), the fragility
  cannot be removed. The allowed set splits into two pieces that no continuous path joins. I believe this
  is a proof, not an expectation; it is written out in the README.
- **E10.** I have no strong view on whether general two-part paths can remove the fragility. I lean
  towards "cannot", at about 60%.
