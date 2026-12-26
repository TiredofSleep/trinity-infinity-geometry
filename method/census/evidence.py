# Classify each ledger row by the git evidence that its registration preceded its outcome (read-only facts gathered
# with git log / git show / the origin/main push reflog; see ledger_notes.md). Writes registration_evidence.csv.
import csv, sys
from collections import Counter
ledger, slcsv, out = sys.argv[1:4]
sl = {int(r["round"]): r for r in csv.DictReader(open(slcsv, encoding="utf-8"))}
A = "A: registration commit pushed before the scoring commit"
A2 = "A2: registration committed before the scoring commit, pushed with it"
B = "B: registration committed and pushed; not yet scored"
C = "C: committed after its run; sha256 seal in the file matches the text"
D = "D: committed after its run; file time only (no outside timestamp)"
E = "E: imported into git with its outcome already written (no git evidence)"
F = "F: registered in the import commit, never scored"
fixed = {  # prefix -> (class, registration commit, scoring commit)
    "GC.G": (A, "d2485b4", "46cd126"), "GC.H": (A, "88440d4", "32e5282"),
    "AL.": (A, "8d54ab0", "c8b7e1f"), "LENS.7": (A, "0a74851", "b9b35a6"),
    "MW.R9.": (A, "81297a4", "bb96062"), "MW.R10.": (A, "4ca6f7d", "d5bf7d5"), "MW.R11.": (A, "4621405", "e714480"),
    "MW.R12.": (A, "719cb2f", "437312b"),
    "BM.MS.L3full": (A, "cd2b2d6", "ba146fa (partial), fd3bab1 (final)"), "BM.MS.L4": (A, "cd2b2d6", "ba146fa"),
    "BM.MS.L0": (F, "cd2b2d6", ""), "FR.W.": (A, "6136c3a", "7195d8c"), "FR.FAM.": (A, "3303742", "2bb7bf0"),
    "FR.FAM.B": (A, "3303742", "0c5873a"),
    "FR.SM.": (C, "ec07756", "ec07756"), "FR.SYM.": (C, "3c5e594", "3c5e594"), "FR.CL.": (C, "3c5e594", "3c5e594"),
    "FR.D1.": (D, "3c5e594", "3c5e594"), "FR.RK1.": (D, "3c5e594", "3c5e594"), "FR.TP.": (D, "3c5e594", "3c5e594"),
}
rows_out, cnt, cnt_scored = [], Counter(), Counter()
for r in csv.DictReader(open(ledger, encoding="utf-8", newline="")):
    i = r["id"]; cls = reg = sc = None
    if i.startswith("SL.R"):
        n = int(i.split(".")[1][1:]); s = sl[n]
        cls = A if s["public_before_scoring_commit"] == "yes" else A2
        reg, sc = s["registration_commit"], s["first_scored_commit"]
    else:
        for p in sorted(fixed, key=len, reverse=True):
            if i.startswith(p):
                cls, reg, sc = fixed[p]; break
    if cls is None:
        if i.startswith("MW.R"):
            cls, reg, sc = E, "81297a4", "81297a4"
        elif i.startswith("PR."):
            cls, reg, sc = "P: dated bet committed in cf28e9f; outside outcome pending (unscored)", "cf28e9f", ""
        else:
            cls, reg, sc = E, "", ""
    if cls == E and r["outcome"] == "unscored":
        cls = "E': imported, never scored"
    rows_out.append([i, r["file"], r["outcome"], cls, reg, sc]); cnt[cls] += 1
    if r["outcome"] in ("held", "died", "inconclusive", "not_decided") and "calibration" not in r["note"].lower():
        cnt_scored[cls] += 1
with open(out, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh); w.writerow(["id", "file", "outcome", "registration_evidence", "registration_commit", "scoring_commit"]); w.writerows(rows_out)
print("all rows:"); [print(f"  {v:4d}  {k}") for k, v in sorted(cnt.items())]
print("scored non-calibration rows:"); [print(f"  {v:4d}  {k}") for k, v in sorted(cnt_scored.items())]
print("total", sum(cnt.values()), "scored non-cal", sum(cnt_scored.values()))
