"""Fetch Samusik_all (HDCytoData's SummarizedExperiment, Bioconductor ExperimentHub EH2246) and convert it once to
samusik_all.npz for c2_lib.load. The author approved this download on 12 December 2026 (A1 of
PREREG_2026-12-12_cytometry_second.md).

  1. download https://experimenthub.bioconductor.org/fetch/2246 (it redirects to Bioconductor's storage) into a new,
     empty folder ~/orthojump_data/cytometry/samusik_all_download/;
  2. check its size (192,164,364 bytes) and MD5 (6403bd4b17cfcfd4bb49d0f8376592d6, the storage's ETag);
  3. read R's serialization with the rdata package's parser (no R code runs; the file is data), walking it with the
     Levine test's reader (../cytometry/fetch_levine.py: walk, unchanged), and pull out by shape and content: the
     cells x channels matrix, the channel and marker names, the marker classes, the population and sample vectors;
  4. check the shape fixed at the pick: 514,386 labelled cells in 24 populations, 39 type markers, 10 samples, each
     sample id carrying a distinct mouse number; stop on any difference;
  5. write ~/orthojump_data/cytometry/samusik_all.npz (+ samusik_all_contents.json describing what was found; the 39
     type marker names are listed there for the antibody check recorded at the pick).

  python -I fetch_samusik.py            (download if absent, then convert)
"""
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import c2_lib as K  # noqa: E402

import fetch_levine as FL  # noqa: E402  (the Levine reader, unchanged; importing it runs nothing)
import numpy as np  # noqa: E402

URL = "https://experimenthub.bioconductor.org/fetch/2246"
SIZE, MD5 = 192164364, "6403bd4b17cfcfd4bb49d0f8376592d6"
DL_DIR = os.path.join(K.DATA_DIR, "samusik_all_download")
RDA = os.path.join(DL_DIR, "Samusik_all_SE.rda")
OUT = os.path.join(K.DATA_DIR, K.FILE)
CONTENTS = os.path.join(K.DATA_DIR, "samusik_all_contents.json")


def download():
    os.makedirs(DL_DIR, exist_ok=True)
    if os.path.exists(RDA) and os.path.getsize(RDA) == SIZE:
        return
    assert not os.listdir(DL_DIR), f"{DL_DIR} is not empty; look before downloading again"
    tmp = RDA + ".part"
    with urllib.request.urlopen(URL, timeout=60) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(tmp, RDA)


def check_file():
    size = os.path.getsize(RDA)
    h = hashlib.md5()
    with open(RDA, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    assert size == SIZE and h.hexdigest() == MD5, f"size {size}, md5 {h.hexdigest()}: not the expected file"
    return size, h.hexdigest()


def _unique(vectors):
    """drop vectors equal to one already kept (the same data reached twice)."""
    out = []
    for v in vectors:
        if not any(len(v) == len(u) and all(a == b for a, b in zip(v, u)) for u in out):
            out.append(v)
    return out


def convert():
    import rdata
    parsed = rdata.parser.parse_file(RDA)
    mats, factors, strs = FL.walk(parsed.object)
    X, dimnames = max(mats, key=lambda t: t[0].size)              # the expression matrix: by far the largest
    if X.shape[0] < X.shape[1]:
        X, dimnames = X.T, (dimnames[::-1] if dimnames else None)
    n, k = X.shape
    cell_vecs = _unique([f for f in factors + strs if len(f) == n])
    pop = [f for f in cell_vecs if len({x for x in f if x is not None} - {K.UNASSIGNED}) == K.EXPECT["populations"]
           and (K.UNASSIGNED in set(f) or None in set(f))]
    samp = [f for f in cell_vecs if len({x for x in f if x is not None}) == K.EXPECT["samples"]]
    assert len(pop) == 1 and len(samp) == 1, f"population vectors {len(pop)}, sample vectors {len(samp)}"
    chan_vecs = _unique([f for f in factors + strs if len(f) == k])
    cls = [f for f in chan_vecs if set(f) <= {"type", "state", "none"} and "type" in set(f)]
    assert len(cls) == 1, f"{len(cls)} marker-class vectors"
    names = [f for f in chan_vecs if f is not cls[0] and None not in set(f) and len(set(f)) == k]
    channels = dimnames[1] if dimnames and dimnames[1] else [str(x) for x in names[0]]
    markers = next(([str(x) for x in v] for v in names if [str(x) for x in v] != list(channels)), list(channels))
    population = np.array([K.UNASSIGNED if x is None else str(x) for x in pop[0]])
    sample = np.array([str(x) for x in samp[0]])
    mice = sorted(set(sample), key=K.mouse_number)
    assert len({K.mouse_number(m) for m in mice}) == len(mice), f"mouse numbers not distinct: {mice}"
    marker_class = [str(x) for x in cls[0]]
    type_names = [mk for mk, c in zip(markers, marker_class) if c == "type"]
    lab = int((population != K.UNASSIGNED).sum())
    contents = dict(file=os.path.basename(RDA), matrix=[int(n), int(k)], channels=list(channels), markers=markers,
                    marker_class=marker_class, type_markers=type_names,
                    name_vectors=[[str(x) for x in v] for v in names],
                    populations={p: int((population == p).sum()) for p in sorted(set(population))},
                    mice={m: int((sample == m).sum()) for m in mice},
                    labelled_per_mouse={m: int(((sample == m) & (population != K.UNASSIGNED)).sum()) for m in mice})
    e = K.EXPECT
    n_type = len(type_names)
    n_pop = len(set(population) - {K.UNASSIGNED})
    assert lab == e["labelled"] and n_pop == e["populations"] and n_type == e["type_markers"] \
        and len(mice) == e["samples"], (lab, n_pop, n_type, len(mice))
    np.savez_compressed(OUT, X=X.astype(np.float32), channels=np.array(channels), markers=np.array(markers),
                        marker_class=np.array(marker_class), population=population, donor=sample)
    json.dump(contents, open(CONTENTS, "w"), indent=1)
    return contents


def main():
    download()
    size, md5 = check_file()
    print(f"Samusik_all_SE.rda: {size} bytes, md5 {md5} as expected")
    c = convert()
    print(f"wrote {os.path.basename(OUT)}: matrix {c['matrix']}, "
          f"{sum(v for p, v in c['populations'].items() if p != K.UNASSIGNED)} gated cells in "
          f"{len(c['populations']) - 1} populations, {len(c['mice'])} mice, {len(c['type_markers'])} type markers")
    print("type markers: " + ", ".join(c["type_markers"]))


if __name__ == "__main__":
    main()
