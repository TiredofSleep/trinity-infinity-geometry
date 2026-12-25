"""Part B of D1_REGISTRATION_FAMILY.md: does dividing each trace by sqrt(p) make the shape effect easier to see?
Statistic (the handoff's coin_harmonics.py, 'elongation y, fixed: conductor, regulator'): profile = mean of U in 15 bins
of p/N below 0.15, U = a_p/sqrt(p) (U1) or a_p (raw); thirds of elongation inside strata of conductor (10) x regulator
(5), strata of at least 30 curves; RMS over the bins of (top-third mean - bottom-third mean); z against 2,000 shuffles
of the labels inside strata. Usage: python d1x_test.py S2_DIR TRACES_DIR TABLE [TABLE ...]   (tables like 020)"""
import json, math, sys
import numpy as np

SEED, NULLS = 20261226, 2000
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k) / k), v)


def elongation(a, c, b):
    a, c, b = a.astype(float).copy(), c.astype(float).copy(), np.abs(b.astype(float))
    for _ in range(80):                                          # Lagrange reduction, vectorised
        sw = c < a; a, c = np.where(sw, c, a), np.where(sw, a, c)
        k = np.round(b / a); c = c - 2 * k * b + k * k * a; b = np.abs(b - k * a)
    sw = c < a; a, c = np.where(sw, c, a), np.where(sw, a, c)
    return a, c, b


def labels(y, strata_vars):
    strata = np.zeros(len(y), int)
    for s, k in strata_vars:
        strata = strata * k + q(s, k)
    lab = np.ones(len(y), int); order = np.argsort(strata, kind="stable")
    groups = np.split(order, np.flatnonzero(np.diff(strata[order])) + 1)
    for g in groups:
        if len(g) >= 30:
            lab[g] = q(y[g], 3)
    return lab, groups


def ztest(M, lab, groups, rng, nulls=NULLS):
    stat = lambda L: float(np.sqrt(((M[L == 2].mean(0) - M[L == 0].mean(0)) ** 2).mean()))
    obs = stat(lab); null = np.empty(nulls)
    for i in range(nulls):
        L = lab.copy()
        for g in groups:
            L[g] = lab[g][rng.permutation(len(g))]
        null[i] = stat(L)
    return obs, float(null.mean()), float(null.std()), float((obs - null.mean()) / null.std())


def both(N, y, R, U1, RAW, base, nulls=NULLS):
    lab, groups = labels(y, [(N, 10), (R, 5)])
    return (ztest(U1, lab, groups, np.random.default_rng(base + 1), nulls),
            ztest(RAW, lab, groups, np.random.default_rng(base + 2), nulls))


def verdicts(zu, zr):
    B1 = "held" if zu >= 3 else ("died" if zu < 1 else "not decided")
    B2 = "held" if zu - zr >= 2 else ("died" if zr - zu >= 2 else "not decided")
    return dict(B1=B1, B2=B2)


def keep(r):                                    # round 12's rule (lab/mordell_weil_shapes/thin_bad_primes.py)
    if not r["ok"] or r["r_hi"] != 2:
        return False
    k = int(round(float(np.sqrt(max(r["sha"], 0.0)))))
    return k >= 1 and abs(r["sha"] - k * k) < 1e-3


def elongation_r12(a, c, b):                    # round 12's function, unchanged: the shapes are round 12's shapes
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


if __name__ == "__main__":
    s2, tr, tables = sys.argv[1], sys.argv[2], sys.argv[3:]
    Ns, H, R, U1, RAW = [], [], [], [], []
    for t in tables:
        recs = [json.loads(l) for l in open(f"{s2}/s2_{t}.jsonl", encoding="utf-8")]
        T = np.load(f"{tr}/trx_{t}.npz")
        assert len(T["N"]) == sum(1 for r in recs if r.get("ok")), "traces and records disagree"
        ok = [r for r in recs if r.get("ok")]
        assert np.array_equal(T["N"], [r["N"] for r in ok])
        cnt = T["n"].reshape(len(ok), 15, 10).sum(2); assert cnt.min() > 0
        u = T["S_u1"].reshape(len(ok), 15, 10).sum(2) / cnt; w = T["S"].reshape(len(ok), 15, 10).sum(2) / cnt
        for i, r in enumerate(ok):
            if keep(r):
                Ns.append(r["N"]); H.append(r["H"]); U1.append(u[i]); RAW.append(w[i])
    N, H, U1, RAW = np.array(Ns, float), np.array(H, float), np.array(U1), np.array(RAW)
    R = H[:, 0] * H[:, 1] - H[:, 2] ** 2                         # the regulator, from the same Gram matrix as the shape
    y = np.array([elongation_r12(*h) for h in H])
    a, c, b = elongation(H[:, 0], H[:, 1], H[:, 2]); assert np.allclose(np.sqrt(R) / a, y, rtol=1e-9), "two reductions disagree"
    (ou, mu, su, zu), (orw, mr, sr, zr) = both(N, y, R, U1, RAW, SEED)
    print(f"tables {', '.join(tables)}: {len(N)} curves kept (round 12's rule)")
    print(f"  a_p/sqrt(p) (U1, decides): observed {ou:.5f}  null {mu:.5f} +- {su:.5f}  z {zu:6.2f}")
    print(f"  raw a_p (reported)       : observed {orw:.4f}  null {mr:.4f} +- {sr:.4f}  z {zr:6.2f}")
    print("  verdicts: " + "; ".join(f"{k} {v}" for k, v in verdicts(zu, zr).items()))
