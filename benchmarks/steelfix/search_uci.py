"""Step 2 of the steel follow-up (PREREG_2026-12-13_steel_followup.md): the search of the UCI Machine Learning
Repository, metadata only. No data file is fetched.

1. The list of datasets (https://archive.ics.uci.edu/api/datasets/list) and each one's metadata
   (https://archive.ics.uci.edu/api/dataset?id=N): the repository's own fields, which its site filters on.
2. The rule's items that the metadata decides: classification; tabular or multivariate; 20 to 500 features; at most
   200,000 rows (and at least 180, the least that 6 classes of 30 need); not used in this repository before (item 6).
3. For the datasets left: the licence sentence of the dataset page, the variables marked ID or Other and any variable
   whose name suggests groups or time (subject, mouse, record, batch, date, ...), the target's description, the
   feature types and the documentation's summary. Items 2 (classes), 4 (measurements, not pixels or raw signals) and
   the group or time column are then read from these by hand, in CANDIDATES_2026-12-13.md.

One request per second, with a generic client name. Metadata is cached in the scratch folder given by --cache, so a
rerun does not fetch again.

  python -I -B search_uci.py --cache=DIR        (writes search_uci.json and search_uci.log here)
"""
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
CACHE = OPTS["cache"]
API = "https://archive.ics.uci.edu/api"
UA = {"User-Agent": "benchmark-dataset-search/1.0"}
# item 6: tabular data used in this repository before (matched on lower-case names)
USED = ("letter recognition", "pen-based", "statlog (landsat", "image segmentation", "texture", "vowel",
        "optical recognition of handwritten digits", "human activity recognition using smartphones",
        "gas sensor array drift", "steel plates", "tennessee eastman", "indian pines", "salinas", "pavia")
GROUPISH = re.compile(r"subject|participant|person|user|patient|mouse|mice|animal|individual|donor|record|session|"
                      r"batch|run\b|machine|device|unit|plant|site|date|time|year|day|month|week|hour", re.I)


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001  (recorded; retried)
            err = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"{url}: {err}")


def cached(name, url, parse=json.loads):
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        return parse(open(path, encoding="utf-8").read())
    txt = get(url)
    open(path, "w", encoding="utf-8").write(txt)
    time.sleep(1.0)
    return parse(txt)


def licence(html):
    m = re.search(r"licensed under (?:a|the)\s*(.{0,300}?)license", re.sub(r"<[^>]+>", " ", html), re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else None


def main():
    os.makedirs(CACHE, exist_ok=True)
    log = open(os.path.join(HERE, "search_uci.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: search_uci (metadata only)")
    ids = [d["id"] for d in cached("list.json", f"{API}/datasets/list")["data"]]
    say(f"UCI lists {len(ids)} datasets")
    meta, failed = {}, []
    for i in ids:
        try:
            meta[i] = cached(f"meta_{i}.json", f"{API}/dataset?id={i}")["data"]
        except Exception as e:  # noqa: BLE001
            failed.append((i, str(e)[:120]))
    say(f"metadata read for {len(meta)}; failed: {failed}")

    steps, left = [], dict(meta)
    for label, keep in [
        ("classification", lambda m: "Classification" in (m.get("tasks") or [])),
        ("tabular or multivariate", lambda m: bool({"Tabular", "Multivariate"} & set(m.get("characteristics") or []))),
        ("20 to 500 features", lambda m: m.get("num_features") is not None and 20 <= m["num_features"] <= 500),
        ("180 to 200,000 rows", lambda m: m.get("num_instances") is not None and 180 <= m["num_instances"] <= 200000),
        ("not used here before (item 6)", lambda m: not any(u in m["name"].lower() for u in USED)),
    ]:
        left = {i: m for i, m in left.items() if keep(m)}
        steps.append((label, len(left)))
    say("filters, in order (datasets left): " + "; ".join(f"{a}: {b}" for a, b in steps))
    gone = [i for i in meta if i not in left and any(u in meta[i]["name"].lower() for u in USED)
            and steps[3][1] and meta[i].get("num_features") and 20 <= meta[i]["num_features"] <= 500
            and "Classification" in (meta[i].get("tasks") or [])
            and {"Tabular", "Multivariate"} & set(meta[i].get("characteristics") or [])
            and 180 <= (meta[i].get("num_instances") or 0) <= 200000]
    say("removed as used here before: " + "; ".join(f"{i} {meta[i]['name'].strip()}" for i in sorted(gone)))
    nf = sorted(i for i, m in meta.items() if "Classification" in (m.get("tasks") or [])
                and {"Tabular", "Multivariate"} & set(m.get("characteristics") or [])
                and 180 <= (m.get("num_instances") or 0) <= 200000 and not m.get("num_features"))
    say(f"not returned by the feature filter because UCI records no feature count (classification, tabular or "
        f"multivariate, 180 to 200,000 rows): {len(nf)}")
    for k in range(0, len(nf), 4):
        say("  " + "; ".join(f"{i} {meta[i]['name'].strip()}" for i in nf[k:k + 4]))

    out = {}
    for i, m in sorted(left.items()):
        html = cached(f"page_{i}.html", m["repository_url"], parse=lambda t: t)
        var = m.get("variables") or []
        out[i] = dict(
            name=m["name"], url=m["repository_url"], rows=m["num_instances"], features=m["num_features"],
            characteristics=m.get("characteristics"), feature_types=m.get("feature_types"),
            missing=m.get("has_missing_values"), area=m.get("area"), licence=licence(html),
            id_other=[v["name"] for v in var if v.get("role") in ("ID", "Other")],
            groupish=[v["name"] for v in var if GROUPISH.search(str(v.get("name"))) and v.get("role") != "Target"],
            targets=[(v["name"], (v.get("description") or "")[:300]) for v in var if v.get("role") == "Target"],
            n_vars=len(var), summary=((m.get("additional_info") or {}).get("summary") or "")[:1500])
    json.dump(out, open(os.path.join(HERE, "search_uci.json"), "w", encoding="utf-8"), indent=1)
    say(f"\n{len(out)} datasets pass the metadata items; their facts are in search_uci.json:")
    for i, r in out.items():
        say(f"  {i:>4} {r['name'][:60]:60} rows {r['rows']:>7} features {r['features']:>4} "
            f"missing {r['missing']:>3} "
            f"licence {(r['licence'] or 'NONE FOUND')[:45]:45} id/other {r['id_other']} "
            f"group/time-like {r['groupish']}")


if __name__ == "__main__":
    main()
