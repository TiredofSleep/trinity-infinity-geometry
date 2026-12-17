"""AFTER THE RUN, NOT REGISTERED (written 12 December 2026, after the Outcome of PREREG_2026-12-11_human_spatial.md).
A reading aid, not a test: it decides nothing.

It replays frozen's greedy (ProofPanel.greedy, the 16-gene panel) on every fold, on the selection subsample the panels
were chosen on, and checks that the replay picks exactly the committed panel. At every pick it splits the chosen gene's
gain into first-cut and second-cut credit (phase 1) or reports the halving gain (phase 2). It also reports the largest
first-cut gain any gene could get from the items of "unsplit" pairs (pairs whose best gene has D < delta; ProofPanel
lets that best gene cut them anyway, through its floor D >= min(delta, best D)).

  python -I human_after_gains.py plaque cah      (writes human_after_gains.log and human_after_gains.json)
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_lib as H  # noqa: E402

L = H.AL
L.low_priority()
import numpy as np  # noqa: E402

from orthojump import ProofPanel  # noqa: E402

N = 16


def main():
    names = sys.argv[1:]
    assert names and all(n in H.DATASETS for n in names)
    P = json.load(open(os.path.join(HERE, "human_panels.json")))
    out, res = [], {}
    say = out.append
    say("AFTER THE RUN, NOT REGISTERED: frozen's 16-gene greedy replayed, gains split by kind")
    for name in names:
        a, _ = H.load(name, None, lambda s: None)
        for f, (itr, ite) in enumerate(H.folds(name, a)):
            key = f"{name}|{f}"
            tr, te, types = H.fold_data(a, itr, ite)
            sub = L.subsample(tr)
            assert len(sub) == P[key]["n_sub"]
            X = np.ascontiguousarray(L.dense(tr.X[sub]).astype(np.float32))
            y = tr.obs.celltype.astype(str).values[sub]
            genes = list(tr.var_names)
            pp = ProofPanel(X, y, genes, delta=L.DELTA)
            K = len(pp.classes)
            sizes = [int((y == c).sum()) for c in pp.classes]
            # item -> ordered pair (a, b), in the order ProofPanel builds its columns
            pa, pb = [], []
            for ai in range(K):
                for bi in range(K):
                    if ai != bi:
                        pa += [ai] * sizes[ai]
                        pb += [bi] * sizes[ai]
            pa, pb = np.array(pa), np.array(pb)
            best = {(ai, bi): float(pp.sharp[(pp.classes[ai], pp.classes[bi])].max())
                    for ai in range(K) for bi in range(K) if ai != bi}
            unsplit_item = np.array([best[(i, j)] < L.DELTA for i, j in zip(pa, pb)])
            Cf, w, W = pp.C.astype(np.float32), pp.w, pp.w.sum()
            cnt, ch, geo, steps = np.zeros(pp.C.shape[1]), [], False, []
            for _ in range(N):
                first = Cf @ (w * (cnt == 0)).astype(np.float32)
                second = Cf @ (w * 0.5 * (cnt == 1)).astype(np.float32)
                avail_u = Cf @ (w * ((cnt == 0) & unsplit_item)).astype(np.float32)
                if not geo:                    # exactly as ProofPanel.greedy computes it (one float32 product)
                    gain = Cf @ (w * np.where(cnt == 0, 1.0, np.where(cnt == 1, 0.5, 0.0))).astype(np.float32)
                    gain[ch] = -1
                    if gain.max() < 0.01 * W:
                        geo = True
                if geo:
                    gain = Cf @ (w * 0.5 ** cnt).astype(np.float32)
                    gain[ch] = -1
                g = int(gain.argmax())
                avail_u[ch] = -1
                steps.append(dict(gene=genes[g], phase=2 if geo else 1, gain=float(gain[g]), first=float(first[g]),
                                  second=float(second[g]), best_unsplit_first=float(avail_u.max()),
                                  best_unsplit_gene=genes[int(avail_u.argmax())]))
                ch.append(g)
                cnt += pp.C[g]
            replay = [genes[g] for g in ch]
            assert replay == P[key]["panels"][str(N)]["frozen"], f"{key}: replay differs from the committed panel"
            n_unsplit = sum(1 for (i, j), b in best.items() if i < j and b < L.DELTA)
            say(f"\n{key}: replay matches the committed 16-gene panel; {K} classes, {n_unsplit} unsplit pairs; "
                f"total item weight {W:.0f} (one per ordered pair)")
            say("  pick  gene        phase   gain   first  second   best first-cut gain from unsplit pairs (gene)")
            for i, s in enumerate(steps, 1):
                say(f"  {i:4d}  {s['gene']:10s}  {s['phase']:5d}  {s['gain']:6.2f}  {s['first']:6.2f}  {s['second']:6.2f}"
                    f"   {s['best_unsplit_first']:6.2f} ({s['best_unsplit_gene']})")
            res[key] = dict(steps=steps, n_unsplit_pairs=n_unsplit, total_weight=float(W))
    with open(os.path.join(HERE, "human_after_gains.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    L.save_json(res, os.path.join(HERE, "human_after_gains.json"))
    print("\n".join(out))


if __name__ == "__main__":
    main()
