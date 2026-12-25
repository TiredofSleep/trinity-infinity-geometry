import csv, sys
from collections import defaultdict, Counter
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", newline="")))
pre = ("towers/binary_magic/", "towers/kernel_ledger/", "towers/planes_and_mirrors/")
g = defaultdict(list)
for r in rows:
    if r["file"].startswith(pre):
        g[(r["file"].replace("towers/", ""), r["round_or_registration"])].append(r)
for k, rs in g.items():
    cal = [r["id"].split(".")[-1] + ":" + r["outcome"][:4] for r in rs if "calibration" in r["note"]]
    real = [r["id"].split(".")[-1] + ":" + r["outcome"][:4] for r in rs if "calibration" not in r["note"]]
    c = Counter(r["outcome"] for r in rs if "calibration" not in r["note"])
    print(f"{k[0][:34]:34s} | {k[1][:26]:26s} | real h{c['held']} d{c['died']} | real: {' '.join(real)} | cal: {' '.join(cal)}")
