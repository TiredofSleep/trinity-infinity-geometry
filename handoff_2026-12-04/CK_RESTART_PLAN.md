# CK restart plan — tree-routed layers (2026-12-04)

## What survived testing (carry forward)
1. Self-organized axes per node (local PCA) — random or Buddhabrot-derived axes fail.
2. Knife-edge cuts (density valley) — better deep splits than median cuts.
3. Alternating 2-then-3 geometry — best neighbour retention and most meaning per tree (vs square, curved, hexagonal).
4. Redundancy: many trees tied by shared traces — accuracy rises with tree count, matches plain distance on cells at a third of the bits.
5. Resonance-gated growth for streams — adapts faster than size-only growth (+3.5 points), but the top frame must still be rebuilt when the world changes.
6. orthojump: edge-first, then sides — wins at tight budgets, ties at large ones.

## What failed (do not rebuild)
Buddhabrot as axis or feature source; sharing geometry between similar frames (sideways or toward parent); fusing 2 and 3 into a single 6-way cut; top-frame-only rebuild as a cheap substitute for a full rebuild.

## Field context
- Fast feedforward (FFF) networks: binary tree-routed feed-forward layers (Belcak & Wattenhofer 2023); UltraFastBERT uses 12 of 4,095 neurons per layer.
- 2026 scaling study (Sedghi et al., arXiv 2604.08565): FFF at 1.3B matches dense after fine-tuning (zero-shot 43.8 vs 43.1); routing collapses toward the leftmost path (>50%) with up to 20% dead leaves at depth 7; layer-level speedups up to 8.7× on A100 but no end-to-end speedups — hardware support is the bottleneck.
- Product-key routing (PKM, PEER "Mixture of a Million Experts"): two independent half-keys = two-axis routing.
- MoE accelerators (ThAME, MONET, PIM designs): tree-shaped on-chip networks for expert traffic; none specific to tree-routed layers.

## Experiment (on the 4070, 12 GB)
Model: an open-weights decoder of roughly 125M–1B parameters. Replace feed-forward blocks with tree-routed layers at matched active compute; fine-tune on a fixed corpus slice; evaluate perplexity and a small zero-shot suite.
Variants: (A) binary FFF baseline; (B) alternating 2-then-3 arity, same leaf count; (C) B with knife-edge routing initialization (thresholds placed at density valleys of each node's projected activations).
Preregistered predictions (record in PREDICTIONS.md with date before running):
- R1: B has fewer dead leaves than A at equal leaf count. Kill: not fewer.
- R2: C's routing is more balanced than A (leftmost-path share below 40%). Kill: not lower.
- R3: B and C stay within 1 perplexity point of dense after fine-tuning. Kill: worse by more than 1 point.
- R4 (hardware simulation): bytes touched per token for the 2-then-3 tree laid out along the continuous fractal path are at least 20% lower than for a breadth-first layout. Kill: under 10%.
Then: FPGA prototype of one tree-routed layer (CK target list already includes FPGA/Verilog).
