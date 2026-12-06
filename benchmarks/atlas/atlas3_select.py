"""Choose the third atlas by the rule registered in PREREG_2026-12-05_brightness_ceiling.md, from CELLxGENE metadata only.

Reads the public CELLxGENE Discover curation API listing (dataset metadata: counts, labels, assays, file sizes) from
standard input. Downloads nothing; no expression value is read.

  curl -s https://api.cellxgene.cziscience.com/curation/v1/datasets | python -I atlas3_select.py
                                                                      (writes atlas3_select.log)
The rule (fixed before this script first ran):
  - one organism; disease 'normal' only; suspension type 'cell' only (dissociated cells, as the first two atlases)
  - one assay for every cell: 10x 3' v3; only if no dataset passes everything else, 10x 3' v2
  - at least 10 donors; 20 to 35 cell types ('unknown' not counted); 20,000 to 100,000 cells, all primary data
  - an H5AD file of at most 1.5 GB
  - no tissue label containing 'kidney', 'renal' or 'lung'; not from the collections of the first two atlases
  - ranking: most donors, then most cell types, then fewest cells; the first is chosen

Amendment (5 December, after the rule above selected nothing: 0 of 2,302 datasets; only per-criterion failure counts
were seen, no dataset names). Relax in this order, stopping at the first step where a dataset passes, 10x 3' v3
before 10x 3' v2 within each step; everything else unchanged:
  1. cell types 15 to 35 (the handoff's own floor, ">= 15-type atlas")
  2. and at least 8 donors
  3. and at least 10,000 cells
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
USED = {"9ea768a2-87ab-46b6-a73d-c4e915f25af3": "kidney (Stewart 2019)",          # dataset ids of the first two atlases
        "0fb7916e-7a68-4a4c-a441-3ab3989f29a7": "mouse lung (Tabula Muris Senis)"}
ASSAYS = ("10x 3' v3", "10x 3' v2")
STEPS = [("the registered rule", dict(min_types=20, min_donors=10, min_cells=20000)),
         ("amendment 1: types 15-35", dict(min_types=15, min_donors=10, min_cells=20000)),
         ("amendment 2: and donors >= 8", dict(min_types=15, min_donors=8, min_cells=20000)),
         ("amendment 3: and cells >= 10,000", dict(min_types=15, min_donors=8, min_cells=10000))]


def labels(x, key):
    return [o.get("label", "") if isinstance(o, dict) else str(o) for o in (x.get(key) or [])]


def check(x, assay, used_collections, min_types=20, min_donors=10, min_cells=20000):
    """reasons a dataset fails the rule (empty list = passes)"""
    why = []
    if len(labels(x, "organism")) != 1:
        why.append("organism")
    if set(labels(x, "disease")) != {"normal"}:
        why.append("disease")
    if [str(s) for s in (x.get("suspension_type") or [])] != ["cell"]:
        why.append("suspension")
    if labels(x, "assay") != [assay]:
        why.append("assay")
    if len(x.get("donor_id") or []) < min_donors:
        why.append("donors")
    nt = len([t for t in labels(x, "cell_type") if t.lower() != "unknown"])
    if not min_types <= nt <= 35:
        why.append("types")
    n = x.get("cell_count") or 0
    if not min_cells <= n <= 100000:
        why.append("cells")
    prim = x.get("primary_cell_count")
    if (prim != n) if prim is not None else (x.get("is_primary_data") != [True]):
        why.append("primary")
    h5 = [a for a in (x.get("assets") or []) if a.get("filetype") == "H5AD"]
    if not h5 or not 0 < (h5[0].get("filesize") or 0) <= 1.5e9:
        why.append("file")
    if any(w in t.lower() for t in labels(x, "tissue") for w in ("kidney", "renal", "lung")):
        why.append("tissue")
    if x.get("collection_id") in used_collections:
        why.append("collection")
    return why


def row(x):
    nt = len([t for t in labels(x, "cell_type") if t.lower() != "unknown"])
    return (len(x["donor_id"]), nt, x["cell_count"], x)


def main():
    d = json.load(sys.stdin)
    used_collections = {x.get("collection_id") for x in d if x.get("dataset_id") in USED}
    out = [f"datasets listed: {len(d)}; collections of the first two atlases: {sorted(used_collections)}"]
    chosen = None
    for step, par in STEPS:
        for assay in ASSAYS:
            rows = sorted((row(x) for x in d if not check(x, assay, used_collections, **par)),
                          key=lambda r: (-r[0], -r[1], r[2]))
            out.append(f"\n== {step} | assay {assay}: {len(rows)} datasets pass (ranked: donors, types, fewest cells)")
            for i, (don, nt, n, x) in enumerate(rows[:12]):
                h5 = [a for a in x["assets"] if a.get("filetype") == "H5AD"][0]
                out.append(f"  {i + 1:2d}. {don} donors, {nt} types, {n} cells, {h5['filesize'] / 1e6:.0f} MB | "
                           f"{labels(x, 'organism')[0]} | {', '.join(labels(x, 'tissue'))[:60]} | "
                           f"{(x.get('title') or '')[:70]} | {x.get('dataset_id')}")
            if rows:
                chosen = rows[0][3]
                break
        if chosen is not None:
            break
    if chosen is None:
        out.append("\nNO DATASET PASSES THE RULE OR ITS AMENDMENTS")
    else:
        x = chosen
        h5 = [a for a in x["assets"] if a.get("filetype") == "H5AD"][0]
        out += ["\n== chosen",
                f"  title: {x.get('title')}",
                f"  dataset_id: {x.get('dataset_id')} | dataset_version_id: {x.get('dataset_version_id')}",
                f"  collection: {x.get('collection_id')} | doi: {x.get('collection_doi') or ''}",
                f"  citation: {(x.get('citation') or '')[:300]}",
                f"  organism: {labels(x, 'organism')} | assay: {labels(x, 'assay')} | suspension: {x.get('suspension_type')}",
                f"  cells: {x.get('cell_count')} (primary {x.get('primary_cell_count')}) | donors: {len(x.get('donor_id'))}",
                f"  tissue: {labels(x, 'tissue')}",
                f"  development stage: {sorted(set(labels(x, 'development_stage')))[:12]}",
                f"  sex: {sorted(set(labels(x, 'sex')))} | raw data location: {x.get('raw_data_location')}",
                f"  cell types ({len(labels(x, 'cell_type'))}): {', '.join(sorted(labels(x, 'cell_type')))}",
                f"  h5ad: {h5.get('url')} | {h5.get('filesize', 0) / 1e6:.0f} MB"]
    with open(os.path.join(HERE, "atlas3_select.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
