# Certificate ratios of the stored cytometry panels (13 December 2026)

- **The author's request (13 December).** The certificate ratio of mRMR's own panels on Levine and Samusik, from the
  stored panels, with no new runs. Recorded; it decides nothing.
- **Files.** Script `cert_stored.py`; output `cert_stored.log` and `cert_stored.json`.
- **What the ratio is.**
  - A panel's objective value (ProofPanel's coverage of class-pair cuts, on the training side's selection subsample),
    divided by the LP bound on the best panel of that size.
  - It is a proven floor on how close the panel comes to the best possible coverage.
  - It is what the package's `audit()` reports for any panel, and it uses no held-out cell.
- **Check.** For each fold the objective was rebuilt as the panel scripts built it. The stored frozen value and LP
  bound were reproduced at every budget on both datasets.

**Ratios, mean over the two folds**

| Arm | Levine 4 | 6 | 8 | 12 | Samusik 4 | 6 | 8 | 12 |
|---|---|---|---|---|---|---|---|---|
| frozen | 98.4% | 99.2% | 99.7% | 99.7% | 97.9% | 98.4% | 99.1% | 99.9% |
| mRMR | 97.7% | 98.7% | 98.7% | 98.6% | 96.1% | 99.0% | 97.9% | 98.2% |
| hybrid | 98.2% | 98.5% | 97.1% | 98.5% | 97.4% | 96.9% | 98.6% | 98.0% |
| SepSolve | 77.0% | 69.7% | 66.3% | 71.0% | 88.0% | 91.9% | 97.0% | 88.0% |
| PhenotypeCover | 91.2% | 93.9% | 91.1% | 98.7% | 84.0% | 88.1% | 94.0% | 96.4% |
| Hopkins CellCover | 87.4% | 91.2% | 84.4% | 98.3% | 62.0% | 67.8% | 75.5% | 93.7% |
| SCMER | 92.1% | 94.1% | 96.9% | 96.6% | 70.8% | 88.6% | 93.5% | 98.2% |
| markers order | 70.2% | 83.9% | 87.4% | 98.4% | 36.8% | 62.5% | 71.7% | 85.4% |
| random (5 draws) | 49.6% | 47.7% | 70.3% | 79.8% | 51.7% | 54.4% | 65.7% | 84.8% |

**What it shows**
- **mRMR's panels certify well too:** 96.1% to 99.0%, within 0.5 to 1.8 points of frozen.
  - Once mRMR was above frozen: at 6 markers on Samusik its panel scored 99.0% on frozen's own objective, against
    98.4%. The greedy is not always the objective's best.
- **So the certificate is a product feature that works on any panel.** The package's `audit()` already reports it.
- **Across methods it tracks held-out accuracy.**
  - Spearman correlation between ratio and LR accuracy across the nine arms, at 4, 6, 8 and 12 markers: Levine +0.83,
    +0.93, +0.95, +0.75; Samusik +0.92, +0.97, +0.90, +0.92.
  - The panels it rated low were the poor ones: SepSolve on Levine (66% to 77%, accuracy 0.52 to 0.62), the Hopkins
    CellCover, the markers order and random panels.
  - It caught SepSolve's 12-marker drop on Samusik: 88.0% at 12 against 97.0% at 8, as its accuracy fell from 0.788
    to 0.742.
  - It sees all this without any held-out cell.
- **Among good panels it does not pick the better one.**
  - Among frozen, mRMR and hybrid (all at 96% or more), the higher ratio went with the higher accuracy in 15 of 24
    pairs.
  - That was 9 of 12 at 8 and 12 markers, and 6 of 12 (chance) at 4 and 6, where mRMR beat frozen on accuracy while
    certifying lower.
- **On "evidence for us".** A lower ratio for mRMR would not have shown that frozen classifies better, because frozen
  is built to maximize this objective. What the ratios show is a screen that flags bad panels in advance, not a
  tie-breaker among good ones.

**For the product.** Any panel can be audited for "certified within X% of the best possible coverage" from reference
data alone. Low values flagged panels that held-out data later confirmed as poor. Differences of a point or two among
good panels did not predict which one classifies better, especially at 4 to 6 markers.
