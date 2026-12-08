"""Download the 9 Zhuang files of PREREG_2026-12-08_spatial_heldout.md from the public Allen bucket (CC BY 4.0), then
check every size to the byte (the sizes in CANDIDATES_2026-12-08.md).

Refuses while the preregistration is still a draft: the author's yes to the download is written there first.
Resumable: a finished file of the right size is skipped, and a partial one continues where it stopped.

  python -I fetch_zhuang.py                 (into ~/orthojump_data/spatial/zhuang)
"""
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/"
DEST = os.path.join(os.path.expanduser("~"), "orthojump_data", "spatial", "zhuang")
FILES = [  # (bucket key, local name, bytes)
    ("expression_matrices/Zhuang-ABCA-1/20230830/Zhuang-ABCA-1-raw.h5ad", "Zhuang-ABCA-1-raw.h5ad", 1193452436),
    ("expression_matrices/Zhuang-ABCA-2/20230830/Zhuang-ABCA-2-raw.h5ad", "Zhuang-ABCA-2-raw.h5ad", 520384543),
    ("expression_matrices/Zhuang-ABCA-3/20230830/Zhuang-ABCA-3-raw.h5ad", "Zhuang-ABCA-3-raw.h5ad", 658305677),
    ("expression_matrices/Zhuang-ABCA-4/20230830/Zhuang-ABCA-4-raw.h5ad", "Zhuang-ABCA-4-raw.h5ad", 64247492),
    *[(f"metadata/Zhuang-ABCA-{k}/20241115/views/cell_metadata_with_cluster_annotation.csv",
       f"Zhuang-ABCA-{k}_cell_metadata_with_cluster_annotation.csv", b)
      for k, b in ((1, 871047338), (2, 376180083), (3, 489287971), (4, 50545200))],
    ("metadata/Zhuang-ABCA-1/20241115/gene.csv", "gene.csv", 84677),
]
assert sum(f[2] for f in FILES) == 4223535417


def fetch(key, path, size):
    part = path + ".part"
    have = os.path.getsize(part) if os.path.exists(part) else 0
    if have > size:                                      # not this file: start again
        os.remove(part)
        have = 0
    if have == size:                                     # finished before a stop, not yet renamed
        os.replace(part, path)
        return
    req = urllib.request.Request(BASE + key, headers={"User-Agent": "orthojump-benchmark"})
    if have:
        req.add_header("Range", f"bytes={have}-")
    with urllib.request.urlopen(req, timeout=120) as r, open(part, "ab" if have else "wb") as fh:
        if have and r.status != 206:                     # the server ignored the range: start again
            fh.seek(0)
            fh.truncate()
        while True:
            chunk = r.read(8 << 20)
            if not chunk:
                break
            fh.write(chunk)
    got = os.path.getsize(part)
    assert got == size, f"{key}: {got} bytes, expected {size}"
    os.replace(part, path)


def main():
    prereg = open(os.path.join(HERE, "PREREG_2026-12-08_spatial_heldout.md"), encoding="utf-8").read()
    if "**Status: DRAFT" in prereg:
        sys.exit("The preregistration is still a draft: record the author's yes there before downloading.")
    os.makedirs(DEST, exist_ok=True)
    for key, name, size in FILES:
        path = os.path.join(DEST, name)
        if os.path.exists(path) and os.path.getsize(path) == size:
            print(f"have {name} ({size:,} bytes)", flush=True)
            continue
        t0 = time.time()
        for attempt in range(1, 6):
            try:
                fetch(key, path, size)
                break
            except Exception as e:                       # network hiccup: resume from the partial file
                print(f"  {name}: attempt {attempt} stopped ({type(e).__name__}: {e}); resuming", flush=True)
                time.sleep(10 * attempt)
        else:
            sys.exit(f"{name}: not downloaded after 5 attempts")
        print(f"got {name} ({size:,} bytes, {time.time() - t0:.0f} s)", flush=True)
    sizes = {name: os.path.getsize(os.path.join(DEST, name)) for _, name, _ in FILES}
    assert all(sizes[name] == size for _, name, size in FILES)
    print(f"all 9 files present, {sum(sizes.values()):,} bytes, every size as listed")


if __name__ == "__main__":
    main()
