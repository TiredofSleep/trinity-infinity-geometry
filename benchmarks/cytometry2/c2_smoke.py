"""Smoke test of the second cytometry test's scripts (no download), in two parts:
  1. checks of the new pieces of c2_lib on toys: the merged LP equals the package's own LP (ProofPanel._lp) at several
     sizes; the near-duplicate count finds a copied marker and a same-target pair; the folds split the mice 5 / 5;
  2. the whole chain on synthetic data shaped like Samusik_all: 24 populations with on/off marker patterns over 39 type
     markers (plus 12 'none' channels), 10 mice with small shifts, uneven population sizes (3 small) and ungated cells.
     Writes DIR/samusik_all.npz, then runs c2_panels, c2_outside, c2_score and c2_summary on it.

  python -I c2_smoke.py DIR
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c2_lib as K  # noqa: E402

import numpy as np  # noqa: E402

from orthojump import ProofPanel  # noqa: E402


def toy(seed, k=5, g=14, n=60):
    rng = np.random.default_rng(seed)
    y = np.repeat([f"t{i}" for i in range(k)], n)
    X = rng.normal(0, 1, (k * n, g)).astype(np.float32)
    for i in range(k):
        X[y == f"t{i}", i % g] += 3.0
        X[y == f"t{i}", (i + 3) % g] += 1.0 * (i % 2)
    return X, y


def check_pieces():
    for seed in (1, 2, 3):
        X, y = toy(seed)
        pp = ProofPanel(X, y)
        P, wu = K.merged_items(pp)
        assert P.shape[0] < int(pp.C.any(0).sum()), "nothing merged on the toy"
        assert abs(wu.sum() - pp.w[pp.C.any(0)].sum()) < 1e-9
        for n in (1, 2, 4, 7):
            a, b = K.default_lp_merged(pp, n, 60), pp._lp(n, False, 60)[0]
            assert a is not None and abs(a - b) < 1e-6 * max(1.0, abs(b)), (seed, n, a, b)
            v = pp.select(n, exact_up_to=0, certify=False).value
            assert v <= a + 1e-6, (seed, n, v, a)
    rng = np.random.default_rng(5)
    Z = rng.normal(0, 1, (400, 4))
    Z = np.c_[Z, Z[:, 0] + 0.01 * rng.normal(0, 1, 400)]
    names = ["CD3", "CD4", "CD8", "CD19(Nd142)Di", "CD3_copy"]
    nd = K.near_duplicates(Z, names, names)
    assert nd["count"] == 1 and {nd["pairs"][0]["a"], nd["pairs"][0]["b"]} == {"CD3", "CD3_copy"}, nd
    nd2 = K.near_duplicates(Z, ["CD19(Nd142)Di", "cd19", "CD4"], ["CD19(Nd142)Di", "cd19", "CD4"])
    assert nd2["count"] == 1 and nd2["pairs"][0]["same_target"], nd2
    d = dict(donor=np.array([f"BM_{i:02d}_x" for i in (3, 1, 10, 2, 7, 5, 9, 4, 8, 6) for _ in range(3)]))
    (a0, b0), (a1, b1) = K.folds(d)
    m0 = sorted({K.mouse_number(x) for x in d["donor"][a0]})
    assert m0 == [1, 2, 3, 4, 5] and sorted({K.mouse_number(x) for x in d["donor"][b0]}) == [6, 7, 8, 9, 10]
    assert set(a1) == set(b0) and set(b1) == set(a0)
    print("pieces: merged LP = ProofPanel._lp on 3 toys x 4 sizes; near-duplicates and folds as designed")


def make(path, seed=12):
    rng = np.random.default_rng(seed)
    k, m, extra = 24, 39, 12
    pops = [f"pop{j:02d}" for j in range(k)]
    on = rng.random((k, m)) < 0.2                       # each population: about 8 positive markers
    for j in range(k):                                   # every population differs from every other somewhere
        on[j, j % m] = True
    sizes = np.r_[rng.integers(4, 12, 3), rng.integers(20, 90, k - 3)]   # cells per mouse
    X, pop, donor = [], [], []
    for mouse in range(1, 11):
        shift = 0.05 * (mouse - 5)
        sid = f"BM2_cct_normalized_{mouse:02d}_non-Neutrophils"
        for j, s in enumerate(sizes):
            s = int(max(1, s * rng.uniform(0.7, 1.3)))
            mu = np.where(on[j], 3.0 + 0.5 * rng.standard_normal(m), 0.4) + shift
            a = mu + 0.6 * rng.standard_normal((s, m))
            X.append(np.c_[np.sinh(a) * 5.0, rng.random((s, extra)) * 100]); pop += [pops[j]] * s; donor += [sid] * s
        s = 150                                           # ungated cells
        a = rng.choice([0.4, 3.0], size=(s, m)) + 0.8 * rng.standard_normal((s, m))
        X.append(np.c_[np.sinh(a) * 5.0, rng.random((s, extra)) * 100]); pop += ["unassigned"] * s; donor += [sid] * s
    X = np.vstack(X).astype(np.float32)
    markers = [f"CD{100 + i}" for i in range(m)] + ["Time", "Cell_length", "BC1", "BC2", "BC3", "BC4", "BC5", "BC6",
                                                     "DNA1", "DNA2", "Cisplatin", "beadDist"]
    np.savez_compressed(path, X=X, channels=np.array([f"{x}(Di)" for x in markers]), markers=np.array(markers),
                        marker_class=np.array(["type"] * m + ["none"] * extra), population=np.array(pop),
                        donor=np.array(donor))
    return X.shape


def main():
    d = os.path.abspath(sys.argv[1])
    os.makedirs(d, exist_ok=True)
    check_pieces()
    shape = make(os.path.join(d, K.FILE))
    print(f"synthetic {K.FILE}: {shape}")
    py = sys.executable
    for s in ("c2_panels.py", "c2_outside.py", "c2_score.py", "c2_summary.py"):
        r = subprocess.run([py, "-I", os.path.join(HERE, s), f"--data={d}", f"--dir={d}"])
        print(f"{s}: exit {r.returncode}", flush=True)
        if r.returncode:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
