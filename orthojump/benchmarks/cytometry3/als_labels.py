"""The label rule of amendment A1 (PREREG_2026-12-13_size_switch.md): one label per cell from the experts' gates.
numpy only, so that the FlowKit environment (label_als.py) and the smoke test share one copy.
  - the label tree: the gates all five workspaces share (the "Memory" branch of experiments 3-5 is not used);
  - a cell's label is the end-point gate (leaf) that holds it;
  - doublet leaves (the CD3+ CD19+ quadrant, B:NK, M:B, T:M) are not labels, and their cells are dropped;
  - the six leaves under TCRgd+ form one population, "gd T";
  - where splits cross, precedence goes to MAIT, then gd T, then Tregs;
  - cells in no leaf, or in two of the remaining populations, are dropped.
Amendment A3 (after the count check, FLOWKIT_CLIPPING.md): eight populations are dropped. A1's rule still runs over all
30 populations first; a cell whose label is a dropped population then gets no label, so that the 22 remaining classes
mean what they meant under A1 (nothing is merged into a parent gate). The count check covers the gates on the paths of
the kept populations and of the doublet leaves.
Gate paths are tuples of gate names as FlowJo stores them (no "root"); label names come from workspaces.label_of.
"""
import numpy as np

from workspaces import label_of

PRECEDENCE = ("MAIT", "gd T", "Tregs")
A3_DROPPED = ("Ab Secreting", "CD4+,CCR6+ / CCR4+,CXCR3+", "CD4+,CCR6+ / CCR4-, CXCR3-", "CD4+,CCR6+ / Th1*",
              "CD4+,CCR6+ / Th17", "MAIT", "Other B", "Tregs")


def label_tree(paths):
    """the label tree's gates and its leaves (sorted), from one sample's gate paths."""
    tree = sorted(q for q in paths if "Memory" not in q)
    tset = set(tree)
    leaves = [q for q in tree if not any(len(c) == len(q) + 1 and c[:-1] == q for c in tset)]
    return tree, leaves


def populations(leaves):
    """the labels the rule can give, sorted: one per leaf, the six gd T leaves merged, doublets left out."""
    return sorted({label_of(q) for q in leaves} - {None})


def assign(members, within=None):
    """members: {leaf path: bool array over the events}. Returns the labels (object array, "" where dropped) and the
    counts of dropped events: doublet, none (in no leaf), two (in two of the remaining populations); with `within` (a
    bool array, e.g. the CD45+ gate), also how many events in it fell in no leaf."""
    leaves = sorted(members)
    n = len(members[leaves[0]])
    doublet = np.zeros(n, bool)
    by_label = {}
    for q in leaves:
        name = label_of(q)
        if name is None:
            doublet |= members[q]
        else:
            by_label.setdefault(name, np.zeros(n, bool))
            by_label[name] |= members[q]
    lab = np.full(n, "", dtype=object)
    taken = doublet.copy()
    for name in PRECEDENCE:
        m = by_label[name] & ~taken
        lab[m] = name
        taken |= m
    rest = sorted(nm for nm in by_label if nm not in PRECEDENCE)
    cnt = np.zeros(n, np.int16)
    for nm in rest:
        cnt += by_label[nm] & ~taken
    for nm in rest:
        lab[by_label[nm] & ~taken & (cnt == 1)] = nm
    free = ~taken
    out = dict(doublet=int(doublet.sum()), none=int((free & (cnt == 0)).sum()), two=int((free & (cnt >= 2)).sum()))
    if within is not None:
        out["none_within"] = int((free & (cnt == 0) & within).sum())
    return lab, out


def kept(pops):
    """A3: the populations that stay, in the order given."""
    return [p for p in pops if p not in A3_DROPPED]


def checked(tree, leaves):
    """A3: the gates the count check covers, every gate on the path of a doublet leaf or of a kept population's leaf
    (the others lead only to dropped populations)."""
    on = set()
    for q in leaves:
        if label_of(q) not in A3_DROPPED:
            on.update(q[:i] for i in range(1, len(q) + 1))
    return [q for q in tree if q in on]


def exclude(lab, members):
    """A3: cells whose A1 label is a dropped population get no label; they are not given another class. Returns the
    labels and two counts: cells excluded, and how many of those were also in a kept population's leaf."""
    gone = np.isin(lab.astype(str), A3_DROPPED)
    out = lab.copy()
    out[gone] = ""
    in_kept = np.zeros(len(lab), bool)
    for q, m in members.items():
        if label_of(q) is not None and label_of(q) not in A3_DROPPED:
            in_kept |= m
    return out, dict(excluded=int(gone.sum()), excluded_in_kept_leaf=int((gone & in_kept).sum()))
