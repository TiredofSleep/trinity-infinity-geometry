"""Diagnostic: per ALS workspace (experiments 3-5), the biex settings, the range of FlowKit's lookup table, and how many
polygon vertex coordinates on fluorescence (biex) dimensions fall above its top or below its bottom, by gate.

  <flowkit python> -I -B vertex_scan.py <dir holding workspaces.py> <workspace dir>
"""
import collections
import os
import sys

sys.path.insert(0, sys.argv[1])
import workspaces as W  # noqa: E402
from flowkit._models.transforms._wsp_transforms import WSPBiexTransform  # noqa: E402


def value(c):
    return float(next(x for k, x in c.attrib.items() if W.local(k) == "value"))


def main():
    for e in (3, 4, 5):
        root = W.load(os.path.join(sys.argv[2], f"n{e}_Spectral.wsp"))
        smp = next(el for el in root.iter() if W.local(el.tag) == "Sample")
        biex = set()
        for tr in smp:
            if W.local(tr.tag) == "Transformations":
                for t in tr:
                    if W.local(t.tag) == "biex":
                        a = {W.local(k): v for k, v in t.attrib.items()}
                        biex.add((a["neg"], a["width"], a["pos"], a["maxRange"]))
        assert len(biex) == 1, biex
        neg, width, pos, top = (float(v) for v in biex.pop())
        t = WSPBiexTransform(negative=neg, width=width, positive=pos, max_value=top)
        xs, ys = t._lut_func.x, t._lut_func.y
        n = 0
        above, below = collections.Counter(), collections.Counter()
        for pop in smp.iter():
            if W.local(pop.tag) != "Population":
                continue
            gates = [c for c in pop if W.local(c.tag) == "Gate"]
            if not gates:
                continue
            gate = list(gates[0])[0]
            dims = [next(v for k, v in d.attrib.items() if W.local(k) == "name")
                    for d in gate.iter() if W.local(d.tag) == "fcs-dimension"]
            verts = [[value(c) for c in vx if W.local(c.tag) == "coordinate"]
                     for vx in gate.iter() if W.local(vx.tag) == "vertex"]
            for i, d in enumerate(dims):
                if d.startswith("Comp-"):
                    vals = [v[i] for v in verts if len(v) > i]
                    n += len(vals)
                    above[pop.attrib["name"].strip()] += sum(v > xs[-1] for v in vals)
                    below[pop.attrib["name"].strip()] += sum(v < xs[0] for v in vals)
        print(f"experiment {e}: biex neg {neg:g}, width {width:g}, pos {pos:g}, top {top:g}; FlowKit's table covers "
              f"[{xs[0]:.1f}, {xs[-1]:.1f}] -> [{ys[0]:.0f}, {ys[-1]:.0f}]; {n} vertex coordinates on biex dimensions: "
              f"{sum(above.values())} above the top, {sum(below.values())} below the bottom")
        print("   above: " + ", ".join(f"{g} {c}" for g, c in above.most_common() if c))
        print("   below: " + ", ".join(f"{g} {c}" for g, c in below.most_common() if c))


if __name__ == "__main__":
    main()
