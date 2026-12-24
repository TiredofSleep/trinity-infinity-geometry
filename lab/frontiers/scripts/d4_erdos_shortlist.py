"""Direction 4. Shortlist open Erdos problems that suit geometric pattern work.
Input: data/problems.yaml from github.com/teorth/erdosproblems (public database, cloned 2026-12-23).
Filter: still open; tagged geometry / distances / packing-type topics; has a formal (Lean) statement so a proof
can be machine-checked; has an OEIS sequence so there is something to compute. Sorted by fewest forum proof claims."""
import yaml, sys, collections
P = yaml.safe_load(open(sys.argv[1]))
st = collections.Counter(p["status"]["state"] for p in P)
print("problems:", len(P)); print("status counts:", dict(st.most_common(8)))
geo = {"geometry", "distances", "convex", "packing", "covering", "discrepancy", "polyominoes", "combinatorial geometry"}
tags = collections.Counter(t for p in P for t in p.get("tags", []))
print("tags matched:", {t: tags[t] for t in tags if any(g in t for g in geo)})
rows = []
for p in P:
    t = set(p.get("tags", []))
    if p["status"]["state"] != "open": continue
    if not any(any(g in x for g in geo) for x in t): continue
    oe = [o for o in p.get("oeis", []) if o.startswith("A")]
    f = p.get("formalized", {}).get("state") == "yes"
    fo = p.get("forum", {})
    rows.append((p["number"], f, oe, fo.get("posts", 0), fo.get("proof_claims", 0), p.get("prize", "no"), sorted(t)))
print("open + geometric:", len(rows), "| with formal statement:", sum(r[1] for r in rows), "| with formal statement and OEIS:", sum(1 for r in rows if r[1] and r[2]))
print("\nShortlist (formal statement and OEIS sequence), least-claimed first:")
for r in sorted([r for r in rows if r[1] and r[2]], key=lambda r: (r[4], r[3])):
    print(f"  #{r[0]:>5}  prize {r[5]:>6}  posts {r[3]:>3}  proof claims {r[4]:>2}  OEIS {','.join(r[2]):24s} {', '.join(r[6])}")
