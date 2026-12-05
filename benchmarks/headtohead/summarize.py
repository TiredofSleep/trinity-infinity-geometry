import json, numpy as np, pandas as pd
r = pd.DataFrame(json.load(open("scores.json")))
for sp in ("human", "mouse"):
    for clf in ("lr", "rf"):
        t = r[(r.species == sp) & (r.clf == clf)].pivot_table(index="size", columns="method", values="bacc", aggfunc="mean")
        print(f"\n{sp} / {clf} (mean held-out-donor balanced accuracy)"); print(t.round(3).to_string())
