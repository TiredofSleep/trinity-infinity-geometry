# For each round: compare the registration section in the last commit BEFORE the first scored commit with HEAD.
# Counts non-empty lines (whitespace-normalised) present in one and not the other.
import re, subprocess, sys, csv, difflib
repo, reg_csv = sys.argv[1], sys.argv[2]
F = "towers/seven_levels/PREREG.md"
def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
order = [l.split()[0] for l in git("log", "--follow", "--reverse", "--format=%h", "--", F).splitlines()]
def regsec(text, n):
    lines = text.splitlines()
    if n == 1:
        i = next(k for k, l in enumerate(lines) if l.startswith("## "))
        return lines[:i]
    for k, l in enumerate(lines):
        if re.match(rf"## Round {n}\b", l) and "scores" not in l.lower():
            e = next((j for j in range(k + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
            return lines[k:e]
    return []
norm = lambda ls: [re.sub(r"\s+", " ", x.strip()) for x in ls if x.strip() and x.strip() != "---"]
head = git("show", f"HEAD:{F}")
show = int(sys.argv[3]) if len(sys.argv) > 3 else 0
for r in csv.DictReader(open(reg_csv, encoding="utf-8")):
    n = int(r["round"]); s = r["first_scored_commit"]
    pre = order[order.index(s) - 1]
    a = norm(regsec(git("show", f"{pre}:{F}"), n)); b = norm(regsec(head, n))
    gone = [x for x in a if x not in b]; new = [x for x in b if x not in a]
    print(f"round {n:2d}: pre-score snapshot {pre}: {len(a)} lines; edited/removed since: {len(gone)}; added since: {len(new)}")
    if show and n == show:
        for x in difflib.unified_diff(a, b, lineterm="", n=0): print("   ", x[:230])
