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
  the table's top, ~~along with every cell brighter than 100,000. The polygon test then keeps an arbitrary share of
  those cells.~~ along with every cell past that top. Those cells sit exactly on the gate's right-hand edge, and the
  polygon test leaves out points on a right-hand edge, so FlowKit drops every one of them (corrected on 18 December
  2026; see the end of this note).

| Sample | Cells above 100,000 | FlowKit (clipped) | Biex continued past the top | FlowJo |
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

## Correction (18 December 2026)

The first version of this note said the polygon test "keeps an arbitrary share" of the cells at the table's top. That
was wrong; the rule is fixed.

- FlowUtils' `points_in_polygon` (a winding number) keeps a point lying exactly on a left or bottom edge and leaves out
  one on a right or top edge, though its docstring says edge points are included. FlowKit's rectangle gates do the
  same (`>= min`, `< max`). See `diag/edge_rule.py` (`edge_rule.log`; no data needed).
- CD45 is the gate's x axis, so every cell clipped to the table's top sits on the gate's right-hand edge, and FlowKit
  drops all of them (`diag/edge_check.py`, `edge_check.log`):

| Sample | Past the table's top | FlowKit keeps | Inside with the biex continued | Other cells that change |
|---|---:|---:|---:|---:|
| Experiment 5, donor 3417 (table's top 108,411.6) | 23,479 | 0 | 23,479 | 0 |
| Experiment 4, donor 2238 (table's top 99,875.7) | 34,388 | 0 | 34,388 | 0 |

- The 11,480 cells counted inside in experiment 5 lie between the setting's top (100,000) and the table's top
  (108,411.6), where nothing is clipped. The first table's column now says "Cells above 100,000", which is what it
  counted.
- By the same rule, cells clipped to the table's bottom that land on a gate's clipped edge are kept, since that edge is
  a left or bottom one.
