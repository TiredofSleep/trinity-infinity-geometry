"""Fetch the two human spatial datasets of the human spatial test (the author said yes on 11 December 2026).

  P  carotid plaque Xenium (Pauli et al. 2025, Nat Commun; Zenodo record 17526248, CC BY 4.0):
     xenium_final_dataset.zip, 265,514,304 bytes, md5 8afac8321a36bdc2e22d9715a8ec8c02 (Zenodo's own checksum).
  C  SEA-AD caudate nucleus Xenium (Allen Institute; ABC atlas release 20261201, CC BY-NC 4.0, noncommercial):
     CaH-Xenium-raw.h5ad, cell_metadata.csv, mmc_results.csv and gene.csv, 805,424,956 bytes in all; each checked
     against its S3 size and ETag (multipart ETags: MD5 of the 8 MiB parts' MD5s).

Every file goes to its own new folder and is checked before it is kept (a failed check deletes the partial file).
--extract lists the zip, refuses any absolute or parent path, and extracts only .h5ad and .md members into a new folder.

  python -I fetch_human.py              (download both; DATA_DIR = ~/orthojump_data/spatial_human)
  python -I fetch_human.py --extract    (unpack the plaque zip)
"""
import hashlib
import json
import os
import sys
import time
import urllib.request
import zipfile

DATA_DIR = os.path.join(os.path.expanduser("~"), "orthojump_data", "spatial_human")
ZENODO = "https://zenodo.org/api/records/17526248/files/xenium_final_dataset.zip/content"
ABC = "https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/"
PART = 8 * 1024 * 1024
FILES = {
    "plaque_download": [(ZENODO, "xenium_final_dataset.zip", 265_514_304, "md5", "8afac8321a36bdc2e22d9715a8ec8c02")],
    "cah": [
        (ABC + "expression_matrices/SEA-AD-CaH-Xenium/20261201/CaH-Xenium-raw.h5ad", "CaH-Xenium-raw.h5ad",
         342_348_954, "etag", "115aaebe37a158483b3b78c644b2a9ad-41"),
        (ABC + "metadata/SEA-AD-CaH-Xenium/20261201/cell_metadata.csv", "cell_metadata.csv",
         354_798_594, "etag", "54b2132038e8335c5c36f9c0e41bf499-43"),
        (ABC + "metadata/SEA-AD-CaH-Xenium/20261201/mmc_results.csv", "mmc_results.csv",
         108_255_919, "etag", "29718254d62f4e4b394b9e91eeb557bf-13"),
        (ABC + "metadata/SEA-AD-CaH-Xenium/20261201/gene.csv", "gene.csv", 21_489, "etag",
         "35b4b368f2830884fa2de28255c77e33"),
    ],
}


def fetch(url, path, size, kind, want):
    """stream url to path, computing md5, the multipart ETag and sha256 on the way; keep the file only if all agree"""
    md5, sha, parts, part, n = hashlib.md5(), hashlib.sha256(), [], hashlib.md5(), 0
    in_part = 0
    req = urllib.request.Request(url, headers={"User-Agent": "python-urllib (research benchmark)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
            md5.update(b)
            sha.update(b)
            n += len(b)
            while b:                                   # split the stream at 8 MiB boundaries for the ETag
                take = min(len(b), PART - in_part)
                part.update(b[:take])
                in_part += take
                b = b[take:]
                if in_part == PART:
                    parts.append(part.digest())
                    part, in_part = hashlib.md5(), 0
    if in_part:
        parts.append(part.digest())
    etag = (hashlib.md5(b"".join(parts)).hexdigest() + f"-{len(parts)}") if len(parts) > 1 else md5.hexdigest()
    got = md5.hexdigest() if kind == "md5" else etag
    ok = n == size and got == want
    if not ok:
        os.remove(path + ".part")
        raise SystemExit(f"{os.path.basename(path)}: size {n:,} (want {size:,}), {kind} {got} (want {want}); deleted")
    os.replace(path + ".part", path)
    return dict(file=os.path.basename(path), bytes=n, md5=md5.hexdigest(), s3_etag=etag, sha256=sha.hexdigest())


def download():
    record = {}
    for folder, items in FILES.items():
        d = os.path.join(DATA_DIR, folder)
        if not os.path.isdir(d):
            os.makedirs(d)
        for url, name, size, kind, want in items:
            path = os.path.join(d, name)
            if os.path.exists(path) and os.path.getsize(path) == size:
                print(f"{name}: present ({size:,} bytes), not fetched again")
                continue
            t = time.time()
            record[name] = fetch(url, path, size, kind, want)
            print(f"{name}: {size:,} bytes, {kind} matches, {time.time() - t:.0f} s; sha256 {record[name]['sha256']}")
    if record:
        p = os.path.join(DATA_DIR, "downloads.json")
        old = json.load(open(p)) if os.path.exists(p) else {}
        old.update(record)
        json.dump(old, open(p, "w"), indent=1)


def extract():
    z = zipfile.ZipFile(os.path.join(DATA_DIR, "plaque_download", "xenium_final_dataset.zip"))
    out = os.path.join(DATA_DIR, "plaque")
    if not os.path.isdir(out):
        os.makedirs(out)
    for m in z.infolist():
        name = m.filename.replace("\\", "/")
        bad = name.startswith("/") or ":" in name or ".." in name.split("/")
        keep = not bad and not m.is_dir() and name.lower().endswith((".h5ad", ".md"))
        print(f"  {'EXTRACT' if keep else ('REFUSED' if bad else 'skip   ')} {m.file_size:>12,}  {name}")
        if keep:
            target = os.path.join(out, os.path.basename(name))
            assert not os.path.exists(target), f"{target} exists"
            with z.open(m) as src, open(target, "wb") as dst:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    dst.write(b)


if __name__ == "__main__":
    extract() if "--extract" in sys.argv[1:] else download()
