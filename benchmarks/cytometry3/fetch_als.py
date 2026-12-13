"""Download the 24 FCS files of experiments 3-5 of the ALS spectral flow set (Zenodo 16749283, CC BY 4.0), approved by
the author on 13 December 2026 (A1). The file list comes from the experiments' workspaces (sample names); each file is
checked against the record's size and MD5 (als_zenodo_files.json, saved before the download) and kept only if both
match. The target folder must be new or empty (downloaded files are untrusted data and live apart from code).

  python -I -B fetch_als.py <workspace dir> <target dir>     (writes fetch_als.log here)
"""
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import workspaces as W  # noqa: E402

RECORD = 16749283
EXPERIMENTS = (3, 4, 5)


def main():
    wdir, target = (os.path.abspath(a) for a in sys.argv[1:3])
    z = {f["key"]: f for f in json.load(open(os.path.join(HERE, "als_zenodo_files.json"), encoding="utf-8"))["files"]}
    names = [name for e in EXPERIMENTS for name, _, _ in W.samples(os.path.join(wdir, f"n{e}_Spectral.wsp"))]
    assert len(names) == len(set(names)) == 24 and all(n in z for n in names), names
    os.makedirs(target, exist_ok=True)
    assert not os.listdir(target), "the target folder must be empty"
    log = open(os.path.join(HERE, "fetch_als.log"), "w", encoding="utf-8")

    def say(s):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    total = sum(z[n]["size"] for n in names)
    say(f"{time.strftime('%Y-%m-%d %H:%M')}: fetch_als: {len(names)} files, {total / 1e6:.1f} MB, record {RECORD}")
    bad = 0
    for name in names:
        t0 = time.time()
        url = f"https://zenodo.org/api/records/{RECORD}/files/{urllib.parse.quote(name)}/content"
        part = os.path.join(target, name + ".part")
        h, n = hashlib.md5(), 0
        with urllib.request.urlopen(url, timeout=300) as r, open(part, "wb") as g:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                h.update(b)
                n += len(b)
                g.write(b)
        ok = n == z[name]["size"] and "md5:" + h.hexdigest() == z[name]["checksum"]
        if ok:
            os.replace(part, os.path.join(target, name))
        else:
            bad += 1
        say(f"  {name}: {n} bytes, md5 {h.hexdigest()} {'OK' if ok else 'MISMATCH (kept as .part)'}; "
            f"{time.time() - t0:.0f} s")
    say(f"done: {len(names) - bad} of {len(names)} files verified")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
