"""Direction 1, checks. (1) traces against brute-force point counts; (2) is the jagged profile real
(same shape in two disjoint conductor halves)?; (3) profile by regulator third; (4) regulator effect in each half."""
import numpy as np, sys, ast
Z = np.load(sys.argv[1]); N = Z["N"].astype(float); R = Z["reg"]; ap = Z["ap"]; pr = Z["primes"]; lab = Z["label"]
rng = np.random.default_rng(1); bad = 0; tot = 0
want = set(lab[rng.choice(len(lab), 6, replace=False)]); ain = {}
for k in range(10, 20):
    for line in open(f"{sys.argv[2]}/cd{k}"):
        c = line.split()
        if c[0] in want: ain[c[0]] = ast.literal_eval(c[10])
for L, (a1, a2, a3, a4, a6) in ain.items():
    i = int(np.flatnonzero(lab == L)[0])
    for j in rng.choice(np.flatnonzero((pr > 3) & (pr < 3000)), 25, replace=False):
        p = int(pr[j]);
        if int(N[i]) % p == 0: continue
        xs = np.arange(p); f = (xs**3 + a2*xs**2 + a4*xs + a6) % p; g = (a1*xs + a3) % p     # y^2 + g y = f
        disc = (g*g + 4*f) % p; sq = np.zeros(p, int); sq[(xs*xs) % p] = 1
        npts = 1 + int((np.where(disc == 0, 1, 2*sq[disc])).sum()); tot += 1; bad += (p + 1 - npts != ap[i, j])
print(f"(1) brute-force check: {tot-bad}/{tot} traces agree")
edges = np.arange(0, 0.1501, 0.01)
cs = np.concatenate([np.zeros((len(N), 1)), np.cumsum(ap, 1, dtype=np.int64)], 1); ix = np.searchsorted(pr, edges[None, :]*N[:, None])
M = (np.take_along_axis(cs, ix[:, 1:], 1) - np.take_along_axis(cs, ix[:, :-1], 1))/np.maximum(ix[:, 1:]-ix[:, :-1], 1)
lo, hi = N < 150000, N >= 150000
print("(2) pooled profile, conductor 100-150k vs 150-200k: correlation across bins %.3f" % np.corrcoef(M[lo].mean(0), M[hi].mean(0))[0, 1])
print("    100-150k " + " ".join(f"{v:6.2f}" for v in M[lo].mean(0))); print("    150-200k " + " ".join(f"{v:6.2f}" for v in M[hi].mean(0)))
q = lambda v, k: np.searchsorted(np.quantile(v, np.arange(1, k)/k), v)
dec = q(N, 10); t = np.zeros(len(N), int)
for d in range(10): t[dec == d] = q(R[dec == d], 3)
print("(3) profile by regulator third (thirds taken inside conductor tenths):")
for k, nm in enumerate(["small ", "middle", "large "]): print("    " + nm + " " + " ".join(f"{v:6.2f}" for v in M[t == k].mean(0)))
d = M[t == 2].mean(0) - M[t == 0].mean(0); print("    large minus small " + " ".join(f"{v:6.2f}" for v in d))
for nm, m in [("100-150k", lo), ("150-200k", hi)]:
    dd = M[m & (t == 2)].mean(0) - M[m & (t == 0)].mean(0); print(f"(4) {nm}: large minus small, mean over bins {dd.mean():.3f}, bins positive {int((dd > 0).sum())}/15")
print("    correlation of the difference curve between the two halves: %.3f" % np.corrcoef(M[lo & (t == 2)].mean(0) - M[lo & (t == 0)].mean(0), M[hi & (t == 2)].mean(0) - M[hi & (t == 0)].mean(0))[0, 1])
print("    median regulator by third: " + ", ".join(f"{np.median(R[t == k]):.3f}" for k in range(3)))
