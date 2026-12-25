import csv, sys
from collections import Counter, defaultdict
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", newline="")))
O = ["held", "died", "inconclusive", "not_decided", "unscored", "withdrawn"]
by = defaultdict(Counter)
for r in rows:
    by[r["file"]][r["outcome"]] += 1
for f in sorted(by):
    c = by[f]
    print(f"{sum(c.values()):4d}  " + " ".join(f"{o[:4]}={c[o]}" for o in O if c[o]) + f"  {f}")
print("blank kind:", [r["id"] for r in rows if not r["kind"]])
print("no date:", Counter(r["file"] for r in rows if not r["registered_date"]))
# real (non-calibration) decided by source
for s in ["author", "ai", "unstated"]:
    sub = [r for r in rows if r["source"] == s and "calibration" not in r["note"]]
    h = sum(r["outcome"] == "held" for r in sub); d = sum(r["outcome"] == "died" for r in sub)
    print(s, "non-cal held", h, "died", d, "held share of held+died", round(h / (h + d), 3) if h + d else None)
# thread reconciliation: binary_magic + kernel_ledger + planes, non-calibration
th = [r for r in rows if r["file"].startswith(("towers/binary_magic/", "towers/kernel_ledger/", "towers/planes_and_mirrors/")) and "calibration" not in r["note"]]
print("thread non-cal:", Counter(r["outcome"] for r in th))
# seven_levels by round
sl = defaultdict(Counter)
for r in rows:
    if r["file"].startswith("towers/seven_levels/"):
        sl[r["id"].split(".")[1]][r["outcome"]] += 1
print({k: dict(v) for k, v in sl.items()})
