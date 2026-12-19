"""Diagnostic, no data needed: the two rules behind FlowKit's CD45+ undercount (FLOWKIT_CLIPPING.md, correction).

1. FlowKit's FlowJo biex (WSPBiexTransform) sets every value outside its lookup table to the table's end; gate
   vertices go through the same transform, so a vertex stored far past the top lands where off-scale events land.
2. FlowUtils' points_in_polygon (a winding number) keeps points on a left or bottom edge and leaves out points on a
   right or top edge. FlowKit's rectangle gates do the same (>= min, < max).

  <flowkit python> -I -B edge_rule.py
"""
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import flowkit as fk  # noqa: E402
import flowutils  # noqa: E402
from flowutils import gating  # noqa: E402

print(f"FlowKit {fk.__version__}, FlowUtils {flowutils.__version__}")

print("\n== 1. The biex lookup table's range, and values past it")
for exp, (neg, width, pos, top) in {3: (0, -1, 4, 1e7), 4: (0, -1, 2.1, 1e5), 5: (0, -1000, 4, 1e5)}.items():
    xf = fk.transforms.WSPBiexTransform(negative=neg, width=width, positive=pos, max_value=top)
    xs = xf._lut_func.x
    print(f"experiment {exp}: {xf!r}: table covers [{xs[0]:.1f}, {xs[-1]:.1f}] -> [0, 4096]")
xf = fk.transforms.WSPBiexTransform(negative=0, width=-1, positive=2.1, max_value=100000)
print("experiment 4 setting: events at 200,000 and 1,000,000 and a vertex at 24,653,129 ->",
      xf.apply(np.array([[2e5], [1e6], [24653129.0]])).ravel())

print("\n== 2. Points on the edges of a unit square: left, right, bottom, top")
on_edges = np.array([[0, .5], [1, .5], [.5, 0], [.5, 1]])
for name, sq in (("polygon, counter-clockwise", [[0, 0], [1, 0], [1, 1], [0, 1]]),
                 ("polygon, clockwise", [[0, 0], [0, 1], [1, 1], [1, 0]])):
    print(f"{name}: {gating.points_in_polygon(np.array(sq, float), on_edges)}")
rect = fk.gates.RectangleGate("square", [fk.Dimension("x", range_min=0, range_max=1),
                                         fk.Dimension("y", range_min=0, range_max=1)])
print(f"rectangle gate: {rect.apply(pd.DataFrame(on_edges, columns=['x', 'y']))}")

print("\n== 3. The CD45+ gate (experiment 4 setting), CD45 on x through the biex, SSC-A on y left raw")
raw = np.array([[24766., -555609.], [22288., 827967.], [24766., 4248775.], [4595556., 4281458.],
                [8466935., 1165690.], [24653129., -206992.], [671454., -533821.], [37834., -1721299.]])
ev = np.array([[50000., 1e6], [2e5, 1e6], [1e6, 1e6], [2e5, 3e6]])


def clipped(v):
    return xf.apply(v.reshape(-1, 1)).ravel()


def continued(v):
    """The same biex continued past the table's top as a logarithm with the table's end slope."""
    xs, ys = xf._lut_func.x, xf._lut_func.y
    out, up = clipped(v), v > xs[-1]
    out[up] = ys[-1] + (ys[-1] - ys[-2]) / np.log(xs[-1] / xs[-2]) * np.log(v[up] / xs[-1])
    return out


print("events at CD45 50,000, 200,000, 1,000,000, 200,000:")
for label, fv, fe in (("vertices and events clipped (FlowKit)", clipped, clipped),
                      ("vertices and events continued", continued, continued),
                      ("events clipped, vertices continued", continued, clipped)):
    inside = gating.points_in_polygon(np.column_stack([fv(raw[:, 0]), raw[:, 1]]),
                                      np.column_stack([fe(ev[:, 0]), ev[:, 1]]))
    print(f"  {label}: {inside}")
