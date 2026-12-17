"""Post hoc: do ProofPanel's training cuts still separate the same pairs on held-out data? For each class pair, take the panel feature with the largest training gap,
fix its training threshold, and measure the gap |Fa - Fb| at that same threshold on the held-out data."""
import sys, json, numpy as np; sys.path.insert(0, 'benchmarks/fields'); sys.path.insert(0, 'benchmarks/hsi')
from data import *
def gaps(Xs, ys, Xt, yt, feats):
    rows = []
    cls = [c for c in np.unique(ys) if c in set(yt)]
    for i in range(len(cls)):
        for j in range(i + 1, len(cls)):
            a, b = cls[i], cls[j]; best = (-1, None, None)
            for f in feats:
                A, B = Xs[ys == a, f], Xs[ys == b, f]; grid = np.quantile(np.concatenate([A, B]), np.linspace(0, 1, 65))
                D = np.abs((A[:, None] <= grid).mean(0) - (B[:, None] <= grid).mean(0)); k = D.argmax()
                if D[k] > best[0]: best = (D[k], f, grid[k])
            D0, f, t = best; At, Bt = Xt[yt == a, f], Xt[yt == b, f]
            rows.append(dict(pair=f'{a}|{b}', train=float(D0), test=float(abs((At <= t).mean() - (Bt <= t).mean()))))
    return rows
if __name__ == "__main__":
  R = json.load(open('benchmarks/fields/results.json')); out = {}
  for ds, k, f in [('gas', k, lambda k=k: gas_split(*GAS_SPLITS[k])) for k in range(3)] + [('har', k, lambda k=k: har_split(k)) for k in range(3)]:
      Xs, ys, Xt, yt = f(); Xs, ys = sample(Xs, ys, 300, np.random.default_rng(10 + k))
      feats = next(x['feats'] for x in R if x['ds'] == ds and x['run'] == k and x['k'] == 8 and x['method'] == 'proofpanel' and x['clf'] == 'svm')
      out[f'{ds}|{k}'] = gaps(Xs, ys, Xt, yt, feats)
      t = np.array([r['train'] for r in out[f'{ds}|{k}']]); s = np.array([r['test'] for r in out[f'{ds}|{k}']])
      print(ds, k, 'train mean', round(t.mean(), 3), 'held-out mean', round(s.mean(), 3), 'share still >= 0.7:', round(float((s >= 0.7).mean()), 2), 'of', round(float((t >= 0.7).mean()), 2))
  json.dump(out, open('benchmarks/fields/survival.json', 'w'))
