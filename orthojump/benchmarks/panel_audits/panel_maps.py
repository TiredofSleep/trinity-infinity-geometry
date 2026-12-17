"""The mapping tables of the six drawn panels (PREREG_2026-12-15_published_panels.md, step 4).

Each panel's markers go to Hao's antibodies, and the populations its publication names go to Hao's labels. The tables
were written after the draw and before any count was read. `python -I panel_audit.py --phase=maps` writes them out as
MAPPING_2026-12-16.md. Only label and antibody names are used here; both were known before the registration.
"""
import re
import textwrap

DROP = ("Doublet", "Platelet", "Eryth")      # level-2 labels left out everywhere, as in the HIPC audit

# Hao's label tree: level 1 -> level 2 -> level 3. Read on 16 December 2026 from the metadata as the set of distinct
# (l1, l2, l3) triples (58, one per level-3 label), with no cell counts and no antibody data.
HAO_TREE = {
    "B": {"B intermediate": ["B intermediate kappa", "B intermediate lambda"],
          "B memory": ["B memory kappa", "B memory lambda"], "B naive": ["B naive kappa", "B naive lambda"],
          "Plasmablast": ["Plasma", "Plasmablast"]},
    "CD4 T": {"CD4 CTL": ["CD4 CTL"], "CD4 Naive": ["CD4 Naive"], "CD4 Proliferating": ["CD4 Proliferating"],
              "CD4 TCM": ["CD4 TCM_1", "CD4 TCM_2", "CD4 TCM_3"],
              "CD4 TEM": ["CD4 TEM_1", "CD4 TEM_2", "CD4 TEM_3", "CD4 TEM_4"], "Treg": ["Treg Memory", "Treg Naive"]},
    "CD8 T": {"CD8 Naive": ["CD8 Naive", "CD8 Naive_2"], "CD8 Proliferating": ["CD8 Proliferating"],
              "CD8 TCM": ["CD8 TCM_1", "CD8 TCM_2", "CD8 TCM_3"],
              "CD8 TEM": ["CD8 TEM_1", "CD8 TEM_2", "CD8 TEM_3", "CD8 TEM_4", "CD8 TEM_5", "CD8 TEM_6"]},
    "DC": {"ASDC": ["ASDC_mDC", "ASDC_pDC"], "cDC1": ["cDC1"], "cDC2": ["cDC2_1", "cDC2_2"], "pDC": ["pDC"]},
    "Mono": {"CD14 Mono": ["CD14 Mono"], "CD16 Mono": ["CD16 Mono"]},
    "NK": {"NK": ["NK_1", "NK_2", "NK_3", "NK_4"], "NK Proliferating": ["NK Proliferating"],
           "NK_CD56bright": ["NK_CD56bright"]},
    "other": {"Doublet": ["Doublet"], "Eryth": ["Eryth"], "HSPC": ["HSPC"], "ILC": ["ILC"], "Platelet": ["Platelet"]},
    "other T": {"MAIT": ["MAIT"], "dnT": ["dnT_1", "dnT_2"], "gdT": ["gdT_1", "gdT_2", "gdT_3", "gdT_4"]},
}
HAO_L1 = sorted(HAO_TREE)
HAO_L2 = sorted(l2 for d in HAO_TREE.values() for l2 in d)
HAO_L3 = sorted(l3 for d in HAO_TREE.values() for l3s in d.values() for l3 in l3s)
L2_OF = {l3: l2 for d in HAO_TREE.values() for l2, l3s in d.items() for l3 in l3s}
L1_OF = {l2: l1 for l1, d in HAO_TREE.items() for l2 in d}


def l2_of(l3):
    """Hao's level-2 label of a level-3 label."""
    return L2_OF[l3]


CONVENTIONS = """\
- **Values.** log1p of each antibody's count, one antibody per channel. A dump or stacked channel is the sum of its
  antibodies' counts, then log1p, as in the HIPC audit. It is also offered to ProofPanel, mRMR and random as a
  candidate.
- **Two antibodies for one marker.** Where Hao has two (CD3-1/CD3-2, CD4-1/CD4-2, CD38-1/CD38-2, CD45-1/CD45-2,
  CD56-1/CD56-2, CD8/CD8a), the published panel gets the combination that scores best by 3-fold cross-validation on
  each fold's training donors: its best case, as the registration says.
- **The gamma-delta TCR.** Hao's antibody names do not say which of TCR-1 and TCR-2 is the gamma-delta TCR, and the
  features file has no clones. The published panel gets whichever scores best, as with two clones of one marker.
- **Classes.** Each population the publication names becomes a class if Hao has a label for it, or a union of labels.
  A named population finer than Hao's labels joins the class of the label that contains it. A parent population is
  not a class on top of its own named children.
- **No Hao label.** A named population with no Hao label (for example effector-memory-RA T cells, activated T cells,
  granulocytes) is not a class. It is listed under each panel.
- **"other".** Every label whose cells the panel's own gating places outside all its named populations.
- **Left out** (neither a class nor "other"): Doublet, Platelet and Eryth everywhere, as in the HIPC audit. Also any
  label whose cells the panel's gating would place inside a named population while Hao gives them a different label,
  with no class of their own (for example Tregs inside a T-cell tube's CD4 naive and memory gates). The HIPC audit did
  the same with CD4 Proliferating and the Treg parent. It keeps a panel from being scored on distinctions it was not
  built to make.
- **Size.** A class with fewer than 200 cells in all is dropped (registration), and its cells are used nowhere. In
  each fold a class needs at least 15 training cells (HIPC audit).
- **Hao's label tree** (which level-3 labels sit under which level-2 and level-1 label) was read from the metadata as
  the set of distinct label triples, with no cell counts and no antibody data.
"""

ANALYSIS = """\
The registration leaves these open; `panel_audit.py` fixes them here, before any count is read.

- **AB2's "two lowest".** The two named populations with the lowest recall include any tied at the second-lowest.
- **A class missing from a held-out donor** gets no recall for that donor. Its mean is over the donors that have it.
- **Measurements saved** is n minus the smallest size k (2 to n) at which ProofPanel's LR mean over the 8 donors is
  within 0.005 of the published panel's. It is 0 if no size qualifies.
- **AB2's tie rule** ("the population with fewer cells") counts cells over all 8 donors.
"""


def ch(marker, *alts):
    """one channel: the marker as published, and the Hao antibodies that can stand for it (best by 3-fold CV)."""
    return (marker, tuple(alts) if alts else (marker,))


def lab(level, *names):
    return [(level, n) for n in names]


CD4_CONV = ("CD4 Naive", "CD4 TCM", "CD4 TEM", "CD4 CTL", "CD4 Proliferating")
CD8_ALL = ("CD8 Naive", "CD8 TCM", "CD8 TEM", "CD8 Proliferating")

PANELS = {}   # filled below, one entry per drawn panel, in draw order


def render_markdown():
    out = ["# Mapping tables for the six drawn panels (16 December 2026)", "",
           "Step 4 of [PREREG_2026-12-15_published_panels.md](PREREG_2026-12-15_published_panels.md). The panels were "
           "drawn in [CANDIDATES_2026-12-15.md](CANDIDATES_2026-12-15.md). This file is written from `panel_maps.py` by "
           "`python -I panel_audit.py --phase=maps`, after the draw and before any count was read.", "",
           "## Conventions (all panels)", "", CONVENTIONS.rstrip(), "",
           "## Analysis choices fixed with these tables", "", ANALYSIS.rstrip(), ""]
    for key, p in PANELS.items():
        cite = p["citation"] if "doi.org/" + p["doi"] in p["citation"] else f"{p['citation']} https://doi.org/{p['doi']}"
        out += [f"## {p['name']}", "", cite, ""]
        if p.get("status"):
            out += [f"**Status: {p['status']}.**", ""]
        if p.get("reading"):
            out += [f"**Reading.** {p['reading']}", ""]
        if p.get("purpose"):
            out += [f"**Purpose.** {p['purpose']}", ""]
        out += [f"**Channels ({len(p['channels'])} matched).**", "", "| Marker, as published | Hao antibody | Note |",
                "|---|---|---|"]
        for marker, alts in p["channels"]:
            note = "; ".join(p.get("channel_notes", {}).get(marker, []))
            shown = " or ".join(f"`{a}`" for a in alts)
            out.append(f"| {marker} | {shown} | {note} |")
        for marker, why in p.get("unmatched", []):
            out.append(f"| {marker} | (none) | not used: {why} |")
        for marker, why in p.get("not_counted", []):
            out.append(f"| {marker} | (none) | not a marker here: {why} |")
        out.append("")
        if p.get("dumps"):
            out += ["**Dump and stacked channels** (the sum of the antibodies' counts):", ""]
            out += [f"- `{nm}` = {' + '.join(f'`{a}`' for a in parts)}" for nm, parts in p["dumps"].items()]
            out.append("")
        out += ["**Classes.**", "", "| Class | Hao labels | The publication's population |", "|---|---|---|"]
        for cls, labs in p["classes"]:
            shown = ", ".join(f"{lv}: {nm}" for lv, nm in labs)
            out.append(f"| {cls} | {shown} | {p.get('class_sources', {}).get(cls, '')} |")
        out += ["", f"**\"other\"**: {', '.join(shown_labels(other_l3(p)))}.", ""]
        if p.get("excluded"):
            out += ["**Left out** (neither a class nor \"other\"), besides Doublet, Platelet and Eryth:", ""]
            out += [f"- {lv}: {nm}. {why}" for lv, nm, why in p["excluded"]]
            out.append("")
        if p.get("unmapped"):
            out += ["**Named, with no Hao label** (not a class):", ""]
            out += [f"- {pop}: {why}" for pop, why in p["unmapped"]]
            out.append("")
        if p.get("notes"):
            out += ["**Notes.**", ""] + [f"- {n}" for n in p["notes"]] + [""]
    lines = []
    for ln in "\n".join(out).split("\n"):
        if len(ln) <= 120 or ln.lstrip().startswith("|"):
            lines.append(ln); continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+", ln)
        ind = " " * m.end() if m else re.match(r"^\s*", ln).group(0)
        lines.append(textwrap.fill(ln, 120, subsequent_indent=ind, break_long_words=False, break_on_hyphens=False))
    return "\n".join(lines).rstrip() + "\n"


def expand(level, name):
    """the level-3 labels under one label."""
    if level == "l3":
        return {name}
    if level == "l2":
        return set(next(d[name] for d in HAO_TREE.values() if name in d))
    return {t for l3s in HAO_TREE[name].values() for t in l3s}


def other_l3(p):
    """the level-3 labels that form "other" for a panel."""
    used = {t for _, labs in p["classes"] for lv, nm in labs for t in expand(lv, nm)}
    used |= {t for lv, nm, _ in p.get("excluded", []) for t in expand(lv, nm)}
    used |= {t for d in DROP for t in expand("l2", d)}
    return sorted(set(HAO_L3) - used)


def shown_labels(l3s):
    """level-3 labels shown compactly: a whole level-2 label by its name, else the level-3 names."""
    out, left = [], set(l3s)
    for l2 in HAO_L2:
        sub = set(expand("l2", l2))
        if sub <= left:
            out.append(l2)
            left -= sub
    return out + [f"{t} (level 3)" for t in sorted(left)]


def check():
    """every label exists at its level; no cell is in two classes, or in a class and the left-out list."""
    valid = {"l1": HAO_L1, "l2": HAO_L2, "l3": HAO_L3}
    for key, p in PANELS.items():
        seen = {}
        for cls, labs in p["classes"]:
            for lv, nm in labs:
                assert nm in valid[lv], (key, cls, lv, nm)
                for t in expand(lv, nm):
                    assert t not in seen, (key, f"{t} in {seen.get(t)} and {cls}")
                    seen[t] = cls
        for lv, nm, _ in p.get("excluded", []):
            assert nm in valid[lv], (key, "excluded", lv, nm)
            for t in expand(lv, nm):
                assert t not in seen, (key, f"{t} is both left out and in {seen[t]}")
        assert not set(DROP) & {nm for _, labs in p["classes"] for lv, nm in labs}, key
        for marker, alts in p["channels"]:
            for a in alts:
                assert a in p.get("dumps", {}) or not set("+()") & set(a), (key, "unknown dump", a)


# ---------------------------------------------------------------- the six panels, in draw order
# A table still in draft carries a "status", and panel_audit.py refuses to run on the real data while any table has
# one. None does: the three Wiley-only panels use the search's reading, by the author's choice (each one's "reading").

PANELS["omip015"] = dict(
    name="OMIP-015", doi="10.1002/cyto.a.22230",
    citation="Mahnke, Beddall and Roederer, Cytometry A 83:179-181 (2013).",
    reading="Read from the search of 15 December, whose agent read the article page. On 16 December Wiley's site answered the re-read with a browser check, and the author chose: \"use yesterdays reading\"" + ".",
    purpose="Title: human regulatory and activated T cells without intracellular staining.",
    channels=[ch("CD3", "CD3-1", "CD3-2"), ch("CD4", "CD4-1", "CD4-2"), ch("CD8", "CD8", "CD8a"), ch("CD25"),
              ch("CD127"), ch("CD39"), ch("CD73"), ch("CD38", "CD38-1", "CD38-2"), ch("CD45RA"), ch("CD45RO"),
              ch("HLA-DR"), ch("PD-1", "CD279")],
    classes=[("Treg", lab("l2", "Treg")), ("CD4 T, not Treg", lab("l2", *CD4_CONV)), ("CD8 T", lab("l1", "CD8 T"))],
    class_sources={"Treg": "regulatory T cells (the title)",
                   "CD4 T, not Treg": "CD4+ T cells, named beside Treg: the CD4 cells that are not Treg (reading C2)",
                   "CD8 T": "CD8+ T cells (a lineage total, reading C1)"},
    excluded=[("l2", "MAIT", "CD3+ T cells, mostly CD8+. The panel has no MAIT marker, so its gates place them among "
                             "the CD8 T cells."),
              ("l2", "gdT", "CD3+ T cells. The panel has no gamma-delta TCR marker, so its gates place the CD8+ ones "
                            "among the CD8 T cells.")],
    unmapped=[("Activated T cells (the title)", "an activation state, with no Hao label")])

PANELS["omip094"] = dict(
    name="OMIP-094", doi="10.1002/cyto.a.24766",
    citation="Pierzchalski, Zenclussen and Herberth, Cytometry A 103:695-702 (2023).",
    reading="Read from the search of 15 December, whose agent read the article page. On 16 December Wiley's site answered the re-read with a browser check, and the author chose: \"use yesterdays reading\"" + ". The populations add those the abstract names, read on 16 December (Europe PMC).",
    purpose="Title: a twenty-four-colour (thirty-marker) panel for deep immunophenotyping of immune cells in human "
            "peripheral blood. The abstract: the main leukocyte types in whole blood on a full-spectrum cytometer, also "
            "used on PBMC, with surface markers only. (Paraphrased.)",
    channels=[ch("CD45", "CD45-1", "CD45-2"), ch("CD3", "CD3-1", "CD3-2"), ch("CD4", "CD4-1", "CD4-2"),
              ch("CD8+CD14+CD177+CD19", "Stack(CD8+CD14+CD177+CD19)", "Stack(CD8a+CD14+CD177+CD19)"), ch("CD25"),
              ch("TCRgd+CD24+CD123", "Stack(TCR-1+CD24+CD123)", "Stack(TCR-2+CD24+CD123)"),
              ch("TCR Vd2", "TCR-V-2"), ch("TCR Va7.2", "TCR-V-7.2"), ch("CD161"), ch("TCR Va24-Ja18", "TCR-V-24-J-18"),
              ch("CD16"), ch("CD39"), ch("IgD+CD57", "Stack(IgD+CD57)"), ch("CD11c"), ch("CD56", "CD56-1", "CD56-2"),
              ch("CD45RA"), ch("CD27"), ch("CD127"), ch("HLA-DR"), ch("CD38", "CD38-1", "CD38-2"), ch("PD-1", "CD279"),
              ch("CD69")],
    dumps={"Stack(CD8+CD14+CD177+CD19)": ("CD8", "CD14", "CD177", "CD19"),
           "Stack(CD8a+CD14+CD177+CD19)": ("CD8a", "CD14", "CD177", "CD19"),
           "Stack(TCR-1+CD24+CD123)": ("TCR-1", "CD24", "CD123"), "Stack(TCR-2+CD24+CD123)": ("TCR-2", "CD24", "CD123"),
           "Stack(IgD+CD57)": ("IgD", "CD57")},
    unmatched=[("CD62L", "not among Hao's antibodies"), ("CD94", "not among Hao's antibodies")],
    classes=[("CD14 Mono", lab("l2", "CD14 Mono")), ("CD16 Mono", lab("l2", "CD16 Mono")), ("pDC", lab("l2", "pDC")),
             ("mDC", lab("l2", "cDC1", "cDC2")), ("MAIT", lab("l2", "MAIT")), ("ILC", lab("l2", "ILC")),
             ("gdT", lab("l2", "gdT")), ("Treg", lab("l2", "Treg")), ("CD4 T, not Treg", lab("l2", *CD4_CONV)),
             ("CD8 T", lab("l1", "CD8 T")), ("B", lab("l2", "B naive", "B intermediate", "B memory")),
             ("Plasmablast", lab("l2", "Plasmablast")), ("NK", lab("l1", "NK"))],
    class_sources={"CD14 Mono": "classical monocytes (search)", "CD16 Mono": "non-classical monocytes (search)",
                   "pDC": "plasmacytoid DCs (search)", "mDC": "myeloid DCs (search): cDC1 and cDC2",
                   "MAIT": "MAIT cells (search; abstract)", "ILC": "innate lymphoid cells (search; abstract)",
                   "gdT": "gamma-delta T cells, with the Vd2 variant (abstract)", "Treg": "Treg cells (abstract)",
                   "CD4 T, not Treg": "CD4+ T helper cells, named beside Treg (abstract; reading C2)",
                   "CD8 T": "CD8+ cytotoxic T cells (abstract)",
                   "B": "total B cells, named beside their plasmocytes (abstract): the B cells that are not "
                        "plasmocytes", "Plasmablast": "plasmocytes (abstract)",
                   "NK": "NK cells (search; abstract), a lineage total"},
    excluded=[("l2", "ASDC", "AXL+ SIGLEC6+ dendritic cells. The panel's gates place them among its plasmacytoid or "
                             "myeloid DCs, and the panel names no class for them (the HIPC audit's DC tube also left "
                             "them unused).")],
    unmapped=[("Neutrophils, eosinophils, basophils", "granulocytes, not among Hao's PBMC labels"),
              ("NKT and invariant NKT cells", "no Hao label; these cells sit in Hao's T-cell labels"),
              ("Bregs", "no Hao label; they sit in Hao's B labels")])

PANELS["hipc_t"] = dict(
    name="HIPC T cell tube", doi="10.1038/nri3158",
    citation="Maecker, McCoy and Nussenblatt, Nat Rev Immunol 12:191-200 (2012), https://doi.org/10.1038/nri3158, "
             "Table 2; with Finak et al., Sci Rep 6:20686 (2016), https://doi.org/10.1038/srep20686, Tables 1 and 2.",
    purpose="Maecker 2012 (section 'T cells'): CD3, CD4, CD8, CD45RA and CCR7 separate naive, central memory, effector "
            "memory and effector CD4+ and CD8+ T cells; CD38 and HLA-DR add activated subsets. Finak 2016 (Methods): "
            "the panels were designed to identify the major immune subsets. (Paraphrased.)",
    channels=[ch("CD4", "CD4-1", "CD4-2"), ch("CD45RA"), ch("CD38", "CD38-1", "CD38-2"), ch("CD8", "CD8", "CD8a"),
              ch("CD3", "CD3-1", "CD3-2"), ch("HLA-DR")],
    unmatched=[("CCR7 (CD197)", "not among Hao's 228 antibodies")],
    not_counted=[("Live/dead dye (FITC)", "a viability dye")],
    classes=[("CD4 Naive", lab("l2", "CD4 Naive")), ("CD4 TCM", lab("l2", "CD4 TCM")),
             ("CD4 TEM", lab("l2", "CD4 TEM")), ("CD8 Naive", lab("l2", "CD8 Naive")),
             ("CD8 TCM", lab("l2", "CD8 TCM")), ("CD8 TEM", lab("l2", "CD8 TEM"))],
    class_sources={"CD4 Naive": "CD4 Naive: CD3+ CD8- CD4+ CCR7+ CD45RA+ (Finak Table 2)",
                   "CD4 TCM": "CD4 Central Memory: CCR7+ CD45RA-",
                   "CD4 TEM": "CD4 Effector Memory: CCR7- CD45RA-",
                   "CD8 Naive": "CD8 Naive: CD3+ CD8+ CD4- CCR7+ CD45RA+",
                   "CD8 TCM": "CD8 Central Memory: CCR7+ CD45RA-",
                   "CD8 TEM": "CD8 Effector Memory (CCR7- CD45RA-) and CD8 Effector (CCR7- CD45RA+): Hao's CD8 TEM "
                              "label holds both"},
    excluded=[("l2", "Treg", "CD4 T cells. The tube's gates place them among the CD4 subsets; it names no Treg "
                             "population."),
              ("l2", "CD4 CTL", "Cytotoxic CD4 T cells. The tube's gates place them among CD4 effector or effector "
                                "memory cells. No Hao label matches CD4 Effector one to one, so this label is left "
                                "out rather than guessed."),
              ("l2", "CD4 Proliferating", "CD4 T cells in cycle; which CD4 subset the gates give them is unknown (as "
                                          "in the HIPC Treg-tube audit)."),
              ("l2", "CD8 Proliferating", "The same, for CD8."),
              ("l2", "MAIT", "CD3+ T cells, mostly CD8+. The tube has no MAIT marker, so its gates place them among "
                             "the CD8 subsets."),
              ("l2", "gdT", "CD3+ T cells. The tube has no gamma-delta TCR marker, so its gates place the CD8+ ones "
                            "among the CD8 subsets.")],
    unmapped=[("CD4 Effector (CCR7- CD45RA+)", "no Hao label one to one (Hao's CD4 CTL is the nearest; left out)"),
              ("CD4 Activated, CD8 Activated (CD38+ HLA-DR+ within CD4 or CD8 T cells)", "an activation state, "
                                                                                          "with no Hao label")],
    notes=["CCR7 is missing, and the tube needs it to split central from effector memory (CCR7+ against CCR7-). "
           "Without it the published panel cannot make that split as designed, so a loss on TCM against TEM says "
           "little about the tube itself. This is why the earlier HIPC audit (`../audits/hipc_audit.py`) left this "
           "tube out.",
           "Finak 2016 marks CD4 CM, CD8 CM, CD8 EM and CD8 Activated as unreliable for automated gating."])

PANELS["omip064"] = dict(
    name="OMIP-064", doi="10.1002/cyto.a.24031",
    citation="Hertoghs, Schwedhelm, Stuart, McElrath and De Rosa, Cytometry A 97:1019-1023 (2020); read in the PMC "
             "author manuscript PMC8485754.",
    purpose="Table 1 gives the purpose as extensive phenotyping. The abstract and background put the focus on innate "
            "lymphoid cells including NK cells and their activation, with MAIT and gamma-delta T cells; the major "
            "lineages are stained to exclude them and to see NK markers on them. (Paraphrased.)",
    channels=[ch("CD16"), ch("CD3", "CD3-1", "CD3-2"), ch("CD19"), ch("HLA-DR"), ch("CD27"), ch("CD8", "CD8", "CD8a"),
              ch("TCRgd", "TCR-1", "TCR-2"), ch("NKG2D", "CD314"), ch("CD56", "CD56-1", "CD56-2"),
              ch("TCR Vd2", "TCR-V-2"), ch("CD38", "CD38-1", "CD38-2"), ch("CD57"), ch("CD4", "CD4-1", "CD4-2"),
              ch("TCR Va7.2", "TCR-V-7.2"), ch("CD14"), ch("CD127"), ch("NKp46", "CD335"), ch("CRTh2", "CD294"),
              ch("c-kit", "CD117"), ch("NKp30", "CD337"), ch("CD161")],
    unmatched=[("FceRIg", "not among Hao's antibodies"), ("Ki-67", "read inside the cell; never matches (rule 3)"),
               ("CD33", "not among Hao's antibodies"), ("NKG2A", "not among Hao's antibodies"),
               ("NKG2C", "not among Hao's antibodies")],
    not_counted=[("Fixable blue viability dye", "a viability dye")],
    classes=[("CD14 Mono", lab("l2", "CD14 Mono")), ("CD16 Mono", lab("l2", "CD16 Mono")), ("MAIT", lab("l2", "MAIT")),
             ("gdT", lab("l2", "gdT")), ("CD4 T", lab("l1", "CD4 T")), ("CD8 T", lab("l1", "CD8 T")),
             ("ILC", lab("l2", "ILC")), ("NK CD56dim", lab("l2", "NK")), ("NK CD56bright", lab("l2", "NK_CD56bright")),
             ("B", lab("l1", "B"))],
    class_sources={"CD14 Mono": "Monocytes (CD14+ SSC-high), split on CD14 against CD16 (Fig. 1)",
                   "CD16 Mono": "the same split",
                   "MAIT": "MAIT: CD3+ TCRgd- CD161+ TCR Va7.2+",
                   "gdT": "gamma-delta T: CD3+ TCRgd+, with its Vd2 subset",
                   "CD4 T": "conventional T cells, CD4+ (Table 2: CD4+ T cells)",
                   "CD8 T": "conventional T cells, CD8+ (Table 2: CD8+ T cells)",
                   "ILC": "ILCs: CD3- CD16- CD127+ CD161+, with ILC1, ILC2 and ILC3",
                   "NK CD56dim": "NK subsets on CD56 against CD16 (Fig. 1): CD56dim NK, with adaptive NK",
                   "NK CD56bright": "the same NK split (the caption counts three subsets)",
                   "B": "B cells, gated out on CD19 (Table 2: B cells)"},
    excluded=[("l2", "NK Proliferating", "NK cells in cycle; which NK subset the gates give them is unknown.")],
    unmapped=[("Ki67+ proliferating cells", "a state within each lineage, gated on Ki-67, which is read inside the "
                                            "cell. Hao's CD4 and CD8 Proliferating stay in CD4 T and CD8 T"),
              ("CD3+ CD56+ cells, with NKT cells", "no Hao label; these cells sit in Hao's T-cell labels"),
              ("Granulocytes", "not in PBMC")],
    notes=["CD33 is missing; the panel uses it to remove granulocytes, monocytes and dendritic cells. Dendritic cells "
           "are 'other' here: the panel removes them with the myeloid cells and names no gate of their own.",
           "The NK-subset and proliferation readouts lean on NKG2A, NKG2C, FceRIg and Ki-67, none of which is "
           "measurable here; Hao's labels do not test those readouts anyway."])

PANELS["omip037"] = dict(
    name="OMIP-037", doi="10.1002/cyto.a.22983",
    citation="Belkina and Snyder-Cappione, Cytometry A 91:175-179 (2017).",
    reading="Read from the search of 15 December, whose agent read the article page. On 16 December Wiley's site answered the re-read with a browser check, and the author chose: \"use yesterdays reading\"" + ".",
    purpose="Title: a 16-colour panel to measure inhibitory receptor signatures from multiple human immune cell subsets.",
    channels=[ch("TCRgd", "TCR-1", "TCR-2"), ch("CD127"), ch("CD8", "CD8", "CD8a"), ch("PD-1", "CD279"),
              ch("CD3", "CD3-1", "CD3-2"), ch("CD16"), ch("CD137"), ch("CD56", "CD56-1", "CD56-2"), ch("LAG-3", "CD223"),
              ch("TIGIT"), ch("TIM-3", "CD366"), ch("CD4", "CD4-1", "CD4-2"), ch("Dump CD14+CD19", "Dump(CD14+CD19)")],
    dumps={"Dump(CD14+CD19)": ("CD14", "CD19")},
    unmatched=[("CD160", "not among Hao's antibodies"), ("Va24 (clone C15)", "not the 6B11 Va24-Ja18 antibody"),
               ("CD1d-PBS57 tetramer", "a tetramer, not an antibody (reading C4)")],
    classes=[("gdT", lab("l2", "gdT")), ("Treg", lab("l2", "Treg")), ("NK", lab("l1", "NK")),
             ("CD4 T, not Treg", lab("l2", *CD4_CONV)), ("CD8 T", lab("l1", "CD8 T"))],
    class_sources={"gdT": "gamma-delta T cells", "Treg": "Treg (the paper's Fig. 1E)",
                   "NK": "NK cells, a lineage total (reading C1)",
                   "CD4 T, not Treg": "CD4+ T cells, named beside Treg (reading C2)",
                   "CD8 T": "CD8+ T cells, a lineage total (reading C1)"},
    excluded=[("l2", "MAIT", "CD3+ TCRgd- T cells, mostly CD8+. The panel has no MAIT marker, so its gates place them "
                             "among the CD8 T cells.")],
    unmapped=[("iNKT cells", "no Hao label; these cells sit in Hao's T-cell labels")])

PANELS["scid_rte"] = dict(
    name="EuroFlow SCID-RTE tube", doi="10.3389/fimmu.2019.01271",
    citation="van Dongen et al., Front Immunol 10:1271 (2019), https://doi.org/10.3389/fimmu.2019.01271, Table 4 and "
             "Figure 6; with Kalina et al., Front Immunol 11:371 (2020), https://doi.org/10.3389/fimmu.2020.00371, "
             "Table 2 and Figure 1.",
    purpose="van Dongen 2019 (Results, 'T-Cell Tubes'): CD31, CD62L and HLA-DR join the five backbone markers \"for "
            "identification of RTEs and activated T-cells\", for strongly reduced naive T-cell production. Kalina "
            "2020: the PID-relevant lymphoid subsets in one 8-colour tube. (Paraphrased except the quote.)",
    channels=[ch("CD4", "CD4-1", "CD4-2"), ch("CD45RO"), ch("CD31"), ch("HLA-DR"), ch("TCRgd", "TCR-1", "TCR-2"),
              ch("CD3", "CD3-1", "CD3-2"), ch("CD8", "CD8", "CD8a")],
    unmatched=[("CD62L", "not among Hao's 228 antibodies")],
    classes=[("CD4 Naive", lab("l2", "CD4 Naive")), ("CD4 TCM", lab("l2", "CD4 TCM")),
             ("CD4 TEM", lab("l2", "CD4 TEM")), ("CD8 Naive", lab("l2", "CD8 Naive")),
             ("CD8 TCM", lab("l2", "CD8 TCM")), ("CD8 TEM", lab("l2", "CD8 TEM")), ("gdT", lab("l2", "gdT")),
             ("dnT", lab("l2", "dnT"))],
    class_sources={"CD4 Naive": "CD4+ naive, with recent thymic emigrants (CD4+ CD8- CD45RO- CD62L+ CD31+ HLA-DR-)",
                   "CD4 TCM": "CD4+ central/transitional memory: CD45RO+ CD62L+",
                   "CD4 TEM": "CD4+ effector memory: CD45RO+ CD62L-",
                   "CD8 Naive": "CD8+ naive: CD45RO- CD62L+",
                   "CD8 TCM": "CD8+ central/transitional memory: CD45RO+ CD62L+",
                   "CD8 TEM": "CD8+ effector memory (CD45RO+ CD62L-) and terminally differentiated (CD45RO- CD62L-): "
                              "Hao's CD8 TEM label holds both",
                   "gdT": "TCRgd+ T cells (a lineage gated first)",
                   "dnT": "CD4- CD8- TCRgd- T cells (Kalina 2020, one of the four lineages)"},
    excluded=[("l2", "Treg", "CD4 T cells. The tube's gates place them among the CD4 subsets; it names no Treg "
                             "population."),
              ("l2", "CD4 CTL", "Cytotoxic CD4 T cells; the gates place them among CD4 terminally differentiated or "
                                "effector memory cells. No Hao label matches CD4 TD one to one (as in the HIPC tube)."),
              ("l2", "CD4 Proliferating", "CD4 T cells in cycle; which CD4 subset the gates give them is unknown."),
              ("l2", "CD8 Proliferating", "The same, for CD8."),
              ("l2", "MAIT", "CD3+ TCRgd- T cells, CD8+ or CD4- CD8-. The tube has no MAIT marker, so its gates place "
                             "them among the CD8 subsets or the double-negative T cells.")],
    unmapped=[("Recent thymic emigrants (CD4+)", "finer than Hao's labels; they join CD4 Naive"),
              ("CD4 terminally differentiated (CD45RO- CD62L-)", "no Hao label one to one (CD4 CTL left out)"),
              ("Activated T cells (HLA-DR+)", "an activation state across subsets, with no Hao label")],
    notes=["CD62L is missing, and the tube needs it to split naive from terminally differentiated cells and central "
           "from effector memory. Without it the published panel cannot make those splits as designed; CD31 still "
           "marks the CD4 naive cells that are recent thymic emigrants.",
           "van Dongen 2019 and Kalina 2020 name the memory subsets differently (Kalina splits effector memory on "
           "CD45RO and gates on HLA-DR-); both map onto the same Hao labels here."])
