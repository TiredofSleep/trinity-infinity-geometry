import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/robot")
exec(open("/home/claude/robot/robot.py").read().split("def lr():")[0])
from itertools import combinations
Xtr, Xin, Xsh = Xtr[:, ::2], Xin[:, ::2], Xsh[:, ::2]; Fd = F[::2]; d = Xtr.shape[1]
sub = np.concatenate([np.where(ytr == c)[0][:150] for c in TER]); Xs, ys = Xtr[sub], ytr[sub]
pairs = list(combinations(range(d), 2)); pid = {p: q for q, p in enumerate(pairs)}
ccp = CellCover(np.stack([Xs[:, i] - Xs[:, j] for i, j in pairs], 1), ys); Cp, w = ccp.C, ccp.w
def cc_ratio(k):
    S = [int(CellCover(Xs, ys).select(1, certify=False).chosen[0])]; cnt = np.zeros(Cp.shape[1]); W = w.sum(); geo = False
    while len(S) < k:
        best, bg = None, -1
        mult = np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0)) * w
        for s in range(d):
            if s in S: continue
            c_new = Cp[[pid[(min(s, t), max(s, t))] for t in S]].sum(0)
            g = float((w * (0.5 ** cnt - 0.5 ** (cnt + c_new))).sum()) if geo else float((mult * (c_new > 0)).sum())
            if g > bg: best, bg = s, g
        if not geo and bg < 0.01 * W: geo = True
        cnt += Cp[[pid[(min(best, t), max(best, t))] for t in S]].sum(0); S.append(best)
    return S
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
rows = []
for k in (4, 8, 16):
    P = {"cc_ratio": cc_ratio(k), "cc_plain": [int(i) for i in CellCover(Xtr, ytr).select(k, certify=False).chosen], "mrmr": mrmr(Xtr, ytr, k),
         "sepsolve": sepsolve_tuned(Xtr, ytr, k)[0], "uniform": list(np.linspace(0, d - 1, k).round().astype(int))}
    P["random"] = [list(np.random.default_rng(s).choice(d, k, replace=False)) for s in range(5)]
    for m, p in P.items():
        for cond, Xt, yt in (("in", Xin, yin), ("shifted", Xsh, ysh)):
            ps = p if m == "random" else [p]
            rows.append(dict(k=k, method=m, cond=cond, bacc=float(np.mean([balanced_accuracy_score(yt, lr().fit(Xtr[:, q], ytr).predict(Xt[:, q])) for q in ps])), hz=[] if m == "random" else [round(float(Fd[i]), 1) for i in p]))
    print("k", k, flush=True)
json.dump(rows, open("/home/claude/robot/robot_rel.json", "w"))
import pandas as pd
r = pd.DataFrame(rows); print(r.pivot_table(index=["cond", "k"], columns="method", values="bacc").round(3).to_string())
m = r.groupby(["cond", "method"]).bacc.mean().unstack(); print("\nmean over k:\n", m.round(3).to_string())
print("kill (mRMR beats cc_ratio on both):", all(m.loc[c, "mrmr"] > m.loc[c, "cc_ratio"] for c in ("in", "shifted")))
print("cc_ratio k=8 bands (Hz):", r[(r.k == 8) & (r.method == "cc_ratio") & (r.cond == "in")].hz.iloc[0])
