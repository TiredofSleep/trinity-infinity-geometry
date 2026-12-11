"""Fetch Levine_32dim (HDCytoData's SummarizedExperiment, Bioconductor ExperimentHub EH2240) and convert it once to
levine32.npz for cyto_lib.load. Run only after the author has said yes to this download.

  1. download https://experimenthub.bioconductor.org/fetch/2240 (it redirects to Bioconductor's storage) into a new,
     empty folder ~/orthojump_data/cytometry/levine32_download/;
  2. check its size (44,173,817 bytes) and MD5 (5ca702a1ea5097786bbcd3a12db9e3fa, the storage's ETag);
  3. read R's serialization with the rdata package's parser (no R code runs; the file is data) and pull out, by shape
     and content rather than by slot names: the cells x channels matrix, its channel names, the marker names and
     classes, the population and donor factors;
  4. check the published shape: 265,627 cells, 104,184 gated in 14 populations, 32 type markers, donors H1 and H2;
     stop on any difference;
  5. write ~/orthojump_data/cytometry/levine32.npz (+ levine32_contents.json describing what was found).

  python -I fetch_levine.py            (download if absent, then convert)
"""
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import cyto_lib as C  # noqa: E402

import numpy as np  # noqa: E402

URL = "https://experimenthub.bioconductor.org/fetch/2240"
SIZE, MD5 = 44173817, "5ca702a1ea5097786bbcd3a12db9e3fa"
DL_DIR = os.path.join(C.DATA_DIR, "levine32_download")
RDA = os.path.join(DL_DIR, "Levine_32dim_SE.rda")
OUT = os.path.join(C.DATA_DIR, "levine32.npz")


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


# ---------------------------------------------------------------- reading R's serialization through rdata's parser

def _tname(o):
    return getattr(getattr(getattr(o, "info", None), "type", None), "name", "")


def _attrs(o):
    """an RObject's attributes as {name: RObject} (attributes are a pairlist: tag = name, value = (car, cdr))."""
    out, node = {}, getattr(o, "attributes", None)
    while node is not None and _tname(node) == "LIST":
        car, cdr = node.value
        tag = node.tag
        if tag is not None and _tname(tag) == "REF":
            tag = tag.referenced_object
        if tag is not None:
            out[_sym(tag)] = car
        node = cdr
    return out


def _sym(o):
    v = o.value
    v = v.value if hasattr(v, "value") else v
    return v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else str(v)


def _strings(o):
    if _tname(o) != "STR":
        return None
    return [None if c.value is None else c.value.decode("utf-8", "replace") for c in o.value]


def _deref(o):
    return o.referenced_object if _tname(o) == "REF" and getattr(o, "referenced_object", None) is not None else o


_SKIP = {"CLO", "BCODE", "EXTPTR", "WEAKREF", "NAMESPACE", "SPECIAL", "BUILTIN", "PACKAGE"}


def walk(root):
    """every matrix (numeric with dim), factor (integer with levels) and string vector reachable from root."""
    mats, factors, strs, seen, stack = [], [], [], set(), [root]
    while stack:
        o = _deref(stack.pop())
        if o is None or id(o) in seen or not hasattr(o, "info"):
            continue
        seen.add(id(o))
        t, at = _tname(o), _attrs(o)
        if t in _SKIP:  # code, pointers, namespaces: no data
            continue
        if t == "ENV":  # an environment's bindings live in its frame or hash table (the assays do, here)
            for part in (getattr(o.value, "frame", None), getattr(o.value, "hash_table", None)):
                if part is not None and hasattr(part, "info"):
                    stack.append(part)
            continue
        if t in ("INT", "REAL", "LGL") and "dim" in at:
            dim = [int(x) for x in np.ravel(_deref(at["dim"]).value)]
            names = None
            if "dimnames" in at:
                dn = _deref(at["dimnames"])
                if _tname(dn) == "VEC" and len(dn.value) == 2:
                    names = [_strings(_deref(x)) for x in dn.value]
            mats.append((np.asarray(o.value).reshape(dim, order="F"), names))
        elif t == "INT" and "levels" in at:
            lev = _strings(_deref(at["levels"]))
            codes = np.asarray(o.value).astype(np.int64)
            factors.append(np.array([None if c < 1 else lev[c - 1] for c in codes], dtype=object))
        elif t == "STR":
            strs.append(np.array(_strings(o), dtype=object))
        val = getattr(o, "value", None)
        if isinstance(val, (list, tuple)):
            stack.extend(v for v in val if hasattr(v, "info"))
        stack.extend(v for v in at.values() if hasattr(v, "info"))
        for extra in ("tag", "referenced_object"):
            v = getattr(o, extra, None)
            if v is not None and hasattr(v, "info"):
                stack.append(v)
    return mats, factors, strs


def convert():
    import rdata
    parsed = rdata.parser.parse_file(RDA)
    mats, factors, strs = walk(parsed.object)
    big = [(m, nm) for m, nm in mats if m.ndim == 2 and C.EXPECT["levine32"]["cells"] in m.shape]
    assert len(big) == 1, f"{len(big)} cells x channels matrices found"
    X, dimnames = big[0]
    if X.shape[0] != C.EXPECT["levine32"]["cells"]:
        X, dimnames = X.T, (dimnames[::-1] if dimnames else None)
    n, k = X.shape
    cell_f = [f for f in factors if len(f) == n]
    donor = [f for f in cell_f if set(x for x in f if x is not None) == set(C.EXPECT["levine32"]["donors"])]
    pop = [f for f in cell_f if len(set(x for x in f if x is not None) - {C.UNASSIGNED}) ==
           C.EXPECT["levine32"]["populations"]]
    assert len(donor) == 1 and len(pop) == 1, f"donor factors {len(donor)}, population factors {len(pop)}"
    chan_vecs = [f for f in factors + strs if len(f) == k]
    cls = [f for f in chan_vecs if set(f) <= {"type", "state", "none"} and "type" in set(f)]
    assert len(cls) == 1, f"{len(cls)} marker-class vectors"
    names = [f for f in chan_vecs if f is not cls[0] and None not in set(f) and len(set(f)) == k]
    channels = dimnames[1] if dimnames and dimnames[1] else [str(x) for x in names[0]]
    markers = next(([str(x) for x in v] for v in names if [str(x) for x in v] != list(channels)), list(channels))
    population = np.array([C.UNASSIGNED if x is None else str(x) for x in pop[0]])
    contents = dict(file=os.path.basename(RDA), matrix=list(X.shape), channels=channels, markers=markers,
                    marker_class=[str(x) for x in cls[0]], name_vectors=[[str(x) for x in v] for v in names],
                    populations={p: int((population == p).sum()) for p in sorted(set(population))},
                    donors={dn: int((donor[0] == dn).sum()) for dn in C.EXPECT["levine32"]["donors"]})
    e = C.EXPECT["levine32"]
    lab = int((population != C.UNASSIGNED).sum())
    n_type = int(sum(str(x) == "type" for x in cls[0]))
    assert n == e["cells"] and lab == e["labelled"] and n_type == e["type_markers"], (n, lab, n_type)
    np.savez_compressed(OUT, X=X.astype(np.float32), channels=np.array(channels), markers=np.array(markers),
                        marker_class=np.array([str(x) for x in cls[0]]), population=population,
                        donor=np.array([str(x) for x in donor[0]]))
    json.dump(contents, open(os.path.join(C.DATA_DIR, "levine32_contents.json"), "w"), indent=1)
    return contents


def main():
    download()
    size, md5 = check_file()
    print(f"{RDA}: {size} bytes, md5 {md5} as expected")
    c = convert()
    print(f"wrote {OUT}: matrix {c['matrix']}, {sum(v for p, v in c['populations'].items() if p != C.UNASSIGNED)} "
          f"gated cells in {len(c['populations']) - 1} populations, donors {c['donors']}")


if __name__ == "__main__":
    main()
