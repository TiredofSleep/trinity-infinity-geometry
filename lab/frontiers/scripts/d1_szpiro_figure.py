"""Figure for d1_posthoc_szpiro2.py (exploratory): the shape effect against Szpiro's ratio, by conductor range, and the
two pooled tables. Reads the npz and the printed output of that script.
Usage: python d1_szpiro_figure.py SZPIRO2.npz SZPIRO2_OUTPUT.txt OUT.png
"""
import re
import sys

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, INK2, GRID, AXIS, SURF = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
SLOT = {"S": "#257de0", "F": "#f47230", "C": "#00b894"}          # the reference palette's first three slots, in order
NAME = {"S": "Set S: conductors 10,000–99,999", "F": "Set F: 100,000–199,999 (first look)",
        "C": "Set C: 200,000–499,999 (held out)"}
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": AXIS,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": SURF,
                     "figure.facecolor": SURF, "axes.spines.top": False, "axes.spines.right": False})

Z = np.load(sys.argv[1])
bins, sets = Z["bins"], Z["set"]
text = open(sys.argv[2], encoding="utf-8").read()
steps = re.findall(r"\|Delta\|/N (= \d+|in \d+-\d+|>= \d+)[^\n]*?n\s+(\d+)\s+pooled ratio ([-+]\d+\.\d+) \+- (\d+\.\d+)", text)
pooled = text.split(" pooled over the sets (inverse-variance weights)")[1]
grp = {k: re.search(re.escape(k) + r"\s+n\s+(\d+)\s+ratio ([-+]\d+\.\d+) \+- (\d+\.\d+)", pooled)
       for k in ("G0: both generators on the identity component everywhere",
                 "G1: a generator off the identity component somewhere")}
pP = re.search(r"set P \(all sigma = 1\)\s+n\s+(\d+)\s+ratio ([-+]\d+\.\d+) \+- (\d+\.\d+)", text)
s1 = steps[0]

fig = plt.figure(figsize=(11, 7.4))
gs = fig.add_gridspec(2, 6, height_ratios=[1, 0.9], hspace=0.55, wspace=0.9)
top = [fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3)]


def frame(ax, ylim=(-4.6, 5.2), label=False):
    ax.set_ylim(*ylim)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for y, lab in ((0, "no effect"), (1, "its size on\nall of set C")):
        ax.axhline(y, color=INK2, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1)
        if label:                                    # named once per row, outside the rightmost panel
            ax.text(1.02, y, lab, transform=ax.get_yaxis_transform(), va="bottom" if y else "top", ha="left",
                    fontsize=7.5, color=INK2, clip_on=False)


for ax, k in zip(top, ("S", "F", "C")):
    b = bins[sets == k]
    frame(ax, label=(k == "C"))
    one, up = b[b[:, 0] == 0], b[b[:, 0] > 0]
    ax.errorbar(up[:, 0], up[:, 2], yerr=up[:, 3], fmt="o", color=SLOT[k], ms=5.5, elinewidth=1.0, capsize=0,
                mec=SURF, mew=1.0, zorder=3)
    ax.errorbar(one[:, 0], one[:, 2], yerr=one[:, 3], fmt="o", color=SLOT[k], ms=5.5, elinewidth=1.0, capsize=0,
                mfc=SURF, mec=SLOT[k], mew=1.5, zorder=3)
    ax.annotate("ratio exactly 1", (one[0, 0], one[0, 2]), xytext=(8, -2), textcoords="offset points", fontsize=7.5,
                color=INK, va="center")
    ax.set_xlim(-0.15, 3.0)
    ax.set_title(NAME[k], fontsize=9, color=INK, loc="left")
    ax.set_xlabel("Szpiro's ratio − 1 (median of each bin)")
top[0].set_ylabel("shape effect, as a multiple of\nits size on all of set C")

ax = fig.add_subplot(gs[1, 0:3])
frame(ax, (-7.6, 6.2))
lab = ["1", "2", "3", "4", "5–9", "10–31", "32–255", "≥ 256"]
r = np.array([float(s[2]) for s in steps])
e = np.array([float(s[3]) for s in steps])
ax.errorbar(np.arange(len(r)), r, yerr=e, fmt="o", color=INK, ms=5.5, elinewidth=1.0, capsize=0, mec=SURF, mew=1.0,
            zorder=3)
ax.set_xticks(np.arange(len(r)), lab)
ax.set_xlim(-0.5, len(r) - 0.5)
ax.set_xlabel("|Δ| / N  (1 means Szpiro's ratio exactly 1)")
ax.set_ylabel("shape effect, as a multiple of\nits size on all of set C")
ax.set_title("The smallest steps above ratio 1, sets S, F and C pooled", fontsize=9, color=INK, loc="left")

ax = fig.add_subplot(gs[1, 3:6])
frame(ax, (-7.6, 6.2), label=True)
rows = [("ratio exactly 1:\nsets S, F, C", float(s1[2]), float(s1[3]), int(s1[1])),
        ("ratio exactly 1:\nprime set P", float(pP.group(2)), float(pP.group(3)), int(pP.group(1))),
        ("above 1: both\ngenerators on the\nidentity component\nat every bad prime",
         float(grp["G0: both generators on the identity component everywhere"].group(2)),
         float(grp["G0: both generators on the identity component everywhere"].group(3)),
         int(grp["G0: both generators on the identity component everywhere"].group(1))),
        ("above 1: a\ngenerator off it\nsomewhere",
         float(grp["G1: a generator off the identity component somewhere"].group(2)),
         float(grp["G1: a generator off the identity component somewhere"].group(3)),
         int(grp["G1: a generator off the identity component somewhere"].group(1)))]
x = np.arange(len(rows))
ax.errorbar(x, [t[1] for t in rows], yerr=[t[2] for t in rows], fmt="o", color=INK, ms=5.5, elinewidth=1.0,
            capsize=0, mec=SURF, mew=1.0, zorder=3)
for i, (xi, t) in enumerate(zip(x, rows)):
    last = i == len(rows) - 1
    ax.annotate(f"{t[1]:+.2f} ± {t[2]:.2f}\nn = {t[3]:,}", (xi, t[1] + (t[2] if last else 0)),
                xytext=(0, 8) if last else (9, 0), textcoords="offset points", ha="center" if last else "left",
                va="bottom" if last else "center", fontsize=7.5, color=INK)
ax.set_xticks(x, [t[0] for t in rows], fontsize=7.5)
ax.set_xlim(-0.5, len(rows) - 0.5)
ax.set_title("Where the generators sit (every point is on it at ratio 1)", fontsize=9, color=INK, loc="left")

fig.suptitle("The lattice-shape effect against Szpiro's ratio (exploratory, on opened data; decides nothing)",
             x=0.06, ha="left", fontsize=11, color=INK)
fig.text(0.06, 0.005, "Each point: the registered no-bins S1 slope (log y | conductor, regulator) for the curves in "
         "the bin, projected on a fixed curve and divided by the value for all of set C. Bars: ±1 sd from 2,000 "
         "residual permutations.\nSzpiro's ratio − 1 = log(|Δ|/N) / log N takes only the values log m / log N for "
         "whole m; the first step above 1 is about 0.05–0.06. Pooled values use inverse-variance weights.",
         fontsize=7.5, color=INK2, ha="left", va="bottom")
fig.subplots_adjust(left=0.08, right=0.88, top=0.9, bottom=0.12)
fig.savefig(sys.argv[3], dpi=150)
print("saved")
