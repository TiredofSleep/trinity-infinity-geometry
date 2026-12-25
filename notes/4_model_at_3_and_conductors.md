# A model of W^7_2 with good reduction at 3, and the conductor read from the nodes

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-11-17 as a draft letter, never sent. On 2026-12-24 it became this plain note, with no addressee.*

**Updated 2026-11-17.** The note this one links to was updated the same day:
- the model at 3 is spelled out;
- a conductor corollary was added and tested against the L-function's functional equation (`verify_conductors.py`,
  all pass).

**The setting.** This concerns the moments of the cubic exponential sums S(a) = Σ_x e((x³ + ax)/p), through the cubics
W^n_2 = {Σ x_i = Σ x_i³ = 0} of Chênevert's thesis (McGill, 2008).
- Chênevert's theorem of §5.7 says the sign part of W^7_2 is the level-35 newform with character ε_35.
- It was found again here from point counts, before the thesis itself was found.
- It is credited to Chênevert everywhere it is mentioned.

**A model with good reduction at 3.** The thesis's conclusion notes that the cohomology of W^7_2 is unramified
outside 5 and 7, though "it is not clear if it admits a model with good reduction at 3." Here is one.
- On Σ x_i = 0 one has Σ x_i³ = 3e_3, so over Z_(3) the closure of W^n_2 is {e_1 = e_3 = 0}.
- Its singular points mod 3 are the sign vectors whose sum is divisible by 9.
- For n = 7 there are none.

**The conductor from the nodes.** The conclusion also suggests vanishing cycles at the ramified primes, and reading
the conductor from geometric data. For odd n these cubics allow both.
- For 5 ≤ l ≤ n the singular points mod l are the sign vectors whose sum is divisible by l. At 3, in the model above,
  they are those whose sum is divisible by 9.
- All are ordinary double points.
- Picard–Lefschetz then makes inertia act on the sign-isotypic part by one reflection for each S_n-orbit of nodes
  whose critical value has odd valuation.

Counting those orbits gives:
- **the determinant:** twisted to weight 0, the sign part has determinant p ↦ (p/A_n), where A_n is n!! with one
  factor of 3 removed from each multiple of 3 (Chênevert's ε_35 at n = 7);
- **the conductor:** 35 at n = 7, the thesis's level; 1155 at n = 11; and 3·5²·7·11·13 at n = 15.

**The evidence.**
- The determinants were read from point counts for n ≤ 27.
- Five more, from n = 29 to 39, were predicted before counting, and all five held.
- At n = 11 and 15 the L-function satisfies its functional equation at those conductors, and fails at rival levels.

The argument, drafted with AI help and not yet reviewed by anyone, is in
[`AIRY_DETERMINANTS_NOTE.md`](../towers/seven_levels/AIRY_DETERMINANTS_NOTE.md).

**CM newforms.** The determinant and the conductor, with Livné's 1995 criterion, make V_7, V_11 and V_15 ⊗ (5/·)
induced from unramified Hecke characters of Q(√−35), Q(√−1155) and Q(√−3003). The traces pin down which ones.
- So V_11 and V_15 are CM newforms of levels 1155 and 3003 (after the twist).
- V_7 is Chênevert's level-35 form again, reached by another route (Corollary 3 in the note).

**Open question.** Is the argument right? It has not been reviewed.

---

**What each claim rests on:**

| claim | status | where |
|---|---|---|
| the closure at 3 is {e_1 = e_3 = 0}; its singular points are the sign vectors with 9 \| sum | proved by hand (Newton's identity Σx³ = e_1³ − 3e_1e_2 + 3e_3, and the Jacobian criterion) | note, §4 Step 4; `verify_determinants.py` D3 (brute force) |
| singular points mod l ≥ 5 are the sign vectors with l \| sum, all ordinary double points | proved; checked by computer to n = 61 | note, Steps 2–3; D3, D4 |
| one reflection per orbit with odd valuation | Picard–Lefschetz (SGA 7 XV) plus the sign of the stabilizer | note, Steps 5–6; D6, D7 |
| the determinant (p/A_n) | proof sketch, unreviewed; read to n = 27; five blind predictions held | note, §2–§4; round 28 |
| the conductors 35, 1155, 3·5²·7·11·13 | the same sketch; the functional equation holds to 10⁻¹⁵ there and fails at rival levels | note, Corollary 2; `verify_conductors.py` |
| V_7, V_11, V_15 ⊗ (5/·) are CM newforms | Livné 1995 + Theorem 8 + Corollary 2 (the same sketch); the Hecke characters are pinned by the traces at every good prime to 401 | note, Corollary 3; `CM_PIECES.md`; `verify_cm_pieces.py` |
