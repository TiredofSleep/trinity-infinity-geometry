"""Knife-edge gene panels: per pair of cell types, each gene is a coin.
Two sides = which type sits higher; the edge = the threshold that best splits the two
(argmax of the Kolmogorov-Smirnov gap); edge sharpness D = max |P(x>t|A) - P(x>t|B)|,
cloud = 1 - D (overlap left at the best cut). A gene separates a pair if D >= delta.
Honest protocol: genes chosen on training cells only; delta chosen by inner CV on training
cells; accuracy measured on held-out cells. Same protocol for the marker baseline."""
import sys, os, warnings, json; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, anndata as ad
from itertools import combinations
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import balanced_accuracy_score
from orthojump import PairCover

DATA = os.environ.get("DATA", "pbmc3k")
if DATA == "pbmc68k":
    import scanpy as sc
    a = sc.datasets.pbmc68k_reduced(); LABEL = "bulk_labels"
else:
    a = ad.read_h5ad("/home/claude/stdata/pbmc3k.h5ad"); LABEL = "louvain"
X = np.asarray(a.X, dtype=np.float32)
genes = np.array(a.var_names); y = a.obs[LABEL].astype(str).values; types = sorted(set(y)); T = len(types)
print(f"dataset {DATA}: {X.shape[0]} cells, {X.shape[1]} genes, {T} types", flush=True)
pairs = list(combinations(range(T), 2)); G = X.shape[1]
GRID = np.quantile(X, np.linspace(0.02, 0.98, 48), axis=0)          # 48 candidate cuts per gene

def edges(idx):
    """D[g, p] (edge sharpness) and cut[g, p] (knife-edge threshold) from cells idx."""
    Xi, yi = X[idx], y[idx]
    above = np.stack([(Xi[yi == t][:, None, :] > GRID[None]).mean(0) for t in types])   # T x 48 x G
    D = np.zeros((G, len(pairs))); cut = np.zeros((G, len(pairs)))
    for p, (i, j) in enumerate(pairs):
        gap = np.abs(above[i] - above[j])                         # 48 x G
        k = gap.argmax(0); D[:, p] = gap.max(0); cut[:, p] = GRID[k, np.arange(G)]
    return D, cut

ADAPTIVE = os.environ.get("ADAPTIVE") == "1"
HYBRID = os.environ.get("HYBRID") == "1" or os.environ.get("SPLIT") == "1"
SPLIT = os.environ.get("SPLIT") == "1"
EDGE_FRAC = 1.0   # share of the budget the edge cover may use (SPLIT mode tunes it)
_MARKER_ORDER = None   # set per training split
def ortho_panel(D, n, delta):
    sep = D >= np.minimum(delta, D.max(0))                        # floor: hardest pair keeps its best genes
    if ADAPTIVE:   # blunt edges need more coins: k = 1 if the pair's sharpest edge >= 0.9, 2 if >= 0.7, else 3
        best = D.max(0); k = np.where(best >= 0.9, 1, np.where(best >= 0.7, 2, 3))
    else:
        k = 1
    pc = PairCover(list(range(G)), pairs, sep, k=k)
    if HYBRID:   # edge first (cover every pair once), then the sides (markers) fill the budget
        edge = [int(g) for g in pc.greedy(budget=max(0, int(round(EDGE_FRAC * n)))).chosen] if EDGE_FRAC > 0 else []
        return edge + [g for g in _MARKER_ORDER(n + len(edge)) if g not in edge][: n - len(edge)], sep
    return [int(g) for g in pc.best_with_budget(n).chosen], sep

def marker_panel(idx, n):
    Xi, yi = X[idx], y[idx]; sd = Xi.std(0) + 1e-9
    order = [list(np.argsort(-((Xi[yi == t].mean(0) - Xi[yi != t].mean(0)) / sd))) for t in types]
    out, ptr = [], [0] * T
    while len(out) < n:
        for i in range(T):
            while order[i][ptr[i]] in out: ptr[i] += 1
            out.append(order[i][ptr[i]]); ptr[i] += 1
            if len(out) == n: break
    return out

def fit_score(tr, te, panel):
    clf = LogisticRegression(max_iter=3000).fit(X[np.ix_(tr, panel)], y[tr])
    return balanced_accuracy_score(y[te], clf.predict(X[np.ix_(te, panel)]))

DELTAS = (0.5, 0.6, 0.7, 0.8); SIZES = (6, 8, 12, 16, 24)
outer = StratifiedKFold(5, shuffle=True, random_state=1)
res = {m: {n: [] for n in SIZES} for m in ("knife-edge", "markers")}; picked = {n: [] for n in SIZES}; picked_frac = {n: [] for n in SIZES}
weak = {m: {n: [] for n in SIZES} for m in ("knife-edge", "markers")}
for f, (tr, te) in enumerate(outer.split(X, y)):
    D_tr, _ = edges(tr)
    _MARKER_ORDER = lambda m, tr=tr: marker_panel(tr, m)
    inner = list(StratifiedKFold(3, shuffle=True, random_state=2).split(X[tr], y[tr]))
    inner_D = [edges(tr[itr])[0] for itr, _ in inner]
    for n in SIZES:
        def inner_score(d):
            global _MARKER_ORDER
            sc = []
            for (itr, ite), Di in zip(inner, inner_D):
                _MARKER_ORDER = lambda m, sub=tr[itr]: marker_panel(sub, m)
                sc.append(fit_score(tr[itr], tr[ite], ortho_panel(Di, n, d)[0]))
            _MARKER_ORDER = lambda m, tr=tr: marker_panel(tr, m)
            return np.mean(sc)
        if SPLIT:
            combos = [(d, fr) for d in DELTAS for fr in (0.0, 0.25, 0.5, 0.75, 1.0)]
            def combo_score(c):
                global EDGE_FRAC
                EDGE_FRAC = c[1]; return inner_score(c[0])
            best, EDGE_FRAC = max(combos, key=combo_score)
            picked_frac[n].append(EDGE_FRAC)
        else:
            best = max(DELTAS, key=inner_score)
        picked[n].append(best)
        panel, sep = ortho_panel(D_tr, n, best)
        res["knife-edge"][n].append(fit_score(tr, te, panel)); weak["knife-edge"][n].append(int(sep[panel].sum(0).min()))
        mp = marker_panel(tr, n)
        res["markers"][n].append(fit_score(tr, te, mp)); weak["markers"][n].append(int(sep[mp].sum(0).min()))
    print(f"fold {f+1} done", flush=True)

print("\nHeld-out balanced accuracy (mean over 5 outer folds), weakest pair = fewest knife-edge separators")
print(f"{'size':>4}  {'knife-edge':>10}  {'markers':>8}  {'diff':>6}  {'weakest KE/MK':>13}  delta picked")
out = []
for n in SIZES:
    ke, mk = np.mean(res["knife-edge"][n]), np.mean(res["markers"][n])
    se = np.std(np.array(res["knife-edge"][n]) - np.array(res["markers"][n])) / np.sqrt(5)
    print(f"{n:>4}  {ke:>10.3f}  {mk:>8.3f}  {ke-mk:>+6.3f}±{se:.3f}  {np.mean(weak['knife-edge'][n]):>6.1f}/{np.mean(weak['markers'][n]):<6.1f}  {picked[n]}")
    out.append(dict(size=n, knife_edge=ke, markers=mk, diff=ke - mk, se=se, deltas=picked[n], edge_frac=picked_frac[n]))
D_all, cut_all = edges(np.arange(len(y)))
hp = int(np.argmin(np.sort(D_all, 0)[-3]))   # pair whose 3rd-best edge is bluntest
top = np.argsort(-D_all[:, hp])[:3]
print(f"\nBluntest pair: {types[pairs[hp][0]]} vs {types[pairs[hp][1]]}; sharpest edges: " +
      ", ".join(f"{genes[g]} D={D_all[g,hp]:.2f} cloud={1-D_all[g,hp]:.2f}" for g in top))
json.dump(out, open(os.path.join(os.path.dirname(__file__), "knife_edge_results%s%s.json" % ("" if DATA == "pbmc3k" else "_" + DATA, "_adaptive" if ADAPTIVE else "_split" if SPLIT else "_hybrid" if HYBRID else "")), "w"), indent=1, default=float)
