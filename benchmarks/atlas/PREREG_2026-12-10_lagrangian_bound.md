# Preregistration: a fast certificate for CellCover (queue item 13)

Registered 10 December 2026, before the bound was run on any kidney key.

## Why

CellCover's certificate solves an LP (`orthojump/cellcover.py`, `_lp`) with one variable per item per level. It took
29 min on kidney (205k items) and 2.9-3.3 h on whole-brain MERFISH (about 540k items). On 10 December the claude.ai
session asked for a cheaper bound (EXTENSIONS_QUEUE.md item 13, Decision 2026-12-10): the Lagrangian dual of the same
LP, reported as work-limited, with this check registered before use: on kidney, the Lagrangian bound must come within
0.5% of the LP bound in at most 60 s; if not, skip the certificate above a size threshold and say so.

## The bound (`lagrangian_bound.py`)

For multipliers u_i >= 0 on the cut rows (z1_i + z2_i <= the number of chosen cuts on item i),

    B(u) = sum_i max(0, w_i - u_i, 1.5 w_i - 2 u_i)  +  (sum of the n largest c_g(u)),   c_g(u) = sum_i C[g,i] u_i

is an upper bound on the LP (weak duality), hence on every panel of n measurements, and min over u of B(u) is the LP
optimum. The item term covers both levels (first cut 1, second 0.5), as the LP does. B is minimized by projected
subgradient steps (Polyak step towards the panel's own value; step factor halved after 25 steps without improvement,
restarting from the best u), warm-started from the greedy panel's marginal values. Any u gives a valid bound; the best
one found is reported.

## The check (`lagrangian_check.py`)

- Keys: the 10 kidney keys of the brightness-ceiling run, kidney|P|0-4 and kidney|S|0-4. Each is rebuilt as
  ceil_panels.py built it (as lib_v02x_check.py did), and the greedy panels at 8, 16 and 32 genes are checked against
  the recorded frozen panels and values.
- Reference: the LP bounds recorded by the ceiling run at 8, 16 and 32 genes (`ceil_panels_kidney.json`; scipy HiGHS
  on the same LP).
- Budget: 60 s of wall clock per size on this PC, in one process at below-normal priority. The clock starts before
  the sparse copy of the cover matrix is built, so the copy counts at every size. The greedy panel is computed before
  the clock starts, since the panel is needed anyway.
- Decisive: 8 and 16 genes, where the frozen recipe certifies (20 cases). 32 genes is reported.

## Verdict rules (fixed now)

- L1 VALID: at all 30 cases the bound is >= the recorded LP bound x (1 - 1e-6). A case below that means a bug, and
  the check fails whatever L2 says.
- L2 FAST: at all 20 decisive cases the best bound comes within 0.5% of the recorded LP bound ((B - LP) / LP <= 0.005)
  within 60 s.
- PASS = L1 and L2. The library may then use the Lagrangian bound above about 250k items, keep the exact LP below
  that, and report ">= x% of optimal, Lagrangian bound after N s". That change gets its own commit and tests.
- FAIL: the certificate is skipped above a size threshold, and the report says so.
- A miss at 32 genes alone does not fail the check; it is recorded as a limit.
- Timing is wall clock. If something heavy runs on the PC during the check (a game), the keys it overlapped are
  rerun and the log says so. Both runs are kept, and the rerun decides.

## Seen before registration

- Synthetic smoke test (`lagrangian_smoke.py`, 18 small problems of 2.5-5k items): the bound never fell below the
  exact LP. It came within 5e-6 of it in 3 s at 17 of 18; the largest gap was +0.0074%.
- Development run on fetal_gut|P|0 (184,020 items; not a kidney key; `lagrangian_dev.log/.json`): within 0.5% of the
  LP at 8.7 s, 9.5 s and 10.5 s (8, 16 and 32 genes), and +0.068% to +0.092% after 60 s; the sparse copy took 5 s.
  No parameter was changed after it. Two edits followed it, neither touching the bound: the validity tolerance in the
  check went from 1e-7 to 1e-6 (as registered here), and its summary line now checks validity at all sizes.
- No kidney key has been run with the bound.

## Prediction (mine)

R8: on kidney every decisive case comes within 0.5% by 20 s, and every gap after 60 s is below 0.2%.

## Outcome (10 December 2026)

Run once, 10 December, 07:24-07:58, on all 10 kidney keys (`lagrangian_check.log/.json`). Nothing else heavy ran on
the PC during the check, so no key was rerun. Every greedy panel matched the recorded frozen panel and value.

**Verdicts:**
- **L1 VALID: HELD.** The bound was above the recorded LP bound at all 30 cases.
- **L2 FAST: MISSED.** 19 of the 20 decisive cases came within 0.5% of the LP bound within 60 s, all of them by 17.3 s.
  The one miss was kidney|P|3 at 8 genes: +0.536% after 60 s, and it never reached 0.5%.
- **The check FAILS.** Under the registered branch, the certificate is skipped above a size threshold and the report
  says so. The library change follows in its own commit.
- **R8 (mine): MISSED.** One decisive case never came within 0.5%, and the gaps after 60 s were up to +0.536% at 8
  genes and +0.315% at 16 genes, not below 0.2%.

**What was measured** (gap = (bound - LP) / LP; 10 keys per size; 162,675-206,780 items, 3.3-6.7 million nonzeros):

| size | warm start | within 1% by | within 0.5% | gap after 60 s |
|---|---|---|---|---|
| 8 genes | +5.3% to +11.6% | 9.0 s (all 10) | 9 of 10, by 17.3 s | +0.26% to +0.54% (median +0.38%) |
| 16 genes | +1.9% to +4.6% | 6.4 s (all 10) | 10 of 10, by 9.6 s | +0.13% to +0.32% (median +0.19%) |
| 32 genes | +0.5% to +2.1% | 5.7 s (all 10) | 10 of 10, by 8.5 s | +0.04% to +0.10% (median +0.07%) |

The sparse copy took 3.8-6.0 s of each budget, and each size ran 1,232-2,028 subgradient steps.

**What this shows.**
- The bound is valid and fast. It was within 1% of the exact LP in under 10 s at every case, where the LP takes 29
  minutes.
- Plain subgradient stalls 0.3-0.5% above the LP at 8 genes, where the greedy panel's warm start is furthest from the
  bound. At 16 and 32 genes it is comfortably inside 0.5%.
- As registered, it does not replace the exact LP.
- Not run, and each would need its own registration on keys it has not seen:
  - a labelled, looser certificate ("≥ x%, Lagrangian bound after 60 s"), with a tolerance fixed in advance;
  - a stronger dual method (bundle or volume steps).
  Spatial Zhuang's recorded LP bounds (8 and 16 genes, about 540k items, 3 folds) are unseen by this bound.
