"""Direction 1 (exploratory, on opened data): the local pieces of each rank-2 height pairing, for Brayden's mechanism
test of 2026-12-24 (evening): "Split each height pairing into its local pieces. Rebuild the lattice with the bad-prime
corrections removed and rerun the shape test on that lattice. Then run it on the correction part alone."

Per curve (Cremona's rank-2 class representatives, the curves of D1's npz files, in the same order):
- Cremona's generators, Gauss-reduced with PARI heights (integer changes of basis on the points themselves).
- Each generator is moved by the torsion point that brings it closest to the identity components (smallest total
  correction); with trivial torsion nothing moves. The heights do not change.
- For P1, P2, P1 + P2 and P1 - P2, the three pieces of d1_local_heights.py, each point checked against PARI's
  ellheight (relative 1e-9).
- Each piece as a 2 x 2 matrix in this basis: diagonal = the piece of h^(P_i); off-diagonal = (piece(P1 + P2) -
  piece(P1 - P2))/4. The three matrices add up to the height matrix, whose determinant must match Cremona's regulator.
  Only the sum is a quadratic form; the pieces are matrices of this basis, not lattices of their own.
Usage: python d1_local_pieces.py OUT.npz RAW_DIR LO HI   (one process per call)
"""
import ast
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_local_heights as LH  # noqa: E402
from cypari import pari  # noqa: E402


def low_priority():
    """Below-normal priority on Windows, typed and checked (as in mw_shapes.py)."""
    if os.name != "nt":
        return
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k.GetPriorityClass.argtypes = [ctypes.c_void_p]
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    assert k.GetPriorityClass(k.GetCurrentProcess()) == 0x4000, "could not lower priority"


def gram(E, P1, P2):
    h = lambda P: float(pari.ellheight(E, P))                         # noqa: E731
    return h(P1), h(P2), (h(pari.elladd(E, P1, P2)) - h(pari.ellsub(E, P1, P2))) / 4


def reduce_basis(E, P1, P2):
    for _ in range(200):
        a, c, b = gram(E, P1, P2)
        if c < a * (1 - 1e-12):
            P1, P2 = P2, P1
            continue
        k = round(b / a)
        if k == 0:
            return P1, P2
        P2 = pari.ellsub(E, P2, pari.ellmul(E, P1, k))
    raise RuntimeError("reduction did not finish")


def total_kappa(a, Q, bad):
    x, y = LH.fr(Q[0]), LH.fr(Q[1])
    return LH.kappa_total({p: LH.kappa(a, x, y, p) for p in bad})


def closest(E, a, P, T, bad):
    """The torsion translate of P with the smallest total correction (P itself on ties)."""
    best, kb = P, total_kappa(a, P, bad)
    for t in T:
        Q = pari.elladd(E, P, t)
        k = total_kappa(a, Q, bad)
        if k > kb + 1e-12:
            best, kb = Q, k
    return best, best is not P


def main():
    low_priority()
    pari.allocatemem(4 * 10 ** 8)
    out, raw, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    rec = {k: [] for k in ("label", "H", "A", "D", "K", "moved", "offp", "ntors", "regerr")}
    t0, worst = time.time(), 0.0
    for blk in range(lo, hi):
        with open(os.path.join(raw, f"cd{blk}"), encoding="utf-8") as f:
            for line in f:
                c = line.split()
                if not (len(c) > 45 and c[28] == "2" and c[2] == "1"):
                    continue
                a, bad = ast.literal_eval(c[10]), ast.literal_eval(c[20])
                E = pari.ellinit(a)
                P1, P2 = (LH.point(*g) for g in ast.literal_eval(c[32]))
                P1, P2 = reduce_basis(E, P1, P2)
                T = LH.torsion_points(E)
                P1, m1 = closest(E, a, P1, T, bad)
                P2, m2 = closest(E, a, P2, T, bad)
                pts = [P1, P2, pari.elladd(E, P1, P2), pari.ellsub(E, P1, P2)]
                got = [LH.check(E, a, Q, bad) for Q in pts]
                h = [g[0] for g in got]
                li = [g[1][0] for g in got]
                ld = [g[1][1] for g in got]
                kp = [LH.kappa_total(g[1][2]) for g in got]
                mat = lambda v: (v[0], v[1], (v[2] - v[3]) / 4)         # noqa: E731
                H = mat(h)
                reg = float(c[34])
                err = abs(H[0] * H[1] - H[2] ** 2 - reg) / reg
                assert err < 1e-8, ("regulator", c[0], H, reg)
                worst = max(worst, err)
                offp = sum(1 for g in got[:2] for p, k in g[1][2].items() if k != 0)
                for k, v in (("label", c[0]), ("H", H), ("A", mat(li)), ("D", mat(ld)), ("K", mat(kp)),
                             ("moved", m1 or m2), ("offp", offp), ("ntors", len(T) + 1), ("regerr", err)):
                    rec[k].append(v)
                if len(rec["label"]) % 5000 == 0:
                    print(f"{len(rec['label'])} curves, {time.time() - t0:.0f} s, worst regulator error {worst:.1e}",
                          flush=True)
    np.savez(out, **{k: np.array(v) for k, v in rec.items()})
    print(f"done: {len(rec['label'])} curves in blocks {lo}-{hi - 1}, {time.time() - t0:.0f} s; every point's three "
          f"pieces agree with PARI's height; worst regulator error {worst:.1e}", flush=True)


if __name__ == "__main__":
    main()
