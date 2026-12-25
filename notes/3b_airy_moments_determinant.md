# A determinant formula for the Airy moments, in the shape of Yun's (p/d!!)

*A note by Brayden Ross Sanders, written with AI assistance (Claude Code) and not reviewed by anyone. It began on
2026-11-17 as a short draft letter, never sent. On 2026-12-24 it became this plain note, with no addressee.*

**Revised 2026-11-17**, after the literature check found Livné (1987) and Chênevert (2008). This note and the page it
links to credit them.

**The setting.** This concerns the moments of the cubic exponential sums S(a) = Σ_x e((x³ + ax)/p), following Livné
(1987) and Chênevert's thesis (McGill, 2008).
- For odd n, the new part of the n-th moment is carried by V_n.
- V_n is the sign part (under S_n) of the primitive middle cohomology of Livné's smooth cubic
  {x_1 + ⋯ + x_n = x_1³ + ⋯ + x_n³ = 0} in P^(n−1).

**The formula.** In every case computed, det V_n((n − 3)/2) is the Jacobi symbol (p/A_n), where A_n is n!! with one
factor of 3 removed from each multiple of 3.
- For n = 7 this is in Chênevert's thesis, where V_7 is the level-35 newform with character ε_35.
- In general it has the shape of Yun's Theorem 1.2.3 for the Kloosterman moments (Compositio Math. 2015,
  arXiv:1308.3920).
- The missing 3s come from Σx_i³ = 3e_3 on Σx_i = 0. At 3 the cubic has the better model e_1 = e_3 = 0, whose ordinary
  double points are the sign vectors with sum divisible by 9.

**The evidence.**
- The determinants were read from point counts for n ≤ 27.
- They were also predicted for n = 29, 31, 33, 35 and 39 before counting. The predictions held at every prime from 41
  to 151.

**The proof sketch.** It is by Picard–Lefschetz, drafted with AI help and not reviewed by anyone. It is in a short
note: [`AIRY_DETERMINANTS_NOTE.md`](../towers/seven_levels/AIRY_DETERMINANTS_NOTE.md).

**Open questions.** Is the formula known? Is the argument right?
