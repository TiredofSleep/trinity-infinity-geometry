"""Shapes, round 12: the share of thin lattices from the bad-prime structure.
Registered in registered/REGISTERED_2026-12-25_thin_share_bad_primes.md before any curve of set X was read.

- Set W (opened): set W of lab/frontiers, the Stein-Watkins tables a.005-a.019 (500,000 <= N < 2,000,000), 571,279
  curves of analytic rank 2 with proved generators.
- Set X (fresh): the tables a.020-a.049 (2,000,000 <= N < 5,000,000), through set W's pipeline unchanged.
- Thin: elongation y >= 2, where y = sqrt(ac - b^2)/a after Lagrange reduction of the height Gram matrix
  [[a, b], [b, c]] (so |b| <= a/2 and a <= c).
- Bad-prime structure, per curve: the torsion order (classes 1, 2, 3+), the Tamagawa product, and G0: both generators,
  each moved by the torsion point that brings it closest to the identity components, sit on the identity component at
  every bad prime. That is the same as a zero correction matrix K.
- Model M (logistic, 8 coefficients): t1, t2, t3, t1*log Tam, t2*log Tam, t3*log Tam, G0, log(N/10^6).

Usage (python -I):
  thin_bad_primes.py fit W_DIR MODEL.json          fit M on all of set W and write it (done once, before sealing)
  thin_bad_primes.py selftest W_DIR                the machinery on opened data: W's tables 013-019 stand in for X
  thin_bad_primes.py run W_DIR X_DIR MODEL.json    the registered tests on set X, once
W_DIR holds s2_005.jsonl .. s2_019.jsonl; X_DIR holds s2_020.jsonl .. s2_049.jsonl (d1w_stage2.py output).
Nothing here computes an a_p.
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

W_TABLES = list(range(5, 20))
X_TABLES = list(range(20, 50))
TB = [(1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 64), (65, 10 ** 12)]
NAMES = ["t1", "t2", "t3+", "t1*logTam", "t2*logTam", "t3+*logTam", "G0", "log(N/1e6)"]
BAR_A, BAR_B, NMIN_B = 0.010, 0.020, 2000


def is_square_sha(s):
    """as in lab/frontiers/scripts/d1w_test.py"""
    k = int(round(float(np.sqrt(max(s, 0.0)))))
    return k >= 1 and abs(s - k * k) < 1e-3


def elongation(a, c, b):
    for _ in range(1000):
        if a > c:
            a, c = c, a
        k = round(b / a)
        if k == 0:
            break
        b, c = b - k * a, c - 2 * k * b + k * k * a
    if a > c:
        a, c = c, a
    return math.sqrt(max(a * c - b * b, 0.0)) / a


def load(d, tables, lo, hi):
    cnt = dict(rows=0, not_ok=0, rank_not_proved=0, bsd_fail=0, kept=0)
    why, out = {}, {k: [] for k in ("table", "N", "tor", "tam", "g0", "y", "G")}
    for k in tables:
        for line in open(os.path.join(d, f"s2_{k:03d}.jsonl"), encoding="utf-8"):
            r = json.loads(line)
            cnt["rows"] += 1
            if not r["ok"]:
                cnt["not_ok"] += 1
                w = r.get("why", "error").split(":")[0]
                why[w] = why.get(w, 0) + 1
                continue
            if r["r_hi"] != 2:
                cnt["rank_not_proved"] += 1
                continue
            if not is_square_sha(r["sha"]):
                cnt["bsd_fail"] += 1
                continue
            assert lo <= r["N"] < hi, (k, r["N"])
            assert not (len(r["primes"]) == 1 and r["primes"][0] == r["N"]), ("prime conductor", r["N"])
            H, K = r["H"], r["K"]
            cnt["kept"] += 1
            out["table"].append(k), out["N"].append(r["N"]), out["tor"].append(r["ntors"])
            out["tam"].append(float(np.prod([float(c) for c in r["tams"]])))
            out["g0"].append(all(abs(v) < 1e-12 for v in K))
            out["y"].append(elongation(H[0], H[1], H[2])), out["G"].append(H)
    elig = cnt["rows"] - cnt["not_ok"] - cnt["rank_not_proved"]
    assert cnt["bsd_fail"] <= 0.02 * elig, "BSD gate: more than 2% of curves fail the square test; nothing runs"
    D = {k: np.array(v, dtype=float) for k, v in out.items()}
    D["g0"] = D["g0"].astype(bool)
    D["thin"] = D["y"] >= 2
    return D, cnt, why


def design(D, with_logN=True):
    t1, t2, t3 = D["tor"] == 1, D["tor"] == 2, D["tor"] >= 3
    lt = np.log(D["tam"])
    cols = [t1, t2, t3, t1 * lt, t2 * lt, t3 * lt, D["g0"]]
    if with_logN:
        cols.append(np.log(D["N"] / 1e6))
    return np.column_stack([np.asarray(c, dtype=float) for c in cols])


def fit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (y - p)
        H = (X * (p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-12:
            break
    p = 1 / (1 + np.exp(-X @ b))
    cov = np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X)
    return b, cov


def tclass(tam):
    for i, (lo, hi) in enumerate(TB):
        if lo <= tam <= hi:
            return i
    raise ValueError(tam)


def enlargements(G, p):
    a, c, b = G
    out = [(a / p / p, c, b / p)]
    for k in range(p):
        out.append((a, (k * k * a + 2 * k * b + c) / p / p, (k * a + b) / p))
    return out


def tests(Wd, Xd, model, say, label_w="W", label_x="X"):
    b, cov = np.array(model["b"]), np.array(model["cov"])
    n, nW = len(Xd["thin"]), len(Wd["thin"])
    XX = design(Xd)
    p = 1 / (1 + np.exp(-XX @ b))
    obs, pred = Xd["thin"].mean(), p.mean()
    grad = (XX * (p * (1 - p))[:, None]).mean(0)
    sd_model = math.sqrt(grad @ cov @ grad)
    sd_samp = math.sqrt(np.sum(p * (1 - p))) / n
    vA = "HOLDS" if abs(obs - pred) <= BAR_A else "FAILS"
    say(f"A (primary): thin share of {label_x} {obs:.4f}, model M predicts {pred:.4f}; difference {obs - pred:+.4f} "
        f"(sampling sd {sd_samp:.4f}, model sd {sd_model:.4f}); bar |difference| <= {BAR_A} -> {vA}")
    cls, bad = [], []
    for i, (lo, hi) in enumerate(TB):
        sel = (Xd["tor"] == 1) & (Xd["tam"] >= lo) & (Xd["tam"] <= hi)
        if sel.sum() < NMIN_B:
            say(f"   B: torsion 1, Tamagawa {lo}-{hi:g}: n {sel.sum()} (below {NMIN_B}, not scored)")
            continue
        o, q = Xd["thin"][sel].mean(), p[sel].mean()
        cls.append(i)
        if abs(o - q) > BAR_B:
            bad.append(f"{lo}-{hi:g}")
        say(f"   B: torsion 1, Tamagawa {lo}-{hi:g}: n {sel.sum():7d} observed {o:.4f} predicted {q:.4f} diff {o - q:+.4f}")
    vB = "HOLDS" if not bad else "FAILS (" + ", ".join(bad) + ")"
    say(f"B: every scored class within {BAR_B} -> {vB}")
    vP = "HOLDS" if (vA == "HOLDS" and vB == "HOLDS") else f"FAILS (A {vA}; B {vB})"
    say(f"PRIMARY (A and B): {vP}")
    bx, cx = fit(XX, Xd["thin"].astype(float))
    sx = np.sqrt(np.diag(cx))
    say("   refit on " + label_x + ": " + ", ".join(f"{nm} {v:+.4f}+-{s:.4f}" for nm, v, s in zip(NAMES, bx, sx)))
    zc = bx[3] / sx[3]
    band = (0.5 * b[3], 1.5 * b[3])
    vC = "FAILS" if zc < 3 else ("HOLDS" if band[0] <= bx[3] <= band[1] else "DIRECTION ONLY")
    say(f"C: t1*logTam on {label_x} {bx[3]:+.4f} +- {sx[3]:.4f}, z {zc:+.2f}; W's {b[3]:+.4f}; band "
        f"[{band[0]:.4f}, {band[1]:.4f}] -> {vC}")
    zd = bx[6] / sx[6]
    vD = "HOLDS" if zd <= -3 else "FAILS"
    say(f"D: G0 on {label_x} {bx[6]:+.4f} +- {sx[6]:.4f}, z {zd:+.2f} -> {vD}")

    def three(z):
        return "HOLDS" if z <= -2 else ("REVERSED" if z >= 2 else "NOT DECIDED")
    pw = Wd["thin"].mean()
    z1 = (obs - pw) / math.sqrt(obs * (1 - obs) / n + pw * (1 - pw) / nW)
    say(f"E1: thin share {label_x} {obs:.4f} against {label_w} {pw:.4f}; z {z1:+.2f} -> {three(z1)}")
    J = {k: np.concatenate([Wd[k], Xd[k]]) for k in ("tor", "tam", "g0", "N", "thin")}
    XJ = np.column_stack([design(J, with_logN=False), np.r_[np.zeros(nW), np.ones(n)]])
    bj, cj = fit(XJ, J["thin"].astype(float))
    z2 = bj[-1] / math.sqrt(cj[-1, -1])
    say(f"E2: at fixed structure, [{label_x}] {bj[-1]:+.4f} +- {math.sqrt(cj[-1, -1]):.4f}, z {z2:+.2f} -> {three(z2)}")
    z3 = bx[7] / sx[7]
    say(f"E3: within {label_x}, log(N/1e6) {bx[7]:+.4f} +- {sx[7]:.4f}, z {z3:+.2f} -> {three(z3)}")
    return dict(primary=vP, A=vA, B=vB, C=vC, D=vD, E1=three(z1), E2=three(z2), E3=three(z3))


def recorded(Xd, say, label="X"):
    say(f"recorded on {label} (no decision):")
    say(f"   G0 {Xd['g0'].sum():.0f} curves, thin {Xd['thin'][Xd['g0']].mean():.4f}; "
        f"G1 {(~Xd['g0']).sum():.0f}, thin {Xd['thin'][~Xd['g0']].mean():.4f}")
    for t in (1, 2, 3):
        for i, (lo, hi) in enumerate(TB):
            sel = ((Xd["tor"] == t) if t < 3 else (Xd["tor"] >= 3)) & (Xd["tam"] >= lo) & (Xd["tam"] <= hi)
            if sel.sum() >= 200:
                say(f"   torsion {t}{'+' if t == 3 else ''}, Tamagawa {lo}-{hi:g}: n {sel.sum():7d} thin "
                    f"{Xd['thin'][sel].mean():.4f}")
    base = (Xd["g0"]) & (Xd["tor"] == 1)
    for p_ in (2, 3, 5, 7):
        ys = np.array([elongation(*E) for i in np.flatnonzero(base) for E in enlargements(Xd["G"][i], p_)])
        say(f"   equal-weight index-{p_} enlargements of the G0, torsion-1 lattices: thin {np.mean(ys >= 2):.4f}")
    for k in sorted(set(Xd["table"].astype(int))):
        sel = Xd["table"] == k
        say(f"   table a.{k:03d}: n {sel.sum():6d} thin {Xd['thin'][sel].mean():.4f}")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    mode = sys.argv[1]
    if mode == "fit":
        Wd, cnt, why = load(sys.argv[2], W_TABLES, 500000, 2000000)
        b, cov = fit(design(Wd), Wd["thin"].astype(float))
        print(f"set W: {cnt}; incomplete {why}")
        print("model M on W: " + ", ".join(f"{nm} {v:+.4f}+-{s:.4f}" for nm, v, s in zip(NAMES, b, np.sqrt(np.diag(cov)))))
        json.dump(dict(names=NAMES, b=[float(v) for v in b], cov=[[float(v) for v in r] for r in cov],
                       n=int(len(Wd["thin"])), thin=float(Wd["thin"].mean())), open(sys.argv[3], "w"), indent=1)
        print("wrote", os.path.basename(sys.argv[3]), sha(sys.argv[3]))
    elif mode == "selftest":
        rng = np.random.default_rng(20261261)
        Wd, cnt, _ = load(sys.argv[2], W_TABLES, 500000, 2000000)
        lo = Wd["table"] <= 12
        Wl = {k: v[lo] for k, v in Wd.items()}
        Wh = {k: v[~lo] for k, v in Wd.items()}
        b, cov = fit(design(Wl), Wl["thin"].astype(float))
        model = dict(b=list(b), cov=cov.tolist())
        print(f"SELF-TEST on opened data: M fitted on W's tables 005-012 (n {lo.sum()}), tested on 013-019 (n {(~lo).sum()})")
        print("1. as is:")
        print("  ", tests(Wl, Wh, model, lambda s: print("     " + s), "W 005-012", "W 013-019"))
        print("2. thin labels shuffled within 013-019 (seed 20261261): structure gone")
        Ws = dict(Wh)
        Ws["thin"] = rng.permutation(Wh["thin"])
        print("  ", tests(Wl, Ws, model, lambda s: print("     " + s), "W 005-012", "shuffled"))
        print("3. 2.5% of the round lattices in 013-019 made thin at random (seed 20261262): the level moves")
        rng2 = np.random.default_rng(20261262)
        Wp = dict(Wh)
        t = Wh["thin"].copy()
        idx = np.flatnonzero(~t)
        t[rng2.choice(idx, size=int(0.025 * len(t)), replace=False)] = True
        Wp["thin"] = t
        print("  ", tests(Wl, Wp, model, lambda s: print("     " + s), "W 005-012", "planted"))
    elif mode == "run":
        Wd, cw, _ = load(sys.argv[2], W_TABLES, 500000, 2000000)
        Xd, cx, why = load(sys.argv[3], X_TABLES, 2000000, 5000000)
        model = json.load(open(sys.argv[4]))
        print(f"model file sha256 {sha(sys.argv[4])}")
        print(f"SET W: kept {cw['kept']}.  SET X: {cx['rows']} curves; stage 2 incomplete {cx['not_ok']} {why}; rank not "
              f"proved 2 {cx['rank_not_proved']}; analytic Sha not a square {cx['bsd_fail']}; kept {cx['kept']}")
        res = tests(Wd, Xd, model, print)
        print("OUTCOMES:", res)
        recorded(Xd, print)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
