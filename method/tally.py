"""Count the ledger of registered, scored predictions, and check every row against its source.

    python -I tally.py [ledger.csv]

Each row of predictions_ledger.csv names a file, the line where the outcome is stated, and the outcome. This script
re-reads that line (and the two lines on either side) and checks that it carries a word for that outcome. A row that
fails the check is listed, not counted silently. Then it counts outcomes, by who the prediction came from and by
where it lives. The ledger itself was built by reading each registration file by hand (census/chunks/, checked
and written by census/build_ledger.py); the judgment calls are in LEDGER_NOTES.md.
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEDGER = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "predictions_ledger.csv"

WORDS = {  # the repository's own words for each outcome (LEDGER_NOTES.md, sections 6 and 10)
    "held": r"\bheld\b|\bholds?\b|\bpass(ed|es)?\b|\bconfirmed\b|\bcorrect\b|\byes\b|replicat|survives|reopens"
            r"|as they must",
    "died": r"\bdied\b|\bdies\b|\bdead\b|\bfail(ed|s)?\b|\bkilled\b|\bmiss(ed|es)?\b|\blost\b|\bfalse\b"
            r"|\bwrong\b|\bno\b|\bmixed\b|not met|partly|as known|\bdeath\b",
    "inconclusive": r"inconclusive|undecided|not decided|no verdict|unresolved|not held|not replicated",
    "not_decided": r"not decided|undecided|inconclusive|\bvoid\b|\bstands\b",
    "withdrawn": r"withdrawn|retracted|dropped",
}


def group(path):
    p = path.replace("\\", "/")
    for prefix, name in [("towers/seven_levels/", "seven_levels"), ("towers/binary_magic/", "binary_magic"),
                         ("towers/kernel_ledger/", "kernel_ledger and planes"),
                         ("towers/planes_and_mirrors/", "kernel_ledger and planes"),
                         ("lab/frontiers/", "lab/frontiers"), ("lab/mordell_weil_shapes/", "lab/mordell_weil_shapes"),
                         ("lab/", "lab, other"), ("THE_LENS", "THE_LENS")]:
        if p.startswith(prefix):
            return name
    return "other"


def main():
    rows = list(csv.DictReader(LEDGER.open(encoding="utf-8", newline="")))
    cache, unchecked, bad = {}, 0, []
    for r in rows:
        out = r["outcome"].strip()
        if out not in WORDS:
            unchecked += 1
            continue
        f = ROOT / r["file"]
        if f not in cache:
            cache[f] = f.read_text(encoding="utf-8").splitlines() if f.exists() else None
        lines = cache[f]
        try:
            n = int(r["outcome_line"])
        except ValueError:
            bad.append((r["id"], r["file"], r["outcome_line"], "no line number"))
            continue
        if lines is None or not 1 <= n <= len(lines):
            bad.append((r["id"], r["file"], n, "file or line missing"))
            continue
        window = " ".join(lines[max(0, n - 3):n + 2]).lower()
        if not re.search(WORDS[out], window):
            bad.append((r["id"], r["file"], n, f"no word for '{out}' near the line"))

    is_cal = lambda r: "calibration" in r.get("note", "").lower()
    chk = [r for r in rows if r["outcome"] != "unscored"]
    unsc = [r for r in rows if r["outcome"] == "unscored"]
    print(f"ledger: {LEDGER.name}, {len(rows)} rows; {len(chk)} checked against their source lines "
          f"({sum(1 for r in chk if not is_cal(r) and r['outcome'] != 'withdrawn')} scored predictions, "
          f"{sum(1 for r in chk if is_cal(r))} scored calibrations, "
          f"{sum(1 for r in chk if r['outcome'] == 'withdrawn')} withdrawn); {len(unsc)} unscored "
          f"({sum(1 for r in unsc if not is_cal(r))} predictions, {sum(1 for r in unsc if is_cal(r))} calibrations) "
          f"point to their registration line")
    print(f"rows whose source line does not carry the outcome: {len(bad)}")
    for b in bad:
        print("   ", b)

    scored = [r for r in rows if r["outcome"] in ("held", "died", "inconclusive", "not_decided")]
    calib = [r for r in scored if "calibration" in r.get("note", "").lower()]
    preds = [r for r in scored if r not in calib]
    print()
    print("outcomes, all rows:", dict(Counter(r["outcome"] for r in rows)))
    print(f"scored predictions, calibrations left out ({len(calib)} scored calibrations): {len(preds)}")
    c = Counter(r["outcome"] for r in preds)
    print("   ", ", ".join(f"{k} {c[k]}" for k in ("held", "died", "inconclusive", "not_decided")))
    print()
    print("by source (who the prediction came from), scored predictions only:")
    by = defaultdict(Counter)
    for r in preds:
        by[r["source"]][r["outcome"]] += 1
    for s in sorted(by):
        print(f"    {s:10s}", ", ".join(f"{k} {by[s][k]}" for k in ("held", "died", "inconclusive", "not_decided")))
    print()
    print("by where it lives, scored predictions only:")
    bg = defaultdict(Counter)
    for r in preds:
        bg[group(r["file"])][r["outcome"]] += 1
    for g in sorted(bg):
        print(f"    {g:26s}", ", ".join(f"{k} {bg[g][k]}" for k in ("held", "died", "inconclusive", "not_decided")))
    kinds = Counter((r.get("kind") or "unlabelled", r["outcome"]) for r in preds)
    print()
    print("by kind:", ", ".join(f"{k}/{o} {n}" for (k, o), n in sorted(kinds.items())))

    print()
    print("Brayden's rows by tag, all rows (held/died/inconclusive/not_decided/unscored):")
    tags = defaultdict(Counter)
    for r in rows:
        if r["source"] == "author":
            m = re.search(r"\[author: ([^\]]+)\]", r.get("note", ""))
            tags[m.group(1) if m else "untagged"][r["outcome"]] += 1
    for t in sorted(tags):
        c = tags[t]
        print(f"    {t:22s} " + "/".join(str(c[k]) for k in ("held", "died", "inconclusive", "not_decided", "unscored"))
              + f" = {sum(c.values())}")

    ev_file = HERE / "registration_evidence.csv"
    if ev_file.exists():
        ev = {e["id"]: e["registration_evidence"].split(":")[0].strip()
              for e in csv.DictReader(ev_file.open(encoding="utf-8", newline=""))}
        print()
        print("when the registration became public (registration_evidence.csv), scored predictions only:")
        names = {"A": "pushed before the scoring commit", "A2": "committed before it, pushed with it",
                 "C": "committed after the run, sha256 seal matches", "D": "committed after the run, file time only",
                 "E": "entered git with the outcome already written"}
        cls = Counter(ev.get(r["id"], "?") for r in preds)
        out4 = ("held", "died", "inconclusive", "not_decided")
        for k in sorted(cls):
            co = Counter(r["outcome"] for r in preds if ev.get(r["id"], "?") == k)
            print(f"    {k:3s} {cls[k]:4d}  {names.get(k, ''):46s} "
                  + ", ".join(f"{o} {co[o]}" for o in out4))
        print("    Brayden's own predictions by class:", "; ".join(
            f"{k} " + "/".join(str(Counter(r["outcome"] for r in preds if ev.get(r["id"], "?") == k
                                           and "[author: own prediction]" in r.get("note", ""))[o]) for o in out4)
            for k in sorted(cls)), "(held/died/inconclusive/not_decided)")
        print("    by source:", "; ".join(
            f"{src} " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(ev.get(r['id'], '?') for r in preds
                                                                         if r['source'] == src).items()))
            for src in ("author", "ai", "unstated")))


if __name__ == "__main__":
    main()
