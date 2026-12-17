"""Smoke test of the steel follow-up's code on synthetic data (PREREG_2026-12-13_steel_followup.md, order of work
step 5). No real data is read. Numbers here mean nothing.

  1. the candidates: the package's item layout is rebuilt exactly; B gives each unordered class pair total weight 1,
     moves no weight and returns frozen's panels when the classes are balanced; A splits a planted two-cluster class
     (and only it), zeroes the blocks between its parts, and is frozen when nothing splits;
  2. mRMR: mrmr_h53 equals run_hsi.mrmr where no measurement is constant; run_hsi.mrmr picks a constant measurement;
  3. the readers on synthetic files in the documented formats (the read check: missing values, small classes, ids,
     categories, MouseID's mouse part), and the group folds;
  4. the chain: sf_tabular.py on synthetic steel, Mice Protein, RT-IoT2022 and TEP files, then sf_summary.py.

  python -I -B sf_smoke.py        (writes sf_smoke.log here; synthetic files in a temporary folder, removed after)
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sf_lib as S  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from orthojump import ProofPanel  # noqa: E402

LOG = open(os.path.join(HERE, "sf_smoke.log"), "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def blobs(rng, sizes, G=12, sep=3.0, two=()):
    X, y = [], []
    for c, n in enumerate(sizes):
        mu = rng.normal(0, sep, G)
        Z = rng.normal(0, 1, (n, G)) + mu
        if c in two:
            Z[n // 2:, :] += 10.0          # a second cluster, far away in every measurement
        X.append(Z)
        y += [c] * n
    return np.vstack(X), np.array(y)


def part1():
    rng = np.random.default_rng(1)
    X, y = blobs(rng, (30, 50, 70, 45))
    pp = ProofPanel(X, y)
    bl, sizes = S.blocks(pp)
    say(f"1a. item layout rebuilt exactly: {len(bl)} blocks, {pp.C.shape[1]} items, sizes {sizes}")
    wb = S.weights_b(pp)
    tot = {}
    for a, b, s0, s1 in bl:
        tot[frozenset((a, b))] = tot.get(frozenset((a, b)), 0.0) + wb[s0:s1].sum()
    assert all(abs(v - 1.0) < 1e-12 for v in tot.values()), tot
    say(f"1b. B: every unordered pair carries total weight 1 ({len(tot)} pairs); moved share on these unbalanced "
        f"classes {S.moved_share(pp.w, wb):.3f}")
    Xb, yb = blobs(rng, (40, 40, 40, 40))
    pan, diag = S.arms_proofpanel(Xb, yb, (1, 2, 3, 4, 6, 8), seed=0)
    assert diag["B"]["same_as_frozen"] and diag["B"]["moved_share"] < 1e-12, diag["B"]
    say(f"1c. B on balanced classes: moved share {diag['B']['moved_share']:.1e}, panels = frozen's at 1-8: True")
    assert diag["A"]["split"] == [] and diag["A"]["same_as_frozen"]
    say(f"1d. A with no planted cluster: no class split ({diag['A']['tried']['0']['silhouettes']} for class 0), "
        f"A = frozen")
    Xa, ya = blobs(rng, (60, 50, 50, 50), two=(0,))
    pan, diag = S.arms_proofpanel(Xa, ya, (2, 4, 6), seed=0)
    a = diag["A"]
    assert a["split"] == ["0"] and a["tried"]["0"]["split"] == 2 and a["tried"]["0"]["parts"] == [30, 30], a
    parts, parent, _ = S.split_classes(Xa, ya, 0)
    pp = ProofPanel(Xa, parts)
    bl, _ = S.blocks(pp)
    sib = sum(s1 - s0 for i, j, s0, s1 in bl if parent[pp.classes[i]] == parent[pp.classes[j]])
    assert sib == a["zero_items"] == 60, (sib, a["zero_items"])
    say(f"1e. A splits the planted two-cluster class only: {a['split']} into {a['tried']['0']['parts']} "
        f"(silhouettes {a['tried']['0']['silhouettes']}); {a['parts']} parts, {a['zero_items']} items between its "
        f"parts at weight 0; the other classes stay whole")
    Xs = np.vstack([Xa[ya == 1], Xa[ya == 2]])
    ys = np.array([1] * 50 + [2] * 50)
    small = S.split_classes(np.vstack([Xs, Xa[:29]]), np.concatenate([ys, [0] * 29]), 0)[2]
    assert "0" not in small, small
    say("1f. a class under 30 samples is not tried")


def part2():
    import run_hsi
    from sklearn.feature_selection import mutual_info_classif
    rng = np.random.default_rng(2)
    X, y = blobs(rng, (40, 40, 40), G=10)
    mi = mutual_info_classif(X, y, random_state=0)
    assert S.mrmr_h53(X, y, 8, mi) == [int(i) for i in run_hsi.mrmr(X, y, 8, mi)]
    Xc = np.hstack([X, np.full((len(y), 1), 3.0)])
    mic = mutual_info_classif(Xc, y, random_state=0)
    with np.errstate(all="ignore"):
        old = [int(i) for i in run_hsi.mrmr(Xc, y, 4, mic)]
    new = S.mrmr_h53(Xc, y, 4, mic)
    assert 10 in old and old[1] == 10, old
    say(f"2. mrmr_h53 = run_hsi.mrmr without constant measurements; with one (index 10) run_hsi.mrmr picks it "
        f"second ({old}), mrmr_h53 gives {new}")
    assert S.sfs_h53(X, y, 5) == [int(i) for i in run_hsi.sfs_lda(X, y, 5)]
    try:
        run_hsi.sfs_lda(Xc, y, 3)
        failed = False
    except ValueError:
        failed = True
    got = S.sfs_h53(Xc, y, 3)
    assert failed and 10 not in got, (failed, got)
    say(f"2. sfs_h53 = run_hsi.sfs_lda without constant measurements; with one, run_hsi.sfs_lda stops with an error "
        f"and sfs_h53 skips it: {got}")


def write_steel(d, rng, n=420):
    os.makedirs(os.path.join(d, "steel"))
    X, y = blobs(rng, (60, 60, 60, 40, 40, 60, 100), G=27, sep=1.0)
    oh = np.zeros((len(y), 7))
    oh[np.arange(len(y)), y] = 1
    np.savetxt(os.path.join(d, "steel", "Faults.NNA"), np.hstack([X, oh]), fmt="%.5f", delimiter="\t")
    open(os.path.join(d, "steel", "Faults27x7_var"), "w").write("\n".join([f"F{i}" for i in range(27)] +
                                                                         [f"Fault{i}" for i in range(7)]))
    return np.bincount(y)


def write_mice(d, rng):
    os.makedirs(os.path.join(d, "mice"))
    rows = []
    cls = [f"{g}-{b}-{t}" for g in "ct" for b in ("CS", "SC") for t in "ms"]
    for ci, c in enumerate(cls):
        mu = rng.normal(0, 1.0, 25)
        for m in range(6):
            mm = mu + rng.normal(0, 0.5, 25)
            for j in range(1, 16):
                rows.append([f"{300 + 10 * ci + m}_{j}"] + list(mm + rng.normal(0, 0.3, 25)) +
                            [c[0], c[-1], c[2:4], c])
    df = pd.DataFrame(rows, columns=["MouseID"] + [f"P{i}_N" for i in range(25)] +
                      ["Genotype", "Treatment", "Behavior", "class"])
    df.loc[rng.choice(len(df), int(0.2 * len(df)), replace=False), "P3_N"] = np.nan     # > 10%: the column goes
    df.loc[rng.choice(len(df), 17, replace=False), "P7_N"] = np.nan                     # few: the rows go
    df.to_csv(os.path.join(d, "mice", "data.csv"), index=False)


def write_rtiot(d, rng):
    os.makedirs(os.path.join(d, "rtiot"))
    sizes = (900, 300, 200, 120, 60, 40, 28)
    X, y = blobs(rng, sizes, G=24, sep=1.5)
    names = [f"f{i}" for i in range(24)]
    df = pd.DataFrame(X, columns=names)
    df.insert(0, "service", rng.choice(["dns", "mqtt", "-"], len(y)))
    df.insert(0, "proto", rng.choice(["tcp", "udp"], len(y)))
    df.insert(0, "id.resp_p", rng.integers(1, 65535, len(y)))
    df.insert(0, "id.orig_p", rng.integers(1, 65535, len(y)))
    df["f23"] = 0.0                                                                       # a constant measurement
    df["Attack_type"] = [f"T{c}" for c in y]
    df.to_csv(os.path.join(d, "rtiot", "RT_IOT2022"))                                     # with an unnamed index


def write_tep(d, rng):
    os.makedirs(os.path.join(d, "tep"))
    for c in range(22):
        mu = rng.normal(0, 1, 52)
        a = rng.normal(0, 1, (60, 52)) + mu
        b = rng.normal(0, 1, (200, 52)) + mu
        np.savetxt(os.path.join(d, "tep", f"d{c:02d}.dat"), a.T if c == 0 else a, fmt="%.4f")
        np.savetxt(os.path.join(d, "tep", f"d{c:02d}_te.dat"), b, fmt="%.4f")


def part3(d):
    rng = np.random.default_rng(3)
    cnt = write_steel(d, rng)
    write_mice(d, rng)
    write_rtiot(d, rng)
    write_tep(d, rng)
    quiet = lambda s: None  # noqa: E731
    X, y, _, names, info = S.load_steel(d, quiet)
    assert X.shape == (sum(cnt), 27) and list(np.bincount(y)) == list(cnt) and names[0] == "F0" and info["passes"]
    say(f"3a. steel reader: {X.shape}, classes {[int(v) for v in np.bincount(y)]}, names read")
    X, y, g, meas, info = S.load_mice(d, quiet)
    assert "P3_N" not in meas and len(meas) == 24 and info["missing"]["dropped_columns"] == ["P3_N"]
    assert len(set(g)) == 48 and info["passes"] and X.shape[0] == 720 - info["missing"]["dropped_rows"]
    say(f"3b. mice reader: the column missing in 20% dropped, then {info['missing']['dropped_rows']} rows; "
        f"{len(set(g))} mice from MouseID; {X.shape[1]} measurements; read check passes")
    X, y, _, meas, info = S.load_rtiot(d, quiet)
    assert info["identifiers"] == ["Unnamed: 0", "id.orig_p", "id.resp_p"]
    assert info["categories"] == ["proto", "service"]
    assert "T6" not in set(y) and len(set(y)) == 6 and X.shape[1] == 24 and info["passes"]
    say(f"3c. rtiot reader: identifiers {info['identifiers']} and categories {info['categories']} not counted; the "
        f"class of 28 dropped; {X.shape[1]} measurements; read check passes")
    X0, y0, Xt0, yt0 = S.load_tep(d, quiet)
    assert X0.shape == (19 * 60, 52) and Xt0.shape == (200 + 18 * 40, 52) and 3 not in set(y0)
    say(f"3d. tep reader: training {X0.shape}, test {Xt0.shape} (faults from sample 161), faults 3, 9, 15 excluded")
    gr = np.array(["b", "a", "c", "a", "d", "b", "e"])
    sp = S.splits_groups(gr)
    assert [sorted(set(gr[te])) for _, te in sp] == [["a", "d"], ["b", "e"], ["c"]]
    say("3e. group folds: groups sorted, dealt in turn to folds 0, 1, 2")
    Xm, ym, _, _, _ = S.load_steel(d, quiet)
    lo, _ = S.read_check("small", Xm[:, :10], ym, list(range(10)), quiet)
    assert not lo
    say("3f. the read check fails a dataset with fewer than 20 measurements")
    py = sys.executable
    r = subprocess.run([py, "-I", "-B", os.path.join(HERE, "sf_tabular.py"), "mice", f"--data={d}", "--check=1",
                        f"--dir={os.path.join(os.path.dirname(d), 'out')}"], capture_output=True, text=True)
    assert r.returncode == 0 and "read check only: passes" in r.stdout, r.stdout[-1500:] + r.stderr[-1500:]
    os.remove(os.path.join(os.path.dirname(d), "out", "sf_mice.log"))
    say("3g. sf_tabular --check=1 runs the read check only")


def part4(d, out):
    py = sys.executable
    for name in ("steel", "mice", "rtiot", "tep"):
        r = subprocess.run([py, "-I", "-B", os.path.join(HERE, "sf_tabular.py"), name, f"--data={d}", f"--dir={out}"],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-3000:]
        say(f"4. sf_tabular {name}: ran; last line: {r.stdout.strip().splitlines()[-1][:16]}...")
    r = subprocess.run([py, "-I", "-B", os.path.join(HERE, "sf_summary.py"), f"--dir={out}"], capture_output=True,
                       text=True)
    assert r.returncode == 0, r.stderr[-3000:]
    lines = r.stdout.splitlines()
    say("4. sf_summary on the synthetic runs (Levine missing, so INCOMPLETE): " +
        " | ".join(x.strip() for x in lines if x.startswith(("INCOMPLETE", "Candidate", "R21"))))


def main():
    say("sf_smoke: synthetic data only")
    part1()
    part2()
    tmp = tempfile.mkdtemp(prefix="sf_smoke_")
    try:
        d, out = os.path.join(tmp, "data"), os.path.join(tmp, "out")
        os.makedirs(d)
        os.makedirs(out)
        part3(d)
        part4(d, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    say("smoke test passed")


if __name__ == "__main__":
    main()
