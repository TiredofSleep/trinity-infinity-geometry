"""Family test (lab/frontiers/D1_REGISTRATION_FAMILY.md): which lattice of an isogeny class carries the shape effect?
Rank-2 classes of Cremona's tables whose curves do not all share one shape. All curves of a class share every a_p, so
the class has one profile: mean of a_p / sqrt(p) in 15 bins of p/N below 0.15. Each class is labelled three ways, by
the elongation of its optimal curve (number 1), of its roundest lattice and of its thinnest lattice: thirds inside
strata of conductor (5) x that lattice's own regulator (4), strata of at least 30 classes. Statistic: RMS over the
bins of (top-third mean profile - bottom-third mean profile); z against 2,000 shuffles of the labels inside strata.
F3a: correlation of the roundest-based and thinnest-based difference curves, against two nulls: (i) the two labels
shuffled independently (the chat's null), (ii) the profiles permuted among classes inside cells of conductor quintile x
the three regulators' quartiles, which keeps the overlap of the two labellings (a class is often roundest-low and
thinnest-low at once), so the correlation that overlap alone produces is in the null.
Decides on sets S and C pooled; S, C and the first look (F) are printed separately, recorded, no decision.
Usage: python d1_family_test.py CLASSES_S.npz TRACES_S.npz CLASSES_C.npz TRACES_C.npz CLASSES_F.npz TRACES_F.npz"""
import sys
import numpy as np

SEED, NULLS = 20261225, 2000
REPS = ("optimal", "roundest", "thinnest")
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k) / k), v)


def load(cpath, tpath):
    C, T = np.load(cpath), np.load(tpath)
    assert list(C["label"]) == list(T["label"]), "class table and traces disagree"
    n = len(C["N"]); cnt = T["n"].reshape(n, 15, 10).sum(2)
    assert cnt.min() > 0, "an empty bin"
    return dict(N=C["N"].astype(float), U1=T["S_u1"].reshape(n, 15, 10).sum(2) / cnt,
                RAW=T["S_raw"].reshape(n, 15, 10).sum(2) / cnt,
                y={"optimal": C["y_opt"], "roundest": C["y_round"], "thinnest": C["y_thin"]},
                R={"optimal": C["R_opt"], "roundest": C["R_round"], "thinnest": C["R_thin"]})


def pool(*sets):
    out = dict(N=np.concatenate([s["N"] for s in sets]), U1=np.vstack([s["U1"] for s in sets]),
               RAW=np.vstack([s["RAW"] for s in sets]))
    out["y"] = {r: np.concatenate([s["y"][r] for s in sets]) for r in REPS}
    out["R"] = {r: np.concatenate([s["R"][r] for s in sets]) for r in REPS}
    return out


def labels(N, y, R):
    strata = q(N, 5) * 4 + q(R, 4); L = np.ones(len(N), int)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    for g in groups:
        if len(g) >= 30:
            L[g] = q(y[g], 3)
    return L, groups


def diff(M, L): return M[L == 2].mean(0) - M[L == 0].mean(0)
def stat(M, L): return float(np.sqrt((diff(M, L) ** 2).mean()))


def shuffled(L, groups, rng):
    l = L.copy()
    for g in groups:
        l[g] = L[g][rng.permutation(len(g))]
    return l


def ztest(M, L, groups, rng, nulls=NULLS):
    obs = stat(M, L); null = np.array([stat(M, shuffled(L, groups, rng)) for _ in range(nulls)])
    return obs, float(null.mean()), float(null.std()), float((obs - null.mean()) / null.std())


def cells(D):
    c = q(D["N"], 5)
    for r in REPS:
        c = c * 4 + q(D["R"][r], 4)
    return [np.flatnonzero(c == v) for v in np.unique(c)]


def f3a(M, La, ga, Lb, gb, cg, rng_ind, rng_joint, nulls=NULLS):
    corr = lambda X, Y: float(np.corrcoef(X, Y)[0, 1])
    obs = corr(diff(M, La), diff(M, Lb))
    ind = np.array([corr(diff(M, shuffled(La, ga, rng_ind)), diff(M, shuffled(Lb, gb, rng_ind))) for _ in range(nulls)])
    joint = np.empty(nulls); idx = np.arange(len(M))
    for i in range(nulls):
        for g in cg:
            idx[g] = g[rng_joint.permutation(len(g))]
        Mp = M[idx]; joint[i] = corr(diff(Mp, La), diff(Mp, Lb))
    qq = lambda v: (float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975)), float(v.mean()))
    (a, b, m), (ja, jb, jm) = qq(ind), qq(joint)
    return dict(obs=obs, ind_lo=a, ind_hi=b, ind_mean=m, joint_lo=ja, joint_hi=jb, joint_mean=jm)


def measure(D, base, prof="U1", nulls=NULLS):
    M = D[prof]; lab = {r: labels(D["N"], D["y"][r], D["R"][r]) for r in REPS}
    z = {r: ztest(M, *lab[r], np.random.default_rng(base + k), nulls) for k, r in enumerate(REPS, 1)}
    c = f3a(M, *lab["roundest"], *lab["thinnest"], cells(D), np.random.default_rng(base + 4), np.random.default_rng(base + 5), nulls)
    agree = {r: float((lab[r][0] == lab["optimal"][0]).mean()) for r in ("roundest", "thinnest")}
    return z, c, agree


def verdicts(z, c):
    zo, zr, zt = (z[r][3] for r in REPS); lo, hi = min(zr, zt), max(zr, zt)
    F2 = "held" if abs(zr - zt) < 2 else "died"
    if c["obs"] < 0 and c["obs"] < c["ind_lo"] and c["obs"] < c["joint_lo"]: F3a = "held"
    elif c["obs"] > c["joint_hi"]: F3a = "died"
    else: F3a = "not decided"
    if zo > lo: F3b = "died"
    elif zo <= lo - 2 and zo > 2: F3b = "held"
    else: F3b = "not decided"
    rival = "held" if (hi - lo >= 2 and lo <= zo <= hi) else "died"
    F1 = "criterion met" if zo >= hi + 2 else "criterion not met"
    return dict(F2=F2, F3a=F3a, F3b=F3b, rival=rival, F1_withdrawn=F1)


def report(name, D, base, decide):
    z, c, agree = measure(D, base)
    print(f"{name}: {len(D['N'])} classes" + ("   <- DECIDES" if decide else "   (recorded, no decision)"))
    for r in REPS:
        o, m, s, zz = z[r]; print(f"  {r:9s} observed {o:.5f}  null {m:.5f} +- {s:.5f}  z {zz:6.2f}")
    print(f"  F3a: correlation of the roundest- and thinnest-based difference curves {c['obs']:+.3f}; independent-shuffle "
          f"null mean {c['ind_mean']:+.3f} (2.5% {c['ind_lo']:+.3f}, 97.5% {c['ind_hi']:+.3f}); overlap-keeping null mean "
          f"{c['joint_mean']:+.3f} (2.5% {c['joint_lo']:+.3f}, 97.5% {c['joint_hi']:+.3f})")
    print(f"  labels equal to the optimal curve's: roundest {agree['roundest']:.1%}, thinnest {agree['thinnest']:.1%}")
    v = verdicts(z, c); print("  verdicts: " + "; ".join(f"{k} {w}" for k, w in v.items()), flush=True)
    return z, c, v


if __name__ == "__main__":
    a = sys.argv[1:]
    S, C, F = load(a[0], a[1]), load(a[2], a[3]), load(a[4], a[5])
    report("S and C pooled (a_p/sqrt p)", pool(S, C), SEED, True)
    report("set S alone", S, SEED + 10, False); report("set C alone", C, SEED + 20, False)
    report("first look, conductors 100,000-199,999 (opened in chat)", F, SEED + 30, False)
    zr, _, _ = measure(pool(S, C), SEED + 40, prof="RAW")
    print("raw a_p on S and C pooled (recorded, no decision): " + ", ".join(f"{r} z {zr[r][3]:.2f}" for r in REPS))
