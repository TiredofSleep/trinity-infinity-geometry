# A 16-observable genuine 5-qubit magic set, and a question about "genuine"

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-11-16 as a draft letter, never sent. On 2026-12-24 it became this plain note, with no addressee.*

It concerns "Irreducible magic sets for n-qubit systems" by Trandafir, Lisoněk and Cabello (Phys. Rev. Lett. 129,
200401 (2022); arXiv:2202.13141), and the question of genuine magic sets with few observables. The paper's title is
given as the draft quoted it; it matches the arXiv listing (checked 2026-12-24).

**A correction, 2026-12-24.** The comparison with the paper's 26 needs its conditions.
- The paper's exhaustive search covered only sets in which every observable lies in exactly four contexts, each of
  four or five observables. It found none with fewer than 19 observables there. The set below lies outside that
  class: its observables lie in two or four contexts, and its contexts have six.
- The paper's 26-observable set comes from a table of examples found by another method. The paper does not claim it
  is minimal, and it lies outside the searched class too.
- The challenge the paper closes with asks for vertex-transitive sets with few observables (so far MS4-21 and
  MS5-27). The set below is not vertex-transitive, so it does not answer that challenge.
- So 16 is fewer than any five-qubit set the paper lists. It beats no minimum the paper proved.

**The set.** Take a 5-cycle with vertices 0 to 4 and edges 01, 02, 13, 24, 34. Put one qubit on each vertex. The
16 observables are:
- X_v and Y_v on each qubit;
- the all-X operator;
- for each edge e, the operator with Y on the two ends of e and X elsewhere.

The all-X operator and the five edge operators are:

  XXXXX, YYXXX, YXYXX, XYXYX, XXYXY, XXXYY.

There are 7 contexts:
- one is those six operators, whose product is −I;
- each of the other six is one of those operators together with the single-qubit operators that multiply to it, for
  example {Y₀, Y₁, X₂, X₃, X₄, YYXXX}. Each has product +I.

The full list is in [`ms5_16.json`](../towers/binary_magic/magic_sets/ms5_16.json).

**Why it is a magic set.** Every observable lies in an even number of contexts: X_v in 4, Y_v in 2, and each of
the six five-qubit operators in 2. Exactly one context has product −I, and each context is a set of commuting
operators. So no assignment of ±1 values can satisfy all seven products.

**Why it is genuine, in the sense used here.**
- Suppose some Pauli operators on k qubits satisfy the same commutation relations and context products.
- Commutation within the contexts forces the symplectic Gram matrix of the images of the X_v and Y_v to be g times the
  standard form, for one bit g.
- If g = 0, all images commute, and the product of all context signs would be +1, not −1.
- So g = 1, the Gram matrix has rank 10, and k ≥ 5.

The same construction on any odd cycle C_n gives 3n + 1 observables and n + 2 contexts.

A computer search over the cases left by four lemmas found no genuine set with fewer than 16 observables at five
qubits. The search covered sets in which no proper subset of the contexts already forms a contradiction.

**A caveat.** The proof rules out realisations by Pauli operators on fewer qubits, not every lower-dimensional
realisation.

**An open question about definitions.**
- "Genuine" was read here as: the set has no realisation by Pauli operators on fewer qubits. The paper's own words
  are "irreducible to any magic set with a smaller number of qubits".
- Under the reading used here, the paper's five-qubit set MS5-26 behaves differently in its parts and as a whole:
  - its smallest internal contradictions fit on at most four qubits (each is a minimal sub-collection of its contexts
    that is itself a parity proof);
  - the set as a whole needs five.
- If the paper's notion is meant to exclude that situation, the 16-observable set answers a different question from
  the one the paper posed. Which one was intended is open.

**Details.** The statements, with the scripts that check them, are in
[`THEOREM.md`](../towers/binary_magic/magic_sets/THEOREM.md) and, for the lower bound,
[`LOWER_BOUND.md`](../towers/binary_magic/magic_sets/LOWER_BOUND.md).
