import json, collections, numpy as np
r = json.load(open('benchmarks/hsi/results.json'))
FILT = ['random', 'uniform', 'anova_f', 'mutual_info', 'mrmr']
for clf in ('svm', 'rf'):
    d = collections.defaultdict(list)
    for x in r:
        if x['clf'] == clf: d[(x['ds'], x['k'], x['method'])].append(x['bacc'])
    m = {k: np.mean(v) for k, v in d.items()}
    print(f'== {clf}')
    for k in (4, 6, 8, 12):
        for ds in ('indian_pines', 'salinas', 'pavia_u'):
            fl = {f: m[(ds, k, f)] for f in FILT if (ds, k, f) in m}
            bf = max(fl, key=fl.get); cc = m[(ds, k, 'cellcover')]; sf = m[(ds, k, 'sfs_lda')]
            print(f'k={k:2d} {ds:13s} cc={cc:.3f} best_filter={bf}:{fl[bf]:.3f} d={cc-fl[bf]:+.3f} sfs={sf:.3f} d_sfs={cc-sf:+.3f}')
    # paired per run deltas vs best filter, for spread
d = collections.defaultdict(dict)
for x in r:
    if x['clf'] == 'svm': d[(x['ds'], x['k'], x['offset'], x['swap'])][x['method']] = x['bacc']
for k in (4, 6, 8, 12):
    dl = [v['cellcover'] - max(v[f] for f in FILT) for kk, v in d.items() if kk[1] == k]
    ds = [v['cellcover'] - v['sfs_lda'] for kk, v in d.items() if kk[1] == k]
    print(f'k={k} per-run cc-best_filter mean {np.mean(dl):+.3f} sd {np.std(dl):.3f} wins {sum(x>0 for x in dl)}/{len(dl)} | cc-sfs {np.mean(ds):+.3f} sd {np.std(ds):.3f}')
for ds in ('indian_pines', 'salinas', 'pavia_u'):
    print(ds, 'all bands', round(np.mean([x['bacc'] for x in r if x['ds'] == ds and x['method'] == 'all_bands']), 3))
