# START HERE — Claude Code handoff (2026-12-03)

Owner: Brayden Sanders. Two packages inside:
- `void_tests/` — physics/void test program and the TIG archive audit (H1–H8c). Read its HANDOFF_VOID_TESTS_2026-12-01.md.
- `orthojump/` — measurement-selection library ("edge first, then sides"), tests, and gene-panel benchmarks. Read README.md and benchmarks/RESULTS.md.
Companion doc (claude.ai artifact): "The Edge and Two Sides — Coin Lens × Nature's Transition Ladder".

## Ground rules
1. Preregister: write each prediction (with date and kill condition) to PREDICTIONS.md BEFORE running the comparison.
2. Honest protocol: choose genes/parameters on training data only; report held-out results with standard errors.
3. No constant-hunting in TIG numbers. Structure first, magnitudes from data.
4. Nothing has been submitted anywhere. "Submitted" lines in md drafts are template text.

## Priority order
### P1 — orthojump on a real atlas (highest value)
Data (fetch on a machine with normal internet; the chat sandbox could not reach these hosts):
- OpenProblems mouse brain atlas, 14,249 cells, 23 cell types: s3://openproblems-data/resources/datasets/... (see openproblems.bio/datasets/mouse_brain_atlas)
- cell2location mouse brain snRNA reference, 40,572 nuclei: cell2location.cog.sanger.ac.uk/tutorial/mouse_brain_snrna/all_cells_20200625.h5ad
- Baron human pancreas, 14 types (GSE84133; also huggingface autoencodix/pancreas-fang)
- Optional: a CELLxGENE lung or brain dataset with 30+ annotated types.
Protocol: reuse `benchmarks/knife_edge.py` (modes: pure, HYBRID=1, SPLIT=1; add a DATA loader). Log-normalize raw counts, z-score per gene, 5 outer folds × 3 inner folds, sizes 8/16/32/64/128 for larger atlases.
Baselines at equal panel size: top markers (as in script), Spapros (pip install spapros; theislab), optionally PERSIST and geneBasis.
Metrics: held-out balanced accuracy; weakest pair (fewest knife-edge separators); share of type pairs with zero separators; redundancy.
**Preregistered predictions (record before running):**
- PR1: SPLIT beats markers at the two smallest panel sizes on every atlas with ≥ 20 types. Kill: no win at either size on two atlases.
- PR2: the SPLIT advantage at the smallest size grows with number of types (positive slope across atlases). Kill: zero or negative slope.
- PR3: at the largest size SPLIT is within 0.01 of the best baseline. Kill: worse by > 0.02.
- PR4: marker and Spapros panels leave ≥ 1 type pair with zero separators at small sizes; SPLIT never does. Kill: baselines already cover every pair.
- PR5: the learned edge share falls as the budget grows. Kill: no trend.
If PR1–PR3 hold against Spapros, write a short methods note: guaranteed pairwise separation + exact minimum-panel certificates (PairCover.exact with LP bound) + learned edge/sides split.

### P2 — Repo fixes from the audit (void_tests H8, H8b, H8c)
- Old WP57 drafts (Gen12/13 md, J06/manuscript/WP57_CROSSING_LEMMA.md): replace Theorem 1/Table 3.3/Theorem 2 with the corrected direction (injective iff g ≡ 1 mod every p | n/d), CL-3 with the every-divisor or unit-group form, add g ≠ 1 to CL-6, mark CL-7..CL-27 as analogies. J06/manuscript.tex already has correct forms; drop or justify hypothesis (i) of thm:joint-sufficient.
- Retire constant-match claims (1/α, dark matter %, CL eigenvalue matches) per the 2026-08 roles-not-magnitudes canon.
- Locate the sound-symbolism analysis (R² = 0.635, p = 0.004) and report n, predictors, adjusted and LOO-CV R².

### P3 — Integrate orthojump
- CK: choose lenses that jointly resolve states; flag zero-score lenses; unit-test the J02 attractor (needs per-step renormalization).
- CustomPOS: troubleshooting flows from examples/pos_diagnostics.py (target mode = fix).

### P4 — Heavy physics tests (void_tests): H1 Choptuik echo, H5b crossing thresholds in non-integrable collisions (preregister the flicker prediction), H2 a₀(z) refit when per-galaxy data appear.

## Update 2026-12-04: orthojump CellCover (product core)
- New: orthojump/orthojump/cellcover.py (v0.2.0). Read orthojump/benchmarks/headtohead/RESULTS.md first.
- Status: beats markers 35/40 and SpaPROS 15/16 on fresh data (frozen recipe); certificate proven >= 97% at 8 genes.
- Next, in order:
  1. Held-out-donor test on a >= 15-type atlas (Tabula Sapiens or HLCA subset) vs SpaPROS (all folds) and markers. Preregister first.
  2. Re-run CK-tree there (its real test; dropped on <= 10 types).
  3. SpaPROS on all 5 fresh folds; random forest + kNN classifiers.
  4. Panel audit mode: DONE (CellCover.audit). 5. Extensions: see orthojump/benchmarks/extensions/RESULTS.md; next = soft routing.
- Keep the core unpublished (service model). Nothing submitted.
