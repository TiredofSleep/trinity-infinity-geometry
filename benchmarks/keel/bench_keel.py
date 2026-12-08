"""H11: many-class non-biology benchmark (Addendum 6)."""
import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from orthojump import CellCover
from competitors import sepsolve_tuned

def load(name, cap=3000):
    d = np.load(f"/tmp/pk/kd/keel_ds/data/balanced/processed/{name}.npz", allow_pickle=True)
    X = np.vstack([d["fold0-x_train"], d["fold0-x_test"]]).astype(np.float32)
    y = np.concatenate([d["fold0-y_train"], d["fold0-y_test"]]).astype(str)
    if len(y) > cap: X, _, y, _ = train_test_split(X, y, train_size=cap, stratify=y, random_state=0)
    keep = X.std(0) > 0
    return X[:, keep], y

def anova(X, y, n): return list(np.argsort(-np.nan_to_num(f_classif(X, y)[0]))[:n])
def mi(X, y, n): return list(np.argsort(-mutual_info_classif(X, y, random_state=0))[:n])
def rf_imp(X, y, n): return list(np.argsort(-RandomForestClassifier(200, random_state=0).fit(X, y).feature_importances_)[:n])
def mrmr(X, y, n):
    rel = mutual_info_classif(X, y, random_state=0); rel = rel / (rel.max() + 1e-12)
    R = np.abs(np.nan_to_num(np.corrcoef(X.T))); ch = [int(rel.argmax())]
    while len(ch) < n:
        s = rel - R[:, ch].mean(1); s[ch] = -np.inf; ch.append(int(s.argmax()))
    return ch
def sepsolve(X, y, n): return sepsolve_tuned(X, y, n)[0]
def cellcover(X, y, n): return [int(i) for i in CellCover(X, y).select(n, certify=False).chosen]
METHODS = dict(cellcover=cellcover, anova=anova, mutual_info=mi, rf_importance=rf_imp, mrmr=mrmr, sepsolve_tuned=sepsolve)

rows = []
for name in sys.argv[1:]:
    X, y = load(name); print(name, X.shape, len(set(y)), "classes", flush=True)
    for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
        for n in (4, 6, 8):
            if n >= X.shape[1]: continue
            for m, fn in METHODS.items():
                p = fn(X[tr], y[tr], n)
                for clf in ("lr", "rf"):
                    mdl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)) if clf == "lr" else RandomForestClassifier(200, random_state=0)
                    mdl.fit(X[tr][:, p], y[tr])
                    rows.append(dict(data=name, fold=f, n=n, method=m, clf=clf, bacc=float(balanced_accuracy_score(y[te], mdl.predict(X[te][:, p])))))
        print(name, "fold", f, flush=True)
    json.dump([r for r in rows if r["data"] == name], open(f"/home/claude/prior/keel_{name}.json", "w"))
