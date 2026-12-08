# New fits (2026-12-05), preregistered (Addendum 14)
- Neuron panels (CK uses panels): PASS. CellCover best on digits/penbased, tied best on letter.
- ASJP language families (binary bigrams): narrow FAIL vs SepSolve (0.300 vs 0.307); both lead the rest.
- Hyperspectral bands: deferred to Claude Code (data host blocked here).
Pattern so far: CellCover's edge is largest on continuous, many-candidate, many-class data (genes, neurons);
it ties on dense low-dimensional tables and on binary features.
- Panel routers (H21): best small router at 4 neurons (3/4), but 8 neurons trail dense routing by 5-10 points.
- Unfamiliar inputs from neurons (H22): ping beats max-softmax 3/4 (one tie); kNN distance beats everything 4/4;
  16-neuron panel ping loses 4-8 points to all-neuron ping.
- Router k-curve (H23): FAIL, kill. Matching dense routing needs 128 of 256 neurons; random catches up by 32.
- Pre-sort hybrids (H24): FAIL. CellCover pool -> SepSolve/mRMR final pick loses to CellCover alone on 6/7 datasets.
- Classifier-stage boost (H25): none. LR is the best reader of 8-16 genes; CellCover leads under every reader on held-out pancreas donors.
