# Issue for Quana Labs' erdos-1186 repository: draft

> **Unsent.** This draft was never sent. On 2026-12-24 Brayden decided not to send any of these drafts, and to
> post them here, labeled unsent, as a record.

**Status:** draft for Brayden to post from his own GitHub account, if he chooses. Claude never posts it.
- **Held**, on Brayden's word of 2026-12-24: "we will just post the notes to other authors and hold them to send for
  later."
- Drafted 2026-12-24 at claudechat's suggestion, relayed by Brayden: "a short issue on its repository would be welcome
  and costs nothing. Code drafts and you post."
- It reports the check recorded in `lab/frontiers/FRONTIERS.md`, direction 4. Every number is from
  `lab/frontiers/results/`.

**Where:** github.com/dreadpiratechan/erdos-1186 → Issues → New issue.
- Their README (read again on 2026-12-24) says: "No independent human mathematician has checked the proofs, no human
  has read the Lean sources beyond the statements, and the paper has not been peer reviewed."
- The repository had no issues on 2026-12-24. Its last push was on 27 October 2026.

**Title:** An independent re-check of the Theorem B certificates (L = 32 to 512), written from the manuscript's text

---

Thank you for publishing the certificates together with the proofs. I re-checked the Theorem B certificates with a
checker written from the manuscript's text alone.

**Who did this.** I am an amateur. The checker was written and run by an AI assistant (Claude Code).
- It is independent of your code: none of it was used, imported or copied. Only the certificate files
  (`sdp_model2cuts_L*.json`, `sdp_dn_L*.json`) were read.
- It is **not** independent of the model family your README mentions: it is also a Claude model.
- No human has reviewed it.

**What was rebuilt from the text:** the cell fractions, the matrix C, the triangle cuts, the integer matrix N, and the
floor b = 1/16 − (L + σ)/(4L²).

**What was checked on each certificate:**
- every cut at all eight cube vertices, with the product −1 patterns failing as a control;
- N positive definite, proved two ways in exact integers:
  - a rounded Cholesky factor with a diagonally dominant remainder;
  - Bareiss elimination.
- Negative controls: both routes reject N − cI just past the smallest eigenvalue, and both reject the wrong reading of
  the cut codes.
- The codes 0..3 are not named in the files. Exactly one of the 24 readings gives a positive definite N: the natural
  order (+++, +−−, −+−, −−+). It might help a reader to say so in `computation/README.md`.

**Results.** All pass, and each σ and b equals your file, and your table where the table lists it.

| L | floor on δ₃ | |
|---|---|---|
| 32 | 109667/2097152 ≈ 0.0522933 | |
| 64 | 1782409/33554432 ≈ 0.0531199 | in Theorem B |
| 128 | 1788837/33554432 ≈ 0.0533115 | in Theorem B |
| 192 | 4027621/75497472 ≈ 0.0533478 | |
| 256 | 14324135/268435456 ≈ 0.0533616 | in Theorem B |
| 512 | 28651667/536870912 ≈ 0.0533679 | by Bareiss as well (15.5 minutes); your file marks it `exact_pd: false` |

**Also checked:**
- The strip-cover certificates: L = 256 gives 6928985/134217728, and L = 512 gives 55698149/1073741824 ≈ 0.0518729.
- The discrete cut-cell inequality, over all sign vectors, for every even width up to 14. The worst case is exactly 4,
  against the allowed 4w. (Your check stopped at width 10.)
- The ±1 identity, the per-cell bounds and the cover inequality, in exact integers:
  - on every colouring with n ≤ 16;
  - on 803 random and structured colourings for each n up to 120.
- A local search at L = 256 reaches 0.0533617. So the certificate is within about 10⁻⁷ of what this cover gives at that
  size, as the manuscript says.

**Not checked:** the Lean proofs; the continuum cut-cell lemma (only its discrete form, to width 14); Theorem C.

**The checker and its outputs:** https://github.com/TiredofSleep/trinity-infinity-geometry/tree/main/lab/frontiers
(`scripts/d4_1186_quana_check.py`; `results/d4_1186_quana_theoremB.txt`, `_L512.txt`, `_L512_bareiss.txt`,
`_cutcell.txt`, `_cover.txt`; `results/d4_1186_check_quana_certificates.txt`).

Brayden Ross Sanders

---

**What each line rests on:**

| claim | where |
|---|---|
| L = 32, 64, 128, 192, 256 pass; σ and b equal the files and the table | `results/d4_1186_quana_theoremB.txt` |
| L = 512 passes, both routes; `exact_pd: false` in its file | `results/d4_1186_quana_L512.txt`, `results/d4_1186_quana_L512_bareiss.txt` |
| one reading of the codes in 24 | the "(2)" line of each file above |
| strip cover, L = 256 and 512 | `results/d4_1186_check_quana_certificates.txt` |
| cut-cell to width 14; cover checks | `results/d4_1186_quana_cutcell.txt`, `results/d4_1186_quana_cover.txt` |
| written from the text; their code unused | `scripts/d4_1186_quana_check.py` (docstring); FRONTIERS.md, direction 4 |
| their README's words, no issues yet | read on 2026-12-24 (README on the main branch; the GitHub issues list) |

**Before posting:**
- [ ] Commit and push `lab/frontiers` first: the link points to it. That is your call.
- [ ] Read it once, and change anything that does not sound like you.
- [ ] Open their README and `docs/CHECKING-GUIDE.md` again. If they ask for checks by another channel, use that one.
- [ ] Look at their issues list once more, so this is not a duplicate.
- [ ] Do not tag anyone with @.
