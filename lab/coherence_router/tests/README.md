# Test record (25 December 2026)

Claude (chat) found the bugs, wrote the repaired and two-value versions and the baseline, registered the held-out
test and ran it once. Claude Code checked the record and ran every script again. `../FINDINGS.md` has the results;
`../REGISTRATION_v2.md` has the registered held-out test and its result.

| File | What it is |
|---|---|
| `../FINDINGS.md` | the three bugs of the first version, and the scores |
| `../REGISTRATION_v2.md` | the held-out test, registered before its single run, with the result added after it |
| `frozen_hashes.txt` | sha256 of `router_v2.py` and `baseline_std.py` at registration (of the files with LF line ends, as git stores them) |
| `router_fixed.py` | the first version, repaired (one past value) |
| `router_v2.py` | the version tested (two past values); the same file as `../coherence_router.py` |
| `baseline_std.py` | the textbook baseline: a nearest-neighbour forecast and the 0–1 test for chaos (Gottwald and Melbourne) |
| `eval_router.py`, `eval_followup.py`, `eval_fixed.py`, `eval_v2_dev.py` | the development tests |
| `eval_v2_heldout.py` | the registered held-out test |
| `eval_*.txt` | the outputs of the registered runs |
| `rerun_2026-12-25/` | the same five scripts, run again on another computer |

Run from this folder. The "original" column needs the first version, `tig_engine_real.py`, which stays in the
archived All-or-Nothing-E repository; give its path:

    python eval_v2_dev.py PATH/tig_engine_real.py
    python eval_v2_heldout.py PATH/tig_engine_real.py eval_v2_dev.py

## The re-run

- `eval_followup.py` reproduced exactly. The other four moved by a few points: up to 1 point in the development
  tests; in the held-out test up to 6 points for the two-value version (sawtooth, 38% to 32%), 5 for the baseline
  (square wave, 14% to 19%) and 8 for the original (sawtooth).
- Held-out means: two-value version 60% (registered run 61%), baseline 72% (72%). Leaving out "driven": 63.8%
  against 77.9% (registered run 64.7% against 77.7%). The kill rule triggers in both.
- The predictions come out the same: P1 held (60.4%, bar 60%), P2 held, P3 held (0% and 0%), P4 failed (sine map
  1%), P5 half failed ("driven" 16%).

`../FINDINGS.md` lists three problems of the All-or-Nothing-E repository: the missing module, "MIT" in its README and
setup.py, and setup.py's URL. They were fixed on 25 December in a copy of that repository, but it is archived on
GitHub and read-only, so the fix could not be pushed. The code is carried forward here instead. The last paragraph of
`../FINDINGS.md` describes the folder it came in: the `README_DRAFT.md` it names became `../README.md`, and its
`coherence_router.py` is `../coherence_router.py`.
