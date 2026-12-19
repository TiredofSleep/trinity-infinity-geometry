"""Diagnostic (no labels used): which of the CD45+ parent's bright cells FlowKit 1.3.2 keeps (FLOWKIT_CLIPPING.md,
correction). Splits the cells above the biex setting's top into those past the lookup table's top (clipped to the
table's end) and those between the two tops (not clipped), then evaluates the gate again with the biex continued past
the table's top, as in cd45test.py.

  <flowkit python> -I -B edge_check.py <workspace.wsp> <file.fcs> <benchmarks/cytometry3 dir>
"""
import os
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
if os.name == "nt":
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # below normal
wsp, fcs, c3dir = (os.path.abspath(a) for a in sys.argv[1:4])
sys.path.insert(0, os.path.join(c3dir, "diag"))
import cd45test as T  # noqa: E402  (puts sys.argv[3] on the path for label_als and workspaces)

CD45, SSC = "PE-Dazzle594-A", "SSC-A"


def main():
    name = os.path.basename(fcs)
    ws = T.fk.Workspace(wsp, fcs_samples=[fcs], filename_as_id=True)
    ws.analyze_samples(sample_id=name, use_mp=False)
    gr = ws.get_gating_results(name)
    row = next(r for _, r in gr.report.iterrows() if str(r["gate_name"]).strip() == T.GATE)
    par = T.LA.norm(row["gate_path"])
    parent = T.LA.membership(gr, par[-1], tuple(["root"] + list(par[:-1])))
    fk_in = T.LA.membership(gr, row["gate_name"], row["gate_path"])
    gs = ws.get_gating_strategy(name)
    gate = gs.get_gate(row["gate_name"], gate_path=row["gate_path"])
    xf = {d.id: gs.get_transform(d.transformation_ref) for d in gate.dimensions}
    bx, ty = xf[CD45], xf[SSC]
    s = ws.get_sample(name)
    s.apply_compensation(ws.get_comp_matrix(name))
    E, lab = s.get_events(source="comp"), list(s.pnn_labels)
    x, y = E[parent, lab.index(CD45)], E[parent, lab.index(SSC)]
    fj, raw = T.raw_gate(wsp, name)
    kept = fk_in[parent]

    xs, ys = bx._lut_func.x, bx._lut_func.y
    top = float(xs[-1])

    def continued(v):
        out, up = bx.apply(v.reshape(-1, 1)).ravel(), v > xs[-1]
        out[up] = ys[-1] + (ys[-1] - ys[-2]) / np.log(xs[-1] / xs[-2]) * np.log(v[up] / xs[-1])
        return out

    def lin(v):
        return ty.apply(v.reshape(-1, 1)).ravel()

    inside_c = T.gating.points_in_polygon(np.column_stack([continued(raw[:, 0]), lin(raw[:, 1])]),
                                          np.column_stack([continued(x), lin(y)]))
    above, clipped = x > bx.max_value, x > top
    between = above & ~clipped
    print(f"{name}: {bx!r}; table top {top:.1f}")
    print(f"  CD45+: FlowKit {int(fk_in.sum())}, biex continued {int(inside_c.sum())}, FlowJo {fj}")
    print(f"  above the setting's top ({bx.max_value:g}): {int(above.sum())}, FlowKit keeps {int(kept[above].sum())}")
    print(f"    past the table's top (clipped): {int(clipped.sum())}, FlowKit keeps {int(kept[clipped].sum())}, "
          f"inside with the biex continued {int(inside_c[clipped].sum())}")
    print(f"    between the two tops (not clipped): {int(between.sum())}, FlowKit keeps {int(kept[between].sum())}")
    print(f"  cells not clipped whose membership differs between FlowKit and the continued biex: "
          f"{int((kept[~clipped] != inside_c[~clipped]).sum())}")


if __name__ == "__main__":
    main()
