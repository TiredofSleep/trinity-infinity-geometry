"""Panel design report: one self-contained HTML page.

    python -m orthojump.report data.h5ad --label cell_type --n 8 [--panel my_genes.txt] [--donor donor] --out report.html
    python -m orthojump.report table.csv --label cell_type --n 8 --out report.html      (rows = cells, columns = measurements)

What it shows: the ProofPanel panel and its LP certificate; expected accuracy (inner cross-validation); the blind
spots (class pairs most often confused) with one suggested addition per blind spot; and, if --panel is given, the same
audit for the user's existing panel side by side. Everything is computed from the reference data supplied.
"""
from __future__ import annotations

import argparse
import html
import json
from itertools import combinations

import numpy as np
import scipy.sparse as sps
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .proofpanel import ProofPanel


def _lr():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))


def _blocks(cc, y):
    n = {c: int((y == c).sum()) for c in cc.classes}; out, s = {}, 0
    for a in cc.classes:
        for b in cc.classes:
            if a != b:
                out[(a, b)] = slice(s, s + n[a]); s += n[a]
    return out


def _panel_view(cc, X, y, idx, blocks, n_flag=5, seed=0):
    classes = cc.classes
    cvp = cross_val_predict(_lr(), X[:, idx], y, cv=StratifiedKFold(3, shuffle=True, random_state=seed))
    bacc = float(balanced_accuracy_score(y, cvp))
    cnt = cc.C[idx].sum(0); sd = X.std(0) + 1e-9
    out_cand = np.setdiff1d(np.arange(X.shape[1]), idx)
    pairs = []
    for a, b in combinations(classes, 2):
        m = np.isin(y, [a, b]); conf = float(((y == a) & (cvp == b) | (y == b) & (cvp == a)).sum() / max(m.sum(), 1))
        cov = 0.5 * ((cnt[blocks[(a, b)]] >= 1).mean() + (cnt[blocks[(b, a)]] >= 1).mean())
        pairs.append(dict(a=a, b=b, confusion=conf, coverage=float(cov)))
    pairs.sort(key=lambda p: -p["confusion"])
    for p in pairs[:n_flag]:
        sl = np.r_[np.arange(blocks[(p["a"], p["b"])].start, blocks[(p["a"], p["b"])].stop),
                   np.arange(blocks[(p["b"], p["a"])].start, blocks[(p["b"], p["a"])].stop)]
        unc = (cnt[sl] == 0).astype(float) * cc.w[sl]
        lm = int(out_cand[np.argmax(cc.C[out_cand][:, sl].astype(float) @ unc)])
        ct = int(out_cand[np.argmax(np.abs(X[y == p["a"]][:, out_cand].mean(0) - X[y == p["b"]][:, out_cand].mean(0)) / sd[out_cand])])
        p["fix"] = cc.names[lm]; p["fix_alt"] = cc.names[ct] if ct != lm else None
    conf_mat = {f"{a}|{b}": float(((y == a) & (cvp == b)).sum() / max((y == a).sum(), 1)) for a in classes for b in classes}
    return dict(bacc_cv=bacc, pairs=pairs, flagged=pairs[:n_flag], conf_mat=conf_mat)


def analyze(X, y, names, n=8, panel=None, groups=None, n_flag=5):
    X = np.asarray(X.toarray() if sps.issparse(X) else X, dtype=np.float32); y = np.asarray(y).astype(str); names = list(names)
    cc = ProofPanel(X, y, names=names, groups=groups)
    res = cc.select(n)
    pos = {g: i for i, g in enumerate(names)}
    blocks = _blocks(cc, y)
    out = dict(n_cells=int(len(y)), n_candidates=len(names), classes=cc.classes, budget=n,
               counts={c: int((y == c).sum()) for c in cc.classes},
               proofpanel=dict(genes=res.chosen, method=res.method, coverage=res.coverage, ratio=res.ratio, notes=list(res.notes),
                               **_panel_view(cc, X, y, [pos[g] for g in res.chosen], blocks, n_flag)))
    out["cellcover"] = out["proofpanel"]          # old key, kept for 0.3.x only (the same object)
    if panel:
        known = [g for g in panel if g in pos]
        a = cc.audit(known)
        out["user"] = dict(genes=known, missing=[g for g in panel if g not in pos], coverage=a["coverage"], ratio=a["ratio"], notes=a.get("notes", []),
                           swaps=a["swaps"], **_panel_view(cc, X, y, [pos[g] for g in known], blocks, n_flag))
    return out


# ---------------------------------------------------------------- rendering
CSS = """
:root{--ink:#1d1d1f;--quiet:#5f6368;--rule:#e3e3e3;--accent:#2f6fde;--warn:#c2410c;--bg:#fff;--card:#fafafa}
@media (prefers-color-scheme:dark){:root{--ink:#ececec;--quiet:#a0a0a0;--rule:#333;--bg:#141414;--card:#1c1c1c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 20px 60px}h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:34px 0 8px}
.sub{color:var(--quiet);margin:0 0 20px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}
.kpi{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:12px 14px}.kpi b{display:block;font-size:24px}
.kpi span{color:var(--quiet);font-size:13px}table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--rule)}th{color:var(--quiet);font-weight:600}
.genes{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.chip{border:1px solid var(--rule);border-radius:999px;padding:2px 10px;font-family:ui-monospace,monospace;font-size:13px}
.note{color:var(--quiet);font-size:13px}.warn{color:var(--warn)}.cols{display:grid;grid-template-columns:1fr 1fr;gap:20px}
@media(max-width:700px){.cols{grid-template-columns:1fr}}svg text{fill:var(--ink)}
"""


def _pct(v):
    return "—" if v is None else f"{100 * v:.1f}%"


def _heatmap(classes, conf, title):
    k = len(classes); cell = max(14, min(34, 420 // max(k, 1))); lab = 130; W = lab + k * cell + 90; H = lab + k * cell + 10
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{html.escape(title)}" style="max-width:{W}px">']
    for i, a in enumerate(classes):
        out.append(f'<text x="{lab - 6}" y="{lab + i * cell + cell * 0.65:.1f}" text-anchor="end" font-size="11">{html.escape(a[:20])}</text>')
        out.append(f'<text transform="translate({lab + i * cell + cell * 0.65:.1f},{lab - 6}) rotate(-60)" font-size="11">{html.escape(a[:20])}</text>')
        for j, b in enumerate(classes):
            v = conf[f"{a}|{b}"]; op = (v ** 0.5) if i != j else 0.0
            col = "#2f6fde" if i == j else "#c2410c"
            out.append(f'<rect x="{lab + j * cell}" y="{lab + i * cell}" width="{cell - 1}" height="{cell - 1}" fill="{col}" '
                       f'fill-opacity="{op if i != j else 0.08 + 0.5 * v:.3f}"><title>{html.escape(a)} called {html.escape(b)}: {_pct(v)}</title></rect>')
    out.append("</svg>")
    return "".join(out)


def _flag_table(view):
    rows = "".join(
        f"<tr><td>{html.escape(p['a'])} vs {html.escape(p['b'])}</td><td>{_pct(p['confusion'])}</td><td>{_pct(p['coverage'])}</td>"
        f"<td><span class='chip'>{html.escape(p['fix'])}</span>{(' or <span class=chip>' + html.escape(p['fix_alt']) + '</span>') if p.get('fix_alt') else ''}</td></tr>"
        for p in view["flagged"])
    return ("<table><tr><th>Blind spot</th><th>Confused</th><th>Sharp-cut coverage</th><th>Suggested addition</th></tr>" + rows + "</table>")


def render_html(r, title="Panel design report", dataset=""):
    cc = r["proofpanel"] if "proofpanel" in r else r["cellcover"]   # reports made before 0.3.0
    parts = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
             f"<title>{html.escape(title)}</title><meta name='claude:search' content='A panel design report: a recommended small set of measurements for telling cell types or classes apart, with a certificate of how close it is to the best possible, expected accuracy, a heatmap of which classes get confused, blind spots with one suggested addition each, and an audit of an existing panel. Also called a marker panel report or probe panel audit.'>"
             f"<style>{CSS}</style></head><body><main>",
             f"<h1>{html.escape(title)}</h1><p class='sub'>{html.escape(dataset)} · {r['n_cells']:,} reference cells · {len(r['classes'])} classes · "
             f"{r['n_candidates']:,} candidate measurements · budget {r['budget']}</p>",
             "<div class='kpis'>",
             f"<div class='kpi'><b>{_pct(cc['ratio'])}</b><span>certified share of the best possible {r['budget']}-measurement panel (LP bound)</span></div>",
             f"<div class='kpi'><b>{_pct(cc['bacc_cv'])}</b><span>expected balanced accuracy (3-fold cross-validation on the reference)</span></div>",
             f"<div class='kpi'><b>{_pct(cc['coverage'])}</b><span>of cell-vs-class comparisons with at least one sharp cut</span></div>",
             "</div>",
             "<h2>Recommended panel</h2><div class='genes'>" + "".join(f"<span class='chip'>{html.escape(g)}</span>" for g in cc["genes"]) + "</div>",
             f"<p class='note'>Chosen by ProofPanel ({html.escape(cc['method'])}). The certificate bounds how much better any panel of this size could do on the coverage objective.</p>",
             "".join(f"<p class='note warn'>{html.escape(t[:1].upper() + t[1:])}.</p>" for t in cc.get("notes", [])),
             "<h2>Blind spots and fixes</h2><p class='note'>The class pairs this panel confuses most on the reference, and the single measurement that adds the missing sharp cut.</p>",
             _flag_table(cc),
             "<h2>Where the panel confuses classes</h2><p class='note'>Row = true class, column = called class; darker orange = more confusion. Hover a square for the rate.</p>",
             _heatmap(r["classes"], cc["conf_mat"], "Confusion of the recommended panel")]
    if "user" in r:
        u = r["user"]
        parts += ["<h2>Audit of your current panel</h2>",
                  "<table><tr><th></th><th>Your panel</th><th>Recommended</th></tr>"
                  f"<tr><td>Measurements</td><td>{len(u['genes'])}</td><td>{len(cc['genes'])}</td></tr>"
                  f"<tr><td>Certified share of best possible</td><td>{_pct(u['ratio'])}</td><td>{_pct(cc['ratio'])}</td></tr>"
                  f"<tr><td>Expected balanced accuracy</td><td>{_pct(u['bacc_cv'])}</td><td>{_pct(cc['bacc_cv'])}</td></tr>"
                  f"<tr><td>Comparisons with a sharp cut</td><td>{_pct(u['coverage'])}</td><td>{_pct(cc['coverage'])}</td></tr></table>",
                  ("<p class='note warn'>Not found in the reference: " + ", ".join(html.escape(g) for g in u["missing"]) + "</p>") if u["missing"] else "",
                  "<h2>Your panel's blind spots</h2>", _flag_table(u)]
        if u["swaps"]:
            parts.append("<h2>Best single swaps for your panel</h2><table><tr><th>Drop</th><th>Add</th><th>Coverage gain</th></tr>" + "".join(
                f"<tr><td><span class='chip'>{html.escape(str(s['drop']))}</span></td><td><span class='chip'>{html.escape(str(s['add']))}</span></td><td>+{s['gain']:.2f}</td></tr>"
                for s in u["swaps"]) + "</table>")
    parts.append("<h2>How to read this</h2><p class='note'>Accuracy is estimated by cross-validation on the reference you supplied; a new donor, batch or "
                 "instrument usually scores lower. The certificate is a mathematical bound on the coverage objective, not on accuracy. "
                 "ProofPanel works best when each measurement means something on its own (genes, protein markers, energy windows) and when the "
                 "budget is small relative to the number of classes.</p></main></body></html>")
    return "".join(parts)


def _load(path, label, donor):
    if path.endswith(".h5ad"):
        import anndata as ad
        a = ad.read_h5ad(path)
        return a.X, a.obs[label].astype(str).values, list(a.var_names), (a.obs[donor].astype(str).values if donor else None)
    import pandas as pd
    d = pd.read_csv(path); y = d.pop(label).astype(str).values; g = d.pop(donor).astype(str).values if donor else None
    return d.values.astype(np.float32), y, list(d.columns), g


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data"); ap.add_argument("--label", required=True); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--panel", help="text file, one measurement per line"); ap.add_argument("--donor", help="column of donor/batch IDs (stable cuts)")
    ap.add_argument("--out", default="report.html"); ap.add_argument("--title", default="Panel design report"); ap.add_argument("--json")
    a = ap.parse_args(argv)
    X, y, names, groups = _load(a.data, a.label, a.donor)
    panel = [l.strip() for l in open(a.panel) if l.strip()] if a.panel else None
    r = analyze(X, y, names, a.n, panel, groups)
    open(a.out, "w").write(render_html(r, a.title, a.data))
    if a.json: json.dump(r, open(a.json, "w"), indent=1, default=float)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
