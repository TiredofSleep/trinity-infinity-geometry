"""Write AUDITS_2026-12-16.md: one audit per drawn panel, from panel_audit.json, panel_audit_ref.json and panel_maps.py.

  python -I write_audits.py

Every number in the tables comes from the two results files. The notes under each panel were written by hand from
those numbers (the class shares of each margin were computed from the per-fold recalls in panel_audit.json).
"""
import collections
import itertools
import json
import os
import re
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from panel_maps import PANELS  # noqa: E402

T = json.load(open(os.path.join(HERE, "panel_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(HERE, "panel_audit_ref.json"), encoding="utf-8"))

NOTES = {
    "omip015": [
        "ProofPanel was behind on 7 of 8 donors. Most of the gap (0.012 of 0.016) is in Tregs: recall 0.931 for the "
        "published panel against 0.882 for ProofPanel's pick.",
        "The panel has CD25 and CD127, the usual surface pair for Tregs. ProofPanel's pick has CD25 in every fold and "
        "CD127 in none, and it spends three of its twelve channels on second clones of CD3, CD4 and CD8.",
        "The audit's best single swaps on the reference data would take out CD127 (3 of 8 folds), CD39 (3) or CD73 "
        "(2). On new donors the panel with CD127 sorted Tregs better than ProofPanel's pick without it, so here the "
        "coverage measure missed what CD127 adds.",
        "No ProofPanel pick of 2 to 12 markers came within 0.005 of the published panel.",
        "Not scored: activated T cells, the panel's second target, which have no Hao label.",
    ],
    "omip094": [
        "ProofPanel was behind on 7 of 8 donors. About half of the gap (0.006 of 0.013) came from the small \"other\" "
        "class, stem and progenitor cells and double-negative T cells (about 86 test cells per donor), which the "
        "published panel recognized better (recall 0.766 against 0.683). Most of the rest came from gdT and Treg.",
        "Under the gating tree, ProofPanel was ahead by 0.121, mostly in plasmablasts (recall 0.123 for the published "
        "panel against 0.812), CD14 monocytes (0.277 against 0.865) and myeloid DCs (0.557 against 0.900). The tree is "
        "a stand-in for manual gating (one threshold on one marker at a time, at most 6 levels, no light scatter), not "
        "the panel's own gating strategy.",
        "ProofPanel's pick holds both versions of the stacked CD8 channel (one with each CD8 clone) in every fold, "
        "besides second clones of CD4 and, in some folds, CD3.",
        "The certified share, 94.8%, sits just under AB1's 95% bar. AB1's call (\"fails\") was right under the gating "
        "tree and wrong under logistic regression.",
        "Not scored: ILC (132 cells, under the 200-cell rule); granulocytes, NKT and invariant NKT cells, and Bregs, "
        "which have no Hao label.",
    ],
    "hipc_t": [
        "CCR7 is not among Hao's antibodies, and the tube needs it to split central from effector memory. The gap is in "
        "those classes, above all CD8 TEM: recall 0.323 for the tube against 0.747 for ProofPanel's pick. This result "
        "measures the tube without CCR7 and says little about the tube as designed; the earlier HIPC audit left the "
        "tube out for this reason.",
        "ProofPanel's pick had CD45RA, CD45RO and CD244 in every fold. Its 4-marker pick (0.736) was already ahead of "
        "the 6-marker tube (0.668).",
        "Under the gating tree the two arms traded classes: ProofPanel's pick sorted CD4 TCM far better (0.688 against "
        "0.147) and CD4 TEM far worse (0.308 against 0.807).",
        "Finak et al. (2016) mark CD4 and CD8 central memory, CD8 effector memory and CD8 activated cells as "
        "unreliable for automated gating, with CCR7 measured.",
        "The audit's best single swap on the reference data, HLA-DR out and CD244 in (6 of 8 folds), drops the tube's "
        "activation marker. Activated cells are not scored here, so a lab would read it as a marker to add, not a "
        "swap.",
    ],
    "omip064": [
        "Level under logistic regression (-0.001, standard error 0.001; ProofPanel ahead on 3 of 8 donors). ProofPanel "
        "needed 19 of its 21 markers to come within 0.005 of the published panel.",
        "Under the gating tree ProofPanel was ahead by 0.079, and 0.065 of that came from the cells outside the named "
        "populations (\"other\": dendritic cells, stem and progenitor cells and double-negative T cells, about 534 "
        "test cells per donor). The published panel's tree put 8.5% of them in their own class, ProofPanel's 73.3%. "
        "The panel removes dendritic cells with CD33, which is not measurable here, and names no gate for them, so "
        "this part of the margin says little about the panel. It is also what made AB1's call (\"works\") wrong under "
        "the gating tree.",
        "Not measurable here: CD33, NKG2A, NKG2C, FceRIg and Ki-67, which serve the panel's NK-subset, adaptive-NK and "
        "proliferation readouts; Hao's labels do not test those readouts. ILC (132 cells) is under the 200-cell rule, "
        "so the panel's central population could not be scored.",
    ],
    "omip037": [
        "Ahead by the registered rule (+0.014), but by less than two standard errors (0.008), on 5 of 8 donors. Almost "
        "all of the gap is in CD4 T cells that are not Tregs: recall 0.831 against 0.912.",
        "In the reading used here, the panel has CD127 but not CD25. ProofPanel's pick has CD25 in every fold.",
        "ProofPanel's 6-marker pick (0.936) matched the 13-marker panel (0.936): 7 measurements saved.",
        "The audit's best single swap on the reference data is PD-1 out and CD25 in (5 of 8 folds), or CD127 out and "
        "CD25 in (3). PD-1 is one of the inhibitory receptors the panel exists to measure, so the useful reading is: "
        "add CD25.",
        "Not measurable here: CD160, the Va24 antibody (clone C15) and the CD1d tetramer, which serve the panel's "
        "inhibitory-receptor and iNKT readouts.",
    ],
    "scid_rte": [
        "CD62L is not among Hao's antibodies, and the tube needs it to split central from effector memory, and naive "
        "from terminally differentiated cells. The gains are in CD8 memory: TEM recall 0.426 for the tube against "
        "0.673, and TCM 0.512 against 0.758. This result measures the tube without CD62L.",
        "The tube sorted double-negative T cells (0.580 against 0.346) and CD4 naive cells (0.929 against 0.878) "
        "better.",
        "The audit's best single swap on the reference data takes out HLA-DR, the marker for the tube's activated T "
        "cells, which are not scored here.",
        "Recent thymic emigrants, the reason for CD31 in the tube, sit inside Hao's CD4 Naive label and are not scored "
        "on their own.",
    ],
}


def wrap(s):
    if len(s) <= 120 or s.lstrip().startswith("|"):
        return s
    m = re.match(r"^(\s*)([-*]|\d+\.)\s+", s)
    sub = " " * m.end() if m else ""
    return textwrap.fill(s, 120, subsequent_indent=sub, break_long_words=False, break_on_hyphens=False)


def f3(x):
    return f"{x:+.3f}"


def anchor(name):
    return re.sub(r"[^a-z0-9 -]", "", name.lower()).replace(" ", "-")


P = T["panels"]
keys = list(P)
out = [
    "# Six published blood panels on new donors (16 December 2026)", "",
    "Registered in [PREREG_2026-12-15_published_panels.md](PREREG_2026-12-15_published_panels.md), where the "
    "Outcome section scores every bet. The six panels were drawn at random from 40 that qualified "
    "([CANDIDATES_2026-12-15.md](CANDIDATES_2026-12-15.md)); their mapping tables are in "
    "[MAPPING_2026-12-16.md](MAPPING_2026-12-16.md). Reference data: Hao et al. 2021, Cell 184:3573 "
    "(https://doi.org/10.1016/j.cell.2021.04.048), CITE-seq of 161,764 blood cells from 8 donors with 228 antibodies.",
    "",
    "**What is measured.** One thing: how well each panel sorts the populations its publication names, on donors it "
    "has not seen, against ProofPanel's pick of the same number of antibodies. An audit never says a study's results "
    "are wrong. The panels do more than sort cells, and much of what they measure (activation, exhaustion, "
    "proliferation) is not scored here.",
    "",
    "**How to read it.**",
    "- Each panel and each ProofPanel pick is read three ways: by logistic regression (LR, which decides), by a random "
    "forest, and by a gating tree (one threshold on one marker at a time, at most 6 levels).",
    "- The score is balanced accuracy over the panel's populations plus \"other\" (the remaining cells). The margin is "
    "ProofPanel minus the published panel, as a mean over the 8 held-out donors: ahead at +0.01 or more, behind at "
    "-0.01 or less.",
    "- Where Hao has two clones of one marker, the published panel gets the combination that scores best on the "
    "training donors.",
    "- The certified share is a panel's coverage of the reference data, as a share of the most that any panel of its "
    "size could reach.",
    "",
    "## Summary", "",
    "| Panel | Antibodies | Published (LR) | ProofPanel (LR) | Margin (SE) | Donors ahead | Verdict | "
    "Certified share, published |",
    "|---|---|---|---|---|---|---|---|",
]
for k in keys:
    p, s = P[k], P[k]["summary"]
    m = s["mean_lr"]
    out.append(f"| [{p['name']}](#{anchor(p['name'])}) | {p['n']} | {m['published']:.3f} | {m['proofpanel']:.3f} | "
               f"{f3(s['margin_lr'])} ({s['se_lr']:.3f}) | {s['donors_ahead']} of 8 | **{s['verdict']}** | "
               f"{100 * s['cert_share']:.1f}% |")
tally = collections.Counter(P[k]["summary"]["verdict"] for k in keys)
out += ["", f"ProofPanel's same-size pick was ahead of {tally['ahead']} panels, level with {tally['level']} and behind "
        f"{tally['behind']}.", ""]

# ---------------------------------------------------------------- what the certificate predicted
rho = T["spearman_share_margin"]
shares = [P[k]["summary"]["cert_share"] for k in keys]
margins = [P[k]["summary"]["margin_lr"] for k in keys]


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0] * len(v)
    for j, i in enumerate(o):
        r[i] = j
    return r


rs, rm = ranks(shares), ranks(margins)
n6 = len(keys)


def sp(a, b):
    return 1 - 6 * sum((x - y) ** 2 for x, y in zip(a, b)) / (n6 * (n6 * n6 - 1))


obs = sp(rs, rm)
hits = sum(sp(rs, list(perm)) <= obs + 1e-12 for perm in itertools.permutations(range(n6)))
nperm = sum(1 for _ in itertools.permutations(range(n6)))
assert abs(obs - rho) < 1e-9
out += [
    "## What the certificate predicted", "",
    "Before any held-out number existed (commit 3a99faf), the author bet that the certificate could tell which panels "
    "work and which fail, \"even with their test methods\". \"Fails\" here means only that a same-size ProofPanel "
    "pick sorted the panel's populations better on new donors, by 0.01 or more.", "",
    "| Panel | Certified share | Predicted | LR: margin, outcome | Gating tree: margin, outcome |",
    "|---|---|---|---|---|",
]
for k in keys:
    p, s, pr = P[k], P[k]["summary"], R["panels"][k]["predictions"]
    ab = p["ab_scoring"]
    cell = []
    for reader, mk in (("lr", "margin_lr"), ("tree", "margin_tree")):
        a = ab[reader]
        cell.append(f"{f3(s[mk])}, {a['AB1_actual']}" + ("" if a["AB1_right"] else " (**wrong**)"))
    out.append(f"| {p['name']} | {100 * s['cert_share']:.1f}% | {pr['AB1']} | {cell[0]} | {cell[1]} |")
abr = T["ab_readers"]
wrong = {r: " and ".join(P[k]["name"] for k in keys if not P[k]["ab_scoring"][r]["AB1_right"]) for r in ("lr", "tree")}
assert all(abr[r]["AB1_wrong"] == 1 for r in ("lr", "tree"))
out += [
    "",
    f"- **AB1, the rule \"below 95% fails\": HELD.** It was wrong on one panel under each reader: {wrong['lr']} under "
    f"LR and {wrong['tree']} under the gating tree (the panel notes below say why). Under the gating tree a same-size "
    "pick was ahead on 5 of 6 panels, so calling every panel \"fails\" would have done as well there; under LR it was "
    "ahead on 3, and AB1 was right on 5 of 6.",
    f"- **The certificate ranked the panels.** Under LR, the lower a published panel's certified share, the more "
    f"ProofPanel's pick gained: Spearman {f3(rho)} over the six panels (bet R26, HELD). With six panels, a correlation "
    f"this strong comes up in {hits} of the {nperm} possible orderings (one-sided p = {hits / nperm:.3f}).",
    f"- **AB2, which population would be sorted worst: MISSED.** It was right on {abr['lr']['AB2_right']} of 6 panels "
    f"under LR and {abr['tree']['AB2_right']} of 6 under the gating tree (OMIP-015 and OMIP-037 both times), no better "
    "than the 2.0 that chance gives. In the two tubes missing a marker, the worst coverage was a 0.0% tie among five "
    "populations that included both of the worst-sorted ones, and the registered tie rule (fewer cells) chose a third.",
    "",
]

# ---------------------------------------------------------------- one section per panel
for k in keys:
    spec, p = PANELS[k], P[k]
    s, rp = p["summary"], R["panels"][k]
    cite = spec["citation"] if "doi.org/" + spec["doi"] in spec["citation"] else \
        f"{spec['citation']} https://doi.org/{spec['doi']}"
    out += [f"## {p['name']}", "", cite, ""]
    if spec.get("reading"):
        out += [f"**Reading.** {spec['reading']}", ""]
    if spec.get("purpose"):
        out += [f"**What it is for.** {spec['purpose']}", ""]
    srcs = spec.get("class_sources", {})
    out += ["**Populations scored** (the publication's population, then Hao's labels):", ""]
    for cls, labs in spec["classes"]:
        if cls not in p["named"]:
            out.append(f"- {cls}: not scored ({rp['dropped'].get(cls, 0)} cells, under the 200-cell rule).")
            continue
        out.append(f"- {cls}: {srcs.get(cls, cls)}. Hao: {', '.join(nm for _, nm in labs)}.")
    miss = [mk for mk, _ in spec.get("unmatched", [])]
    nch = len(spec["channels"])
    out += ["", f"**Measured here:** {nch} of {nch + len(miss)} channels"
            + (f"; not measurable: {', '.join(miss)}." if miss else ".")
            + (" Viability dyes are not counted." if spec.get("not_counted") else ""), ""]
    out += ["| Arm | LR | Random forest | Gating tree |", "|---|---|---|---|",
            f"| Published panel | {s['mean_lr']['published']:.3f} | {s['mean_rf']['published']:.3f} | "
            f"{s['mean_tree']['published']:.3f} |",
            f"| ProofPanel, same size | {s['mean_lr']['proofpanel']:.3f} | {s['mean_rf']['proofpanel']:.3f} | "
            f"{s['mean_tree']['proofpanel']:.3f} |",
            f"| mRMR, same size | {s['mean_lr']['mrmr']:.3f} | | |",
            f"| Random, same size (mean of 10) | {s['mean_lr']['random']:.3f} | | |",
            f"| **ProofPanel minus published** | **{f3(s['margin_lr'])}** | "
            f"{f3(s['mean_rf']['proofpanel'] - s['mean_rf']['published'])} | {f3(s['margin_tree'])} |", ""]
    pr = rp["predictions"]
    out += [f"- **Verdict (LR):** {s['verdict']}; standard error {s['se_lr']:.3f}; ProofPanel ahead on "
            f"{s['donors_ahead']} of 8 donors.",
            f"- **Certified share:** published panel {100 * s['cert_share']:.1f}%, ProofPanel's pick "
            f"{100 * s['pp_cert_share']:.1f}%. The published panel's worst-covered pair: {pr['AB2_pair'][0]} against "
            f"{pr['AB2_pair'][1]} ({100 * pr['AB2_coverage']:.1f}%).",
            f"- **Measurements saved:** {s['saved']}"
            + (f" (ProofPanel's {s['k_match']}-marker pick came within 0.005)." if s["saved"] else
               " (no smaller pick came within 0.005)."), ""]
    out += ["**Recall per population** (mean over the held-out donors):", "",
            "| Population | Published, LR | ProofPanel, LR | Published, tree | ProofPanel, tree |",
            "|---|---|---|---|---|"]
    rc = s["recall"]
    for t in p["named"]:
        vals = [rc[g].get(t) for g in ("published lr", "proofpanel lr", "published tree", "proofpanel tree")]
        out.append(f"| {t} | " + " | ".join("-" if v is None else f"{v:.3f}" for v in vals) + " |")
    picks = collections.Counter(g for f in rp["folds"].values() for g in f["proofpanel"])
    always = [g for g, c in picks.most_common() if c == 8]
    vary = [f"{g} ({c})" for g, c in picks.most_common() if c < 8]
    out += ["", f"**ProofPanel's pick, in all 8 folds:** {', '.join(always)}."
            + (f" In some folds (count): {', '.join(vary)}." if vary else ""), ""]
    sw = collections.Counter((x["drop"], x["add"]) for f in rp["folds"].values() for x in f["pub_swaps"][:1])
    if sw:
        out += ["**The audit's best single swap into the published panel** (on the reference data, by fold): "
                + "; ".join(f"{a} out, {b} in ({c} of 8)" for (a, b), c in sw.most_common()) + ".", ""]
    out += ["**Notes.**", ""] + [f"- {n}" for n in NOTES[k]] + [""]

out += [
    "## Caveats (all panels)", "",
    "- **CITE-seq is not flow cytometry.** There is no spillover, no fluorochrome brightness and no light scatter, and "
    "clones may differ. The published panels were built under constraints that ProofPanel's picks were not.",
    "- **ProofPanel chooses from 224 antibodies.** Its picks include second clones of one antigen (CD3, CD4, CD8), "
    "which no lab would stain. Its objective credits a second correct cut, and a second clone supplies one. The "
    "held-out numbers are for the picks as made.",
    "- **Two of ProofPanel's three wins are on tubes missing a marker they need here:** CCR7 (HIPC T cell tube) and "
    "CD62L (SCID-RTE tube). Their certified shares (89.8% and 83.8%) flagged them before the held-out test; the "
    "certificate measures a panel as it can be measured, not as designed.",
    "- **Hao's labels partly come from protein,** so a panel with the antibodies used to label the cells gets credit "
    "for them. Both arms can pick such antibodies.",
    "- **Three of the six publications** (OMIP-015, OMIP-037 and OMIP-094) were mapped from the search's reading of 15 "
    "December, by the author's choice, because Wiley's site blocked a second reading.",
    "- **Six panels is a small sample.** The tally and the correlation would move with a different draw.",
]
text = "\n".join(wrap(x) for x in "\n".join(out).split("\n")).rstrip() + "\n"
open(os.path.join(HERE, "AUDITS_2026-12-16.md"), "w", encoding="utf-8", newline="\n").write(text)
print(f"wrote AUDITS_2026-12-16.md ({len(text.splitlines())} lines); permutation count {hits}/{nperm}")
