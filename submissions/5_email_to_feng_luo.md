# Email to Lingxuan Feng and Shunlong Luo: final draft

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** ready for the author to send from the author's own email. Claude never sends it.
- Drafted 2026-11-17, at the author's request ("1 and 2 yes, keep it in the tower").
- Revised after round 31, as asked: "1 yes, round 31 first, then the email". The first observation is now the
  pattern by p mod 3.
- Updated after round 32 ("yes, round 32 at the edge"): the pattern's end at 31, 37 and 43.
- Updated 2026-11-18 after "make it rigor": the p = 7 proof now has rigorous bounds (interval arithmetic with its
  own cosine enclosures, lemmas in exact rational arithmetic), so the email no longer says "double precision".
- Updated 2026-11-21 ("1 yes, then p = 5 alongside everything else"): the optimum at 5 is now proved too, one
  orbit of 500 states. That is their own case, so the subject and the first observation now lead with it.
- Updated 2026-11-24 ("go", option a): the theorems at 3, 5 and 7 are now proved a second time, by a separate program
  in Arb's ball arithmetic. One clause in the email and one row of the table below say so.
- It links the note `towers/seven_levels/QUDIT_NEGATIVITY_NOTE.md`, which keeps the result in the tower, off the front
  page.

**To:** Lingxuan Feng and Shunlong Luo, State Key Laboratory of Mathematical Sciences, Academy of Mathematics and
Systems Science, Chinese Academy of Sciences, Beijing.
- Their addresses are listed on the APS page of their paper (Phys. Rev. A 113, 042434):
  https://journals.aps.org/pra/abstract/10.1103/d36z-tb7h
  - Feng: fenglingxuan at amss dot ac dot cn
  - Luo: luosl at amt dot ac dot cn
- Check them there before sending, and send to both.

**Subject:** The optimal diagonal gates at p = 5 and 7 (computer-assisted proofs), and a pattern by p mod 3

---

Dear Professor Luo and Lingxuan Feng,

I am an amateur who has been studying, with AI assistance, the Wigner negativity of single-qudit diagonal magic states,
after reading your papers on the optimality of the Howard–Vala T gate. Two observations may interest you.

First, on your open question. For every prime up to 23, our searches find the T gate to be the most Wigner-negative
diagonal gate exactly when p = 3 or p ≡ 1 (mod 3). From 29 on it is beaten everywhere.
- At p = 5, 11, 17 and 23, all ≡ 2 (mod 3), we find explicit diagonal states that beat the T state. At 5 this is your
  result, and we can now prove the optimum there. A rigorous branch and bound shows that no diagonal state on five
  levels has Σ|W| above 1.97757582130854…, and that the optimal states form exactly one orbit of 500 under the
  diagonal Clifford group, matching your count. The optimum's one symmetry is an antiunitary reflection. A second,
  separately written program, in Arb's ball arithmetic, proves it again.
- At p = 7 we can prove it. A computer-assisted branch and bound over every phase vector shows Σ|W| ≤ 2.4503041185
  for every diagonal state on seven levels, with equality only at the best class of T states. Every bound in it is
  rigorous: rounding errors are enclosed, the cosines come from the program's own interval enclosures, and the
  lemmas at the maximizers are proved in exact rational arithmetic. It is not formally verified in a proof
  assistant. A floating-point version of the same program fails at p = 5, as your result says it must.
- At p = 13 and 19 the same fixed numerical search, about 650 optimizations, returns only the best T state
  (Σ|W| = 3.204742 and 3.873476). That is evidence, not a proof.
- A plausible reason is your three Clifford classes of T gates when p ≡ 1 (mod 3). The best class sits near 0.889√p,
  above the roughly 0.88√p that other diagonal states reach, while for p ≡ 2 the single class sits near 0.85√p.
- The pattern ends where we predicted it would. The best class tends to (8/(3π))√p ≈ 0.849√p, and from p = 31 it is
  below the other states: at 31, 37 and 43 we find diagonal states that beat it. So the T gate's optimality looks
  like a small-prime fact: at 3, 7, 13 and 19.

Second, as p grows the T state's Wigner norm tends to (8/(3π))√p, by the semicircle law for Birch sums. That is above
the Haar-random value √(2/π)√p, and every T state beat the exact random mean at every prime we checked, from 31 to 5000.
Higher-degree phase gates do no better. Their limits are the mean absolute trace of a random USp(2m) matrix, and for
degrees 5 and 6 that is 0.7905, below the random value 0.7979. So among polynomial phase gates, only the cubic level
is asymptotically more negative than random states.

We registered every prediction before computing. All held except two guesses that something beats the T state at
p = 7. Both failed, and their failure led us to the pattern above. A short note with the statements, tables and
evidence is here:
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/towers/seven_levels/QUDIT_NEGATIVITY_NOTE.md

Does the pattern agree with your own computations, and do you know a reason the classes should decide it? Even a brief
reply would help me a great deal.

With thanks and respect,
Brayden Ross Sanders
Hot Springs, Arkansas

---

**What each sentence rests on** (so you can answer a follow-up yourself):

| claim | status | where |
|---|---|---|
| T beaten at 5, 11, 17, 23 (≡ 2 mod 3) | explicit witnesses from the fixed search; at 5 it agrees with their result | note §2(6)–(7); `fine_phases_test.log`, `diagonal_coin_test.log` |
| the optimum at 5 is one orbit of 500, Σ\|W\| = 1.97757582130854… | proved, computer-assisted, with rigorous bounds: the generalized program certifies the neighbourhoods of the 20 maximizers in D itself (signs, interval Hessian, Krawczyk) and discards 629 676 boxes; it reproduces Li–Luo at 3 | note §2(6); `diagonal_optimum/OPTIMUM.md`, `bb5.log` |
| the second proof (3, 5 and 7) | a separate program in Arb's ball arithmetic (python-flint), with Arb's own cos and sin and none of the first program's arithmetic: 780 204 boxes at 5, 100 185 058 at 7 (9.6 hours); encloses the optimum at 5 in [1.97757582130854207, 1.97757582130854211]. The candidates' symmetries, which neither program checks, are checked in integer arithmetic. The mathematics (the reduction and the bounds' derivation) is shared, so running twice does not check it | `diagonal_optimum/OPTIMUM.md`, `arb_check.py`, `arb5.log`, `arb7.log`, `symmetry_check.log` |
| T optimal at 7 | proved, computer-assisted, with rigorous bounds: branch and bound over all phases, every rounding enclosed, its own cos/sin enclosures, lemmas in exact rational arithmetic, 47 174 654 boxes all discarded; a separate AI review (not a human referee) found nothing that breaks it. The float version (47 136 512 boxes) fails at 5, as it must | note §2(6); `t7_rigorous/RIGOROUS.md`, `t7_rigorous/t7_rigorous.log`; `t_optimal_7.py` |
| T unbeaten at 13, 19 (≡ 1 mod 3) | numerical: about 690 optimizations each, all returning the T state; not a proof | note §2(7); `diagonal_coin_test.log` |
| at 3 the T gate is optimal | their own theorem with Li (*Phys. Lett. A* 2023), reproduced by our search | note §2(4); `fine_phases_calibrate.log` |
| the classes as the reason | an observation (0.889√p for the best class against about 0.88√p for the others), not a proof | note §2(7) |
| the pattern ends at 31, 37, 43 | explicit witnesses from the same search, predicted before it ran (round 32); the 43 margin is thin (0.8759 against 0.8756) | note §2(7); `diagonal_coin_edge.log` |
| T state's norm → (8/(3π))√p | theorem (equidistribution of Birch sums: Livné, Katz); measured mean 0.84890 at 1000–3000 | note §2(1), §3 |
| above the random mean at every prime 31–5000 | measured, every class, against the exact formula p·E\|2X − 1\| | note §2(2), §3 |
| degrees 5, 6 → 0.7905 < 0.7979 | rests on Katz's Sp(2m) monodromy (as we read it) + Deligne; measured 0.78989–0.79067 at every prime 700–1500 | note §2(3), §3 |
| the three classes when p ≡ 1 (mod 3) | their own result (EPJ Plus 2025), credited in the note | note §2(1) |

**Before sending:**
- [ ] Read it aloud once and change anything that does not sound like you.
- [ ] Open the link and check that the note displays.
- [ ] Take the addresses from the APS page and send to both. Keep it to one link and no attachments.
- [ ] Order: this one does not depend on the other emails, so it can go whenever you like. If you want one thing at a
      time, send it after Chênevert's.
- [ ] If a reply comes, save it (or a note of what was said) with the date.
