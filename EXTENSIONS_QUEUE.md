# Queued extensions (2026-12-07) — not yet run; preregister each before running

1. Pair weighting. Let the lab weight cell-type pairs by importance (tumor vs normal > two T-cell subtypes).
   Coverage weights per ordered pair; audit reports against the same weights. Cheap to build.
2. Relational mode for genes. Knife cuts on log-ratios of gene pairs (won on simulated MRI, H30). Ratios cancel cell
   size and some batch scaling; may help cross-donor / cross-species. Trim candidates first (e.g., pairs among the
   top 200 genes by single-gene coverage) to avoid ~2M pairs.
3. Certificates for the newer modes. Stable-cut (groups=...), relational, add-on and cost-aware modes need an LP bound
   like select() has: add-on = fixed variables at 1; cost-aware = knapsack constraint sum(cost x) <= budget.
4. Budget-aware stable cuts (from H31): stable cuts for small panels, pooled for larger ones. Chosen AFTER seeing
   pancreas results, so test only on fresh data (kidney, lung, fetal gut atlases on the local PC).
5. Hyperspectral band selection (Indian Pines, Salinas, Pavia) with the radiation harness (deferred: data host).
6. Real radiation spectra (H28 was simulated); real MRI scans (H29/H30 were simulated).
7. Spatial data with held-out sections (agreed with the local session; candidates: Moffitt 2018 MERFISH,
   He 2022 CosMx NSCLC, Zhang 2023 whole-brain MERFISH — verify panel size, donors, label source before registering).
   Status 2026-12-08: draft preregistration benchmarks/spatial/PREREG_2026-12-08_spatial_heldout.md (held-out
   animals, so every section of a test animal is held out; Zhang 2023 required, Moffitt 2018 optional, CosMx
   excluded as form-gated and unlabelled). Scripts smoke-tested on synthetic files. Waiting on the author's yes to
   the download.
   Status 2026-12-09: DONE (registered 8 December; run on Zhang 2023 alone, the author declined Moffitt). Outcome in
   the PREREG: Q1-Q4 held (frozen beats markers, SpaPROS, scGeneFit and top_mean at 8 and 16 genes on all 3
   held-out mice), C3 held (>= 99.4%), no product kill; R6 (mine) missed, R7 held.

Do not revisit (killed): adaptive / soft-routing trees, pre-sort hybrids, classifier-stage boost, neuron-panel routers, CellCover hash keys for lookups,
as a compute saving, contrast-only organizer.
8. Cost-aware at realistic budgets (from H33 seam): costs scaled so budgets buy 8-32 genes; register before running.
9. Add-on vs SepSolve on human (H32): SepSolve's LP with fixed base was strongest there; check whether CellCover's
   add-on should weight pairs the base already covers weakly (ties into item 1, pair weighting).
10. CERN-style particle ID on real GEANT showers (CaloChallenge datasets; JetNet for jet tagging): toy calorimeter
    (H37) was too easy to separate methods. Include pile-up and calibration shift; cost-aware mode for trigger budgets.
11. Robotics with stable cuts (from H35/H36): train on several robots/speeds as groups; real IMU terrain datasets.
12. Stability selection: TESTED (H39, failed). Do not revisit in frequency-ranking form.
13. Exact step (seam from H41; redefined 2026-12-08 after the local ILP report). At atlas size the 60 s ILP never
    finished its root LP: no incumbent on fetal gut and mouse lung, a worse one on kidney (59-86% of greedy), at all
    35 keys (benchmarks/atlas/ceil_ilp.log). It is inert there, and the LP bound carries the claim. So: switch the
    exact step to a deterministic work limit, or skip it above a size threshold, and always report the LP-certified
    ratio.
