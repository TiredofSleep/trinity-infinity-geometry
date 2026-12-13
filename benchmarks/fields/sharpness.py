"""Sharpness profile (best single-feature KS per class pair) for every dataset with filter comparators. Computed on training data only, before accuracy."""
import sys, json, numpy as np; sys.path.insert(0, 'benchmarks/fields'); sys.path.insert(0, 'benchmarks/hsi'); sys.path.insert(0, 'benchmarks/qubit')
from data import *
out = {}
rng = np.random.default_rng(0)
for k, (tr, te) in enumerate(GAS_SPLITS):
    Xs, ys, _, _ = gas_split(tr, te); Xs, ys = sample(Xs, ys, 300, rng); s, b = sharp_share(Xs, ys); out[f'gas|{k}'] = dict(S=s, best=b.tolist())
for k in range(3):
    Xs, ys, _, _ = har_split(k); Xs, ys = sample(Xs, ys, 300, rng); s, b = sharp_share(Xs, ys); out[f'har|{k}'] = dict(S=s, best=b.tolist())
import run_hsi as H
for name in H.SETS:
    cube, gt = H.load(name); black, white = H.masks(gt, 0); ys = gt[black]; Xs = cube[black]
    ok = [c for c in np.unique(gt) if c != 0 and (ys == c).sum() >= 20 and (gt[white] == c).sum() >= 20]
    Xs, ys = Xs[np.isin(ys, ok)], ys[np.isin(ys, ok)]; Xs, ys = H.sample(Xs, ys, 300, np.random.default_rng(0))
    s, b = sharp_share(Xs, ys); out[f'{name}|0'] = dict(S=s, best=b.tolist())
import run_qubit as Q
for sc in 'AB':
    Xs, ys = Q.make(sc, 300, np.random.default_rng(1000 + (0 if sc == 'A' else 50))); s, b = sharp_share(Xs, ys); out[f'qubit_{sc}|0'] = dict(S=s, best=b.tolist())
json.dump(out, open('benchmarks/fields/sharpness.json', 'w'))
for k, v in out.items(): print(k, round(v['S'], 3), 'median best D', round(float(np.median(v['best'])), 3))
