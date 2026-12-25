"""Shapes, round 12, exploratory: what the opened data showed before set X was registered. Decides nothing.

  python -I thin_opened.py w W_DIR
      set W: the thin share by torsion, Tamagawa product, G0 and conductor; the equal-weight enlargement model;
      the model with the number of primes where c_p > 1.
  python -I thin_opened.py cremona W_DIR LOCAL_DIR CREMONA_DIR
      does set W's thin share by stratum (torsion, Tamagawa class, G0) account for Cremona's higher share, through
      Cremona's own mix? LOCAL_DIR holds lp_S.npz, lp_F.npz, lp_C1.npz, lp_C2.npz (lab/frontiers/scripts/
      d1_local_pieces.py on sets S, F and C); CREMONA_DIR holds d1_bins_1_10.npz, d1_bins_10_20.npz and
      d1_bins_20_50.npz (sets S, F and C of lab/frontiers), for the Tamagawa products, torsion and conductors.
  python -I thin_opened.py power W_DIR MODEL.json
      what set X can show, if it looked like set W moved up to X's conductors (850,000 curves assumed).
"""
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thin_bad_primes import (NAMES, TB, W_TABLES, design, elongation, enlargements, fit, load,  # noqa: E402
                             tclass)


def share(t):
    t = np.asarray(t, bool)
    if len(t) == 0:
        return "n 0"
    p = t.mean()
    return f"n {len(t):7d} thin {p:.4f} +- {math.sqrt(p * (1 - p) / len(t)):.4f}"


def mode_w(wdir):
    D, cnt, _ = load(wdir, W_TABLES, 500000, 2000000)
    th = D["thin"]
    print(f"set W: kept {cnt['kept']}; {share(th)}")
    print(f"  G0: {share(th[D['g0']])};  G1: {share(th[~D['g0']])}")
    for t in (1, 2, 3, 4):
        sel = D["tor"] == t
        print(f"  torsion {t}: {share(th[sel])} | G0 {share(th[sel & D['g0']])} | G1 {share(th[sel & ~D['g0']])}")
    for lo, hi in TB:
        sel = (D["tam"] >= lo) & (D["tam"] <= hi) & (D["tor"] == 1)
        print(f"  torsion 1, Tamagawa {lo}-{hi:g}: {share(th[sel])} | G0 {share(th[sel & D['g0']])} | "
              f"G1 {share(th[sel & ~D['g0']])}")
    for lo in range(500000, 2000000, 250000):
        sel = (D["N"] >= lo) & (D["N"] < lo + 250000)
        print(f"  N in [{lo}, {lo + 250000}): {share(th[sel])}")
    print("equal-weight enlargement model: L0 drawn from the G0, torsion-1 lattices; L one of L0's p + 1 index-p "
          "enlargements, each equally likely; against curves of torsion 1 whose Tamagawa product is p at one prime, G1:")
    base = np.flatnonzero(D["g0"] & (D["tor"] == 1))
    print(f"  base: n {len(base)}, thin {th[base].mean():.4f}")
    # the single-prime strata (Tamagawa product p, with exactly one c_p > 1) need the per-prime list; the rows are
    # read again with load()'s keeping rule, and their count is checked against it
    rows = []
    for k in W_TABLES:
        for line in open(os.path.join(wdir, f"s2_{k:03d}.jsonl"), encoding="utf-8"):
            r = json.loads(line)
            if not r["ok"] or r["r_hi"] != 2:
                continue
            k_ = int(round(float(np.sqrt(max(r["sha"], 0.0)))))
            if not (k_ >= 1 and abs(r["sha"] - k_ * k_) < 1e-3):
                continue
            rows.append([c for c in r["tams"] if c > 1])
    assert len(rows) == len(th)
    big = rows
    for p in (2, 3, 5, 7):
        ys = np.array([elongation(*E) for i in base for E in enlargements(D["G"][i], p)])
        sel = np.array([b == [p] for b in big]) & (D["tor"] == 1) & ~D["g0"]
        print(f"  p {p}: model thin {np.mean(ys >= 2):.4f} | observed {share(th[sel])}")
    nbig = np.array([len(b) for b in big], float)
    X = np.column_stack([design(D), np.log1p(nbig)])
    b, cov = fit(X, th.astype(float))
    print("model M + log(1 + number of primes with c_p > 1): " +
          ", ".join(f"{n} {v:+.3f}+-{s:.3f}" for n, v, s in zip(NAMES + ["log1p(nbig)"], b, np.sqrt(np.diag(cov)))))


def mode_cremona(wdir, ldir, cdir):
    D, _, _ = load(wdir, W_TABLES, 500000, 2000000)

    def stratum(tor, tam, g0):
        return (int(tor) if tor in (1, 2, 3) else 4, tclass(tam), bool(g0))
    tw = defaultdict(lambda: [0, 0])
    for tor, tam, g0, t in zip(D["tor"], D["tam"], D["g0"], D["thin"]):
        s = stratum(tor, tam, g0)
        tw[s][0] += 1
        tw[s][1] += t
    crem = []
    pairs = [("lp_S.npz", "d1_bins_1_10.npz", None), ("lp_F.npz", "d1_bins_10_20.npz", None),
             ("lp_C1.npz", "d1_bins_20_50.npz", 0), ("lp_C2.npz", "d1_bins_20_50.npz", 1)]
    off = 0
    for lp, bins, part in pairs:
        z0 = np.load(os.path.join(ldir, lp))
        z = {k: z0[k] for k in ("label", "H", "K")}
        b0 = np.load(os.path.join(cdir, bins))
        b = {k: b0[k] for k in ("label", "tam", "tors", "N")}
        n = len(z["label"])
        if part is not None:
            if part == 0:
                off = 0
            b = {k: v[off:off + n] for k, v in b.items()}
            off += n
        assert list(b["label"]) == list(z["label"]), lp
        for i in range(n):
            H = z["H"][i]
            crem.append((stratum(b["tors"][i], b["tam"][i], np.all(np.abs(z["K"][i]) < 1e-12)),
                         elongation(H[0], H[1], H[2]) >= 2, int(b["N"][i])))
    pw = {s: (v[1] + 0.5) / (v[0] + 1) for s, v in tw.items()}
    gw = D["thin"].mean()
    obs = np.mean([t for _, t, _ in crem])
    pred = np.mean([pw.get(s, gw) for s, _, _ in crem])
    print(f"W {len(D['thin'])} curves, thin {gw:.4f}; Cremona (sets S, F, C) {len(crem)} curves: observed {obs:.4f}, "
          f"predicted from W's strata {pred:.4f}")
    for lo, hi in [(10000, 100000), (100000, 200000), (200000, 500000)]:
        sel = [r for r in crem if lo <= r[2] < hi]
        print(f"  N in [{lo}, {hi}): n {len(sel)} observed {np.mean([t for _, t, _ in sel]):.4f} predicted "
              f"{np.mean([pw.get(s, gw) for s, _, _ in sel]):.4f}")
    tc = defaultdict(lambda: [0, 0])
    for s, t, _ in crem:
        tc[s][0] += 1
        tc[s][1] += t
    print("  stratum (torsion, Tamagawa class, G0): W n, thin | Cremona n, thin")
    for s in sorted(set(tw) | set(tc)):
        a, c = tw.get(s, [0, 0]), tc.get(s, [0, 0])
        if a[0] + c[0] < 400:
            continue
        fa = f"{a[1] / a[0]:.4f}" if a[0] else "-"
        fc = f"{c[1] / c[0]:.4f}" if c[0] else "-"
        print(f"    {str(s):18s} W {a[0]:7d} {fa:>6s} | C {c[0]:7d} {fc:>6s}   Tamagawa {TB[s[1]][0]}-{TB[s[1]][1]:g}")


def mode_power(wdir, model_path):
    """What set X can show, if it looked like set W moved to X's conductors (W's own curves, with log N shifted by
    ln(3.2/1.2), about X's mean against W's), at an assumed 850,000 curves."""
    D, _, _ = load(wdir, W_TABLES, 500000, 2000000)
    m = json.load(open(model_path))
    b, cov = np.array(m["b"]), np.array(m["cov"])
    shift, nx = math.log(3.2 / 1.2), 850000
    Ds = dict(D)
    Ds["N"] = D["N"] * math.exp(shift)
    X = design(Ds)
    p = 1 / (1 + np.exp(-X @ b))
    grad = (X * (p * (1 - p))[:, None]).mean(0)
    pred = p.mean()
    print(f"if X were W moved up by ln(3.2/1.2) = {shift:.3f} in log N: M predicts thin {pred:.4f} (W {D['thin'].mean():.4f})")
    print(f"  A: sampling sd at n {nx}: {math.sqrt(pred * (1 - pred) / nx):.4f}; model sd {math.sqrt(grad @ cov @ grad):.4f}; "
          f"bar 0.010")
    for lo, hi in TB:
        sel = (D["tor"] == 1) & (D["tam"] >= lo) & (D["tam"] <= hi)
        q = p[sel].mean()
        nn = sel.mean() * nx
        print(f"  B: torsion 1, Tamagawa {lo}-{hi:g}: about {nn:7.0f} curves, predicted {q:.4f}, sampling sd "
              f"{math.sqrt(q * (1 - q) / nn):.4f}; bar 0.020")
    sc = math.sqrt(cov[3, 3] * len(D["thin"]) / nx)
    sg = math.sqrt(cov[6, 6] * len(D["thin"]) / nx)
    print(f"  C: sd of t1*logTam on X about {sc:.4f}: z about {b[3] / sc:.0f} at W's slope; the band is +-{0.5 * b[3]:.3f}")
    print(f"  D: sd of G0 on X about {sg:.4f}: z about {b[6] / sg:.0f} at W's value")
    pw = D["thin"].mean()
    s1 = math.sqrt(pred * (1 - pred) / nx + pw * (1 - pw) / len(D["thin"]))
    print(f"  E1: X - W expected {pred - pw:+.4f} if the decline goes on at W's rate; sd {s1:.4f}; z about "
          f"{(pred - pw) / s1:.0f}")
    lnx = np.log(np.linspace(2.0, 5.0, 3001))
    spread = lnx.std()
    sw = np.log(D["N"] / 1e6).std()
    s3 = math.sqrt(cov[7, 7] * len(D["thin"]) / nx) * sw / spread
    print(f"  E3: sd of log N within X (2 to 5 million, spread {spread:.3f} against W's {sw:.3f}) about {s3:.4f}; z about "
          f"{b[7] / s3:.1f} at W's slope")


if __name__ == "__main__":
    if sys.argv[1] == "w":
        mode_w(sys.argv[2])
    elif sys.argv[1] == "power":
        mode_power(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "cremona":
        mode_cremona(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
