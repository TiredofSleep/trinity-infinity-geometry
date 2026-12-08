import json, glob, pandas as pd
r = pd.DataFrame(sum([json.load(open(f)) for f in glob.glob("presort_*.json")], []))
g = r.groupby(["data", "method"]).bacc.mean().unstack()[["cellcover", "sepsolve", "cc>sepsolve", "mrmr", "cc>mrmr"]]
print(g.round(3).to_string())
genes = [d for d in g.index if d in ("human", "mouse", "muscle", "pbmc68k")]; neur = [d for d in g.index if d not in genes]
h24 = [(d, bool(g.loc[d, "cc>sepsolve"] > max(g.loc[d, "cellcover"], g.loc[d, "sepsolve"]))) for d in genes]
h24b = [(d, bool(g.loc[d, "cc>mrmr"] > max(g.loc[d, "cellcover"], g.loc[d, "mrmr"]))) for d in neur]
print("\nH24 genes (cc>sepsolve beats both parents):", h24); print("H24b neurons (cc>mrmr beats both parents):", h24b)
print("\nhybrid minus better parent:")
for d in g.index:
    print(f"  {d}: cc>sepsolve {g.loc[d,'cc>sepsolve'] - max(g.loc[d,'cellcover'], g.loc[d,'sepsolve']):+.3f}   cc>mrmr {g.loc[d,'cc>mrmr'] - max(g.loc[d,'cellcover'], g.loc[d,'mrmr']):+.3f}   sepsolve gain from pre-sort {g.loc[d,'cc>sepsolve'] - g.loc[d,'sepsolve']:+.3f}   mrmr gain {g.loc[d,'cc>mrmr'] - g.loc[d,'mrmr']:+.3f}")
