# coherence_router: the held-out test (25 December 2026)

The code and its whole test record live in the All-or-Nothing-E repository
(github.com/TiredofSleep/All-or-Nothing-E, folder `tests/`). Two of its files are copied here unchanged, so the
prediction ledger (`../../method/`) can point at them:

- `REGISTRATION_v2.md`: Claude (chat)'s five predictions and kill rule for the two-value version on held-out series,
  written before the single run, with the result added after it. The ledger rows are CR.P1–CR.P5.
- `FINDINGS.md`: the three bugs of the first version, and the scores. Its last paragraph describes the folder it
  came in: that folder's README_DRAFT.md became the router repository's README.md, and the licence change it asks
  for (non-commercial, not MIT) has been made there.

**What it is now.** A teaching tool. On held-out series a plain textbook baseline did better (72% against 61%), and
the registered kill rule for it as a classifier triggered.

**Checked again.** Claude Code ran every evaluation script again on another computer on 25 December. Single shares
moved by up to 6 points for the two-value version and 5 for the baseline; the means (60% and 72%), the five
predictions' outcomes and the kill rule came out the same.
