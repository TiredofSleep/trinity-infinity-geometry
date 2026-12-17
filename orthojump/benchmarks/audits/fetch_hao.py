"""Fetch the antibody (ADT) counts and cell metadata of Hao et al. 2021 (Cell 184:3573; GEO GSE164378, 3' CITE-seq of
PBMCs, 228 antibodies, 8 donors) for the protein audit of the HIPC tubes (queue item 17). The author said yes to these
four files on 11 December 2026; nothing else is fetched (no RNA).

  1. download each file into a new, empty folder ~/orthojump_data/protein/hao2021_download/ and check its size against
     GEO's listing (GEO publishes no checksums; the SHA-256 of what arrived is recorded);
  2. convert once (no code in the files runs; they are text): cells x antibodies counts for the cells in the metadata,
     with donor, time point and the three label levels, to ~/orthojump_data/protein/hao2021_adt.npz
     (+ hao2021_contents.json describing what was found).

  python -I fetch_hao.py
"""
import gzip
import hashlib
import json
import os
import sys
import urllib.request

import numpy as np

ROOT = os.path.join(os.path.expanduser("~"), "orthojump_data", "protein")
DL_DIR = os.path.join(ROOT, "hao2021_download")
OUT = os.path.join(ROOT, "hao2021_adt.npz")
GEO = "https://ftp.ncbi.nlm.nih.gov/geo"
FILES = {   # name: (url, size in bytes from GEO's listing, 11 December 2026)
    "GSM5008738_ADT_3P-matrix.mtx.gz": (f"{GEO}/samples/GSM5008nnn/GSM5008738/suppl/GSM5008738_ADT_3P-matrix.mtx.gz",
                                        104745344),
    "GSM5008738_ADT_3P-barcodes.tsv.gz": (f"{GEO}/samples/GSM5008nnn/GSM5008738/suppl/GSM5008738_ADT_3P-barcodes.tsv.gz",
                                          683095),
    "GSM5008738_ADT_3P-features.tsv.gz": (f"{GEO}/samples/GSM5008nnn/GSM5008738/suppl/GSM5008738_ADT_3P-features.tsv.gz",
                                          1373),
    "GSE164378_sc.meta.data_3P.csv.gz": (f"{GEO}/series/GSE164nnn/GSE164378/suppl/GSE164378_sc.meta.data_3P.csv.gz",
                                         3119866),
}


def download():
    os.makedirs(DL_DIR, exist_ok=True)
    have = {f for f in os.listdir(DL_DIR)}
    assert have <= set(FILES), f"{DL_DIR} holds unexpected files {sorted(have - set(FILES))}; look before downloading"
    for name, (url, size) in FILES.items():
        path = os.path.join(DL_DIR, name)
        if os.path.exists(path) and os.path.getsize(path) == size:
            continue
        tmp = path + ".part"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        os.replace(tmp, path)


def check():
    out = {}
    for name, (url, size) in FILES.items():
        path = os.path.join(DL_DIR, name)
        got = os.path.getsize(path)
        assert got == size, f"{name}: {got} bytes, expected {size}"
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        out[name] = dict(bytes=got, sha256=h.hexdigest())
        print(f"{name}: {got} bytes as listed; sha256 {h.hexdigest()}")
    return out


EXPECT = dict(cells=161764, antibodies=228, nonzeros=33599680, donors=("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"))


def convert(files):
    import pandas as pd
    import scipy.io
    f = {k: os.path.join(DL_DIR, k) for k in FILES}
    feat = [l.rstrip("\n").split("\t") for l in gzip.open(f["GSM5008738_ADT_3P-features.tsv.gz"], "rt", encoding="utf-8")]
    names = [x[1] for x in feat]
    bc = [l.strip() for l in gzip.open(f["GSM5008738_ADT_3P-barcodes.tsv.gz"], "rt", encoding="utf-8")]
    M = scipy.io.mmread(f["GSM5008738_ADT_3P-matrix.mtx.gz"]).tocsr()       # antibodies x cells, integer counts
    meta = pd.read_csv(f["GSE164378_sc.meta.data_3P.csv.gz"], index_col=0)
    e = EXPECT
    assert M.shape == (len(names), len(bc)) == (e["antibodies"], e["cells"]) and M.nnz == e["nonzeros"], (M.shape, M.nnz)
    assert len(meta) == e["cells"] and len(set(names)) == len(names), (len(meta), len(set(names)))
    pos = {b: i for i, b in enumerate(bc)}
    idx = np.array([pos[b] for b in meta.index])                           # every metadata cell has counts
    X = M[:, idx].T.toarray()
    assert X.min() >= 0 and X.max() < 2 ** 31
    col = {c: np.asarray(meta[c].astype(str).tolist(), dtype=str)          # plain strings: loads without pickle
           for c in ("donor", "time", "celltype.l1", "celltype.l2", "celltype.l3", "Batch", "lane")}
    assert tuple(sorted(set(col["donor"]))) == e["donors"], sorted(set(col["donor"]))
    np.savez_compressed(OUT, X=X.astype(np.int32), antibodies=np.array(names), barcodes=np.asarray(meta.index.astype(str).tolist(), dtype=str),
                        donor=col["donor"], time=col["time"], l1=col["celltype.l1"], l2=col["celltype.l2"],
                        l3=col["celltype.l3"], batch=col["Batch"], lane=col["lane"])
    contents = dict(files=files, cells=int(X.shape[0]), antibodies=names, nonzeros=int(M.nnz),
                    donors={d: int((col["donor"] == d).sum()) for d in e["donors"]},
                    time={t: int((col["time"] == t).sum()) for t in sorted(set(col["time"]))},
                    l2={k: int(v) for k, v in pd.Series(col["celltype.l2"]).value_counts().items()},
                    l3={k: int(v) for k, v in pd.Series(col["celltype.l3"]).value_counts().items()})
    json.dump(contents, open(os.path.join(ROOT, "hao2021_contents.json"), "w"), indent=1)
    print(f"wrote {OUT}: {X.shape[0]} cells x {X.shape[1]} antibodies; donors {contents['donors']}")


def main():
    download()
    files = check()
    if "--convert" in sys.argv:
        convert(files)


if __name__ == "__main__":
    main()
