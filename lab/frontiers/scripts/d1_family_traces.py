"""Family test, traces (D1_REGISTRATION_FAMILY.md). For each class of a class table from d1_family_classes.py:
a_p by PARI ellap at every prime p < 0.15 N (bad primes included), summed in fine bins floor(1000 p / N) = 0..149,
both a_p (GP integers) and a_p / sqrt(p). All curves of a class share every a_p, so curve number 1 is used.
Prints counts and timings only: no profile, height or shape. Before the run, a_p is checked against naive point
counts at the primes below 60 on the first 20 classes.
Usage: python d1_family_traces.py CLASSES.npz OUT.npz [PART NPARTS]   (a part takes every NPARTS-th class)"""
import ctypes, sys, time
from ctypes import wintypes
import numpy as np
from cypari import pari

k32 = ctypes.WinDLL("kernel32", use_last_error=True)                     # below-normal priority (standing rule)
k32.GetCurrentProcess.restype = wintypes.HANDLE
k32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]; k32.SetPriorityClass.restype = wintypes.BOOL
assert k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)


def brute(ais, Ns):
    bad = tot = 0
    for ai, N in list(zip(ais, Ns))[:20]:
        E = pari.ellinit(pari(ai)); a1, a2, a3, a4, a6 = (int(t) for t in pari(ai))
        for p in (int(t) for t in pari.primes(17)):
            if N % p == 0:
                continue
            cnt = 1 + sum(1 for x in range(p) for y in range(p)
                          if (y * y + a1 * x * y + a3 * y - x ** 3 - a2 * x * x - a4 * x - a6) % p == 0)
            tot += 1; bad += p + 1 - cnt != int(pari.ellap(E, p))
    print(f"point counts against ellap at the primes below 60 on 20 classes: {tot - bad} of {tot} agree", flush=True)
    assert bad == 0


def main():
    C = np.load(sys.argv[1]); out = sys.argv[2]
    part, nparts = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    idx = np.arange(part, len(C["N"]), nparts); labels = C["label"][idx]; Ns = C["N"][idx].astype(np.int64); ais = C["ai"][idx]
    pari.allocatemem(4 * 10 ** 8)
    fbin = pari("(e, N) -> my(B = (150*N - 1)\\1000, S = vector(150), U = vector(150, i, 0.), C = vector(150), j, a); "
                "forprime(p = 2, B, j = (1000*p)\\N + 1; a = ellap(e, p); S[j] += a; U[j] += a/sqrt(p); C[j]++); [S, U, C]")
    if part == 0:
        brute(ais, Ns)
    t0 = time.time(); S = np.zeros((len(idx), 150), np.int64); U = np.zeros((len(idx), 150)); n = np.zeros((len(idx), 150), np.int64)
    for i, (ai, N) in enumerate(zip(ais, Ns)):
        r = fbin(pari.ellinit(pari(ai)), int(N))
        S[i] = [int(v) for v in r[0]]; U[i] = [float(v) for v in r[1]]; n[i] = [int(v) for v in r[2]]
        if (i + 1) % 2000 == 0:
            print(f"{i + 1} of {len(idx)} classes, {time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(out, label=labels, N=Ns, S_raw=S, S_u1=U, n=n, idx=idx)
    print(f"done: {len(idx)} classes, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
