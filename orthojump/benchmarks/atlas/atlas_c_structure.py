"""Structural check of atlas C after download (PREREG_2026-12-05_brightness_ceiling.md; reads no accuracy).

Registered floor (amendment, step 1 on): integer counts, donor_id and cell_type present, and at least 15 types with
>= 15 training cells in every donor fold. Also recorded: the file's size and SHA-256, where the counts live, cells and
developmental stage per donor, and each fold's test donors and dropped types.

  python -I atlas_c_structure.py      (writes atlas_c_structure.log)
"""
import hashlib
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402

NAME = "fetal_gut"
EXPECTED_BYTES = 898093319          # Content-Length of the CELLxGENE file, 5 December 2026
FLOOR_TYPES = 15


def main():
    import anndata as ad
    out = []
    say = out.append
    path = os.path.join(L.DATA_DIR, L.ATLAS_C[NAME])
    size = os.path.getsize(path)
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 22), b""):
            h.update(block)
    say(f"file {L.ATLAS_C[NAME]}: {size} bytes (expected {EXPECTED_BYTES}: {'ok' if size == EXPECTED_BYTES else 'MISMATCH'}); "
        f"SHA-256 {h.hexdigest()}")

    a = ad.read_h5ad(path)
    say(f"X: {a.shape}, {a.X.dtype}, {type(a.X).__name__}; raw: {'present ' + str(a.raw.shape) if a.raw is not None else 'none'}")
    for col in ("donor_id", "cell_type"):
        say(f"obs['{col}'] present: {col in a.obs}")
    counts = a.raw.X if a.raw is not None else a.X
    data = counts.data if hasattr(counts, "data") else np.asarray(counts).ravel()
    integer = bool(np.all(data == np.round(data)))
    say(f"counts from {'raw.X' if a.raw is not None else 'X'}: {len(data)} stored values, all integers: {integer}; "
        f"min {data.min():g}, max {data.max():g}")
    vc = a.obs.cell_type.astype(str).value_counts()
    say(f"cell types ({len(vc)}; 'unknown' present: {'unknown' in vc.index}): "
        + ", ".join(f"{t} {c}" for t, c in vc.items()))
    st = "development_stage" if "development_stage" in a.obs else None
    say("donors (cells; developmental stage; tissues):")
    for d, g in a.obs.groupby(a.obs.donor_id.astype(str), observed=True):
        stage = ", ".join(sorted(set(g[st].astype(str)))) if st else "-"
        tis = ", ".join(sorted(set(g["tissue"].astype(str)))) if "tissue" in g else "-"
        say(f"  {d}: {len(g)} cells; {stage}; {tis}")
    del a, counts, data

    b, source = L.load_atlas(NAME)
    say(f"load_atlas: {b.n_obs} cells, {b.n_vars} genes after the >= 3 cells filter, {b.obs.celltype.nunique()} types, "
        f"{b.obs.donor.nunique()} donors; counts from {source}")
    ok_all = integer
    for f, (itr, ite) in enumerate(L.donor_folds(b)):
        tr_vc = b.obs.celltype.values[itr]
        tr_vc = {t: int((tr_vc == t).sum()) for t in sorted(set(b.obs.celltype))}
        kept = [t for t, c in tr_vc.items() if c >= L.MIN_CELLS]
        dropped = [f"{t} ({c})" for t, c in tr_vc.items() if c < L.MIN_CELLS]
        test_donors = sorted(set(b.obs.donor.values[ite]))
        te_kept = int(np.isin(b.obs.celltype.values[ite], kept).sum())
        ok = len(kept) >= FLOOR_TYPES
        ok_all &= ok
        say(f"fold {f}: test donors {test_donors} ({len(ite)} cells, {te_kept} of kept types); train {len(itr)} cells; "
            f"types with >= {L.MIN_CELLS} training cells: {len(kept)} ({'ok' if ok else 'BELOW FLOOR'}); "
            f"dropped: {', '.join(dropped) if dropped else 'none'}")
    say(f"structural check: {'PASS' if ok_all else 'FAIL'} (floor: integer counts, >= {FLOOR_TYPES} types with "
        f">= {L.MIN_CELLS} training cells in every fold)")
    with open(os.path.join(HERE, "atlas_c_structure.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
