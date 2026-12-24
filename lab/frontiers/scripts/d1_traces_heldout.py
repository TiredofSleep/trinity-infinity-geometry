"""Direction 1, registered test (D1_REGISTRATION.md). Frobenius traces for rank-2 curves (number 1 of each isogeny
class), reduced to per-curve sums of a_p in the fine bins floor(1000 p / N) = 0..149, i.e. p/N < 0.15, bad primes
included as in the exploratory run. Also stores the BSD invariants used as controls.

    python d1_traces_heldout.py DATA_DIR LO HI OUT.npz [WORKERS]
        traces from PARI ellap for all primes p < 0.15 N (p < 75,000 covers conductors below 500,000)
    python d1_traces_heldout.py --from-npz TRAIN.npz DATA_DIR LO HI OUT.npz
        the same bins from traces already computed by d1_traces.py (primes below 30,000: enough for N < 200,000)

Columns of Cremona's curvedata used (counted from 1): 3 number in class, 10 conductor, 11 a-invariants, 29 rank,
34 heights, 35 regulator, 36 torsion, 39 Tamagawa product, 40 real period, 44 leading value, 46 Sha.
Before anything is computed the BSD identity col40 x col35 x col39 x col46 / col36^2 = col44 is checked; if its largest
relative error exceeds 1e-12 the run stops (registered rule).
"""
import ast, sys, time
import numpy as np

PMAX, NB = 75000, 150


def rows(d, lo, hi):
    for k in range(lo, hi):
        with open(f"{d}/cd{k}", encoding="utf-8") as f:
            for line in f:
                c = line.split()
                if len(c) > 45 and c[28] == "2" and c[2] == "1":
                    yield (c[0], int(c[9]), c[10], ast.literal_eval(c[33]), float(c[34]), int(c[35]), int(c[38]),
                           float(c[39]), float(c[43]), int(c[45]))


def bsd_check(R):
    rel = np.array([abs(om * reg * tam * sha / tors**2 - lv) / lv for (_, _, _, _, reg, tors, tam, om, lv, sha) in R])
    print(f"BSD identity on {len(R)} curves: largest relative error {rel.max():.2e}", flush=True)
    if not rel.max() <= 1e-12:
        sys.exit("STOP: the column reading fails the BSD identity (registered rule); nothing computed")


def bins_for(N, pr, ap):
    keep = 1000 * pr < NB * N                                       # p/N < 0.15, exact integers
    b = (1000 * pr[keep]) // N
    return (np.bincount(b, weights=ap[keep], minlength=NB).astype(np.int32),
            np.bincount(b, minlength=NB).astype(np.int16))


_P = None


def _init():
    global _P
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)             # stay at below-normal priority in each worker
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k.GetPriorityClass.argtypes = [ctypes.c_void_p]
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    assert k.GetPriorityClass(k.GetCurrentProcess()) == 0x4000
    from cypari import pari
    pari.allocatemem(2 * 10**8, silent=True)
    pari(f"P=primes([2,{PMAX}])")
    _P = pari


def work(chunk):
    pari = _P; pr_all = np.array(pari("P").python(), dtype=np.int64); out_S, out_n, small = [], [], []
    for (_, N, a, *_rest) in chunk:
        k = int(np.searchsorted(pr_all, -(-3 * N // 20)))           # primes p < 3N/20 = 0.15 N
        ap = np.array(pari(f"E=ellinit({a});vector({k},i,ellap(E,P[i]))").python(), dtype=np.int64)
        S, n = bins_for(N, pr_all[:k], ap); out_S.append(S); out_n.append(n)
        small.append(int(ap[pr_all[:k] < 200].sum()))
    return np.array(out_S), np.array(out_n), np.array(small)


def brute_check(R, seed=1):
    """a_p from PARI against brute-force point counts, 6 random curves x 25 random primes (as scripts/d1_checks.py)."""
    from cypari import pari
    rng = np.random.default_rng(seed); bad = tot = 0
    pr = np.array(pari("primes([5,3000])").python(), dtype=np.int64)
    for i in rng.choice(len(R), 6, replace=False):
        N, a = R[i][1], R[i][2]; a1, a2, a3, a4, a6 = ast.literal_eval(a); E = pari(f"ellinit({a})")
        for p in rng.choice(pr, 25, replace=False):
            p = int(p)
            if N % p == 0:
                continue
            xs = np.arange(p); f = (xs**3 + a2 * xs**2 + a4 * xs + a6) % p; g = (a1 * xs + a3) % p
            disc = (g * g + 4 * f) % p; sq = np.zeros(p, int); sq[(xs * xs) % p] = 1
            npts = 1 + int(np.where(disc == 0, 1, 2 * sq[disc]).sum()); tot += 1
            bad += (p + 1 - npts != int(pari.ellap(E, p)))
    print(f"brute-force check: {tot - bad}/{tot} traces agree", flush=True)
    return bad == 0


def save(out, R, S, n, small):
    np.savez_compressed(out, label=[r[0] for r in R], N=np.array([r[1] for r in R]), h=np.array([r[3] for r in R]),
                        reg=np.array([r[4] for r in R]), tors=np.array([r[5] for r in R]), tam=np.array([r[6] for r in R]),
                        omega=np.array([r[7] for r in R]), lval=np.array([r[8] for r in R]), sha=np.array([r[9] for r in R]),
                        S=S, n=n, small=small)
    print(f"saved {out.replace(chr(92), '/').rsplit('/', 1)[-1]}: {S.shape[0]} curves, bins {S.shape[1]}", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "--from-npz":
        Z = np.load(args[1]); d, lo, hi, out = args[2], int(args[3]), int(args[4]), args[5]
        R = list(rows(d, lo, hi)); bsd_check(R)
        assert [r[0] for r in R] == [str(x) for x in Z["label"]], "curve lists differ"
        pr = Z["primes"].astype(np.int64); AP = Z["ap"]                 # load once: each Z[...] access re-reads the file
        assert pr.max() < 30000 < pr.max() + 30 and 3 * max(r[1] for r in R) < 20 * 30000, "primes do not reach 0.15 N"
        S, n, small = [], [], []
        for i, r in enumerate(R):
            ap = AP[i].astype(np.int64); s_, n_ = bins_for(r[1], pr, ap); S.append(s_); n.append(n_)
            small.append(int(ap[pr < 200].sum()))
        save(out, R, np.array(S), np.array(n), np.array(small))
    else:
        d, lo, hi, out = args[0], int(args[1]), int(args[2]), args[3]; workers = int(args[4]) if len(args) > 4 else 4
        t0 = time.time(); R = list(rows(d, lo, hi)); print(f"{len(R)} rank-2 classes in blocks {lo}..{hi - 1}", flush=True)
        bsd_check(R); assert max(r[1] for r in R) * 3 / 20 < PMAX
        assert brute_check(R), "PARI traces disagree with point counts"
        chunks = [R[i:i + 400] for i in range(0, len(R), 400)]
        from multiprocessing import Pool
        with Pool(workers, initializer=_init, maxtasksperchild=4) as pool:   # fresh workers every 4 chunks: cypari leaks ~55 MB a chunk
            parts = []
            for j, part in enumerate(pool.imap(work, chunks)):
                parts.append(part)
                if j % 25 == 0:
                    print(f"  chunk {j + 1}/{len(chunks)}  {time.time() - t0:.0f}s", flush=True)
        S = np.vstack([p[0] for p in parts]); n = np.vstack([p[1] for p in parts]); small = np.concatenate([p[2] for p in parts])
        save(out, R, S, n, small); print(f"total {time.time() - t0:.0f}s")
