# orthojump

Pick the fewest (or cheapest) measurements that tell states apart, and see exactly what is still confused.

**Closed on 16 December 2026.** No further tests are planned. Every result stands as recorded in the scoreboard below.

**All rights reserved.** You may read this code and run it to reproduce the results here; any other use needs
permission. To ask, write to brayden.ozark@gmail.com. See [LICENSE](LICENSE).

**Scoreboard.** Every recorded margin against every method ProofPanel has faced, the certificate that proves
each panel's coverage, and the losses: [SCOREBOARD.md](SCOREBOARD.md).

**References.** Every method, dataset and software package used, with links and licences:
[REFERENCES.md](REFERENCES.md). Code from other projects, with its licences:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Built from the orthogonal-jump rule in the TIG joint-injectivity work (J06, CL-5): a new measurement is only worth adding if it splits pairs that every current measurement still lumps together. The theory behind it is the separating-systems problem in combinatorics; the J06 theorems are included as a check (`examples/zn_lenses.py`).

## Related projects on GitHub

ProofPanel was tested against these panel-design methods. The results, losses included, are in
[SCOREBOARD.md](SCOREBOARD.md), and how each method was run is in [REFERENCES.md](REFERENCES.md).
- [SepSolve](https://github.com/bborozan/SepSolve): optimal marker genes for c-separated cell types (Borozan et al.,
  Genome Research 2025).
- [PhenotypeCover](https://github.com/euxhenh/phenotype-cover): multiset multicover methods for discriminative marker
  selection (Hasanaj et al., Cell Reports Methods 2022).
- [scGeneFit](https://github.com/solevillar/scGeneFit-python): optimal marker gene selection for cell type
  discrimination (Dumitrascu et al., Nature Communications 2021).
- [SCMER](https://github.com/KChen-lab/SCMER): manifold-preserving feature selection for rare cell populations (Liang
  et al., Nature Computational Science 2021).
- [SpaPROS](https://github.com/theislab/spapros): probe set selection for targeted spatial transcriptomics (Kuemmerle
  et al., Nature Methods 2024).
- [CellCover](https://pypi.org/project/CellCover/) (Johns Hopkins; the R version is
  [lanlanji/CoveringPackage](https://github.com/lanlanji/CoveringPackage)): marker gene panels capturing developmental
  progression (Ji et al., eLife 2026).

It was also compared with mRMR, forward selection with LDA and standard filters, and it audited six published blood
panels: OMIP-015, OMIP-037, OMIP-064, OMIP-094, the HIPC T cell tube and the EuroFlow SCID-RTE tube
([benchmarks/panel_audits/](benchmarks/panel_audits/)). The library runs on [NumPy](https://github.com/numpy/numpy)
and [SciPy](https://github.com/scipy/scipy) with the [HiGHS](https://github.com/ERGO-Code/HiGHS) solver. The
benchmarks also use [scikit-learn](https://github.com/scikit-learn/scikit-learn),
[scanpy](https://github.com/scverse/scanpy) and [anndata](https://github.com/scverse/anndata), and the spectral flow
test read FlowJo workspaces with [FlowKit](https://github.com/whitews/FlowKit). The versions that produced the results
are in [requirements.txt](requirements.txt).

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

## ProofPanel (v0.3): panels that sort individual samples, with a certificate

```python
from orthojump import ProofPanel
pp = ProofPanel(X_reference, labels, names=gene_names)   # delta=0.7 default; choose by inner CV in production
r = pp.select(16)          # panel, certified within X% of the best possible coverage (LP bound over all candidates)
print(r.report())
a = pp.audit(lab_panel)    # existing panel: certified share, worst class pairs, best single swaps
h = pp.select(16, hybrid=True)   # option (0.3.1): cover every class pair once, then fill from the markers order
s = pp.select(4, small="mrmr")   # option (0.3.5): mRMR's panel at 6 markers or fewer, the default above; certified
```

`small="mrmr"` (0.3.5) is the size switch: at a budget of `cutoff` (6 unless given) or fewer it returns mRMR's panel,
computed on the reference data, and above it the default. Registered test survived, margins under 0.01; the cut-off of
6 isn't pinned down by the data (any value from 4 to 7 gave the same result). The certificate is always reported for
whichever panel is returned, at any size. It reproduces all 24 switch panels of the three cytometry tests, with their
certificates (benchmarks/cytometry3/check_switch_flag.log). It was tested on cytometry panels, and the default is
unchanged. 0.3.5 also fixes a crash in `hybrid=True` when the budget plus the pair cover's picks exceeded the number of
measurements; no panel changes.

Since 0.3.6, `select(n)` is greedy at every size, plus the certificate: the recipe every benchmark tested. Before,
budgets of 8 or fewer also ran an exact step, an integer program stopped after 60 seconds, so under CPU load the same
call could return a different panel (benchmarks/PREDICTIONS_headtohead.md, lines 536-538). The step is still there as
an option, `select(n, exact_up_to=8)`. No preregistered test's panel changes, because all of them ran greedy; the
earlier head-to-heads (through H42) and the HIPC audit's pooled reports ran the exact step.

`hybrid=True` (0.3.1) is the hybrid arm of the benchmarks, and it reproduces all 18 of their human spatial hybrid
panels exactly (benchmarks/spatial_human/check_hybrid_flag.log). It led the default at 16 genes on mouse MERFISH and
carotid plaque and trailed it in cytometry, so the default is unchanged (see the Decision in
benchmarks/spatial_human/PREREG_2026-12-11_human_spatial.md).

Three candidates for a new default were tested and are not in the package: the second-cut cap (withdrawn before its
test), graded accumulation (0.3.2; rejected by its mouse MERFISH check) and first cuts first (0.3.3; killed on its
fresh skin MERFISH test, where it trailed SepSolve by 0.0105 at 8 genes, past the 0.005 line; removed in 0.3.4, and
the tested code is the git tag first-cuts-tested). See benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md.

Renamed from CellCover in 0.3.0; that name belongs to a published Johns Hopkins method (Ji et al., eLife 14:RP107531;
reviewed preprint 2025, version of record 2026). The old names
(`CellCover`, `CellCoverResult`, the module `orthojump.cellcover`, and the report's `"cellcover"` key) still work in
0.3.x and go in 0.4. Benchmark scripts written before 0.3.0 use them and run unchanged.

Evidence in short (held-out donors, mice or patients throughout): ahead of scGeneFit, PhenotypeCover and the Johns
Hopkins CellCover in every test that ran them. Ahead of SpaPROS on single-cell atlases (one exception, under a
brightness ceiling) and on mouse MERFISH, but not on human Xenium (carotid plaque: ahead at 8 genes, behind at 16
and 32). Behind SepSolve on carotid plaque, tissue with graded cell states (by 0.023 at 8 genes and 0.063 at 16),
and narrowly on fresh human skin MERFISH (by 0.009 at 8 genes, 0.002 at 16 and 0.011 at 32); ahead of it on the
single-cell head-to-heads. Across three cytometry datasets: consistently ahead of the Johns Hopkins CellCover,
PhenotypeCover and SCMER (on the two that ran them); ahead of or level with SepSolve (level on the third); level with
mRMR. A size rule combining mRMR at small budgets with ProofPanel above it edged both on fresh data. The details follow.
Single-cell head-to-heads (benchmarks/headtohead/RESULTS.md): ahead of markers, SpaPROS, SepSolve and scGeneFit on
held-out donors and fresh data (of tuned SepSolve, by 0.018 on average). On low-dimensional dense tables (KEEL) it is
top-tier, not best.
Under brightness ceilings on three held-out-donor atlases (benchmarks/atlas/PREREG_2026-12-05_brightness_ceiling.md)
it stayed ahead of SpaPROS, scGeneFit and the brightest allowed genes at 8 and 16 genes, with one exception: under
the strict ceiling, SpaPROS led by 0.013 +/- 0.017 at 16 genes on fetal gut.
On imaging data (whole-brain MERFISH, 1,122-gene panel, 3 held-out mice; benchmarks/spatial/
PREREG_2026-12-08_spatial_heldout.md) it beat SpaPROS by 0.155 at 8 genes and 0.123 at 16, with every panel certified
within 0.6% of the best possible coverage; SpaPROS was level by 32 genes.
On mass cytometry (Levine_32dim, select on one donor, score on the other; benchmarks/cytometry/
PREREG_2026-12-10_cytometry.md) it beat markers, SepSolve, PhenotypeCover, the Johns Hopkins CellCover and SCMER at 4,
6, 8 and 12 markers; mRMR led at 4 and 6 markers (by 0.063 and 0.009), and ProofPanel led at 8 and 12.
On a second mass cytometry dataset (Samusik_all: mouse bone marrow, 39 markers, 24 expert-gated populations; select
on 5 mice, score on the other 5, both ways; benchmarks/cytometry2/PREREG_2026-12-12_cytometry_second.md) it beat
markers, PhenotypeCover, the Johns Hopkins CellCover and SCMER at 4, 6, 8 and 12 markers, and SepSolve on average (by
0.059; level at 8 markers). mRMR led at 4 and 6 markers (by 0.035 and 0.040) and ProofPanel at 8 and 12 (by 0.010 and
0.030), so over the four sizes the two are level (mRMR ahead by 0.009). Every panel was certified within 2.7% of the
best possible coverage.
On a third cytometry dataset (spectral flow cytometry of ALS patients and controls: 21 antibodies, 22 expert-gated
populations, 23 donors in two halves, select on one and score on the other, both ways; benchmarks/cytometry3/
PREREG_2026-12-13_size_switch.md) mRMR led at 4 markers (by 0.033), the two picked the same six at 6, and ProofPanel
led at 8 (by 0.0015) and 12 (by 0.025). The size rule beat ProofPanel alone by 0.008 and mRMR alone by 0.007 on
average. SepSolve was level with it (ahead by 0.004 at 4 markers; the folds split at 8) and ahead of ProofPanel alone
at 4 markers (0.505 against 0.468). The labels come from the experts' FlowJo gates, applied with a fix to FlowKit's
reader; 8 of the 30 populations were dropped because FlowKit could not reproduce their gates within 1%, so the task
may be easier than the full gating.
Against three classic HIPC flow tubes on CITE-seq antibody counts (8 held-out donors; benchmarks/audits/
PREREG_2026-12-11_hipc_protein.md), a 7-antibody pick from the same list was ahead on the Treg (+0.017) and B cell
(+0.015) tubes and behind on DC/mono/NK (-0.010).
Against six published blood panels drawn at random (benchmarks/panel_audits/PREREG_2026-12-15_published_panels.md), a
same-size pick was ahead of three on held-out donors, level with one and behind two. The certificate, computed before
the test, called which ones it would beat (5 of 6).
On human imaging data (carotid plaque Xenium, 314-gene panel, 12 patients in 3 held-out groups; benchmarks/
spatial_human/PREREG_2026-12-11_human_spatial.md) it held against top_mean, scGeneFit, mRMR, PhenotypeCover and the
Johns Hopkins CellCover at 8 and 16 genes, with every panel certified within 0.2% of the best possible coverage.
SepSolve beat it (by 0.023 at 8 genes and 0.063 at 16), SpaPROS led at 16 and 32 genes, and the hybrid arm (single-cut
pair cover, then markers) led it by 0.044 at 16 genes. There, 12-20% of cell-type pairs have no sharply separating gene.
A comparison on noncommercially licensed SEA-AD data is recorded in that preregistration only.
On fresh human skin MERFISH (434 genes shared by the atlas's two panels, 45 cell types, 22 donors in 3 held-out groups;
benchmarks/firstcuts/PREREG_2026-12-12_first_cuts_first.md) it was ahead of SpaPROS and mRMR at 8 and 16 genes,
level with scGeneFit at 8 and ahead of it at 16; SepSolve led it at every size (above), and SpaPROS and the hybrid
arm led it by 0.011 and 0.010 at 32 genes.
Prior art: test cover, scGeneFit, G-PC, SepSolve. Distinct here: per-pair knife cuts, per-sample coverage with
diminishing returns, an optional exact small-budget ILP, certificate on that objective, audit mode.

## Panel design report (demo / deliverable)

```bash
python -m orthojump.report data.h5ad --label cell_type --n 8 --panel current_panel.txt --donor donor --out report.html
python -m orthojump.report table.csv --label cell_type --n 8 --out report.html     # rows = cells, columns = measurements
```
One self-contained HTML page: recommended panel + LP certificate, expected accuracy (3-fold CV), confusion heatmap,
blind spots with one suggested addition each, and (with --panel) an audit of the user's current panel with best swaps.
Sample: benchmarks/demo/sample_report.html (Baron human pancreas, 8 genes, vs a textbook marker panel).

## Repository notes

The working notes cited in the preregistrations (`HOME_TODO.md`, `EXTENSIONS_QUEUE.md` and two handoff folders) were
removed from this version on 15 December 2026. They remain in the git history.
