# The optimal diagonal gates at p = 5 and 7 (computer-assisted proofs), and a pattern by p mod 3

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-11-17 as a draft letter, never sent. On 2026-12-24 it became this plain note, with no addressee.*

**Updates, dated.**
- After round 31: the first observation became the pattern by p mod 3.
- After round 32: the pattern's end at 31, 37 and 43.
- 2026-11-18: the p = 7 proof gained rigorous bounds (interval arithmetic with its own cosine enclosures, and lemmas
  in exact rational arithmetic), so the text no longer says "double precision".
- 2026-11-21: the optimum at 5 is proved too: one orbit of 500 states. That is Feng and Luo's own case, so the first
  observation leads with it.
- 2026-11-24: the theorems at 3, 5 and 7 are proved a second time, by a separate program in Arb's ball arithmetic.
- 2026-12-24: the optimum at 5 is among diagonal states only. Over all states, pure or mixed, the maximum is Jain and
  Prakash's state, which is not diagonal; Mittermeier proved it maximal (Zenodo, 20 December 2026). See below.
- The full statements, tables and evidence are in
  [`QUDIT_NEGATIVITY_NOTE.md`](../towers/seven_levels/QUDIT_NEGATIVITY_NOTE.md).

This concerns the Wigner negativity of single-qudit diagonal magic states, after Feng and Luo's papers on the
optimality of the Howard–Vala T gate (Phys. Rev. A 113, 042434; EPJ Plus 2025), and Li and Luo's theorem at p = 3
(Phys. Lett. A 2023).

**First: Feng and Luo's open question.** For every prime up to 23, the searches here find the T gate to be the most
Wigner-negative diagonal gate exactly when p = 3 or p ≡ 1 (mod 3). From 29 on it is beaten everywhere.
- **At p = 5, 11, 17 and 23**, all ≡ 2 (mod 3), there are explicit diagonal states that beat the T state.
- **At p = 5 the optimum is proved.** This is Feng and Luo's result.
  - A rigorous branch and bound shows that no diagonal state on five levels has Σ|W| above 1.97757582130854….
  - The optimal states form exactly one orbit of 500 under the diagonal Clifford group, matching Feng and Luo's count.
  - The optimum's one symmetry is an antiunitary reflection.
  - A second, separately written program, in Arb's ball arithmetic, proves it again.
  - This is the optimum among diagonal states. The all-states maximum is higher: Σ|W| = 2.11335 (mana 0.74828),
    Jain and Prakash's conjectured value, proved by Mittermeier (Zenodo 10.5281/zenodo.25420756, 20 December 2026)
    and attained by 500 states that are not diagonal. The diagonal optimum has mana 0.68187.
- **At p = 7 the T gate is proved optimal.**
  - A computer-assisted branch and bound over every phase vector shows Σ|W| ≤ 2.4503041185 for every diagonal state
    on seven levels, with equality only at the best class of T states.
  - Every bound in it is rigorous: rounding errors are enclosed, the cosines come from the program's own interval
    enclosures, and the lemmas at the maximizers are proved in exact rational arithmetic.
  - It is not formally verified in a proof assistant.
  - A floating-point version of the same program fails at p = 5, as Feng and Luo's result says it must.
- **At p = 13 and 19** the same fixed numerical search, about 650 optimizations, returns only the best T state
  (Σ|W| = 3.204742 and 3.873476). That is evidence, not a proof.
- **A plausible reason** is Feng and Luo's three Clifford classes of T gates when p ≡ 1 (mod 3).
  - The best class sits near 0.889√p, above the roughly 0.88√p that other diagonal states reach.
  - For p ≡ 2 the single class sits near 0.85√p.
- **The pattern ends where it was predicted to.** The best class tends to (8/(3π))√p ≈ 0.849√p, and from p = 31 it is
  below the other states: at 31, 37 and 43 there are diagonal states that beat it. So the T gate's optimality looks
  like a small-prime fact: it holds at 3, 7, 13 and 19.

**Second: the limit.** As p grows, the T state's Wigner norm tends to (8/(3π))√p, by the semicircle law for Birch sums.
- That is above the Haar-random value √(2/π)√p.
- Every T state beat the exact random mean at every prime checked, from 31 to 5000.
- Higher-degree phase gates do no better. Their limits are the mean absolute trace of a random USp(2m) matrix, and for
  degrees 5 and 6 that is 0.7905, below the random value 0.7979.
- So among polynomial phase gates, only the cubic level is asymptotically more negative than random states.

**How the predictions fared.** Every prediction was registered before computing, and all held except two guesses that
something beats the T state at p = 7. Both failed, and their failure led to the pattern above.

**Open questions.** Does the pattern agree with other computations? Is there a reason the classes should decide it?

---

**What each claim rests on:**

| claim | status | where |
|---|---|---|
| T beaten at 5, 11, 17, 23 (≡ 2 mod 3) | explicit witnesses from the fixed search; at 5 it agrees with Feng and Luo's result | note §2(6)–(7); `fine_phases_test.log`, `diagonal_coin_test.log` |
| the optimum at 5 is one orbit of 500, Σ\|W\| = 1.97757582130854… | proved, computer-assisted, with rigorous bounds: the generalized program certifies the neighbourhoods of the 20 maximizers in D itself (signs, interval Hessian, Krawczyk) and discards 629 676 boxes; it reproduces Li–Luo at 3 | note §2(6); `diagonal_optimum/OPTIMUM.md`, `bb5.log` |
| the second proof (3, 5 and 7) | a separate program in Arb's ball arithmetic (python-flint), with Arb's own cos and sin and none of the first program's arithmetic: 780 204 boxes at 5, 100 185 058 at 7 (9.6 hours); encloses the optimum at 5 in [1.97757582130854207, 1.97757582130854211]. The candidates' symmetries, which neither program checks, are checked in integer arithmetic. The mathematics (the reduction and the bounds' derivation) is shared, so running twice does not check it | `diagonal_optimum/OPTIMUM.md`, `arb_check.py`, `arb5.log`, `arb7.log`, `symmetry_check.log` |
| T optimal at 7 | proved, computer-assisted, with rigorous bounds: branch and bound over all phases, every rounding enclosed, its own cos/sin enclosures, lemmas in exact rational arithmetic, 47 174 654 boxes all discarded; a separate AI review (not a human referee) found nothing that breaks it. The float version (47 136 512 boxes) fails at 5, as it must | note §2(6); `t7_rigorous/RIGOROUS.md`, `t7_rigorous/t7_rigorous.log`; `t_optimal_7.py` |
| T unbeaten at 13, 19 (≡ 1 mod 3) | numerical: about 690 optimizations each, all returning the T state; not a proof | note §2(7); `diagonal_coin_test.log` |
| at 3 the T gate is optimal | Li and Luo's theorem (*Phys. Lett. A* 2023), reproduced by the search here | note §2(4); `fine_phases_calibrate.log` |
| the classes as the reason | an observation (0.889√p for the best class against about 0.88√p for the others), not a proof | note §2(7) |
| the pattern ends at 31, 37, 43 | explicit witnesses from the same search, predicted before it ran (round 32); the 43 margin is thin (0.8759 against 0.8756) | note §2(7); `diagonal_coin_edge.log` |
| T state's norm → (8/(3π))√p | theorem (equidistribution of Birch sums: Livné, Katz); measured mean 0.84890 at 1000–3000 | note §2(1), §3 |
| above the random mean at every prime 31–5000 | measured, every class, against the exact formula p·E\|2X − 1\| | note §2(2), §3 |
| degrees 5, 6 → 0.7905 < 0.7979 | rests on Katz's Sp(2m) monodromy (as read here) + Deligne; measured 0.78989–0.79067 at every prime 700–1500 | note §2(3), §3 |
| the three classes when p ≡ 1 (mod 3) | Feng and Luo's result (EPJ Plus 2025), credited in the note | note §2(1) |
