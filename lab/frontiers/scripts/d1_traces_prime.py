"""Direction 1, extend 5 (D1_REGISTRATION_CLOSENESS.md): generators, gates and traces for the fresh prime-conductor
set P = every class of analytic rank 2 in the Stein-Watkins prime table p.00 with 5e5 <= N < 2e7 (one curve each).

  python -I d1_traces_prime.py P00_BZ2 OUT.npz [WORKERS]

Per curve:
- |disc| = N (the floor c log|disc| is then c log N);
- generators as in round 10 (lab/mordell_weil_shapes/watkins_round.py): PARI ellrank, effort 0, 2, 5, then
  ellsaturation(., 100) and ellheightmatrix;
- BSD: Sha_an = L* / (ellbsd(E) * Reg), with L* = the table's leading coefficient L^(r)(1)/r!;
- a_p by ellap at every prime p < 0.15 N, summed in fine bins floor(1000 p / N), 0..149 (GP integer arithmetic).
Prints counts and timings only. No profile, height or shape is printed.
"""
import bz2
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

LO, HI = 5 * 10 ** 5, 2 * 10 ** 7
BELOW_NORMAL = 0x00004000
_pari = None
_fbin = None


def low_priority():
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k.GetPriorityClass.argtypes = [ctypes.c_void_p]
    k.SetPriorityClass(k.GetCurrentProcess(), BELOW_NORMAL)
    assert k.GetPriorityClass(k.GetCurrentProcess()) == BELOW_NORMAL, "could not lower priority"


def _init():
    global _pari, _fbin
    low_priority()
    from cypari import pari
    pari.allocatemem(2 * 10 ** 8)
    _pari = pari
    _fbin = pari("(e, N) -> my(B = (150*N - 1)\\1000, S = vector(150), C = vector(150), j); "
                 "forprime(p = 2, B, j = (1000*p)\\N + 1; S[j] += ellap(e, p); C[j]++); [S, C]")


def read_rows(path):
    rows, head = [], None
    with bz2.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            if line[0] != "[":
                head = line.split()
            elif head is not None:
                N, r = int(head[0]), int(head[2])
                if r == 2 and LO <= N < HI:
                    rows.append((N, [int(t) for t in line.split()[0].strip("[]").split(",")], float(head[3])))
                head = None                                  # first curve of the class only
    return rows


def one(N, ai, lstar):
    pari = _pari
    t0 = time.time()
    E = pari.ellinit(ai)
    out = dict(N=N, ai=ai, lstar=lstar, disc_ok=abs(int(E.disc())) == N, ok=False)
    pts, r_lo = [], None
    for effort in (0, 2, 5):
        try:
            rk = pari.ellrank(E, effort, pts) if pts else pari.ellrank(E, effort)
        except Exception as e:                                # noqa: BLE001  (recorded, curve dropped)
            out["err"] = repr(e)[:80]
            continue
        r_lo = int(rk[0])
        pts = [p for p in rk[3]]
        if r_lo >= 2:
            break
    if r_lo is not None and r_lo >= 2:
        S = pari.ellsaturation(E, pts, 100)
        if len(S) == 2:
            H = pari.ellheightmatrix(E, S)
            G = [[float(H[i][j]) for j in range(2)] for i in range(2)]
            reg = G[0][0] * G[1][1] - G[0][1] ** 2
            bsd = float(pari.ellbsd(E))
            tors = int(pari.elltors(E)[0])
            tam = int(pari.ellglobalred(E)[2])
            out.update(ok=True, G=G, reg=reg, bsd=bsd, tors=tors, tam=tam, omega=bsd * tors * tors / tam,
                       sha=lstar / (bsd * reg))
            SC = _fbin(E, N)
            out["S"] = [int(v) for v in SC[0]]
            out["n"] = [int(v) for v in SC[1]]
    out["sec"] = time.time() - t0
    return out


def chunk(job):
    return [one(*r) for r in job]


def run_tagged(cj):
    c, job = cj
    return c, chunk(job)


def brute_check(rows, k=20, pmax=60):
    """a_p by naive point counts at the first primes, on k curves, against ellap"""
    from cypari import pari
    import random
    rng = random.Random(20261233)
    bad = 0
    primes = [p for p in range(2, pmax) if all(p % q for q in range(2, int(p ** 0.5) + 1))]
    for N, ai, _ in rng.sample(rows, k):
        a1, a2, a3, a4, a6 = ai
        E = pari.ellinit(ai)
        for p in primes:
            cnt = 1 + sum(1 for x in range(p) for y in range(p)
                          if (y * y + a1 * x * y + a3 * y - (x ** 3 + a2 * x * x + a4 * x + a6)) % p == 0)
            if p + 1 - cnt != int(pari.ellap(E, p)):
                bad += 1
    return bad, k * len(primes)


if __name__ == "__main__":
    low_priority()
    src, dst = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    rows = read_rows(src)
    print(f"{len(rows)} classes of analytic rank 2 with {LO} <= N < {HI}", flush=True)
    bad, tot = brute_check(rows)
    print(f"brute-force point counts vs ellap at primes below 60 on 20 curves: {tot - bad} of {tot} agree", flush=True)
    assert bad == 0, "ellap disagrees with point counts"
    order = sorted(range(len(rows)), key=lambda i: rows[i][0])
    nchunks = 340
    jobs = [[rows[i] for i in order[c::nchunks]] for c in range(nchunks)]
    part = dst + ".parts.jsonl"
    done = set()
    if os.path.exists(part):                                  # resume after an interruption
        with open(part, encoding="utf-8") as f:
            for line in f:
                done.add(json.loads(line)["c"])
    todo = [(c, jobs[c]) for c in range(nchunks) if c not in done]
    t0, ndone = time.time(), len(done)
    with Pool(workers, initializer=_init, maxtasksperchild=4) as pool, open(part, "a", encoding="utf-8") as fo:
        for c, res in pool.imap_unordered(run_tagged, todo):
            fo.write(json.dumps(dict(c=c, res=res)) + "\n")
            fo.flush()
            ndone += 1
            el = time.time() - t0
            if ndone % 10 == 0 or ndone == nchunks:
                rate = (ndone - len(done)) / max(el, 1e-9)
                print(f"  {ndone}/{nchunks} chunks, {el / 60:.1f} min, about {(nchunks - ndone) / max(rate, 1e-9) / 60:.0f}"
                      f" min left", flush=True)
    res = []
    with open(part, encoding="utf-8") as f:
        for line in f:
            res += json.loads(line)["res"]
    res.sort(key=lambda r: r["N"])
    ok = [r for r in res if r["ok"]]
    print(f"{len(res)} curves: |disc| != N on {sum(not r['disc_ok'] for r in res)}; without two independent points "
          f"{len(res) - len(ok)}; seconds per curve: median {np.median([r['sec'] for r in res]):.2f}", flush=True)
    np.savez_compressed(
        dst, N=np.array([r["N"] for r in ok], np.int64), label=np.array([str(r["N"]) for r in ok]),
        ai=np.array([json.dumps(r["ai"]) for r in ok]),
        h=np.array([[r["G"][0][0], r["G"][1][1]] for r in ok]), h01=np.array([r["G"][0][1] for r in ok]),
        reg=np.array([r["reg"] for r in ok]), S=np.array([r["S"] for r in ok], np.int64),
        n=np.array([r["n"] for r in ok], np.int64), omega=np.array([r["omega"] for r in ok]),
        tam=np.array([r["tam"] for r in ok], float), lval=np.array([r["lstar"] for r in ok]),
        tors=np.array([r["tors"] for r in ok]), sha=np.array([r["sha"] for r in ok]),
        disc_ok=np.array([r["disc_ok"] for r in ok]),
        dropped=np.array([json.dumps(dict(N=r["N"], ai=r["ai"], disc_ok=r["disc_ok"], err=r.get("err", ""))) for r in res
                          if not r["ok"]]))
    print(f"saved {len(ok)} curves", flush=True)
