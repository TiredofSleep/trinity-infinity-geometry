import sys, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/claude/prior", "/home/claude/handoff_master/orthojump"): sys.path.insert(0, p)
import numpy as np, pandas as pd
from collections import Counter
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score
from bench_keel_lib import load as kload, METHODS

def asjp():
    L = pd.read_csv("/home/claude/asjp/repo/cldf/languages.csv", usecols=["ID", "Glottocode", "Family"]).dropna()
    L = L.drop_duplicates("Glottocode"); F = pd.read_csv("/home/claude/asjp/repo/cldf/forms.csv", usecols=["Language_ID", "Graphemes"])
    F = F[F.Language_ID.isin(L.ID)]
    big = {}
    for lid, g in F.groupby("Language_ID"):
        s = set()
        for w in g.Graphemes.dropna():
            t = w.split(); s.update(zip(t[:-1], t[1:]))
        big[lid] = s
    L = L[L.ID.isin(big)]; vc = L.Family.value_counts(); L = L[L.Family.isin(vc[vc >= 40].index)]
    L = L.groupby("Family", group_keys=False).apply(lambda g: g.sample(min(len(g), 300), random_state=0))
    cnt = Counter(b for lid in L.ID for b in big[lid]); top = [b for b, _ in cnt.most_common(400)]
    X = np.array([[b in big[lid] for b in top] for lid in L.ID], dtype=np.float32)
    return X, L.Family.astype(str).values
def neuron_feats(Xtr, ytr, Xte):
    sc = StandardScaler().fit(Xtr); m = MLPClassifier((256,), max_iter=300, random_state=0).fit(sc.transform(Xtr), ytr)
    act = lambda Z: np.maximum(0, sc.transform(Z) @ m.coefs_[0] + m.intercepts_[0])
    return act(Xtr).astype(np.float32), act(Xte).astype(np.float32), m.score(sc.transform(Xte), None) if False else None
def rand_sel(X, y, n, seed): return list(np.random.default_rng(seed).choice(X.shape[1], n, replace=False))
def score(Xtr, ytr, Xte, yte, p, clf):
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)) if clf == "lr" else RandomForestClassifier(200, random_state=0)
    return balanced_accuracy_score(yte, m.fit(Xtr[:, p], ytr).predict(Xte[:, p]))
fit = sys.argv[1]; rows = []
sets = {"letter": lambda: kload("letter"), "penbased": lambda: kload("penbased"), "digits": lambda: tuple(a.astype(np.float32) if i == 0 else a.astype(str) for i, a in enumerate(load_digits(return_X_y=True)))} if fit == "neurons" else {"asjp": asjp}
for name, ld in sets.items():
    X, y = ld(); print(name, X.shape, len(set(y)), "classes", flush=True)
    for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=0).split(X, y)):
        if fit == "neurons": Xtr, Xte, _ = neuron_feats(X[tr], y[tr], X[te])
        else: Xtr, Xte = X[tr], X[te]
        keep = Xtr.std(0) > 0; Xtr, Xte = Xtr[:, keep], Xte[:, keep]
        for n in (4, 8, 16):
            P = {m: fn(Xtr, y[tr], n) for m, fn in METHODS.items()}
            for clf in ("lr", "rf"):
                for m, p in P.items(): rows.append(dict(data=name, fold=f, n=n, method=m, clf=clf, bacc=float(score(Xtr, y[tr], Xte, y[te], p, clf))))
                rows.append(dict(data=name, fold=f, n=n, method="random", clf=clf, bacc=float(np.mean([score(Xtr, y[tr], Xte, y[te], rand_sel(Xtr, y[tr], n, s), clf) for s in range(5)]))))
        print(name, "fold", f, flush=True)
    json.dump([r for r in rows if r["data"] == name], open(f"/home/claude/fits/fit_{name}.json", "w"))
