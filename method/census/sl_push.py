import csv, json, subprocess, sys
repo, reg_csv, pj, out_csv = sys.argv[1:5]
push = json.load(open(pj))
def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
rows = list(csv.DictReader(open(reg_csv, encoding="utf-8")))
for r in rows:
    R, S = r["registration_commit"], r["first_scored_commit"]
    pr, ps = push.get(R[:7], ("", ""))[0], push.get(S[:7], ("", ""))[0]
    sc = git("show", "-s", "--format=%ci", S)
    r["registration_first_pushed"] = pr[:16]
    r["scored_commit_time"] = sc[:16]
    r["scored_first_pushed"] = ps[:16]
    r["public_before_scoring_commit"] = "yes" if pr and pr < sc else ("no (pushed together with or after the scores)" if pr else "unknown")
with open(out_csv, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
from collections import Counter
print(Counter(r["public_before_scoring_commit"] for r in rows))
for r in rows:
    print(r["round"], r["registration_commit"], "pushed", r["registration_first_pushed"], "| scored", r["first_scored_commit"], r["scored_commit_time"], "pushed", r["scored_first_pushed"], "|", r["public_before_scoring_commit"])
