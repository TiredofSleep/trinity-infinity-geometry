"""D1, set W: the registered test of D1_REGISTRATION_BADPRIMES.md (the hypothesis Brayden sent on 2026-12-24, evening).

The shape effect of a group of curves: the registered no-bins S1 slope (log y | s(log N), s(log Reg), the controls
fitted inside the group), projected on u_C and divided by c = 0.5023, so ratio 1 = the shape effect on all of set C.
u_C is set C's S1 curve (opened data, d1_szpiro_lib.directions), recomputed here from C's npz; c = 0.5023 is the size
an independent set with C's effect is expected to give along u_C (results/d1_small_directions.txt). 2,000 residual
permutations per group; a difference of two disjoint groups takes the difference of their permutation draws.

Groups (from the points of d1w_stage2.py, after its gates):
- G0: every generator sits on the identity component at every bad prime, torsion allowed (K11 = K22 = 0 in the basis
  moved by torsion; the same for every basis). It holds all curves with every Tamagawa number 1 (T1), so all curves
  with |Delta| = N. G1: the rest. T2: a Tamagawa number above 1.
- rho = -tr K / tr (H - K): the share of the generators' naive height that the bad-prime corrections take away.

Tests (bars one-sided; the primary at 2, the two secondaries at 2.24, Bonferroni for two):
- PRIMARY. D = R(G1) - R(G0). PASSES if (D - 0.5) / sd >= 2; FAILS if D + 2 sd < 0.5; else NOT DECIDED.
- SECONDARY 1, dose-response, inside G1. Terciles of rho (cut points from W's gated G1, fixed before any trace).
  Dr = R(top third) - R(bottom third). GROWS if z >= 2.24 (the prediction as sent); FALLS if z <= -2.24 (the opened
  direction); else NOT DECIDED.
- SECONDARY 2, the step at |Delta|/N = 4. REPEATS if z <= -2.24 (below zero, as on opened data); else DROPPED.
- SPLIT (sets the write-up's wording only). A = R(G1) - R(T2 and G0), B = R(T2 and G0) - R(T1), each at 2.24.
Usage:
  python d1w_test.py run C.npz W_DIR          (W_DIR: s2_005..s2_019.jsonl and tr_005..tr_019.npz)
  python d1w_test.py selftest C.npz RAW_C LP_C1,LP_C2
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_posthoc_mechanism as PL  # noqa: E402
import d1_registered_test as T  # noqa: E402
import d1_szpiro_lib as Z  # noqa: E402

L = np.log
NN = 2000
BAR_P, BAR_S, GMIN = 2.0, 2.24, 0.5
TABLES = range(5, 20)
SEED_RUN, SEED_SELF = 20261258, 20261259
RHO_CUTS = (0.429812206919636, 0.632143106748343)   # W's gated G1 terciles, from results/d1w_power.txt (before sealing)


def direction(cnpz):
    C = T.load(cnpz)
    beta = Z.slope(C, L(C["y"]))
    assert abs(np.linalg.norm(beta) - 0.587733) < 1e-5, "set C's curve is not the registered one (|curve| 0.5877)"
    return beta / np.linalg.norm(beta), Z.C0         # c0 = 0.5023: C's effect along u, C's own noise taken out


def is_square_sha(s):
    k = int(round(float(np.sqrt(max(s, 0.0)))))
    return k >= 1 and abs(s - k * k) < 1e-3


def load_W(wdir, with_traces=True):
    out = {k: [] for k in ("N", "H", "K", "tam1", "m", "M", "tam")}
    cnt = dict(rows=0, not_ok=0, rank_not_proved=0, bsd_fail=0, kept=0)
    why = {}
    for k in TABLES:
        rows = [json.loads(s) for s in open(os.path.join(wdir, f"s2_{k:03d}.jsonl"), encoding="utf-8")]
        cnt["rows"] += len(rows)
        ok = [r for r in rows if r["ok"]]
        for r in rows:
            if not r["ok"]:
                cnt["not_ok"] += 1
                w = r.get("why", "?").split(":")[0]
                why[w] = why.get(w, 0) + 1
        if with_traces:
            tr = np.load(os.path.join(wdir, f"tr_{k:03d}.npz"))
            assert [int(v) for v in tr["N"]] == [r["N"] for r in ok], "traces out of order"
            assert [str(v) for v in tr["ai"]] == [json.dumps(r["ai"]) for r in ok], "traces out of order"
            S15 = tr["S"].astype(np.int64).reshape(len(ok), 15, 10).sum(2)
            n15 = tr["n"].astype(np.int64).reshape(len(ok), 15, 10).sum(2)
            assert n15.min() > 0
            M = S15 / n15
        for i, r in enumerate(ok):
            if r["r_hi"] != 2:
                cnt["rank_not_proved"] += 1
                continue
            if not is_square_sha(r["sha"]):
                cnt["bsd_fail"] += 1
                continue
            cnt["kept"] += 1
            out["N"].append(r["N"]), out["H"].append(r["H"]), out["K"].append(r["K"])
            out["tam1"].append(all(c == 1 for c in r["tams"])), out["m"].append(r["m"])
            out["tam"].append(float(np.prod([float(c) for c in r["tams"]])))
            if with_traces:
                out["M"].append(M[i])
    D = {k: np.array(v, dtype=float if k not in ("tam1", "m") else None) for k, v in out.items() if v}
    D["m"] = np.array(out["m"], dtype=object)
    D["tam1"] = np.array(out["tam1"], bool)
    H, Kc = D["H"], D["K"]
    D["reg"] = H[:, 0] * H[:, 1] - H[:, 2] ** 2
    D["y"], _ = PL.shape(H[:, 0], H[:, 1], H[:, 2])
    H0 = H - Kc
    D["rho"] = -(Kc[:, 0] + Kc[:, 1]) / (H0[:, 0] + H0[:, 1])
    D["g0"] = (Kc[:, 0] == 0) & (Kc[:, 1] == 0)
    D["pd"] = (H0[:, 0] > 0) & (H0[:, 0] * H0[:, 1] - H0[:, 2] ** 2 > 0)
    D["y0"] = np.full(len(D["y"]), np.nan)
    D["y0"][D["pd"]], _ = PL.shape(H0[D["pd"], 0], H0[D["pd"], 1], H0[D["pd"], 2])
    D["delta"] = L(D["y"]) - L(D["y0"])
    D["m1"] = np.array([m == 1 for m in out["m"]])
    D["m4"] = np.array([m == 4 for m in out["m"]])
    return D, cnt, why


def load_C(cnpz, raw, lp):
    D = Z.read(cnpz, raw, 20, 50)
    PL.attach(D, lp.split(","))
    D["g0"] = D["g0k"]
    D["m1"] = np.isclose(D["logm"], 0.0)
    D["m4"] = np.isclose(D["logm"], L(4.0))
    return D


def tercile_cuts(D):
    g1 = ~D["g0"]
    return np.quantile(D["rho"][g1], [1 / 3, 2 / 3])


def effect(D, mask, u, c, rng):
    S = {k: D[k][mask] for k in ("N", "reg", "y", "M")}
    Q = K.orth(K.design([L(S["N"]), L(S["reg"])]))
    t = L(S["y"])
    tt = t - Q @ (Q.T @ t)
    m = (S["M"] - Q @ (Q.T @ S["M"])) @ u / c
    ss = tt @ tt
    null = np.empty(NN)
    for s in range(0, NN, 50):
        null[s:s + 50] = rng.permuted(np.tile(tt, (50, 1)), axis=1) @ m / ss
    return dict(r=float(tt @ m / ss), null=null, n=int(mask.sum()))


def piece(D, mask, t_key, other_key, extra_smooth, u, c, rng):
    """Recorded only: the joint fit of one piece of the shape with the other held (as d1_posthoc_mechanism.py)."""
    S = {k: D[k][mask] for k in ("N", "reg", "y0", "delta", "tam", "M")}
    tv = {"log y0": L(S["y0"]), "delta": S["delta"]}
    sm = [L(S["N"]), L(S["reg"])] + ([L(S["tam"])] if extra_smooth else [])
    Q = K.orth(np.column_stack([K.design(sm), tv[other_key][:, None]]))
    t = tv[t_key]
    tt = t - Q @ (Q.T @ t)
    m = (S["M"] - Q @ (Q.T @ S["M"])) @ u / c
    ss = tt @ tt
    null = np.empty(NN)
    for s in range(0, NN, 50):
        null[s:s + 50] = rng.permuted(np.tile(tt, (50, 1)), axis=1) @ m / ss
    return dict(r=float(tt @ m / ss), null=null, n=int(mask.sum()))


def zs(e):
    sd = float(e["null"].std())
    return e["r"], sd, (e["r"] - float(e["null"].mean())) / sd


def diff(a, b):
    r = a["r"] - b["r"]
    null = a["null"] - b["null"]
    sd = float(null.std())
    return r, sd, (r - float(null.mean())) / sd


def core(D, u, c, rng, cuts, say=print):
    g0, g1, t1 = D["g0"], ~D["g0"], D["tam1"]
    lo, hi = cuts
    groups = {"G0": g0, "G1": g1, "T1": t1, "T2": ~t1, "T2 and G0": g0 & ~t1, "|Delta|/N = 1": D["m1"],
              "T1 with |Delta|/N > 1": t1 & ~D["m1"], "|Delta|/N = 4": D["m4"], "|Delta|/N = 4, T1": D["m4"] & t1,
              "|Delta|/N = 4, T2": D["m4"] & ~t1, "G1, rho third 1": g1 & (D["rho"] < lo),
              "G1, rho third 2": g1 & (D["rho"] >= lo) & (D["rho"] < hi), "G1, rho third 3": g1 & (D["rho"] >= hi)}
    E = {}
    for name, m in groups.items():
        if m.sum() < 300:
            say(f"  {name:28s} n {int(m.sum()):7d}  (fewer than 300 curves: not computed)")
            continue
        E[name] = effect(D, m, u, c, rng)
        r, sd, z = zs(E[name])
        say(f"  {name:28s} n {E[name]['n']:7d}  ratio {r:+.3f} +- {sd:.3f}  z {z:+.2f}")
    res = {}
    D_, sd, z = diff(E["G1"], E["G0"])
    res["primary"] = ("PASSES" if (D_ - GMIN) / sd >= BAR_P else "FAILS" if D_ + BAR_P * sd < GMIN else "NOT DECIDED")
    note = " (a gap is shown, but not that it reaches 0.5)" if res["primary"] == "NOT DECIDED" and z >= BAR_P else ""
    say(f" PRIMARY  D = R(G1) - R(G0) = {D_:+.3f} +- {sd:.3f}  z {z:+.2f}  (D - 0.5)/sd {(D_ - GMIN) / sd:+.2f}  "
        f"-> {res['primary']}{note}")
    Dt, sdt, zt = diff(E["T2"], E["T1"])
    tam = "PASSES" if (Dt - GMIN) / sdt >= BAR_P else "FAILS" if Dt + BAR_P * sdt < GMIN else "NOT DECIDED"
    res["tamagawa_version"] = tam
    say(f"   beside it, by Tamagawa: R(T2) - R(T1) = {Dt:+.3f} +- {sdt:.3f}  z {zt:+.2f}  -> {tam} (same rule)")
    Dr, sdr, zr = diff(E["G1, rho third 3"], E["G1, rho third 1"])
    res["dose"] = "GROWS" if zr >= BAR_S else "FALLS" if zr <= -BAR_S else "NOT DECIDED"
    r123 = [E[f"G1, rho third {i}"]["r"] for i in (1, 2, 3)]
    mono = "rising" if r123[0] < r123[1] < r123[2] else "falling" if r123[0] > r123[1] > r123[2] else "not monotone"
    say(f" SECONDARY 1 (dose-response)  R(third 3) - R(third 1) = {Dr:+.3f} +- {sdr:.3f}  z {zr:+.2f}  -> "
        f"{res['dose']}  (the three thirds: {r123[0]:+.2f}, {r123[1]:+.2f}, {r123[2]:+.2f}: {mono})")
    r4, sd4, z4 = zs(E["|Delta|/N = 4"])
    res["step"] = "REPEATS" if z4 <= -BAR_S else "DROPPED"
    say(f" SECONDARY 2 (the step at |Delta|/N = 4)  R = {r4:+.3f} +- {sd4:.3f}  z {z4:+.2f}  -> {res['step']}")
    if "T2 and G0" in E:
        A, sda, za = diff(E["G1"], E["T2 and G0"])
        B, sdb, zb = diff(E["T2 and G0"], E["T1"])
        res["split"] = ("both" if za >= BAR_S and zb >= BAR_S else "position" if za >= BAR_S else
                        "Tamagawa" if zb >= BAR_S else "not split")
        say(f" SPLIT  A = R(G1) - R(T2 and G0) = {A:+.3f} +- {sda:.3f} z {za:+.2f};  B = R(T2 and G0) - R(T1) = "
            f"{B:+.3f} +- {sdb:.3f} z {zb:+.2f}  -> {res['split']}")
    else:
        res["split"] = "not split (too few curves in T2 and G0)"
        say(f" SPLIT  -> {res['split']}")
    g1pd = g1 & D["pd"]
    say(f" RECORDED (no decision): the pieces of the shape on G1 ({int(g1pd.sum())} curves; stripped matrix not "
        f"positive on {int((g1 & ~D['pd']).sum())})")
    for extra in (False, True):
        for tk, ok_ in (("log y0", "delta"), ("delta", "log y0")):
            r, sd, z = zs(piece(D, g1pd, tk, ok_, extra, u, c, rng))
            say(f"  {tk:6s} with {ok_:6s} held, controls s(log N), s(log Reg){' + s(log Tamagawa)' if extra else '':20s}"
                f"  ratio {r:+.3f} +- {sd:.3f}  z {z:+.2f}")
    return res, E


def run(argv):
    cnpz, wdir = argv
    u, c = direction(cnpz)
    D, cnt, why = load_W(wdir)
    print(f"SET W: {cnt['rows']} curves; stage 2 incomplete {cnt['not_ok']} {why}; rank not proved 2 "
          f"{cnt['rank_not_proved']}; analytic Sha not a square {cnt['bsd_fail']}; kept {cnt['kept']}")
    assert cnt["bsd_fail"] <= 0.02 * (cnt["rows"] - cnt["not_ok"] - cnt["rank_not_proved"]), "BSD gate: nothing runs"
    cuts = tercile_cuts(D)
    assert RHO_CUTS is not None and np.allclose(cuts, RHO_CUTS, rtol=0, atol=1e-12), "tercile cuts differ"
    print(f"rho thirds in G1 cut at {cuts[0]:.6f} and {cuts[1]:.6f}; u_C as registered; seed {SEED_RUN}")
    core(D, u, c, np.random.default_rng(SEED_RUN), cuts)


def plant(D, u, c, k):
    """Profiles shuffled across curves, then a slope of k[i] ratio units along u planted on log y, curve by curve."""
    M = D["M"][np.random.default_rng(SEED_SELF + 1).permutation(len(D["N"]))]
    return M + (k * c * L(D["y"]))[:, None] * u[None, :]


def selftest(argv):
    cnpz, raw, lp = argv
    u, c = direction(cnpz)
    D = load_C(cnpz, raw, lp)
    cuts = tercile_cuts(D)
    rng = np.random.default_rng(SEED_SELF)
    g0, g1, t1 = D["g0"], ~D["g0"], D["tam1"]
    third = np.digitize(D["rho"], cuts)
    worlds = {
        "shuffled, nothing planted": np.zeros(len(g0)),
        "G1 1.2 in every third, G0 0 (D = 1.2)": np.where(g1, 1.2, 0.0),
        "the opened pattern: G0 -2.3; G1 thirds 2.3, 0.85, 0.45; |Delta|/N = 4 at -5.5":
            np.where(D["m4"], -5.5, np.where(g0, -2.3, np.choose(third, [2.3, 0.85, 0.45]))),
        "the mechanism: G0 0; G1 thirds 0.5, 1.2, 1.9": np.where(g0, 0.0, np.choose(third, [0.5, 1.2, 1.9])),
        "Tamagawa, not position: T1 -2.3, T2 and G0 1.2, G1 1.2": np.where(t1, -2.3, 1.2)}
    print(f"SELF-TEST on opened set C ({len(g0)} curves; profiles shuffled across curves, then slopes planted)")
    print(f"  G0 {int(g0.sum())}, T1 {int(t1.sum())}, T2 and G0 {int((g0 & ~t1).sum())}, |Delta|/N = 4 "
          f"{int(D['m4'].sum())}; rho thirds in G1 cut at {cuts[0]:.4f}, {cuts[1]:.4f}")
    real_M = D["M"]
    for name, k in worlds.items():
        print(f"\n world: {name}")
        D["M"] = plant(D, u, c, k)
        core(D, u, c, rng, cuts)
    D["M"] = real_M


def low_priority():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.GetCurrentProcess.restype = wintypes.HANDLE
        k.SetPriorityClass.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        k.GetPriorityClass.argtypes = (wintypes.HANDLE,)
        h = k.GetCurrentProcess()
        assert k.SetPriorityClass(h, 0x00004000) and k.GetPriorityClass(h) == 0x00004000


if __name__ == "__main__":
    low_priority()
    {"run": run, "selftest": selftest}[sys.argv[1]](sys.argv[2:])
