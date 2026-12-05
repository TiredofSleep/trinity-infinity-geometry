"""Non-SpaPROS panels per held-out-donor fold: markers, orthojump hybrid, ck-tree, high-var, random.
Also orthojump certificates (exact ILP vs LP bound) on each training fold."""
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/handoff_master/orthojump"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, scipy.sparse as sps
from itertools import combinations
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from orthojump import PairCover
from prep import load, fold

SIZES = (8, 12, 16, 24); DELTA = 0.7   # delta fixed a priori (inner-CV picks on PBMC were 0.6-0.8)

def dense(m): return m.toarray() if sps.issparse(m) else np.asarray(m)

def ks_gap(Xa, Xb, grid):
    """max over cuts of |P(x>t|a) - P(x>t|b)| per gene."""
    pa = (Xa[:, None, :] > grid[None]).mean(0); pb = (Xb[:, None, :] > grid[None]).mean(0)
    return np.abs(pa - pb).max(0)

def marker_order(X, y, types):
    sd = X.std(0) + 1e-9
    orders = [list(np.argsort(-((X[y == t].mean(0) - X[y != t].mean(0)) / sd))) for t in types]
    def take(n, skip=()):
        out, ptr = [g for g in skip], [0] * len(types)
        while len(out) < n:
            for i in range(len(types)):
                while orders[i][ptr[i]] in out: ptr[i] += 1
                out.append(orders[i][ptr[i]]); ptr[i] += 1
                if len(out) == n: break
        return out
    return take

def ck_tree(X, y, types, grid, seed=0):
    """CK scaffold: recursive 2-way then 3-way splits of cell types (alternating), knife-picked genes per node."""
    C = np.stack([X[y == t].mean(0) for t in types]); C = (C - C.mean(0)) / (C.std(0) + 1e-9)
    Z = PCA(min(10, len(types) - 1), random_state=seed).fit_transform(C)
    slots = []                                  # (depth, D-vector over genes) per child pair, BFS order
    queue = [(list(range(len(types))), 0)]
    while queue:
        S, depth = queue.pop(0)
        if len(S) < 2: continue
        k = min(2 if depth % 2 == 0 else 3, len(S))
        lab = KMeans(k, n_init=10, random_state=seed).fit_predict(Z[S]) if len(S) > k else np.arange(k)
        kids = [[S[i] for i in range(len(S)) if lab[i] == c] for c in range(k)]
        kids = [g for g in kids if g]
        cells = [np.isin(y, [types[t] for t in g]) for g in kids]
        for a, b in combinations(range(len(kids)), 2):
            slots.append((depth, ks_gap(X[cells[a]], X[cells[b]], grid)))
        for g in kids: queue.append((g, depth + 1))
    def take(n):
        out = []; ptr = [np.argsort(-d) for _, d in slots]; pos = [0] * len(slots)
        while len(out) < n:
            for s in range(len(slots)):
                o = ptr[s]
                while o[pos[s]] in out: pos[s] += 1
                out.append(int(o[pos[s]])); pos[s] += 1
                if len(out) == n: break
        return out
    return take, len(slots)

results = {}
for species, donors in (("human", ("human1", "human2", "human3", "human4")), ("mouse", ("mouse1", "mouse2"))):
    a = load(species)
    for d in donors:
        tr, te = fold(a, d)
        X = dense(tr.X).astype(np.float32); y = tr.obs.celltype.astype(str).values
        types = sorted(set(y)); genes = list(tr.var_names)
        grid = np.quantile(X, np.linspace(0.02, 0.98, 32), axis=0)
        pairs = list(combinations(range(len(types)), 2))
        D = np.stack([ks_gap(X[y == types[i]], X[y == types[j]], grid) for i, j in pairs], 1)   # genes x pairs
        sep = D >= np.minimum(DELTA, D.max(0))
        mk = marker_order(X, y, types); ck, nslots = ck_tree(X, y, types, grid)
        cert = {}
        for k in (1, 2, 3):
            e = PairCover(genes, pairs, sep, k=k).exact()
            cert[k] = dict(opt=len(e.chosen), lp=float(e.lower_bound))
        rng = np.random.default_rng(0); hv = list(np.argsort(-X.var(0)))
        entry = dict(genes=genes, types=types, cert=cert, ck_slots=nslots, panels={})
        for n in SIZES:
            pc = PairCover(list(range(len(genes))), pairs, sep, k=1)
            edge = [int(g) for g in pc.greedy(budget=n).chosen]
            hyb = edge + [g for g in mk(n + len(edge)) if g not in edge][: n - len(edge)]
            P = dict(markers=mk(n), hybrid=hyb, ck_tree=ck(n), high_var=hv[:n],
                     random=[list(map(int, rng.choice(len(genes), n, replace=False))) for _ in range(5)])
            entry["panels"][n] = {m: ([[genes[g] for g in p] for p in v] if m == "random" else [genes[g] for g in v]) for m, v in P.items()}
        results[f"{species}|{d}"] = entry
        print(species, d, len(types), "types; cert", cert, "; ck slots", nslots, flush=True)
json.dump(results, open("panels.json", "w"))
