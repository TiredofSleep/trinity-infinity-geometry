# Read-only git audit: for each seven_levels round, the first commit whose PREREG.md has the round's registration,
# and the first commit whose scores section for that round carries an outcome word. Also: do the registration-section
# table rows at the registration commit survive unchanged to HEAD?
import csv, re, subprocess, sys
repo, out_csv = sys.argv[1], sys.argv[2]
F = "towers/seven_levels/PREREG.md"
def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
log = git("log", "--follow", "--reverse", "--name-only", "--format=@@%h %ad", "--date=iso", "--", F)
commits, cur = [], None
for line in log.splitlines():
    if line.startswith("@@"):
        h, d = line[2:].split(" ", 1); cur = [h, d[:16], None]; commits.append(cur)
    elif line.strip() and cur and cur[2] is None:
        cur[2] = line.strip()
OUTW = re.compile(r"\b(held|died|lost|not held|not met|void|inconclusive|stands|failed|passes)\b", re.I)
def sections(text):
    lines = text.splitlines(); idx = [i for i, l in enumerate(lines) if l.startswith("## ")]
    secs = {}
    for j, i in enumerate(idx):
        end = idx[j + 1] if j + 1 < len(idx) else len(lines)
        secs.setdefault(lines[i], lines[i + 1:end])
    return lines, secs
def find(text, n):
    lines, secs = sections(text)
    reg = score = None
    for h, body in secs.items():
        if n == 1:
            if h.startswith("## Scores"):
                score = body
        else:
            m = re.match(rf"## Round {n}\b(.*)", h)
            if m:
                if "scores" in m.group(1).lower(): score = body
                else: reg = (h, body)
    if n == 1:
        i = next((k for k, l in enumerate(lines) if l.startswith("## ")), len(lines))
        reg = (lines[0], lines[1:i])
    scored = bool(score) and any(OUTW.search(l) for l in score if l.startswith("|") or "**" in l)
    return reg, scored
def table_rows(body):
    return [re.sub(r"\s+", " ", l.strip()) for l in body if l.startswith("|") and not re.match(r"^\|\s*-", l)]
texts = {h: git("show", f"{h}:{p}") for h, d, p in commits}
head = git("show", f"HEAD:{F}")
rows = []
for n in range(1, 34):
    first_reg = first_score = None
    for k, (h, d, p) in enumerate(commits):
        reg, scored = find(texts[h], n)
        if reg and first_reg is None: first_reg = (k, h, d, reg)
        if scored and first_score is None: first_score = (k, h, d)
    hreg, _ = find(head, n)
    r0 = table_rows(first_reg[3][1]) if first_reg else []
    r1 = table_rows(hreg[1]) if hreg else []
    changed = len([x for x in r0 if x not in r1])
    verdict = ("registration committed before scores" if first_reg and first_score and first_reg[0] < first_score[0]
               else "same commit" if first_reg and first_score and first_reg[0] == first_score[0] else "check")
    hdr = hreg[0] if hreg else ""
    m = re.search(r"\(registered ([^)]*)\)", hdr)
    rows.append([n, m.group(1) if m else "", first_reg[1] if first_reg else "", first_reg[2] if first_reg else "",
                 first_score[1] if first_score else "", first_score[2] if first_score else "",
                 (first_score[0] - first_reg[0]) if first_reg and first_score else "", verdict,
                 f"{changed} of {len(r0)}"])
with open(out_csv, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["round", "header_says", "registration_commit", "registration_commit_date", "first_scored_commit",
                "first_scored_commit_date", "commits_between", "verdict", "registration_table_rows_edited_since"])
    w.writerows(rows)
for r in rows: print(r)
