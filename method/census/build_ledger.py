"""Build predictions_ledger.csv from the chunk files and print the totals.

Usage: python -I -B -X utf8 build_ledger.py CHUNKS_DIR REPO_DIR OUT_CSV CHECK_TXT

Reads the repository files only to check that each outcome_line exists; it runs nothing in the repository.
"""
import csv
import os
import sys
from collections import Counter, defaultdict

FIELDS = ["id", "file", "outcome_line", "registered_date", "round_or_registration",
          "source", "source_evidence", "outcome", "kind", "note"]
OUTCOMES = ["held", "died", "inconclusive", "not_decided", "unscored", "withdrawn"]
SOURCES = ["author", "ai", "unstated"]
KINDS = {"structural", "numeric", ""}
GROUPS = ["seven_levels", "binary_magic", "kernel_ledger/planes", "lab/frontiers",
          "lab/mordell_weil_shapes", "lab other", "THE_LENS"]
THREAD_PREFIXES = ("towers/binary_magic/", "towers/kernel_ledger/", "towers/planes_and_mirrors/",
                   "lab/generation_loop/")
AUTHOR_TAGS = ["[author: own prediction]", "[author: rule made exact]", "[author: sentence made exact]"]


def group_of(path):
    if path.startswith("towers/seven_levels/"):
        return "seven_levels"
    if path.startswith("towers/binary_magic/"):
        return "binary_magic"
    if path.startswith("towers/kernel_ledger/") or path.startswith("towers/planes_and_mirrors/"):
        return "kernel_ledger/planes"
    if path.startswith("lab/frontiers/"):
        return "lab/frontiers"
    if path.startswith("lab/mordell_weil_shapes/"):
        return "lab/mordell_weil_shapes"
    if path.startswith("lab/"):
        return "lab other"
    if path == "THE_LENS.md":
        return "THE_LENS"
    raise ValueError("no group for " + path)


def main():
    chunks_dir, repo_dir, out_csv, check_txt = sys.argv[1:5]
    rows, errors = [], []
    for name in sorted(os.listdir(chunks_dir)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(chunks_dir, name), encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                line = line.rstrip("\r\n")
                if not line.strip():
                    continue
                parts = line.split("\u00a6")
                if len(parts) != 10:
                    errors.append(f"{name}:{n}: {len(parts)} fields")
                    continue
                rows.append(dict(zip(FIELDS, [p.strip() for p in parts]), _chunk=name, _n=n))

    seen = Counter(r["id"] for r in rows)
    for k, v in seen.items():
        if v > 1:
            errors.append(f"duplicate id {k} x{v}")
    file_cache = {}
    check_lines = []
    for r in rows:
        where = f'{r["_chunk"]}:{r["_n"]} {r["id"]}'
        if r["outcome"] not in OUTCOMES:
            errors.append(f'{where}: outcome {r["outcome"]!r}')
        if r["source"] not in SOURCES:
            errors.append(f'{where}: source {r["source"]!r}')
        if r["kind"] not in KINDS:
            errors.append(f'{where}: kind {r["kind"]!r}')
        if r["source"] in ("author", "ai") and not r["source_evidence"]:
            errors.append(f'{where}: {r["source"]} without evidence')
        if len(r["source_evidence"].split()) > 20:
            errors.append(f'{where}: evidence over 20 words ({len(r["source_evidence"].split())})')
        if r["source"] == "author" and not any(t in r["note"] for t in AUTHOR_TAGS):
            errors.append(f'{where}: author row without a tag')
        try:
            ln = int(r["outcome_line"])
        except ValueError:
            errors.append(f'{where}: outcome_line {r["outcome_line"]!r}')
            continue
        path = os.path.join(repo_dir, r["file"])
        if path not in file_cache:
            if not os.path.isfile(path):
                errors.append(f'{where}: missing file {r["file"]}')
                file_cache[path] = None
            else:
                with open(path, encoding="utf-8") as fh:
                    file_cache[path] = fh.read().split("\n")
        text = file_cache[path]
        if text is None:
            continue
        if not 1 <= ln <= len(text):
            errors.append(f'{where}: line {ln} outside 1..{len(text)}')
            continue
        group_of(r["file"])
        check_lines.append(f'{r["id"]}\t{r["outcome"]}\t{r["file"]}:{ln}\t{text[ln - 1].strip()[:170]}')

    if errors:
        print("ERRORS:")
        for e in errors:
            print("  " + e)
        sys.exit(1)

    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL, lineterminator="\r\n")
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([r[f] for f in FIELDS])
    with open(check_txt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(check_lines) + "\n")

    # Round trip: the CSV must parse back to the same rows.
    with open(out_csv, encoding="utf-8", newline="") as fh:
        back = list(csv.reader(fh))
    assert back[0] == FIELDS and len(back) == len(rows) + 1
    assert all(back[i + 1] == [rows[i][f] for f in FIELDS] for i in range(len(rows)))

    def table(title, key_fn, subset=None):
        sub = rows if subset is None else subset
        counts = defaultdict(Counter)
        for r in sub:
            counts[key_fn(r)][r["outcome"]] += 1
        print(f"\n{title}")
        print("  " + "group".ljust(26) + "".join(o[:11].rjust(13) for o in OUTCOMES) + "total".rjust(8))
        keys = [k for k in (SOURCES + GROUPS) if k in counts] + sorted(k for k in counts if k not in SOURCES + GROUPS)
        tot = Counter()
        for k in keys:
            c = counts[k]
            tot.update(c)
            print("  " + str(k).ljust(26) + "".join(str(c[o]).rjust(13) for o in OUTCOMES)
                  + str(sum(c.values())).rjust(8))
        print("  " + "ALL".ljust(26) + "".join(str(tot[o]).rjust(13) for o in OUTCOMES)
              + str(sum(tot.values())).rjust(8))

    is_cal = lambda r: "calibration" in r["note"]
    print(f"rows: {len(rows)}")
    oc = Counter(r["outcome"] for r in rows)
    print("by outcome: " + ", ".join(f"{o} {oc[o]}" for o in OUTCOMES))
    table("source x outcome (all rows)", lambda r: r["source"])
    table("file group x outcome (all rows)", lambda r: group_of(r["file"]))
    real = [r for r in rows if not is_cal(r)]
    cal = [r for r in rows if is_cal(r)]
    print(f"\ncalibration rows: {len(cal)}; non-calibration rows: {len(real)}")
    table("source x outcome (non-calibration rows)", lambda r: r["source"], real)
    table("calibration rows by outcome", lambda r: "calibration", cal)
    table("file group x outcome (non-calibration rows)", lambda r: group_of(r["file"]), real)
    for t in AUTHOR_TAGS:
        sub = [r for r in rows if t in r["note"]]
        table(f"author tag {t}", lambda r: r["source"], sub)
    thread = [r for r in rows if r["file"].startswith(THREAD_PREFIXES) and r["source"] == "unstated"]
    table("unstated rows in thread files (binary_magic, kernel_ledger, planes, generation_loop)",
          lambda r: group_of(r["file"]) if not r["file"].startswith("lab/generation_loop/") else "generation_loop",
          thread)
    thread_real = [r for r in thread if not is_cal(r)]
    print(f"  of which non-calibration: {len(thread_real)}")
    rival = [r for r in rows if "rival (unattributed)" in r["note"]]
    table("rival (unattributed) rows", lambda r: r["source"], rival)
    mixed = [r for r in rows if "mixed origin" in r["note"]]
    print("\nmixed-origin rows: " + ", ".join(r["id"] + "=" + r["source"] for r in mixed))
    partly = [r for r in rows if "partly" in r["note"].lower() and r["outcome"] == "died"]
    print("died rows whose note says partly held/partly: " + ", ".join(r["id"] for r in partly))
    kinds = Counter(r["kind"] or "(blank)" for r in rows)
    print("kind: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    dated = sum(1 for r in rows if r["registered_date"])
    print(f"rows with a registered_date: {dated}")


if __name__ == "__main__":
    main()
