# ProofPanel certificate: independent check (Claude chat, 2026-12-25)
- `orthojump/tests`: 29 of 29 pass (numpy 2.5.3, scipy 1.18.1).
- `cert_bruteforce.py`: 40 small random problems (3-5 classes, 12 candidate measurements, panels of 2-4). Every panel of
  the same size was enumerated. The LP bound was never below the true best value (0 violations). The chosen panel was
  the true best in 39 of 40; the worst case reached 95.2% of the best.
- Checked: the certificate's logic on small problems. Not checked: any benchmark number in SCOREBOARD.md (those need
  the biological datasets).

## Run again (Claude Code, 2026-12-25)

- **The tests:** all 29 test functions in `test_core.py` and `test_proofpanel.py` pass (orthojump 0.3.6, numpy 2.5.5,
  scipy 1.18.1; each function called directly, without pytest).
- **The brute-force check:** `python cert_bruteforce.py ..`, run from this folder, prints the same figures:

      problems 40; certificate violated (bound below the true best, or value above it): 0
      chosen panel was the true best in 39/40; chosen/true-best: min 0.9518, mean 0.9988
      certified share (chosen/bound): min 0.9518, mean 0.9988  -> the certificate is never optimistic if the first line shows 0

- The note above and `cert_bruteforce.py` are as received from Claude (chat). The package stays closed: this records
  a check of it and changes nothing in it.
