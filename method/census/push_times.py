# Read-only: map each commit to the time it first became reachable from origin/main by a push (remote-tracking reflog).
import subprocess, sys, json
repo, out = sys.argv[1], sys.argv[2]
def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
ent = []
for l in git("reflog", "show", "--date=iso", "--format=%H|%gd|%gs", "origin/main").splitlines():
    h, gd, gs = l.split("|", 2)
    d = gd[gd.index("{") + 1: gd.index("}")]
    ent.append((d, h, gs))
ent.reverse()  # oldest first
first = {}
prev = None
for d, h, gs in ent:
    rng = [h] if prev is None else [f"{prev}..{h}"]
    for c in git("rev-list", *rng).split():
        first.setdefault(c[:7], (d, gs))
    prev = h
json.dump(first, open(out, "w"))
print(len(ent), "reflog entries;", len(first), "commits mapped; kinds:", sorted(set(g.split(":")[0] for _, _, g in ent)))
