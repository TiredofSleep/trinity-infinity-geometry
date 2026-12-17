"""Facts from the FlowJo workspaces of the two candidate datasets: gates and FlowJo's stored counts only.

No cell file is read. Usage:
    python -I -B workspaces.py <data dir holding als_workspaces/ and malaria_workspaces/> <als_zenodo_files.json>
Writes nothing; the run's output is kept as workspaces.log.
"""
import collections
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET

GATES = ("Population", "OrNode", "AndNode", "NotNode")
DOUBLETS = {"Q2: Comp-BUV805-A+ , Comp-BV605-A+", "B:NK", "M:B ", "T:M"}     # names as FlowJo stores them
PANEL = {  # channel -> antibody, from the paper's methods (Nature 2025, PMC12657233)
    "BUV395-A": "CCR6", "BUV496-A": "CD8", "BUV563-A": "CD20", "BUV805-A": "CD3", "BV421-A": "gdTCR",
    "BV480-A": "CD14", "BV570-A": "CD45RA", "BV605-A": "CD19", "BV650-A": "CD161", "BV711-A": "CD25",
    "BV785-A": "CCR7", "FITC-A": "CD26", "PerCP-Cy5.5-A": "CD38", "PE-A": "CXCR3", "PE-Dazzle594-A": "CD45",
    "PE-Cy5-A": "CD16", "PE-Fire 700-A": "CD127", "PE-Cy7-A": "CCR4", "APC-A": "CD56", "Alexa Fluor 700-A": "HLA-DR",
    "APC-eFluor 780-A": "CD4"}
NOT_MARKERS = {"eFluor 506-A": "viability", "AF-A": "autofluorescence"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def load(path):
    raw = open(path, "rb").read()
    head = raw[:200000].lower()
    assert b"<!doctype" not in head and b"<!entity" not in head, "DTD or entity declaration: refused"
    return ET.fromstring(raw)


def walk(node, path, out):
    """path (tuple of gate names) -> (FlowJo count, gate dimensions, gate kind, number of child gates)."""
    for sub in (s for s in node if local(s.tag) == "Subpopulations"):
        for p in (g for g in sub if local(g.tag) in GATES):
            q = path + (p.get("name"),)
            dims = []
            for g in p.iter():
                if local(g.tag) == "Subpopulations":
                    break
                if local(g.tag) == "fcs-dimension":
                    dims += [v for k, v in g.attrib.items() if local(k) == "name"]
            kids = [c for s in p if local(s.tag) == "Subpopulations" for c in s if local(c.tag) in GATES]
            cnt = p.get("count")
            out[q] = (int(cnt) if cnt else None, tuple(dict.fromkeys(dims))[:2], local(p.tag), len(kids))
            walk(p, q, out)


def samples(path):
    """[(sample name, gate dict, keywords)] for one workspace."""
    out = []
    for s in (x for x in load(path).iter() if local(x.tag) == "Sample"):
        sn = next(d for d in s if local(d.tag) == "SampleNode")
        t = {}
        walk(sn, (), t)
        kw = {k.get("name"): k.get("value") for kws in s if local(kws.tag) == "Keywords" for k in kws}
        out.append((urllib.parse.unquote(sn.get("name")), t, kw))
    return out


def channels(kw):
    n = int(kw.get("$PAR", "0"))
    ps = [(kw.get(f"$P{i}N") or "", kw.get(f"$P{i}S") or "") for i in range(1, n + 1)]
    return [p for p in ps if not re.match(r"(Time|TIME|FSC|SSC|FS|SS|SampleID)", p[0])]


def malaria(d):
    print("== Malaria CD4 set (Zenodo 17567448): three workspaces")
    for f in ("Pf_Pv_Exvivo_Cohort2_final", "PfPv_PMA_Nalubega", "Tfreg_Nalubega"):
        ss = samples(f"{d}/malaria_workspaces/{f}.wsp")
        ch = channels(ss[0][2])
        shapes = collections.Counter(tuple(sorted(t)) for _, t, _ in ss)
        common, k = shapes.most_common(1)[0]
        ref = next(t for _, t, _ in ss if tuple(sorted(t)) == common)
        kinds = collections.Counter(ref[q][2] for q in common)
        leaves = [q for q in common if ref[q][3] == 0]
        print(f"{f}: {len(ss)} samples; {len(ch)} non-scatter channels; most common tree ({k} samples): "
              f"{len(common)} gates {dict(kinds)}, {len(leaves)} end-points")
        print("   channels: " + "; ".join(f"{a}={b}" for a, b in ch))
        print("   end-points: " + "; ".join(q[-1] for q in sorted(leaves))[:600])


def label_of(q):
    """the population a leaf gives under the proposed rule (None = dropped)."""
    if q[-1] in DOUBLETS:
        return None
    if "TCRgd+" in q:
        return "gd T"
    if q[-2].startswith("CD4+,CCR6"):
        return f"{q[-2]} / {q[-1].strip()}"
    return q[-1].strip()


def als(d, zpath):
    z = {f["key"]: f for f in json.load(open(zpath, encoding="utf-8"))["files"]}
    fcs = [k for k in z if k.lower().endswith(".fcs")]
    print(f"\n== ALS spectral set (Zenodo 16749283): {len(z)} files, {len(fcs)} FCS, "
          f"{sum(z[k]['size'] for k in fcs) / 1e6:.1f} MB of FCS")
    rows, trees = [], {}
    for e in range(1, 6):
        ss = samples(f"{d}/als_workspaces/n{e}_Spectral.wsp")
        shapes = {tuple(sorted(t)) for _, t, _ in ss}
        trees[e] = ss[0][1]
        leaves = [q for q, v in ss[0][1].items() if v[3] == 0]
        print(f"experiment {e}: {len(ss)} samples, {len(shapes)} distinct tree(s), {len(ss[0][1])} gates, "
              f"{len(leaves)} end-points")
        if e == 1:
            ch = channels(ss[0][2])
            stains = [b for _, b in ch if b]
            print(f"   {len(ch)} non-scatter channels; stain names in the files: {stains or 'none'}")
            names = [a for a, _ in ch]
            assert set(names) == set(PANEL) | set(NOT_MARKERS), names
            print("   panel (paper): " + "; ".join(f"{c}={PANEL[c]}" for c in names if c in PANEL))
            print(f"   {len(PANEL)} antibodies; not markers: " + ", ".join(NOT_MARKERS.values()))
        for name, t, _ in ss:
            well, donor = name[:-4].split()[:2]
            key = next(k for k in fcs if k.startswith(f"{well} {donor} "))
            lab = collections.Counter()
            for q, v in t.items():
                if "Memory" in q:
                    continue
                kids = [c for c in t if len(c) == len(q) + 1 and c[:-1] == q and "Memory" not in c]
                if not kids and label_of(q):
                    lab[label_of(q)] += v[0]
            g = {q[-1].strip(): v[0] for q, v in t.items()}
            cd4 = [t[q][0] for q in t if q[-1] == "CD4 T"][0]
            par4 = {q[-1]: v[0] for q, v in t.items() if len(q) > 1 and q[-2] == "CD4 T"}
            cd8 = g["CD8 T"]
            rows.append(dict(exp=e, well=well, donor=int(donor), dx=key.split()[2][:-4], key=key, lab=lab,
                             cd4=[par4[n] / cd4 for n in ("Tn", "Tcm", "Tem", "TEMRA")],
                             cd8=[g[n] / cd8 for n in ("CD8 Tn", "CD8 Tcm", "CD8 Tem", "CD8 TEMRA")]))
    extra = sorted(set(trees[3]) - set(trees[1]))
    print(f"gates in experiments 3-5 and not 1-2: {len(extra)}, all under "
          f"{sorted({'/'.join(q[q.index('Memory') - 1:q.index('Memory') + 1]) for q in extra})}; "
          f"in 1-2 and not 3-5: {len(set(trees[1]) - set(trees[3]))}")
    print("\nper sample (FlowJo counts): CD4 T split Tn/Tcm/Tem/TEMRA | CD8 T split")
    for r in rows:
        print(f"   exp {r['exp']} {r['well']:>3} {r['donor']} {r['dx']:<3} | " + " ".join(f"{x:.2f}" for x in r["cd4"])
              + " | " + " ".join(f"{x:.2f}" for x in r["cd8"]))
    for grp, es in (("experiments 1-2", (1, 2)), ("experiments 3-5", (3, 4, 5))):
        rr = [r for r in rows if r["exp"] in es]
        print(f"{grp}: CD4 naive {min(r['cd4'][0] for r in rr):.2f}-{max(r['cd4'][0] for r in rr):.2f}, "
              f"CD4 central memory {min(r['cd4'][1] for r in rr):.2f}-{max(r['cd4'][1] for r in rr):.2f}")
    donors = {(r["donor"], r["dx"]) for r in rows}
    print(f"\n{len(rows)} samples, {len(donors)} donors: ALS {sum(x[1] == 'ALS' for x in donors)}, "
          f"HC {sum(x[1] == 'HC' for x in donors)}; repeated donors: "
          f"{[k for k, v in collections.Counter(r['donor'] for r in rows).items() if v > 1]}")

    for name, es in (("experiments 3-5", (3, 4, 5)), ("all five", (1, 2, 3, 4, 5))):
        fold, slot, dealt = {}, 0, []
        for e in es:
            for r in sorted((r for r in rows if r["exp"] == e), key=lambda r: (r["dx"] != "ALS", r["donor"])):
                dealt.append((r, fold.setdefault(r["donor"], slot)))
                slot = 1 - slot
        mb = sum(z[r["key"]]["size"] for r, _ in dealt) / 1e6
        print(f"\nfolds, {name}: {len(dealt)} files, {len({r['donor'] for r, _ in dealt})} donors, {mb:.1f} MB")
        tot = {0: collections.Counter(), 1: collections.Counter()}
        for f in (0, 1):
            fr = [r for r, g in dealt if g == f]
            dn = {(r["donor"], r["dx"]) for r in fr}
            files = ", ".join(f"e{r['exp']} {r['donor']} {r['dx']}" for r in fr)
            print(f"   fold {f}: {len(fr)} files; donors ALS {sum(x[1] == 'ALS' for x in dn)}, "
                  f"HC {sum(x[1] == 'HC' for x in dn)}: {files}")
            for r in fr:
                tot[f].update(r["lab"])
        pops = sorted(set(tot[0]) | set(tot[1]))
        print(f"   populations under the proposed rule: {len(pops)} (FlowJo counts, overlaps not removed)")
        for p in sorted(pops, key=lambda p: min(tot[0][p], tot[1][p])):
            print(f"      {p}: {tot[0][p]} / {tot[1][p]}")


if __name__ == "__main__":
    malaria(sys.argv[1])
    als(sys.argv[1], sys.argv[2])
