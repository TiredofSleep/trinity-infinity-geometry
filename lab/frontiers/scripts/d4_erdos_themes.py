"""Quick search: which Erdos problems touch the program's themes?  python erdos_themes.py PROBLEMS_YAML LEAN_DIR
Joins teorth/erdosproblems metadata (status, tags, OEIS, forum) with the statements written as docstrings in
google-deepmind/formal-conjectures, and prints open problems whose statement matches each theme."""
import os, re, sys, yaml
P = {str(p["number"]): p for p in yaml.safe_load(open(sys.argv[1], encoding="utf-8"))}
D = sys.argv[2]
themes = {
    "three-part sums (x+y=z, x+z=2y, three unit fractions)": r"sum-free|sum free|\bschur|x\s*\+\s*y\s*=\s*z|a\s*\+\s*b\s*=\s*c|three[- ]term|3[- ]term|\b3-AP|progressions? of length 3|three unit fractions|1/x\s*\+\s*1/y\s*\+\s*1/z|4/n",
    "triangles and isosceles": r"triangle|isosceles|equilateral",
    "lattices": r"lattice|hexagonal|eisenstein",
    "collinear points and cubic curves": r"collinear|orchard|ordinary line|cubic curve|no three|three points on a line",
    "digits and bases": r"\bbase \$?\d|\bin base\b|digit|ternary|binary expansion|decimal expansion|repunit|powers of 3|powers of three",
    "magic squares, Hadamard, determinants": r"magic|hadamard|determinant",
    "Steiner triple systems and designs": r"steiner|triple system|block design",
    "spheres, packing, contact": r"sphere|spherical|kissing|packing|touching|contact",
}
rows = []
for fn in os.listdir(D):
    m = re.fullmatch(r"(\d+)\.lean", fn)
    if not m: continue
    n = m.group(1); s = open(os.path.join(D, fn), encoding="utf-8").read()
    docs = re.findall(r"/-[-!](.*?)-/", s, flags=re.S)
    text = " ".join(" ".join(d.split()) for d in docs)
    text = re.sub(r"Copyright.*?limitations under the License\.", "", text)
    meta = P.get(n, {}); st = meta.get("status", {}).get("state", "?")
    opens = len(re.findall(r"category research open", s)); solved = len(re.findall(r"category research solved", s))
    rows.append((int(n), st, meta.get("tags", []), meta.get("oeis", []), meta.get("prize", "no"), meta.get("forum", {}), text, opens, solved))
rows.sort()
print(f"problems with Lean files: {len(rows)}; metadata entries: {len(P)}")
for name, pat in themes.items():
    hits = [r for r in rows if re.search(pat, r[6], flags=re.I) and r[1].startswith("open")]
    print(f"\n=== {name}: {len(hits)} open")
    for (n, st, tags, oe, prize, fo, text, o, sv) in hits:
        stmt = re.sub(r"\*?References?:?\*?.*?(?=Let |Is |Are |Does |Do |Find |Show |Prove |Estimate |What |For |If |Must |Can |How |Suppose )", "", text, count=1)
        print(f"  #{n:>4} {st:12s} prize {prize:>6} posts {fo.get('posts', 0):>3} claims {fo.get('proof_claims', 0):>2} "
              f"OEIS {','.join(o for o in oe if str(o).startswith('A'))[:30]:30s} {', '.join(tags)[:45]}")
        print(f"        {stmt[:230]}")
