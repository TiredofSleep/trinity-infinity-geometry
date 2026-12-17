"""Score every panel on the held-out donor: logistic regression and random forest, balanced accuracy."""
import sys, json, os, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/hh")
import numpy as np, scipy.sparse as sps
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from prep import load, fold

P = json.load(open("panels.json"))
S = json.load(open("spapros_sel.json")) if os.path.exists("spapros_sel.json") else {}
def dense(m): return m.toarray() if sps.issparse(m) else np.asarray(m)
def score(tr, te, genes, clf):
    Xtr = dense(tr[:, genes].X); Xte = dense(te[:, genes].X)
    ytr = tr.obs.celltype.astype(str).values; yte = te.obs.celltype.astype(str).values
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)) if clf == "lr" else RandomForestClassifier(300, random_state=0, n_jobs=1)
    m.fit(Xtr, ytr); return balanced_accuracy_score(yte, m.predict(Xte))

rows = []; cache = {}
for key, entry in P.items():
    species, donor = key.split("|")
    if species not in cache: cache[species] = load(species)
    tr, te = fold(cache[species], donor)
    for n, panels in entry["panels"].items():
        panels = dict(panels)
        sk = f"{species}|{donor}|{n}"
        if sk in S: panels["spapros"] = S[sk]["sel"]
        for m, g in panels.items():
            for clf in ("lr", "rf"):
                v = np.mean([score(tr, te, gg, clf) for gg in g]) if m == "random" else score(tr, te, g, clf)
                rows.append(dict(species=species, donor=donor, size=int(n), method=m, clf=clf, bacc=float(v)))
        print(key, n, "done", flush=True)
json.dump(rows, open("scores.json", "w"), indent=0)
