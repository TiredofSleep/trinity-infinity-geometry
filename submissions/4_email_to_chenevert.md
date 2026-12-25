# Email to Gabriel Chênevert: final draft

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** ready for the author to send from the author's own email. Claude never sends it.
Drafted 2026-11-17. The note it links to was updated the same day: the model at 3 is spelled out, and a conductor
corollary was added and tested against the L-function's functional equation (`verify_conductors.py`, all pass).

**To:** Gabriel Chênevert, professor of mathematics and computer science at JUNIA in Lille, France (formerly ISEN
Lille), and head of that department according to the personal page https://krab.fr/chenevert/. It is the right
person: the same page lists the McGill thesis (2008).
- The address is on https://krab.fr/chenevert/contact.html, written as a riddle: first name, a dot, last name without
  the accent, at junia dot com. Check it there before sending.

**Subject:** A model of your W^7_2 with good reduction at 3

---

Dear Professor Chênevert,

I am an amateur who has been studying, with AI assistance, the moments of the cubic exponential sums
S(a) = Σ_x e((x³ + ax)/p) through the cubics W^n_2 = {Σ x_i = Σ x_i³ = 0} of your thesis. I should say first that we
found your theorem of §5.7 again from point counts before we found your thesis: the sign part of W^7_2 is the level-35
newform with character ε_35. It is now credited to you everywhere we mention it.

Your conclusion notes that the cohomology of W^7_2 is unramified outside 5 and 7, though "it is not clear if it admits
a model with good reduction at 3." Here is one. On Σ x_i = 0 one has Σ x_i³ = 3e_3, so over Z_(3) the closure of W^n_2 is
{e_1 = e_3 = 0}. Its singular points mod 3 are the sign vectors whose sum is divisible by 9, and for n = 7 there are
none.

Your conclusion also suggests vanishing cycles at the ramified primes, and reading the conductor from geometric data.
For odd n these cubics allow both. For 5 ≤ l ≤ n the singular points mod l are the sign vectors whose sum is divisible
by l, and at 3 (in the model above) those whose sum is divisible by 9. All are ordinary double points. Picard–Lefschetz
then makes inertia act on the sign-isotypic part by one reflection for each S_n-orbit of nodes whose critical value
has odd valuation. Counting those orbits gives:

- the determinant: twisted to weight 0, the sign part has determinant p ↦ (p/A_n), where A_n is n!! with one factor of
  3 removed from each multiple of 3 (your ε_35 at n = 7);
- the conductor: 35 at n = 7, your level; 1155 at n = 11; and 3·5²·7·11·13 at n = 15.

We read the determinants from point counts for n ≤ 27, and predicted five more, from n = 29 to 39, before counting; all
five held. At n = 11 and 15 the L-function satisfies its functional equation at those conductors, and fails at rival
levels. A short note with the argument, drafted with AI help and not yet reviewed by anyone, is here:
https://github.com/TiredofSleep/trinity-infinity-geometry/blob/main/towers/seven_levels/AIRY_DETERMINANTS_NOTE.md

Does the argument look right to you? Even a one-line answer would help me a great deal.

With thanks and respect,
Brayden Ross Sanders
Hot Springs, Arkansas

P.S. With the determinant and the conductor, Livné's 1995 criterion makes V_7, V_11 and V_15 ⊗ (5/·) induced from
unramified Hecke characters of Q(√−35), Q(√−1155) and Q(√−3003), and the traces pin down which ones. So V_11 and
V_15 are CM newforms of levels 1155 and 3003 (after the twist), and V_7 is your level-35 form again, reached by
another route (Corollary 3 in the note).

---

**What each sentence rests on** (so you can answer a follow-up yourself):

| claim | status | where |
|---|---|---|
| the closure at 3 is {e_1 = e_3 = 0}; its singular points are the sign vectors with 9 \| sum | proved by hand (Newton's identity Σx³ = e_1³ − 3e_1e_2 + 3e_3, and the Jacobian criterion) | note, §4 Step 4; `verify_determinants.py` D3 (brute force) |
| singular points mod l ≥ 5 are the sign vectors with l \| sum, all ordinary double points | proved; checked by computer to n = 61 | note, Steps 2–3; D3, D4 |
| one reflection per orbit with odd valuation | Picard–Lefschetz (SGA 7 XV) plus the sign of the stabilizer | note, Steps 5–6; D6, D7 |
| the determinant (p/A_n) | proof sketch, unreviewed; read to n = 27; five blind predictions held | note, §2–§4; round 28 |
| the conductors 35, 1155, 3·5²·7·11·13 | the same sketch; the functional equation holds to 10⁻¹⁵ there and fails at rival levels | note, Corollary 2; `verify_conductors.py` |
| V_7, V_11, V_15 ⊗ (5/·) are CM newforms (P.S.) | Livné 1995 + Theorem 8 + Corollary 2 (the same sketch); the Hecke characters are pinned by the traces at every good prime to 401 | note, Corollary 3; `CM_PIECES.md`; `verify_cm_pieces.py` |

**Before sending:**
- [ ] Read it aloud once and change anything that does not sound like you.
- [ ] Take the address from the contact page, and send from the address where you want replies.
- [ ] Open the link and check that the note displays. Its title is now "The determinant and conductor of the Galois
      representations attached to the Airy moments".
- [ ] Keep it to one question and one link, with no attachments. English is fine, since the thesis is in English. Do
      not add a machine translation.
- [ ] Order (chosen 2026-11-17): this one first, and Yun's about a week later, so that any correction from Chênevert
      is in the note before Yun reads it.
- [ ] If a reply comes, save it (or a note of what was said) with the date. It would be the first outside review of
      Theorem 8.
