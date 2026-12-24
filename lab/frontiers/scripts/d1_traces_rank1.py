"""Direction 1, Extend 3 (D1_REGISTRATION_RANK1.md): Frobenius traces for rank-1 curves (number 1 of each isogeny class),
reduced to the same fine bins floor(1000 p / N) = 0..149 as the rank-2 runs. Reuses d1_traces_heldout.py unchanged
(its BSD gate, brute-force check, PARI worker and save); only the rank filter differs.
    python d1_traces_rank1.py DATA_DIR LO HI OUT.npz [WORKERS]
"""
import ast, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_traces_heldout as H


def rows1(d, lo, hi):
    for k in range(lo, hi):
        with open(f"{d}/cd{k}", encoding="utf-8") as f:
            for line in f:
                c = line.split()
                if len(c) > 45 and c[28] == "1" and c[2] == "1":
                    yield (c[0], int(c[9]), c[10], ast.literal_eval(c[33]), float(c[34]), int(c[35]), int(c[38]),
                           float(c[39]), float(c[43]), int(c[45]))


if __name__ == "__main__":
    d, lo, hi, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    t0 = time.time(); R = list(rows1(d, lo, hi)); print(f"{len(R)} rank-1 classes in blocks {lo}..{hi - 1}", flush=True)
    H.bsd_check(R)
    assert all(len(r[3]) == 1 and abs(r[3][0] - r[4]) <= 1e-6 * r[4] for r in R), "rank-1 regulator is not the generator height"
    assert max(r[1] for r in R) * 3 / 20 < H.PMAX
    assert H.brute_check(R), "PARI traces disagree with point counts"
    chunks = [R[i:i + 400] for i in range(0, len(R), 400)]
    from multiprocessing import Pool
    with Pool(workers, initializer=H._init, maxtasksperchild=4) as pool:
        parts = []
        for j, part in enumerate(pool.imap(H.work, chunks)):
            parts.append(part)
            if j % 50 == 0:
                print(f"  chunk {j + 1}/{len(chunks)}  {time.time() - t0:.0f}s", flush=True)
    S = np.vstack([p[0] for p in parts]); n = np.vstack([p[1] for p in parts]); small = np.concatenate([p[2] for p in parts])
    H.save(out, R, S, n, small); print(f"total {time.time() - t0:.0f}s")
