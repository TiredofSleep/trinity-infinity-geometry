"""Diagnostic: for each run of the count check (label_als.json files), every miss by gate, and the populations whose
label-tree path holds a missed gate in any sample (those whose labels the check does not vouch for).

  python -I -B survivors.py <dir holding als_labels.py and workspaces.py> <workspace dir> NAME=run.json ...
"""
import collections
import json
import os
import sys

sys.path.insert(0, sys.argv[1])
import als_labels as A  # noqa: E402
import workspaces as W  # noqa: E402


def main():
    tree, leaves = A.label_tree(list(W.samples(os.path.join(sys.argv[2], "n3_Spectral.wsp"))[0][1]))
    pops = A.populations(leaves)
    for arg in sys.argv[3:]:
        name, path = arg.split("=", 1)
        J = json.load(open(path, encoding="utf-8"))
        by = collections.defaultdict(list)
        missed = set()
        for sample, s in J["samples"].items():
            for m in s["misses"]:
                q = tuple(x.strip() for x in m["gate"].split(" / "))
                missed.add(q)
                fj = m.get("flowjo")
                by[q[-1]].append(f"e{s['experiment']} {sample.split()[1]}: {m['flowkit']} vs {fj}"
                                 + (f" ({100 * (m['flowkit'] - fj) / max(1, fj):+.1f}%)" if fj is not None else ""))
        bad = {W.label_of(q) or "(a doublet gate)" for q in leaves
               if any(tuple(x.strip() for x in q[:i]) in missed for i in range(1, len(q) + 1))}
        n = sum(len(s["misses"]) for s in J["samples"].values())
        print(f"{name}: {n} misses in {sum(1 for s in J['samples'].values() if s['misses'])} of "
              f"{len(J['samples'])} samples; populations with a missed gate on the path: "
              f"{len(bad - {'(a doublet gate)'})} -> {len([p for p in pops if p not in bad])} kept")
        print("   not vouched for: " + ", ".join(sorted(bad)))
        if n <= 60:
            for g, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
                print(f"   {g} ({len(v)}): " + "; ".join(v))


if __name__ == "__main__":
    main()
