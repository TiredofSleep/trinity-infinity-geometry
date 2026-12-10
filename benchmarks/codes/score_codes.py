import json, numpy as np, collections
P = json.load(open("benchmarks/codes/pancreas.json")); H = json.load(open("benchmarks/codes/hsi.json"))
def table(rows, cell):
    d = collections.defaultdict(list)
    for r in rows: d[(cell(r), r["method"])].append(r)
    return d
cells = {}
for r in P: r["cell"] = f"pancreas k={r['k']}"
for r in H: r["cell"] = f"HSI k={r['k']}"
d = collections.defaultdict(list)
for r in P + H: d[(r["cell"], r["method"])].append(r)
gaps = []
for cell in ("pancreas k=8", "pancreas k=16", "HSI k=8", "HSI k=12"):
    print("==", cell)
    ms = sorted({m for c, m in d if c == cell})
    agg = {}
    for m in ms:
        rs = d[(cell, m)]
        agg[m] = {k: np.mean([r[k] for r in rs]) for k in ("base", "known_mean", "known_worst", "silent_mean")}
        a = agg[m]; print(f"  {m:11s} base {a['base']:.3f} known {a['known_mean']:.3f} worst {a['known_worst']:.3f} silent {a['silent_mean']:.3f} | silent drop {a['base']-a['silent_mean']:.3f} n={len(rs)}")
    comp = [m for m in ms if not m.startswith("cc_")]
    best = max(comp, key=lambda m: agg[m]["known_mean"])
    g = agg["cc_default"]["known_mean"] - agg[best]["known_mean"]; gaps.append(g)
    print(f"  P1 cc_default - best comparator ({best}) known: {g:+.3f}")
    dd = agg["cc_default"]["base"] - agg["cc_default"]["silent_mean"]; dc = agg["cc_code"]["base"] - agg["cc_code"]["silent_mean"]
    print(f"  P2 silent drop default {dd:.3f} code {dc:.3f}; base diff code-default {agg['cc_code']['base']-agg['cc_default']['base']:+.3f}")
    if "sfs_lda" in agg: print(f"  P3 silent drop sfs {agg['sfs_lda']['base']-agg['sfs_lda']['silent_mean']:.3f} vs cc {dd:.3f}")
print("P1 mean gap", round(np.mean(gaps), 3), "wins", sum(g > 0 for g in gaps), "/4")
for ds in ("indian_pines", "salinas", "pavia_u"):
    for k in (8, 12):
        rs = [r for r in H if r["data"] == ds and r["k"] == k]
        m = {mm: np.mean([r["known_mean"] for r in rs if r["method"] == mm]) for mm in {r["method"] for r in rs}}
        print(ds, k, {a: round(b, 3) for a, b in sorted(m.items(), key=lambda x: -x[1])})
