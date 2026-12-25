import hashlib, re, sys
from pathlib import Path
root = Path(sys.argv[1])
for name in sys.argv[2:]:
    lines = (root / name).read_bytes().decode("utf-8").split("\n")
    for i, l in enumerate(lines):
        m = re.search(r"\(everything above this line\):\s*([0-9a-f]{64})", l)
        if not m: continue
        want, hits = m.group(1), []
        for drop in range(0, 4):
            base = lines[:i - drop] if drop else lines[:i]
            for strip_blank in (False, True):
                a = base[:]
                if strip_blank:
                    while a and a[-1].strip() == "": a.pop()
                for nl in ("\n", "\r\n"):
                    for trail in ("", "\n", "\n\n"):
                        body = nl.join(x.rstrip("\r") for x in a) + trail.replace("\n", nl)
                        if hashlib.sha256(body.encode("utf-8")).hexdigest() == want:
                            hits.append((drop, strip_blank, repr(nl), repr(trail)))
        print(name, i + 1, "MATCH" if hits else "no match", hits[:2])
