"""Frozen CellCover on non-gene data vs standard feature selection. Stratified 5-fold; selection on training folds only."""
import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/handoff_master/orthojump")
import numpy as np, pandas as pd
from sklearn.datasets import load_digits, load_wine, load_breast_cancer
from sklearn.model_selection import StratifiedKFold
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
sets = {"digits (64 pixels, 10 classes)": load_digits(return_X_y=True),
        "wine (13 chem. tests, 3 classes)": load_wine(return_X_y=True),
        "breast cancer (30 measures, 2 classes)": load_breast_cancer(return_X_y=True)}
def sel_anova(X, y, n): return list(np.argsort(-np.nan_to_num(f_classif(X, y)[0]))[:n])
def sel_mi(X, y, n): return list(np.argsort(-mutual_info_classif(X, y, random_state=0))[:n])
def sel_rf(X, y, n): return list(np.argsort(-RandomForestClassifier(300, random_state=0).fit(X, y).feature_importances_)[:n])
def sel_cc(X, y, n): return CellCover(X, y).greedy(n) if n > 8 else [int(i) for i in CellCover(X, y).select(n, certify=False).chosen]
rows = []
for name, (X, y) in sets.items():
    X = X.astype(np.float32); y = y.astype(str)
    for n in (2, 3, 4, 6, 8):
        if n >= X.shape[1]: continue
        for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
            for m, fn in (("cellcover", sel_cc), ("anova", sel_anova), ("mutual_info", sel_mi), ("rf_importance", sel_rf)):
                p = fn(X[tr], y[tr], n)
                for clf in ("lr", "rf"):
                    mdl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)) if clf == "lr" else RandomForestClassifier(300, random_state=0)
                    mdl.fit(X[tr][:, p], y[tr])
                    rows.append(dict(data=name, n=n, fold=f, method=m, clf=clf, bacc=balanced_accuracy_score(y[te], mdl.predict(X[te][:, p]))))
        print(name, n, flush=True)
r = pd.DataFrame(rows); json.dump(rows, open("general.json", "w"), default=float)
print(r[r.clf == "lr"].pivot_table(index=["data", "n"], columns="method", values="bacc").round(3).to_string())
t = r.pivot_table(index=["data", "n", "fold", "clf"], columns="method", values="bacc")
for m in ("anova", "mutual_info", "rf_importance"):
    d = t.cellcover - t[m]; print(f"cellcover vs {m}: wins {int((d > 0).sum())}, ties {int((d == 0).sum())}, losses {int((d < 0).sum())}, mean {d.mean():+.3f}")
for ds in sets:
    tt = t.loc[ds]; d = tt.cellcover - tt[["anova", "mutual_info", "rf_importance"]].max(1)
    print(f"{ds}: vs best baseline per cell mean {d.mean():+.3f}")
