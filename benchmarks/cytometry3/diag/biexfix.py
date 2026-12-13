"""Diagnostic patch (not used by the registered scripts): FlowKit 1.3.2's FlowJo biex (WSPBiexTransform) sets every
value outside its lookup table to the table's end, for events and for gate vertices alike. This continues it instead:
  top     as a logarithm with the table's slope at its top;
  bottom  by BIEX_BOTTOM: clip (as FlowKit), odd (mirrored, y(-x) = 2 y0 - y(x), when the table starts at 0; else a
          logarithm in |x| with the table's slope at its bottom) or linear (the table's slope at its bottom).
Imported after flowkit, it replaces WSPBiexTransform.apply for the whole process.
"""
import os

import numpy as np
from flowkit._models.transforms import _wsp_transforms as WT

MODE = os.environ.get("BIEX_BOTTOM", "clip")
_orig = WT.WSPBiexTransform.apply


def apply(self, events):
    ev = np.asarray(events, dtype=float)
    out = np.asarray(_orig(self, ev), dtype=float)
    xs, ys = self._lut_func.x, self._lut_func.y
    hi = ev > xs[-1]
    if hi.any():
        s = (ys[-1] - ys[-2]) / np.log(xs[-1] / xs[-2])
        out[hi] = ys[-1] + s * np.log(ev[hi] / xs[-1])
    lo = ev < xs[0]
    if lo.any() and MODE != "clip":
        if MODE == "linear":
            out[lo] = ys[0] + (ys[1] - ys[0]) / (xs[1] - xs[0]) * (ev[lo] - xs[0])
        elif xs[0] == 0:
            out[lo] = 2 * ys[0] - np.asarray(apply(self, -ev[lo]), dtype=float)
        else:
            s0 = (ys[1] - ys[0]) / np.log(xs[0] / xs[1])
            out[lo] = ys[0] - s0 * np.log(ev[lo] / xs[0])
    return out


WT.WSPBiexTransform.apply = apply
print(f"biexfix: top continued as a logarithm; bottom: {MODE}", flush=True)
