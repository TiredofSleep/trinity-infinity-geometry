# Re-implements (does not import or run) the word check described in method/tally.py (its first version),
# so the ledger can be pre-checked: for each scored row, does lines n-2..n+2 of its source carry a word for its outcome?
import csv, re, sys
from pathlib import Path
ledger, root = Path(sys.argv[1]), Path(sys.argv[2])
WORDS = {
    "held": r"\bheld\b|\bholds?\b|\bpass(ed|es)?\b|\bconfirmed\b|\bcorrect\b|\byes\b",
    "died": r"\bdied\b|\bdies\b|\bdead\b|\bfail(ed|s)?\b|\bkilled\b|\bmiss(ed)?\b|\blost\b|\bfalse\b|\bwrong\b|\bno\b",
    "inconclusive": r"inconclusive|undecided|not decided|no verdict|unresolved",
    "not_decided": r"not decided|undecided|inconclusive",
    "withdrawn": r"withdrawn|retracted|dropped",
}
rows = list(csv.DictReader(ledger.open(encoding="utf-8", newline="")))
cache, bad = {}, []
for r in rows:
    out = r["outcome"]
    if out not in WORDS:
        continue
    f = root / r["file"]
    if f not in cache:
        cache[f] = f.read_text(encoding="utf-8").splitlines()
    n = int(r["outcome_line"])
    window = " ".join(cache[f][max(0, n - 3):n + 2]).lower()
    if not re.search(WORDS[out], window):
        bad.append((r["id"], out, r["file"], n, cache[f][n - 1].strip()[:110]))
print(len(bad), "rows would be flagged")
for b in bad:
    print(" | ".join(map(str, b)))
