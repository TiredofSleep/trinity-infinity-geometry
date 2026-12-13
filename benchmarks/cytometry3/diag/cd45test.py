"""Diagnostic (no labels used): one sample's CD45+ gate evaluated (a) through FlowKit's biex, which clips values outside
its lookup table, and (b) through the same biex continued past its top as a logarithm, beside FlowJo's stored count.

  <flowkit python> -I -B cd45test.py <workspace.wsp> <file.fcs> <dir holding label_als.py and workspaces.py>
"""
import os
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[3])
import flowkit as fk  # noqa: E402
from flowutils import gating  # noqa: E402

import label_als as LA  # noqa: E402
import workspaces as W  # noqa: E402

GATE = "cd45+, SSC-A subset"


def raw_gate(wsp_path, name):
    """FlowJo's count and the raw (untransformed) vertices of GATE for one sample, read from the workspace."""
    for smp in W.load(wsp_path).iter():
        if W.local(smp.tag) != "Sample":
            continue
        nodes = [c for c in smp.iter() if W.local(c.tag) == "SampleNode"]
        if not nodes or nodes[0].attrib.get("name") != name:
            continue
        for pop in smp.iter():
            if W.local(pop.tag) == "Population" and pop.attrib.get("name", "").strip() == GATE:
                g = [c for c in pop if W.local(c.tag) == "Gate"][0]
                v = [[float(next(x for k, x in c.attrib.items() if W.local(k) == "value"))
                      for c in vx if W.local(c.tag) == "coordinate"]
                     for vx in g.iter() if W.local(vx.tag) == "vertex"]
                return int(pop.attrib["count"]), np.array(v)
    raise KeyError(name)


def main():
    wsp_path, fcs = sys.argv[1], sys.argv[2]
    name = os.path.basename(fcs)
    ws = fk.Workspace(wsp_path, fcs_samples=[fcs], filename_as_id=True)
    ws.analyze_samples(sample_id=name, use_mp=False)
    gr = ws.get_gating_results(name)
    row = next(r for _, r in gr.report.iterrows() if str(r["gate_name"]).strip() == GATE)
    par = LA.norm(row["gate_path"])
    parent = LA.membership(gr, par[-1], tuple(["root"] + list(par[:-1])))
    fk_in = LA.membership(gr, row["gate_name"], row["gate_path"])
    gs = ws.get_gating_strategy(name)
    gate = gs.get_gate(row["gate_name"], gate_path=row["gate_path"])
    xf = {d.id: gs.get_transform(d.transformation_ref) for d in gate.dimensions}
    s = ws.get_sample(name)
    s.apply_compensation(ws.get_comp_matrix(name))
    E, lab = s.get_events(source="comp"), list(s.pnn_labels)
    x, y = E[parent, lab.index("PE-Dazzle594-A")], E[parent, lab.index("SSC-A")]
    bx, ty = xf["PE-Dazzle594-A"], xf["SSC-A"]
    fj, raw = raw_gate(wsp_path, name)
    print(f"{name}: CD45 transform {bx!r}")
    print(f"  raw vertices: {np.round(raw, 0).tolist()}")
    print(f"  the same in FlowKit's display space: {np.round(np.array(gate.vertices, float), 1).tolist()}")
    hi = x > bx.max_value
    print(f"  parent {int(parent.sum())}; FlowKit CD45+ {int(fk_in.sum())}; FlowJo {fj}; "
          f"parent events above the transform's top ({bx.max_value:g}): {int(hi.sum())}")

    def clipped(v):
        return bx.apply(v.reshape(-1, 1)).ravel()

    def continued(v):
        xs, ys = bx._lut_func.x, bx._lut_func.y
        out, up = clipped(v), v > xs[-1]
        out[up] = ys[-1] + (ys[-1] - ys[-2]) / np.log(xs[-1] / xs[-2]) * np.log(v[up] / xs[-1])
        return out

    def lin(v):
        return ty.apply(v.reshape(-1, 1)).ravel()

    for label, f in (("clipped (FlowKit)", clipped), ("continued past the top", continued)):
        inside = gating.points_in_polygon(np.column_stack([f(raw[:, 0]), lin(raw[:, 1])]),
                                          np.column_stack([f(x), lin(y)]))
        print(f"  {label}: CD45+ {int(inside.sum())} (FlowJo {fj}; {int(inside.sum()) - fj:+d}); "
              f"above the top: {int(inside[hi].sum())} of {int(hi.sum())} inside; "
              f"same membership as FlowKit's: {100 * float((inside == fk_in[parent]).mean()):.2f}%")


if __name__ == "__main__":
    main()
