"""Direction 1, step 1. Frobenius traces for rank-2 curves, one per isogeny class.
Input : Cremona ecdata 'curvedata' blocks (public, github.com/JohnCremona/ecdata).
Output: data/d1_curves.npz  (conductor, heights, regulator, torsion, traces a_p for p < PMAX)
Usage : python3 d1_traces.py DATA_DIR LO HI   (blocks are tens of thousands, e.g. 10 20)
"""
import sys, numpy as np, cypari2, ast
from multiprocessing import Pool
PMAX = 30000
def rows(d, lo, hi):
    for k in range(lo, hi):
        with open(f"{d}/cd{k}") as f:
            for line in f:
                c = line.split()
                if c[28] == "2" and c[2] == "1":          # rank 2, first curve of its class
                    yield (c[0], int(c[9]), c[10], ast.literal_eval(c[33]), float(c[34]), int(c[35]))
def work(chunk):
    p = cypari2.Pari(); p.allocatemem(2*10**8, silent=True)
    p(f"P=primes([2,{PMAX}])")
    out = []
    for (_, _, a, _, _, _) in chunk:
        p(f"E=ellinit({a})")
        out.append(np.array(p("vector(#P,i,ellap(E,P[i]))").python(), dtype=np.int16))
    return np.array(out)
if __name__ == "__main__":
    d, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    R = list(rows(d, lo, hi)); print(len(R), "rank-2 classes", flush=True)
    chunks = [R[i:i+500] for i in range(0, len(R), 500)]
    with Pool(2) as pool: A = np.vstack(pool.map(work, chunks))
    pr = np.array(cypari2.Pari()(f"primes([2,{PMAX}])").python())
    np.savez_compressed(f"{d}/d1_curves_{lo}_{hi}.npz", label=[r[0] for r in R], N=[r[1] for r in R],
        h=np.array([r[3] for r in R]), reg=[r[4] for r in R], tors=[r[5] for r in R], ap=A, primes=pr)
    print("saved", A.shape)
