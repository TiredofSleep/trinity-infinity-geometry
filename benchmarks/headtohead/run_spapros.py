import sys, json, os, time, warnings; warnings.filterwarnings("ignore")
import numpy as np
np.in1d = np.isin
import spapros as sp
from prep import load, fold
jobs = [('human', d, 16) for d in ('human1','human2','human3','human4')] + [('mouse', d, 16) for d in ('mouse1','mouse2')] + [('human', d, n) for n in (8, 24) for d in ('human1','human2','human3','human4')]
out = 'spapros_sel.json'; done = json.load(open(out)) if os.path.exists(out) else {}
cache = {}
for sp_, d, n in jobs:
    key = f'{sp_}|{d}|{n}'
    if key in done: continue
    if sp_ not in cache: cache[sp_] = load(sp_)
    tr, _ = fold(cache[sp_], d)
    t = time.time()
    s = sp.se.ProbesetSelector(tr, n=n, celltype_key='celltype', verbosity=0, save_dir=None, n_jobs=2)
    s.select_probeset()
    ps = s.probeset
    done[key] = dict(sel=list(ps.index[ps.selection]), rank=ps['rank'].dropna().sort_values().index.tolist()[:60] if 'rank' in ps else None, sec=time.time()-t)
    json.dump(done, open(out, 'w')); print(key, round(time.time()-t), flush=True)
