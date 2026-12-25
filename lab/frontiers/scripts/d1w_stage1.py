"""Set W, stage 1 (no traces, no points): every isogeny class of analytic rank 2 in the Stein-Watkins all-conductor
tables a.005 ... with conductor N >= 500,000 (below is Cremona's range, opened), first curve listed in each class (as
for set P). Per curve, from the table: N, a-invariants, L^(2)(1)/2!, analytic Sha, torsion, the valuations of Delta.
From PARI ellglobalred: the conductor (checked against the table), whether the model is minimal (u = 1), the local
data (Kodaira symbol and Tamagawa number at each bad prime). |Delta|/N = m comes from the valuations.
Nothing here reads or computes an a_p.
Usage: python d1w_stage1.py OUT.jsonl TABLE.bz2 [MIN_N]   (one table per process; MIN_N 500000 unless a check
on opened conductors asks for less)
"""
import bz2
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d1_local_pieces import low_priority  # noqa: E402


def classes(path, min_n=500000):
    cur, first = None, False
    with bz2.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            if line[0] != "[":
                x = line.split()
                cur = dict(N=int(x[0]), primes=[int(t) for t in x[1].strip("[]").split(",") if t], rank=int(x[2]),
                           lstar=x[3])
                first = True
            elif first:
                first = False
                if cur["rank"] == 2 and cur["N"] >= min_n:
                    x = line.split()
                    cur.update(ai=[int(t) for t in x[0].strip("[]").split(",")], vD=x[1], sha=x[2], tors=x[3])
                    yield cur


def main():
    low_priority()
    from cypari import pari
    pari.allocatemem(2 * 10 ** 8)
    out, path = sys.argv[1], sys.argv[2]
    min_n = int(sys.argv[3]) if len(sys.argv) > 3 else 500000
    t0, n, bad = time.time(), 0, 0
    with open(out, "w", encoding="utf-8") as g:
        for c in classes(path, min_n):
            E = pari.ellinit(c["ai"])
            gr = pari.ellglobalred(E)
            N = int(gr[0])
            u = int(gr[1][0])
            sign = -1 if c["vD"].startswith("(") else 1
            vD = [int(t) for t in c["vD"].strip("[]()").split(",")]
            disc = int(E.disc())
            m_num = 1
            for p, v in zip(c["primes"], vD):
                m_num *= p ** v
            fa = gr[3]                                                     # local data [f, kod, change, c_p]
            loc = {int(fa[i, 0]): (int(gr[4][i][1]), int(gr[4][i][3])) for i in range(len(gr[4]))}
            rec = dict(N=c["N"], ai=c["ai"], lstar=float(c["lstar"]), sha=c["sha"], tors=c["tors"],
                       primes=c["primes"], vD=vD, sign=sign, cond_ok=(N == c["N"]), minimal=(u == 1),
                       disc_ok=(abs(disc) == m_num and (disc > 0) == (sign > 0)),
                       kod=[loc[p][0] for p in c["primes"]], tam=[loc[p][1] for p in c["primes"]],
                       m=m_num // c["N"] if m_num % c["N"] == 0 else None)
            bad += not (rec["cond_ok"] and rec["minimal"] and rec["disc_ok"])
            g.write(json.dumps(rec) + "\n")
            n += 1
    print(f"{os.path.basename(path)}: {n} rank-2 classes with N >= {min_n}; failing a check {bad}; {time.time() - t0:.0f} s",
          flush=True)


if __name__ == "__main__":
    main()
