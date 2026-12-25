"""Part B of D1_REGISTRATION_FAMILY.md, traces for set X's tables (the routine of d1w_traces.py, with a_p / sqrt(p)
summed beside a_p). For every curve that passed round 12's stage 2: a_p by PARI ellap at every prime p < 0.15 N,
summed in fine bins floor(1000 p / N) = 0..149. Prints counts and timings only: no profile, height or shape.
Before the run, a_p is checked against naive point counts at the primes below 60 on the first 20 curves.
Usage: python d1x_traces.py S2.jsonl OUT.npz   (one process per table)"""
import ctypes, json, sys, time
from ctypes import wintypes
import numpy as np
from cypari import pari

k32 = ctypes.WinDLL("kernel32", use_last_error=True)                     # below-normal priority (standing rule)
k32.GetCurrentProcess.restype = wintypes.HANDLE
k32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]; k32.SetPriorityClass.restype = wintypes.BOOL
assert k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)


def brute(rows):
    bad = tot = 0
    for r in rows[:20]:
        E = pari.ellinit(r["ai"]); a1, a2, a3, a4, a6 = r["ai"]
        for p in (int(q) for q in pari.primes(17)):
            if r["N"] % p == 0:
                continue
            cnt = 1 + sum(1 for x in range(p) for y in range(p)
                          if (y * y + a1 * x * y + a3 * y - x ** 3 - a2 * x * x - a4 * x - a6) % p == 0)
            tot += 1; bad += p + 1 - cnt != int(pari.ellap(E, p))
    print(f"point counts against ellap at the primes below 60 on 20 curves: {tot - bad} of {tot} agree", flush=True)
    assert bad == 0


def main():
    pari.allocatemem(4 * 10 ** 8)
    fbin = pari("(e, N) -> my(B = (150*N - 1)\\1000, S = vector(150), U = vector(150, i, 0.), C = vector(150), j, a); "
                "forprime(p = 2, B, j = (1000*p)\\N + 1; a = ellap(e, p); S[j] += a; U[j] += a/sqrt(p); C[j]++); [S, U, C]")
    rows = [json.loads(s) for s in open(sys.argv[1], encoding="utf-8")]
    rows = [r for r in rows if r["ok"]]
    brute(rows)
    t0 = time.time(); N = np.array([r["N"] for r in rows], np.int64)
    S = np.zeros((len(rows), 150), np.int64); U = np.zeros((len(rows), 150)); C = np.zeros((len(rows), 150), np.int64)
    for i, r in enumerate(rows):
        x = fbin(pari.ellinit(r["ai"]), r["N"])
        S[i] = [int(v) for v in x[0]]; U[i] = [float(v) for v in x[1]]; C[i] = [int(v) for v in x[2]]
        if (i + 1) % 2000 == 0:
            print(f"{i + 1} of {len(rows)} curves, {time.time() - t0:.0f} s", flush=True)
    ai = np.array([json.dumps(r["ai"]) for r in rows])
    np.savez_compressed(sys.argv[2], N=N, ai=ai, S=S, S_u1=U, n=C)
    print(f"done: {len(rows)} curves, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
