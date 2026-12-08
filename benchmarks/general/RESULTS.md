# CellCover beyond genes (2026-12-04, exploratory, not preregistered)
sklearn digits (10 classes), wine (3), breast cancer (2); stratified 5-fold; selection on training folds only.
vs ANOVA 94W/18T/38L (+0.028); vs mutual info 87/38/25 (+0.023); vs RF importance 78/38/34 (+0.014).
Digits 8 features: 0.862 vs best baseline 0.801. Wine and breast cancer: ties (within ~1 point).
Reading: the advantage scales with the number of classes (pairs to split). Next: a preregistered many-class
fault-diagnosis or spectral dataset.
