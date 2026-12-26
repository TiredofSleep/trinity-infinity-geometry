# coherence_router

**A teaching tool.** It fits a simple rule to a series of numbers, "the next value is a quadratic function of the
last two", and tells you how that rule behaves: settles, oscillates, is chaotic, or drifts. If the rule does not fit
the data, it says so instead of guessing.

**It is not a general-purpose classifier.** On held-out test series a plain textbook baseline did better (72% to
61%). The numbers are below. Earlier versions of its README claimed uses in server monitoring, finance and "any time
series"; those claims were not supported by tests and have been removed.

```python
import math
from coherence_router import classify

s = [0.3]
for _ in range(99): s.append(3.8 * s[-1] * (1 - s[-1]))      # a chaotic rule
classify(s)                                                  # "MOLECULAR"
classify([0.5 + 0.3 * math.sin(i * 0.3) for i in range(100)])  # "CELLULAR"
classify([0.5] * 20)                                         # "CRYSTAL"
```
Needs numpy. One file: copy `coherence_router.py` into your project (it is not on PyPI). Run
`python test_coherence_router.py` in this folder for the examples above and three more checks.

## Labels
| Label | Meaning |
|---|---|
| CRYSTAL, ORGANIC | settles to a steady value (fast, slow) |
| CELLULAR | oscillates: periodic or quasi-periodic |
| MOLECULAR | chaotic |
| DRIVEN | random fluctuation about a stable level |
| UNMODELLED | the rule explains under half the variation; no label given |
| VOID, SPARK | the fitted rule runs away (fast, slow) |

## What it gets right and wrong (200 samples per series, 100 trials each, registered before the run)
| Series | Right answer | This tool | Textbook baseline |
|---|---|---|---|
| Hénon map with 5% noise | chaotic | 98% | 100% |
| logistic map, period 4 | periodic | 100% | 100% |
| two sines with unrelated periods | periodic | 100% | 100% |
| square wave | periodic | 100% | 14% |
| van der Pol oscillator | periodic | 100% | 100% |
| damped ring-down | settles | 100% | 100% |
| exponential approach to a level | settles | 100% | 100% |
| heavy-tailed noise | noise | 100% | 100% |
| sawtooth | periodic | 38% | 2% |
| random walk with drift | driven | 14% | 0% |
| sine map (chaos, not quadratic) | chaotic | 5% | 98% |
| Rössler system | chaotic | 0% | 0% |
| Mackey–Glass | chaotic | 0% | 100% |
| Ikeda map | chaotic | 0% | 96% |
| **mean over 14 classes** | | **61%** | **72%** |

These are the registered run's numbers (`tests/eval_v2_heldout.txt`). The same script with the same seed, run again
on another computer, gave 60% and 72%; single shares moved by up to 6 points for this tool and 5 for the baseline.
The conclusion did not change (`tests/README.md`).

## Why it fails where it fails
- It remembers two past values. Systems that need more (Rössler, Mackey–Glass) look like plain oscillations to it.
- Its rule is a quadratic. Chaos from another kind of rule (sine map, Ikeda) fits badly or runs away.

## History
The first version (February 2026) used one past value and had three bugs: it called anything that settled "periodic",
its answer depended on the units of the data, and it labelled pure noise "healthy". The findings are in
`FINDINGS.md`, the registered held-out test in `REGISTRATION_v2.md`, and every test's code and output in `tests/`.

## Limits
Thresholds (fit quality 0.5, settling 0.02, Lyapunov 0.05) are conventions, fixed before the held-out test and not
tuned afterwards. No expert has reviewed this.

## Licence
Non-commercial. See [LICENSE](LICENSE): free to use, copy and modify for personal and educational purposes; any
commercial use needs written permission from 7Site LLC.

## Where it came from
- **First published** in the All-or-Nothing-E repository (github.com/TiredofSleep/All-or-Nothing-E, February 2026).
  That repository is now archived on GitHub, so it is read-only.
- **Its 25 December update could not be pushed there.** This page, the module, the checks and the test record are
  carried forward here instead.
  - The archived repository's README and setup.py still say MIT. Its LICENSE file is the non-commercial licence
    copied here.
  - The first version, `tig_engine_real.py`, stays there. The test scripts take its path for their "original"
    column (`tests/README.md`).
- **Who did what.** Claude (chat) found the bugs, wrote the repaired and two-value versions and the baseline, and
  registered the held-out test before its single run. Claude Code checked the record and ran every script again.
- **The prediction ledger** (`../../method/`) holds the five registered predictions as rows CR.P1–CR.P5, pointing at
  `REGISTRATION_v2.md`. Three held and two died.
