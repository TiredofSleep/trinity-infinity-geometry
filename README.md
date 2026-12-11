# orthojump

Pick the fewest (or cheapest) measurements that tell states apart, and see exactly what is still confused.

Built from the orthogonal-jump rule in the TIG joint-injectivity work (J06, CL-5): a new measurement is only worth adding if it splits pairs that every current measurement still lumps together. The theory behind it is the separating-systems problem in combinatorics; the J06 theorems are included as a check (`examples/zn_lenses.py`).

## Use

```python
from orthojump import Measurement, Problem

p = Problem(
    states=faults,                                    # anything: names, dicts, ints
    measurements=[
        Measurement("Is the screen on?", lambda f: info[f]["screen"], cost=5),
        Measurement("What error code?",  lambda f: info[f]["code"],   cost=10),
    ],
    target=lambda f: info[f]["fix"],                  # optional: only separate different fixes
)
print(p.greedy().report())          # fast, cost-aware, never adds a useless step, prunes redundancy
print(p.exact(use_cost=True).report())   # provably cheapest; exhaustive, for up to ~25 candidates
```

| Method | What it gives |
|---|---|
| `pairs_left(names)` | Size of the residual blind region (pairs that must differ but don't) |
| `score(candidate, family)` | How many of those pairs a candidate would split |
| `is_separating(names)` | True when nothing that matters is still confused |
| `confused_pairs(names)` | The actual confused pairs, for debugging a flow |
| `redundant(names)` | Members you can drop without losing separation |
| `greedy(start=..., use_cost=True, prune=True)` | Fast selection; `start` forces measurements you already have |
| `exact(use_cost=False)` | Smallest (or cheapest) separating set |

**Target mode** separates only pairs whose targets differ. A support flow needs to tell apart faults with *different fixes*, not every fault, so it asks fewer, cheaper questions.

## Robust panels (`PairCover`)

When single measurements are noisy, require every pair to be split by at least `k` measurements. `PairCover` takes any pair-separation matrix (it need not come from a labeling), supports pair weights and costs, and gives:
- `greedy()` / `best_with_budget(n)`: fast panels; the budget version keeps raising robustness once every pair is covered;
- `exact()`: minimum-cost panel by integer programming, plus an LP lower bound, so you can prove no smaller panel exists.

First benchmark: gene panels for single-cell / spatial transcriptomics on PBMC3k (`benchmarks/`, results in `benchmarks/RESULTS.md`).

## Where it fits

- **CustomPOS:** troubleshooting flows (`examples/pos_diagnostics.py`): identifying the exact fault costs 33 s of questions, choosing the right fix costs 23 s.
- **CK:** choose which lenses to run so states are fully resolved, and flag lenses that add nothing.
- **Clark Commons / civic data:** pick the fewest fields that uniquely identify a record, or that are enough to route a request.
- **Sensors / ALPR:** which features jointly identify a plate or vehicle class, at least cost.

## Notes

- Counting works on groups, never by listing pairs, so 100k states are fine for `greedy`.
- `greedy` is the standard set-cover greedy; it is near-optimal in practice but not guaranteed minimal. Use `exact` when the candidate list is small.
- Tests: `python3 tests/test_core.py` (counts are checked against brute force on random problems).

## ProofPanel (v0.2.x; code class still named CellCover until the rename): panels that sort individual samples, with proof

```python
from orthojump import CellCover
cc = CellCover(X_reference, labels, names=gene_names)   # delta=0.7 default; choose by inner CV in production
r = cc.select(16)          # panel + "proven >= X% of optimal" (LP bound over all candidates)
print(r.report())
a = cc.audit(lab_panel)    # existing panel: proven ratio, worst class pairs, best single swaps
```

Evidence (see benchmarks/headtohead/RESULTS.md): beats markers, SpaPROS, SepSolve and scGeneFit on single-cell
panels (held-out donors and fresh data). On low-dimensional dense tables (KEEL) it is top-tier, not best.
Under brightness ceilings on three held-out-donor atlases (benchmarks/atlas/PREREG_2026-12-05_brightness_ceiling.md)
it stayed ahead of SpaPROS, scGeneFit and the brightest allowed genes at 8 and 16 genes, with one exception: under
the strict ceiling, SpaPROS led by 0.013 +/- 0.017 at 16 genes on fetal gut.
On imaging data (whole-brain MERFISH, 1,122-gene panel, 3 held-out mice; benchmarks/spatial/
PREREG_2026-12-08_spatial_heldout.md) it beat SpaPROS by 0.155 at 8 genes and 0.123 at 16, with every panel proven
>= 99.4% of optimal; SpaPROS was level by 32 genes.
Prior art: test cover, scGeneFit, G-PC, SepSolve. Distinct here: per-pair knife cuts, per-sample coverage with
diminishing returns, exact small-budget ILP, certificate on that objective, audit mode.

## Panel design report (demo / deliverable)

```bash
python -m orthojump.report data.h5ad --label cell_type --n 8 --panel current_panel.txt --donor donor --out report.html
python -m orthojump.report table.csv --label cell_type --n 8 --out report.html     # rows = cells, columns = measurements
```
One self-contained HTML page: recommended panel + LP certificate, expected accuracy (3-fold CV), confusion heatmap,
blind spots with one suggested addition each, and (with --panel) an audit of the user's current panel with best swaps.
Sample: benchmarks/demo/sample_report.html (Baron human pancreas, 8 genes, vs a textbook marker panel).
