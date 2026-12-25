# coherence_router (repository All-or-Nothing-E): test results, 25 December 2026
Tested: `tig_engine_real.py` (`Fitter.fit` -> `Op.band`), the only classifier code in the repository.

## Repository problems
- The module the README describes (`coherence_router`, zero dependencies) is not in the repository; the tests import it
  and cannot run. The code present needs numpy. `pip install coherence_router` fails: no such package on PyPI.
- LICENSE says non-commercial only; README and setup.py say MIT. Brayden chose non-commercial on 25 December.
- setup.py's URL points to a different repository.

## Three bugs (eval_followup.txt)
1. A fitted map that settles to one point passes the periodicity test, so noise and Lorenz came out "periodic".
2. The test orbit always starts at 0.5 whatever the data's range; the same noise series changed label in 97 of 200
   trials after adding 50.
3. No fit-quality check: white noise (fit explains under 1%) was labelled CRYSTAL, "healthy", 70-74% of the time.

## Scores (share of trials labelled correctly, mean over classes with one right answer)
| Version | Development set (14 classes) | Held-out set (14 classes) |
|---|---|---|
| Original | 38% | 44% |
| Repaired, one past value (router_fixed.py) | 65% | 48% |
| Two past values (router_v2.py) | 87% | 61% |
| Baseline: nearest-neighbour forecast + 0-1 test (baseline_std.py) | 86% | 72% |

The held-out run was registered first (REGISTRATION_v2.md): three of Claude's five predictions held, one failed, one
was half failed and half unrecorded. **The registered kill rule triggered:** leaving out the one class only the router
can label, the baseline led by 13 points (77.7% to 64.7%). The router is not a competitive dynamics classifier.

## Brayden's decision (25 December): keep it as a teaching tool
See README_DRAFT.md and coherence_router.py in this folder. Licence: non-commercial (his choice the same day); the README and setup.py still say MIT and must be changed.
