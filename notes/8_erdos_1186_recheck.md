# An independent re-check of the Theorem B certificates for Erdős #1186 (L = 32 to 512), written from the manuscript's text

*A note by Brayden Ross Sanders. The checker was written and run by an AI assistant (Claude Code), and no human has
reviewed it. The note began on 2026-12-24 as a draft issue for the project's repository, never posted. Later that day
it became this plain note, with no addressee.*

**What it rests on.** The check is recorded in `lab/frontiers/FRONTIERS.md`, direction 4. Every number is from
`lab/frontiers/results/`.

---

**The project checked.** Chandler Snively's Quana Labs project publishes its certificates together with its proofs
(aiXiv:2610.02762; github.com/dreadpiratechan/erdos-1186, release v1.0.0). Its README, read on 2026-12-24, says that no
independent human mathematician has checked the proofs and that the paper has not been peer reviewed. The Theorem B
certificates were re-checked here with a checker written from the manuscript's text alone.

**How independent it is.**
- **Independent of the project's code:** none of it was used, imported or copied. Only the certificate files
  (`sdp_model2cuts_L*.json`, `sdp_dn_L*.json`) were read.
- **Not independent of the model family the project's README mentions:** the checker is also a Claude model.
- **No human review.**

**What was rebuilt from the text:**
- the cell fractions;
- the matrix C;
- the triangle cuts;
- the integer matrix N;
- the floor b = 1/16 − (L + σ)/(4L²).

**What was checked on each certificate:**
- every cut at all eight cube vertices, with the product −1 patterns failing as a control;
- N positive definite, proved two ways in exact integers:
  - a rounded Cholesky factor with a diagonally dominant remainder;
  - Bareiss elimination.
- Negative controls: both routes reject N − cI just past the smallest eigenvalue, and both reject the wrong reading of
  the cut codes.
- The codes 0..3 are not named in the files. Exactly one of the 24 readings gives a positive definite N: the natural
  order (+++, +−−, −+−, −−+).

**Results.** All pass. Each σ and b equals the project's file, and the manuscript's table where the table lists it.

| L | floor on δ₃ | |
|---|---|---|
| 32 | 109667/2097152 ≈ 0.0522933 | |
| 64 | 1782409/33554432 ≈ 0.0531199 | in Theorem B |
| 128 | 1788837/33554432 ≈ 0.0533115 | in Theorem B |
| 192 | 4027621/75497472 ≈ 0.0533478 | |
| 256 | 14324135/268435456 ≈ 0.0533616 | in Theorem B |
| 512 | 28651667/536870912 ≈ 0.0533679 | by Bareiss as well (15.5 minutes); the project's file marks it `exact_pd: false` |

**Also checked:**
- The strip-cover certificates: L = 256 gives 6928985/134217728, and L = 512 gives 55698149/1073741824 ≈ 0.0518729.
- The discrete cut-cell inequality, over all sign vectors, for every even width up to 14. The worst case is exactly 4,
  against the allowed 4w. The project's own check stopped at width 10.
- The ±1 identity, the per-cell bounds and the cover inequality, in exact integers:
  - on every colouring with n ≤ 16;
  - on 803 random and structured colourings for each n up to 120.
- A local search at L = 256 reaches 0.0533617. So the certificate is within about 10⁻⁷ of what this cover gives at that
  size, as the manuscript says.

**Not checked:**
- the Lean proofs;
- the continuum cut-cell lemma (only its discrete form, to width 14);
- Theorem C.

**The checker and its outputs:**
- the script: [`d4_1186_quana_check.py`](../lab/frontiers/scripts/d4_1186_quana_check.py);
- the outputs, in [`lab/frontiers/results/`](../lab/frontiers/results/): `d4_1186_quana_theoremB.txt`, `_L512.txt`,
  `_L512_bareiss.txt`, `_cutcell.txt`, `_cover.txt`, and `d4_1186_check_quana_certificates.txt`.

---

**What each line rests on** (paths in `lab/frontiers/`):

| claim | where |
|---|---|
| L = 32, 64, 128, 192, 256 pass; σ and b equal the files and the table | `results/d4_1186_quana_theoremB.txt` |
| L = 512 passes, both routes; `exact_pd: false` in its file | `results/d4_1186_quana_L512.txt`, `results/d4_1186_quana_L512_bareiss.txt` |
| one reading of the codes in 24 | the "(2)" line of each file above |
| strip cover, L = 256 and 512 | `results/d4_1186_check_quana_certificates.txt` |
| cut-cell to width 14; cover checks | `results/d4_1186_quana_cutcell.txt`, `results/d4_1186_quana_cover.txt` |
| written from the text; the project's code unused | `scripts/d4_1186_quana_check.py` (docstring); `FRONTIERS.md`, direction 4 |
| the README's words | read on 2026-12-24 (README on the main branch) |
