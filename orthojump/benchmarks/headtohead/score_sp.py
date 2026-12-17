import sys, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/hh")
import numpy as np, pandas as pd
from evaluate_lib import score
from prep import load, fold
S = json.load(open("spapros_sel.json")); rows = []; cache = {}
for k, v in S.items():
    sp, d, n = k.split("|")
    if sp not in cache: cache[sp] = load(sp)
    tr, te = fold(cache[sp], d)
    for clf in ("lr", "rf"): rows.append(dict(species=sp, donor=d, size=int(n), method="spapros", clf=clf, bacc=float(score(tr, te, v["sel"], clf))))
old = [r for r in json.load(open("scores.json")) if r["method"] != "spapros"]
json.dump(old + rows, open("scores.json", "w"), indent=0)
r = pd.DataFrame(old + rows); r = r[r.size.isin([int(k.split("|")[2]) for k in S])] if False else r
for sp in ("human", "mouse"):
    for clf in ("lr", "rf"):
        t = r[(r.species == sp) & (r.clf == clf)].pivot_table(index=["size", "donor"], columns="method", values="bacc")
        have = sorted({(int(k.split('|')[2])) for k in S if k.startswith(sp)})
        for n in have:
            tt = t.loc[n].dropna(subset=["spapros"])
            print(f"{sp} {clf} size {n} ({len(tt)} donors):", tt[["spapros","markers","hybrid","ck_tree"]].mean().round(3).to_dict())
            print("   per-donor spapros-markers:", (tt.spapros - tt.markers).round(3).tolist(), " spapros-hybrid:", (tt.spapros - tt.hybrid).round(3).tolist())
