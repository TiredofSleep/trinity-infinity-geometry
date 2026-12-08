# Extensions (2026-12-05), all preregistered in ../PREDICTIONS_headtohead.md (Addenda 7-11)
- H12 adaptive knife tree vs fixed panel at equal cost: FAIL (2/6; kill). Wins at 3-5 measurements/sample
  (human 0.676 vs 0.567, muscle 0.623 vs 0.432); loses deeper (hard-routing errors compound; letter -0.22).
- H13 ping (inversion: detect a never-seen type): PASS. AUROC human 0.890, mouse 0.928, pbmc68k 0.846
  (LR 0.379), muscle 0.701 (LR 0.864). Beats kNN distance 4/4.
- H14 organizer v1 (contrast ping): FAIL, kill. 2-3 categories vs 8-10 true.
- H15 organizer v2 (+ typicality cloud): FAIL, kill. Same stall: mixed seeds have wide clouds.
- H16 organizer v3 (+ knife split, merge): PARTIAL. n_cats 8/8, 9/10, 7/8, 6/9 (H16c pass); plastic > static 4/4
  (H16a pass); below Leiden 4/4 (H16b fail; pbmc 0.541 vs 0.573; muscle 0.328 vs 0.666). Kill not triggered.
  Caveat: Leiden is transductive on test cells; organizer transfers from training stream.
Next: soft (multi-path) routing for the tree; open-world stream with categories appearing mid-stream.
- H17 soft routing: FAIL, kill (1/6 vs fixed; 0/6 vs hard). Tree is capacity-limited, not misrouted.
- H18 open world: FAIL (1/4), not killed. Leiden re-run per batch detects more, sooner.
- Fractal check (exploratory): finite hierarchy (depth 3-4), not scale-invariant. Shuffled null exposed a circular
  in-sample split test -> organizer v4 must confirm splits on held-out cells.
Next: (1) path-accumulated evidence at the leaf; (2) organizer v4 with held-out split confirmation.
