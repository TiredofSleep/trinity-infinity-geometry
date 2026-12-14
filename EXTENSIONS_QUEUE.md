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
5. Hyperspectral band selection: DONE as H45 (Addendum 36), narrow pass. Data on the HybridSN GitHub mirror. Next: compare against published HSI band-selection methods (OPBS, ISSC, E-FDPC, BS-Nets) on fully disjoint regions, and time CellCover vs SFS-LDA.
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
   Next (2026-12-10, claude.ai session): human spatial data from a different lab, standing in for M, with the same
   hybrid arm as item 14.
   Status 2026-12-11: human spatial DONE (benchmarks/spatial_human/PREREG_2026-12-11_human_spatial.md; registered
   f8412c7, amendment A1). P = carotid plaque Xenium (CC BY 4.0, 12 patients, labels from its own clustering) decides;
   C = SEA-AD caudate Xenium (CC BY-NC) is a comparison only. On P:
   - held: top_mean, scGeneFit, mRMR, PhenotypeCover, Johns Hopkins CellCover;
   - mixed: markers, SpaPROS;
   - KILLED: SepSolve beats frozen, by 0.023 at 8 genes and 0.063 at 16;
   - C5 held (>= 99.8%); the kill missed by 0.0004 (SepSolve ahead of hybrid by 0.0196 at 8 genes);
   - hybrid rule MET (+0.032 to +0.059 at 16 genes on all folds). Cytometry said footnote; the default is the author's
     call; the code is unchanged;
   - R13 (mine) held, R14 (mine) missed.
   After the run: 12-20% of P's type pairs have no gene with D >= 0.7 (2% on C), and frozen spends slots on second
   cuts. Proposals are in the Outcome.
   Status 2026-12-12: DECISION hold (frozen stays the default; hybrid is an option, select(n, hybrid=True), 0.3.1).
   My first diagnosis was wrong (frozen does credit unsplit pairs, through its floor); the corrected one (second cuts
   on classes cut away from all others outbid unsplit pairs) is in the Outcome (e1cb201). The fix is registered as
   benchmarks/second_cuts/PREREG_2026-12-12_second_cut_cap.md (12f31cb): option (b), the class-size cap, select(n,
   cap=True) (8eb33c1); its test dataset is chosen by a fixed rule, and SepSolve is the kill.
   Later 12-12: the cap was WITHDRAWN before its test (development data: the objective, not the greedy, causes the
   8-gene loss). Its replacement, graded accumulation (benchmarks/graded/, registered 53b231d), was REJECTED by its
   registered non-regression check on mouse MERFISH (-0.013 at 16 genes; 16c5b0c), so the fresh test was not run and
   the fresh data stays unread. Both candidates kept the second-cut credit on sharp pairs; SepSolve gives every pair
   nothing past its threshold.
   Third candidate 12-12: first cuts first (benchmarks/firstcuts/, registered 399c90c; 0.3.3). NR1 and NR2 held on
   development; KILLED on fresh human skin MERFISH (3ac826b): -0.0105 vs SepSolve at 8 genes, within 0.002 of frozen,
   whose own gap to SepSolve there is -0.009, -0.002 and -0.011 at 8, 16 and 32 genes. Removed in 0.3.4 by the author's
   decision; the tested code is the tag first-cuts-tested. Its development gain in cytometry (+0.031 to +0.075 at 4-8
   markers on Levine) cannot be claimed; any revisit is a new registration on fresh cytometry data.

Do not revisit (killed): adaptive / soft-routing trees, pre-sort hybrids, classifier-stage boost, neuron-panel routers, CellCover hash keys for lookups,
as a compute saving, contrast-only organizer, qubit readout by raw time-bin selection (H47), double-cover "code" panels (H46).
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
    Decision 2026-12-10 (claude.ai session): a cheaper bound, reported as work-limited. Lagrangian dual of the coverage
    LP: relax the coverage rows with u_i in [0, w_i]; B(u) = sum_i (w_i - u_i) + the sum of the n largest column sums
    c_g(u) = sum_{i in g} u_i is an upper bound for every such u. Minimize by projected subgradient, warm-started from
    the greedy panel's covered items; keep items x genes sparse; extend to the levels as the LP does (one z per item
    per level). Report ">= x% of optimal, Lagrangian bound after N s". Keep the exact LP under about 250k items.
    Registered check before use: on kidney the Lagrangian bound must come within 0.5% of the LP bound in <= 60 s; if
    not, skip the certificate above a size threshold and say so. (Local timing: the LP took 29 min at 205k items on
    kidney, and 2.9-3.3 h at about 540k items on whole-brain MERFISH.)
    Outcome 2026-12-10 (benchmarks/atlas/PREREG_2026-12-10_lagrangian_bound.md, registered 3c3ba10, Outcome e865fc3):
    FAIL as registered. The bound was valid at all 30 kidney cases (10 keys x 8/16/32 genes) and within 1% of the LP in
    under 10 s everywhere, but within 0.5% in 60 s at 19 of the 20 decisive cases: kidney|P|3 at 8 genes stalled at
    +0.536%. At 8 genes plain subgradient ends 0.26-0.54% above the LP; at 16 genes 0.13-0.32%; at 32 genes 0.04-0.10%.
    Registered branch taken (9629322): select() and audit() default to certify="auto", which skips the certificate
    above 250,000 items and says so (the report shows the note); certify=True still forces it. Older benchmark scripts
    that call select(n) with the default all ran at <= 221,616 items, so they would still certify. Open, each needing
    its own registration on unseen keys (spatial Zhuang's recorded LP bounds are unseen): a labelled looser certificate
    with a tolerance fixed in advance, or a stronger dual method.
14. Flow / mass cytometry marker panels (the real small-budget market: 4-20 markers). Levine_32dim (32 markers,
    14 gated populations, donors H1/H2; arcsinh cofactor 5), select on one donor, score on the other; budgets 4/6/8/12;
    comparators CellCover, SCMER (prior art, tested on this dataset), MiniMarS (2025 bioRxiv, wraps geneBasisR, sc2marker, CiteFuse etc.), SepSolve, mRMR, markers, random. Optional second:
    Samusik_01 (39 markers, 24 populations). Note fpSelection (fluorophore assignment) is a different, physics-side
    problem CellCover does not address.
    Decision 2026-12-10 (claude.ai session): the next test, run as written, with rivals added: CellCover (Johns
    Hopkins, eLife 2025; see 16), PhenotypeCover (pip install phenotype-cover) and RECOMBINE (Genome Research, May
    2026); plus hybrid as a second named arm. Frozen stays the default; hybrid replaces frozen only if, on fresh data,
    it beats frozen at 16 genes by >= 0.01 on >= 2/3 folds and is not worse than -0.005 at 8 and 32; otherwise it is a
    footnote. Then human spatial (item 7). Cost-aware budgets (item 8) wait.
    Status 2026-12-10 (local): DRAFT preregistration and scripts in benchmarks/cytometry/ (PREREG_2026-12-10_cytometry.md,
    CANDIDATES_2026-12-10.md), smoke-tested on synthetic data. Waiting on the author's yes to the download (Levine_32dim
    from Bioconductor ExperimentHub, 44 MB; FlowRepository's TLS certificate has expired) and the installs (rdata reader;
    PhenotypeCover; Hopkins CellCover + gurobipy trial license; SCMER + torch). MiniMarS and RECOMBINE are R-only, and R
    is not installed: proposed to skip. The hybrid rule needs mapping to budgets 4/6/8/12 (proposed: +0.01 at 8 markers
    on both folds; >= -0.005 at 4 and 12).
    Status 2026-12-11: DONE (registered 78d1a0c; amendments A1-A4 before any accuracy; panels committed 3015b07).
    Levine_32dim, two folds (H1/H2). Frozen beats markers, SepSolve, PhenotypeCover, Hopkins CellCover and SCMER at
    every budget (K1, K2, K4-K6 HELD); mRMR leads at 4 and 6 markers (K3 MIXED: -0.063, -0.009; frozen +0.043 at 8,
    +0.066 at 12). C4 held (>= 97.9%); no kill; hybrid a footnote; R9 held, R10 missed (SepSolve below random at 12).
    MiniMarS and RECOMBINE skipped (need R; the author's call). Outcome in benchmarks/cytometry/PREREG_2026-12-10_cytometry.md.
    Next (2026-12-12, the author's reply; TOP PRIORITY): a second fresh cytometry test, since cytometry is now the lead
    product claim and rests on one dataset. Registered as benchmarks/cytometry2/PREREG_2026-12-12_cytometry_second.md:
    data by a rule fixed first (Samusik_all first), the Levine protocol and rivals, budgets 4/6/8/12; kill = frozen
    below SepSolve on average across the budgets (then cytometry stops being a lead claim); near-duplicate count
    recorded.
    DONE 2026-12-13 on Samusik_all (Outcome in that file): the SepSolve kill HELD (K = +0.059, mostly from 12 markers);
    the mRMR kill the author added (A1) FIRED (K_M = -0.009: mRMR ahead at 4 and 6 markers, frozen at 12), so the
    claim narrows to "beats the published panel-design tools; level with mRMR". C4 held (>= 97.36%).
    Author 2026-12-13: narrowed claim accepted. Next: a size switch (mRMR at 6 markers or fewer, frozen above; the
    chosen panel's certificate reported; hybrid recorded), registered as benchmarks/cytometry3/
    PREREG_2026-12-13_size_switch.md and tested on a third fresh cytometry dataset picked by a rule fixed first; kill
    = it does not beat both frozen and mRMR on average across 4/6/8/12. Also: the certificate ratio of mRMR's stored
    panels on Levine and Samusik.
    HOLD (author 2026-12-13): module draft M1 on whole-brain MERFISH (benchmarks/module/PREREG_DRAFT_module.md, a
    draft). Its cloud stand-in H50 was KILLED on 9-16-class data (Addendum 41), so expect little.
    DONE 2026-12-13 on the ALS spectral flow set (Outcome in benchmarks/cytometry3/PREREG_2026-12-13_size_switch.md):
    the size switch SURVIVED (D_F = +0.0083, D_M = +0.0067; both margins under 0.01; any cut-off from 4 to 7 gives the
    same result there). Recorded: switch - SepSolve MIXED (+0.016 on average, level). Labels from the experts' FlowJo
    gates via FlowKit with a biex reader fix; 8 of 30 populations dropped (A3), so possibly an easier task.
    Author 2026-12-13: the switch becomes an option, select(n, small="mrmr", cutoff=6) (0.3.5; the certificate is
    always reported; benchmarks/cytometry3/check_switch_flag.log reproduces all 24 switch panels of the three tests).
    Frozen stays the default. The claim becomes: "Across three cytometry datasets: consistently ahead of the Hopkins
    CellCover, PhenotypeCover and SCMER (on the two that ran them); ahead of or level with SepSolve (level on the
    third); level with mRMR. A size rule combining mRMR at small budgets with ProofPanel above it edged both on fresh
    data." Next: the steel follow-up (benchmarks/steelfix), finalized and run.

15. Loss-map product feature (from H43; fix tested in H44: workflow works, gene choice ~ pair contrast): report per pair = inner-CV confusion (flags trouble) + loss-map explanation
    (missing sharp cut) + best single add/swap to fix it; test whether the suggested fix reduces held-out confusion
    for that pair more than a random or centroid-guided addition.
16. RENAME (decided 2026-12-10): the product is ProofPanel (CellCover is taken by a published Johns Hopkins method, eLife 2025). Rename the class/module and package, keep a CellCover alias for one version, reserve "proofpanel" on PyPI and GitHub. Wording rule everywhere: "certified within X% of the best possible coverage", never "proven optimal panel". Report strings and README heading already switched.
    HOLD (HOME_TODO 2026-12-11): stay fully private while the author weighs selling or exclusively licensing. Do NOT
    reserve the name on PyPI or GitHub yet; publish and push nothing public. The code rename itself goes ahead (HOME_TODO
    item 3). geneCover (label-free) is out of scope.
    Status 2026-12-11: code rename DONE (v0.3.0). Class ProofPanel / ProofPanelResult in orthojump/proofpanel.py; the
    old names (CellCover, CellCoverResult, module orthojump.cellcover as the same module object, report key "cellcover")
    stay for 0.3.x and go in 0.4. Result text now says "certified within X% of the best possible coverage". 19/19 tests
    pass; the audit smoke test gives identical panels and numbers through the old names. Not done: renaming the package
    (orthojump) itself, which waits on the author's naming and licensing decision; no PyPI or GitHub reservation.

17. Public-panel audits (lead-generation examples). Tried 2026-12-10 on PBMC3k (RNA) with the HIPC / Stanford HIMC DC/mono/NK tube (CD56, CD123, CD11c, CD16, CD3+19+20 dump, CD14, HLA-DR): NOT FAIR, not for use. Two of seven markers (NCAM1, IL3RA) are barely detected as RNA, and the dump's CD3E is sparse, so the tube looks weak (CV bacc 0.70 vs 0.89 for a free 7-gene pick) for reasons that are about RNA, not the panel. Rule: audit protein panels only against protein reference data. Next: fetch CITE-seq with protein counts (10x pbmc_10k_protein_v3, cf.10xgenomics.com; blocked in the cloud workspace) and audit the five HIPC tubes on the ADT counts, ProofPanel picking from the same antibody list at the same budget. Gene panels (Xenium/MERSCOPE add-ons, RNAscope sets) can be audited against scRNA.
    Status 2026-12-11 (local): NOT RUN on pbmc_10k_protein_v3. Its 14 antibodies cover 11 of the 23 tube markers; no
    tube is complete (HLA-DR, in four tubes, and CD38, in three, are absent). Evidence and table:
    benchmarks/audits/HIPC_TUBES_COVERAGE_2026-12-11.md. Fair alternative proposed, awaiting the author's yes: Hao 2021
    CITE-seq (GSE164378; 228 antibodies, 8 donors; ~109 MB of antibody counts + metadata), with held-out-donor folds.
    DONE 2026-12-11 (author's yes; registered 9ab4fba): Hao lacks CCR7 and CXCR3, so 3 tubes audited, leave one donor
    out. ProofPanel - tube (LR): Treg +0.017 (HELD), B cell +0.015 (HELD), DC/mono/NK -0.010 (MIXED); certificates
    >= 99.1%; reports hipc_treg/bcell/dcmononk.html. Outcome: benchmarks/audits/PREREG_2026-12-11_hipc_protein.md.

18. Clone groups (from the 2026-12-11 protein audit): ProofPanel picked both CD4 clones in every Treg fold, and the
    Treg report suggests adding a second CD4 clone. Candidates that measure one target (antibody clones; probes of one
    gene) should form a group with at most one pick; the audit's swap suggestions should respect it. Test it on the same
    Hao folds before shipping (the registered run is unchanged).
