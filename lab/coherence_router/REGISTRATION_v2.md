# Registration: coherence_router v2 on held-out series
Written 2026-12-25 by Claude (chat), before the held-out script below was run even once.
router_v2.py and baseline_std.py are frozen; their hashes are in frozen_hashes.txt:
e13257adc9e8a29012ceb91c05414626fdcab2b08a8a3071afacb8b64d053a60  router_v2.py
d5c2a74a4786260bead7c1dc294168aa53c41f7443251c45903891524ce82cd2  baseline_std.py

Development result already seen (eval_v2_dev.txt): v2 87%, baseline 86% overall; the baseline scored 100% on every
class it has a label for, v2 failed Lorenz (0%).

Held-out classes (none used in development): Rossler, Mackey-Glass, Ikeda map, sine map, Henon with 5% noise,
logistic period 4, two incommensurate sines, square wave, sawtooth, van der Pol, damped ring-down, exponential
approach, Student-t noise, random walk with drift; and two with no single answer (MA(3) noise, AR(2) noisy oscillator).
100 trials per class, 200 samples, seed 777.

Predictions (Claude's):
P1  v2's mean over the 14 classes with one right answer is at least 60%.
P2  Leaving out the 'driven' class, the baseline's mean is at least v2's.
P3  v2 scores under 50% on Rossler and on Mackey-Glass (they need more than two past values).
P4  v2 scores at least 90% on each of: sine map, logistic period 4, square wave.
P5  On random walk with drift the baseline says 'chaotic' at least half the time; v2 says 'driven' at least half the time.

Kill rule for v2 as a product: if, leaving out 'driven', the baseline beats v2 by 10 points or more, v2 has no selling
point as a dynamics classifier beyond the 'driven' label and the fit-quality refusal.
The script runs once. No threshold is changed afterwards.

---
## Result (added after the single run; eval_v2_heldout.txt)
Mean over the 14 classes with one right answer: original 44%, repaired one-value 48%, v2 61%, baseline 72%.
Leaving out 'driven' (13 classes): v2 64.7%, baseline 77.7%.
P1 held (61%, bar 60%).  P2 held.  P3 held (0% and 0%).
P4 failed: sine map 5% (the fitted map diverged in 94% of trials); period 4 and square wave were 100%.
P5: v2 half failed ('driven' 14%). The baseline half was not recorded by the script (its label on that class was
    not printed, only that it was never right); an omission in the script, left as is.
Kill rule: triggered. The baseline leads by 13 points with 'driven' left out.
