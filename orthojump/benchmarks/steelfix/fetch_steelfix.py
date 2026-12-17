"""Download the steel follow-up's data (PREREG_2026-12-13_steel_followup.md; pick b02c74c), approved by the author on
14 December 2026 ("yes, download all four"):

  mice/     Mice Protein Expression, UCI's CSV copy (dataset 342), CC BY 4.0
  rtiot/    RT-IoT2022, UCI's zip (dataset 942), CC BY 4.0, unpacked from rtiot_zip/
  steel/    Steel Plates Faults, UCI's zip (dataset 198), CC BY 4.0, unpacked from steel_zip/
  tep/      Tennessee Eastman, the 44 run files of the GitHub copy H51 used (RamanHacks/Fault-Diagnosis, no licence
            stated; used for the non-regression rerun only)

Each source goes to its own new, empty folder under the target folder, and each zip is unpacked into another new
folder after its member names are checked. UCI publishes no checksums, so sizes and SHA-256 are recorded. Each TEP
file is checked against the git blob hash and size in GitHub's own file listing, and kept only if both match. Nothing
here reads the data's content.

  python -I -B fetch_steelfix.py <target folder>        (writes fetch_steelfix.log and fetch_steelfix.json here)
"""
import hashlib
import json
import os
import sys
import time
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "benchmark-data-fetch/1.0"}
UCI = "https://archive.ics.uci.edu/static/public"
GH_LIST = "https://api.github.com/repos/RamanHacks/Fault-Diagnosis/contents/data"
GH_RAW = "https://raw.githubusercontent.com/RamanHacks/Fault-Diagnosis/master/data/"
TEP = [f"d{c:02d}{s}.dat" for c in range(22) for s in ("", "_te")]


def get(url, path):
    sha, n = hashlib.sha256(), 0
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, \
            open(path + ".part", "wb") as g:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            sha.update(b)
            n += len(b)
            g.write(b)
    os.replace(path + ".part", path)
    return n, sha.hexdigest()


def git_blob(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def unpack(zpath, dest, say, limit=500e6):
    with zipfile.ZipFile(zpath) as z:
        infos = [i for i in z.infolist() if not i.is_dir()]
        for i in infos:
            parts = i.filename.replace("\\", "/").split("/")
            assert not i.filename.startswith(("/", "\\")) and ".." not in parts and ":" not in i.filename, i.filename
        assert sum(i.file_size for i in infos) < limit, "unpacked size over the limit"
        os.makedirs(dest)
        for i in infos:
            z.extract(i, dest)
            say(f"    unpacked {i.filename}: {i.file_size} bytes")


def main():
    root = os.path.abspath(sys.argv[1])
    os.makedirs(root, exist_ok=True)
    assert not os.listdir(root), "the target folder must be empty"
    log = open(os.path.join(HERE, "fetch_steelfix.log"), "w", encoding="utf-8")
    rec = {}

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: fetch_steelfix (approved 14 December 2026)")
    for key, url, name, unpack_to in [
        ("mice", f"{UCI}/342/data.csv", "data.csv", None),
        ("rtiot_zip", f"{UCI}/942/rt-iot2022.zip", "rt-iot2022.zip", "rtiot"),
        ("steel_zip", f"{UCI}/198/steel+plates+faults.zip", "steel+plates+faults.zip", "steel"),
    ]:
        d = os.path.join(root, key)
        os.makedirs(d)
        t0 = time.time()
        n, h = get(url, os.path.join(d, name))
        rec[f"{key}/{name}"] = dict(url=url, bytes=n, sha256=h)
        say(f"  {key}/{name}: {n} bytes, sha256 {h}; {time.time() - t0:.0f} s")
        if unpack_to:
            unpack(os.path.join(d, name), os.path.join(root, unpack_to), say)
        time.sleep(1)

    with urllib.request.urlopen(urllib.request.Request(GH_LIST, headers=UA), timeout=60) as r:
        listing = {f["name"]: f for f in json.load(r) if f["type"] == "file"}
    assert all(t in listing for t in TEP), [t for t in TEP if t not in listing]
    d = os.path.join(root, "tep")
    os.makedirs(d)
    bad = 0
    for t in TEP:
        n, h = get(GH_RAW + t, os.path.join(d, t))
        ok = n == listing[t]["size"] and git_blob(os.path.join(d, t)) == listing[t]["sha"]
        bad += not ok
        rec[f"tep/{t}"] = dict(url=GH_RAW + t, bytes=n, sha256=h, git_blob=listing[t]["sha"], verified=ok)
        say(f"  tep/{t}: {n} bytes, git blob {'matches' if ok else 'MISMATCH'}, sha256 {h}")
        time.sleep(0.5)
    tot = sum(r["bytes"] for k, r in rec.items() if k.startswith("tep/"))
    say(f"done: TEP {len(TEP) - bad} of {len(TEP)} files verified ({tot / 1e6:.1f} MB)")
    json.dump(rec, open(os.path.join(HERE, "fetch_steelfix.json"), "w", encoding="utf-8"), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
