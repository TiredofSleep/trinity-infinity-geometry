"""Independent check of ProofPanel's certificate: on small random problems, enumerate every panel of the same
size and confirm  bound >= true best value >= chosen value.  Usage: python3 cert_bruteforce.py /path/to/orthojump"""
import sys, itertools, numpy as np
sys.path.insert(0, sys.argv[1]); from orthojump import ProofPanel
rng = np.random.default_rng(20261225); viol = 0; worst = 1.0; opt_hit = 0; trials = 0; ratios = []; true_ratios = []
for t in range(40):
    k = int(rng.integers(3, 6)); per = 30; m = 12; n = int(rng.integers(2, 5))
    y = np.repeat([f"c{i}" for i in range(k)], per); X = rng.normal(0, 1, (k*per, m)).astype(np.float32)
    for c in range(k):                                    # weak, overlapping signals so the choice is not obvious
        for j in rng.choice(m, 3, replace=False): X[y == f"c{c}", j] += rng.uniform(0.8, 2.5)
    pp = ProofPanel(X, y); r = pp.select(n, certify=True)
    if r.bound is None: continue
    best = max(pp._value(list(c)) for c in itertools.combinations(range(m), n)); trials += 1
    viol += (r.bound + 1e-6 < best) or (best + 1e-9 < r.value); opt_hit += abs(best - r.value) < 1e-9
    ratios.append(r.value/r.bound); true_ratios.append(r.value/best)
print(f"problems {trials}; certificate violated (bound below the true best, or value above it): {viol}")
print(f"chosen panel was the true best in {opt_hit}/{trials}; chosen/true-best: min {min(true_ratios):.4f}, mean {np.mean(true_ratios):.4f}")
print(f"certified share (chosen/bound): min {min(ratios):.4f}, mean {np.mean(ratios):.4f}  -> the certificate is never optimistic if the first line shows 0")
