"""Shared pieces for the held-out-donor atlas test (PREREG_2026-12-04_held_out_donors.md).

marker_order, ks_gap and ck_tree are copied unchanged from ../headtohead/panels.py, which cannot be imported (it runs
its whole benchmark at import time). The frozen recipe is the library's orthojump.CellCover with its defaults.
"""
from __future__ import annotations

import ctypes
import os
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")                       # gentle: few BLAS threads per process

import numpy as np
import scipy.sparse as sps

CAP, SEED, DELTA, MIN_CELLS, N_HVG = 500, 20261204, 0.7, 15, 2000
SIZES = (8, 16, 32)
DATA_DIR = os.path.join(os.path.expanduser("~"), "orthojump_data")
ATLASES = {"kidney": "38c99c2a-e9f1-49a7-a83a-95d45c4eccb1.h5ad",
           "mouse_lung": "e67a08e2-96fc-4244-b8a3-fca092b22f77.h5ad"}
# PREREG_2026-12-05_brightness_ceiling.md. Atlas C is kept out of ATLASES, so the 4 December scripts (which loop over
# ATLASES) run exactly as they did.
ATLAS_C = {"fetal_gut": "f3e9fca9-ae11-42fa-a081-8ab3ad796367.h5ad"}
CEILINGS = {"U": None, "P": 6.0, "S": 4.0}          # none; SpaPROS's q99 <= 6; stress q99 <= 4 (log1p of counts per 10k)
ARMS = {"fetal_gut": ("U", "P", "S"), "kidney": ("P", "S"), "mouse_lung": ("P", "S")}


def low_priority():
    """below-normal priority for this process (typed ctypes; the untyped call fails silently on 64-bit)"""
    try:
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def peak_memory_gb() -> float:
    """peak working set of this process (Windows), in GB; 0 if unavailable"""
    try:
        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_uint32), ("PageFaultCount", ctypes.c_uint32),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        c = PMC(); c.cb = ctypes.sizeof(PMC)
        k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
        ps = ctypes.windll.psapi; ps.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_uint32]
        ps.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return c.PeakWorkingSetSize / 1e9
    except Exception:
        return 0.0


def save_json(obj, path):
    """write atomically: a crash mid-write must not lose the results already saved (added 5 December, after the CPU
    faults; see hardware_faults_2026-12-05.log). Retries while another program (OneDrive) holds the file."""
    import json
    import time
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh)
    for _ in range(30):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(2)
    os.replace(tmp, path)


def pop_options():
    """remove `--name=value` arguments from sys.argv and return them as a dict.
    --out=PATH: the output file (used to recompute chosen keys for a check). --hours=H: the time budget of a launch."""
    opts = {}
    for a in list(sys.argv[1:]):
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            opts[k] = v
            sys.argv.remove(a)
    return opts


def whea_latest() -> float:
    """time (epoch seconds) of the newest corrected hardware error in the Windows System log; 0 if none or unreadable"""
    import re
    import subprocess
    from datetime import datetime, timezone
    q = "*[System[Provider[@Name='Microsoft-Windows-WHEA-Logger']]]"
    try:
        r = subprocess.run(["wevtutil", "qe", "System", f"/q:{q}", "/c:1", "/rd:true", "/f:xml"],
                           capture_output=True, text=True, errors="replace", timeout=60)
        m = re.search(r"SystemTime=['\"]([^'\"]+)['\"]", r.stdout)
        if not m:
            return 0.0
        return datetime.strptime(m.group(1)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except Exception:
        return 0.0


class Guard:
    """stops a run cleanly between keys (added 6 December; hardware_faults_2026-12-05.log):
      - at its time budget (--hours=H), with exit 0, so each launch stays inside the app's 12-hour keep-awake hold;
      - when Windows has logged a corrected hardware error since the run began, with exit 3."""

    def __init__(self, hours, say):
        import time
        self.t0, self.say = time.time(), say
        self.hours = float(hours) if hours else None
        self.whea0 = whea_latest()

    def check(self):
        import time
        if self.hours is not None and time.time() - self.t0 > self.hours * 3600:
            self.say(f"time budget of {self.hours:.2f} h reached; stopping cleanly")
            sys.exit(0)
        w = whea_latest()
        if w > self.whea0:
            self.say(f"Windows logged a corrected hardware error at "
                     f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(w))}; stopping (exit 3)")
            sys.exit(3)


def dense(m):
    return m.toarray() if sps.issparse(m) else np.asarray(m)


# ---------------------------------------------------------------- data

def load_atlas(name):
    """raw counts -> genes in >= 3 cells -> normalize_total(1e4) -> log1p; labels obs.celltype, donors obs.donor"""
    import anndata as ad
    import scanpy as sc
    a = ad.read_h5ad(os.path.join(DATA_DIR, {**ATLASES, **ATLAS_C}[name]))
    if a.raw is not None:
        counts, var = a.raw.X, a.raw.var.copy()
        source = "raw.X"
    else:
        counts, var = a.X, a.var.copy()
        source = "X"
    sample = dense(counts[:2000]).ravel()
    assert np.allclose(sample, np.round(sample)), "counts are not integers"
    b = ad.AnnData(sps.csr_matrix(counts, dtype=np.float32), obs=a.obs[["cell_type", "donor_id"]].copy(), var=var)
    b.obs["celltype"] = b.obs.cell_type.astype(str)
    b.obs["donor"] = b.obs.donor_id.astype(str)
    b.var["symbol"] = var["feature_name"].astype(str) if "feature_name" in var else b.var_names
    sc.pp.filter_genes(b, min_cells=3)
    b.obs["total_counts"] = np.asarray(b.X.sum(1)).ravel()   # the totals normalize_total divides by (recorded only)
    sc.pp.normalize_total(b, target_sum=1e4)
    sc.pp.log1p(b)
    return b, source


def donor_folds(a):
    from sklearn.model_selection import GroupKFold
    return list(GroupKFold(5).split(np.zeros(a.n_obs), groups=a.obs.donor.values))


def fold_data(a, itr, ite):
    """kept types (>= 15 training cells), 2,000 HVGs from training cells, returns tr, te restricted to both"""
    import scanpy as sc
    tr = a[itr].copy()
    vc = tr.obs.celltype.value_counts()
    keep_types = sorted(vc[vc >= MIN_CELLS].index)
    tr = tr[tr.obs.celltype.isin(keep_types)].copy()
    te = a[ite].copy()
    te = te[te.obs.celltype.isin(keep_types)].copy()
    sc.pp.highly_variable_genes(tr, n_top_genes=min(N_HVG, tr.n_vars - 1))
    keep = tr.var_names[tr.var.highly_variable]
    return tr[:, keep].copy(), te[:, keep].copy(), keep_types


def subsample(tr, cap=CAP, seed=SEED):
    """the same <= cap cells per type for every selection method"""
    rng = np.random.default_rng(seed)
    y = tr.obs.celltype.astype(str).values
    idx = []
    for t in sorted(set(y)):
        ix = np.where(y == t)[0]
        idx.extend(ix if len(ix) <= cap else np.sort(rng.choice(ix, cap, replace=False)))
    return np.sort(np.asarray(idx))


# ---------------------------------------------------------------- copied from ../headtohead/panels.py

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
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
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


# ---------------------------------------------------------------- pair separation (same numbers as ks_gap per pair)

def pair_sharpness(X, y, types, grid):
    """genes x pairs matrix D of knife sharpness; identical to ks_gap(X[y==a], X[y==b], grid) for each pair,
    computed from per-type above-fractions once instead of per pair"""
    above = [(X[y == t][:, None, :] > grid[None]).mean(0) for t in types]
    pairs = list(combinations(range(len(types)), 2))
    D = np.stack([np.abs(above[i] - above[j]).max(0) for i, j in pairs], 1)
    return pairs, D


def separator_stats(panel_idx, sep):
    """weakest-pair separators and the share of pairs with none, for a panel (gene indices) under sep (genes x pairs)"""
    cnt = sep[panel_idx].sum(0)
    return int(cnt.min()), float((cnt == 0).mean())


# ---------------------------------------------------------------- brightness ceiling (PREREG_2026-12-05)

def ceiling_pool(X, ceiling):
    """genes eligible under a ceiling: 0.99 quantile of log1p(counts per 10k) over the selection subsample <= ceiling
    (every gene if ceiling is None). X: subsample x HVGs. Returns (indices kept, q99 of every gene)."""
    q = np.quantile(np.asarray(X, dtype=np.float64), 0.99, axis=0)
    keep = np.arange(X.shape[1]) if ceiling is None else np.flatnonzero(q <= ceiling)
    return keep, q


def panel_brightness(idx, q, X, totals):
    """median q99 of a panel's genes, and the panel's mean raw counts per cell on the subsample
    (raw = expm1(log1p value) * total / 10,000, inverting normalize_total)"""
    idx = list(idx)
    raw = np.expm1(np.asarray(X[:, idx], dtype=np.float64)) * (np.asarray(totals, dtype=np.float64)[:, None] / 1e4)
    return float(np.median(q[idx])), float(raw.sum(1).mean())


# ---------------------------------------------------------------- scoring

def score(tr, te, genes, clf):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import balanced_accuracy_score
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    Xtr = dense(tr[:, genes].X); Xte = dense(te[:, genes].X)
    ytr = tr.obs.celltype.astype(str).values; yte = te.obs.celltype.astype(str).values
    if clf == "lr":
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
    elif clf == "rf":
        m = RandomForestClassifier(300, random_state=0, n_jobs=2)
    else:
        m = make_pipeline(StandardScaler(), KNeighborsClassifier(15))
    m.fit(Xtr, ytr)
    return float(balanced_accuracy_score(yte, m.predict(Xte)))
