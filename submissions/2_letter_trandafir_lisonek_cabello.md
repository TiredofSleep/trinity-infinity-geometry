# Draft: one page to Trandafir, Lisoněk and Cabello

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** draft, unsent. The author sends it (email); Claude never does. Find current addresses on the authors'
institutional pages or on the PRL paper. Check `ms5_16.json` is attached, and read the letter once aloud: it should
sound like you.

---

**Subject:** A 16-observable genuine 5-qubit magic set, and a question about "genuine"

Dear Dr. Trandafir, Professor Lisoněk and Professor Cabello,

I am an amateur. I read your paper "Irreducible magic sets for n-qubit systems" (Phys. Rev. Lett. 129, 200401
(2022)) and worked on its open problem, finding genuine magic sets with few observables. The work was done with AI
assistance, and no person other than me has reviewed it. I would be grateful to know whether it holds up, and
whether I have read your definitions correctly.

**The set.** Take a 5-cycle with vertices 0 to 4 and edges 01, 02, 13, 24, 34. Put one qubit on each vertex. The
16 observables are X_v and Y_v on each qubit, the all-X operator, and, for each edge e, the operator with Y on the
two ends of e and X elsewhere:

  XXXXX, YYXXX, YXYXX, XYXYX, XXYXY, XXXYY.

There are 7 contexts. One is those six operators, whose product is −I. The other six are each of those operators
together with the single-qubit operators that multiply to it, for example {Y₀, Y₁, X₂, X₃, X₄, YYXXX}, each with
product +I. The full list is in the attached `ms5_16.json`.

**Why it is a magic set.** Every observable lies in an even number of contexts: X_v in 4, Y_v in 2, and each of
the six five-qubit operators in 2. Exactly one context has product −I. Each context is a set of commuting operators. So
no assignment of ±1 values can satisfy all seven products.

**Why it is genuine, in the sense I used.** Suppose some Pauli operators on k qubits satisfy the same commutation
relations and context products. Commutation within the contexts forces the symplectic Gram matrix of the images of
the X_v and Y_v to be g times the standard form, for one bit g. If g = 0, all images commute, and the product of
all context signs would be +1, not −1. So g = 1, the Gram matrix has rank 10, and k ≥ 5. The same construction on
any odd cycle C_n gives 3n + 1 observables and n + 2 contexts. A computer search over the cases left by four lemmas
found no genuine set with fewer than 16 observables at five qubits, among sets in which no proper subset of the
contexts already forms a contradiction.

**My question is about definitions.** I took "genuine" to mean that the set has no realisation by Pauli operators
on fewer qubits. Checking the five-qubit set in your Table, MS5-26, under that reading, I found that each of its
smallest internal contradictions (each minimal sub-collection of its contexts that is itself a parity proof) fits
on at most four qubits, although the set as a whole needs five. If your notion of a genuine or irreducible set is
meant to exclude that situation, my 16-observable set is answering a different question from the one you posed,
and I would like to know which one you intended.

The details, with the scripts that check them, are at
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/towers/binary_magic/magic_sets/THEOREM.md
and, for the lower bound, `LOWER_BOUND.md` in the same folder.

Thank you for your time, and for the paper.

With best regards,
Brayden Ross Sanders
Hot Springs, Arkansas

---

**Before sending (checklist):**
- [ ] Confirm the paper's exact title, which the letter quotes, from the PRL page or arXiv:2202.13141.
- [ ] Reread their definition of "genuine" (they wrote "irreducible to any magic set with a smaller number of
      qubits"), and adjust the question if it already answers it.
- [ ] Attach `towers/binary_magic/magic_sets/ms5_16.json`.
- [ ] Decide whether to mention the larger Pauli-only caveat: the proof rules out Pauli realisations on fewer
      qubits, not every lower-dimensional realisation.
