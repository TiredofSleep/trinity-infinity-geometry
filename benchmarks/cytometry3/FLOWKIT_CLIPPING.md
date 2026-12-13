# Why the label run stopped (13 December 2026)

The label run stopped at A1's count check (`label_als_run1.log`, 769da9c): FlowKit 1.3.2 missed the check (1% or 20
events) in 23 of the 24 samples, 837 misses in all. Below is the diagnosis. No labels were written or used, and no
panel or accuracy has been computed. As A1 says, **the author decides**. The scripts and their output are in `diag/`
(`flowkit_diag.log`).

## The cause, confirmed

- FlowKit evaluates FlowJo's gates in FlowJo's biex display space, through a lookup table. Every value outside the
  table is set to the table's end: "any values outside the range set to the min / max of LUT"
  (`flowkit/_models/transforms/_wsp_transforms.py`). Gate vertices go through the same clipping.
- Each workspace uses one biex setting for every fluorescence channel. The top of the range is 10,000,000 in
  experiment 3 and 100,000 in experiments 4 and 5.
- The CD45+ gate's vertices reach 24.6 million. In experiments 4 and 5, four of its eight vertices land on one line at
  the table's top, along with every cell brighter than 100,000. The polygon test then keeps an arbitrary share of
  those cells.

| Sample | Cells above the top | FlowKit (clipped) | Biex continued past the top | FlowJo |
|---|---:|---:|---:|---:|
| Experiment 5, donor 3417 | 34,959 | 164,081 (11,480 of them inside) | 187,560 (all inside) | 187,751 (−0.10%) |
| Experiment 4, donor 2238 | 34,142 | 156,882 (none inside) | 191,270 (all inside) | 191,736 (−0.24%) |

The same clipping happens at the bottom of the range. With width −1 (experiments 3 and 4) the table starts at 0, so
every negative value is clipped to 0. Twenty to 22 vertex coordinates per workspace lie below that bottom, in the gates
for Live, Memory, Other B, antibody-secreting B, Tregs and, in experiment 4, MAIT.

## The check with the biex continued

The top was continued as a logarithm (`diag/biexfix.py`), and the bottom three ways. Out of 24 × 61 gate counts:

| Bottom | Misses | Samples failing | Populations with a missed gate on their path |
|---|---:|---:|---|
| Clipped, as FlowKit does | 37 | 22 | 8 (22 kept) |
| Mirrored about zero | 41 | 19 | 8 (22 kept) |
| Straight line | 41 | 19 | 7 (23 kept; Other B passes) |

- **Gates that miss under all three:**
  - Tregs and MAIT, typically by 1 to 6%.
  - Antibody-secreting B, mostly 1 to 2%, but far off in two donors: 97 to 267 cells against 597 in donor 6941, and
    −14% in donor 2238.
  - The CCR6+ helper gate in donor 3740, by −1.1%. That puts its four subsets on the list.
- Experiment 5's Tregs miss by 1 to 3% whatever the bottom, so the bottom is not the only cause there.
- I found no description of what FlowJo itself does outside the table. The top continuation is confirmed on the CD45
  gate only; the bottom treatments are guesses.
