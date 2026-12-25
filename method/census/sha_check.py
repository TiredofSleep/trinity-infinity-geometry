# Verify sha256 seals recorded inside the frontiers registration files ("sha256 of this file as saved (everything above this line): <hex>").
import hashlib, re, sys
from pathlib import Path
root = Path(sys.argv[1])
for name in sys.argv[2:]:
    raw = (root / name).read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    for i, l in enumerate(lines):
        m = re.search(r"sha256 of this file[^:]*\(everything above this line\):\s*([0-9a-f]{16,64})", l)
        if not m:
            continue
        want = m.group(1)
        above = lines[:i]
        ok = []
        for nl in ("\n", "\r\n"):
            for trail in (True, False):
                for strip_blank in (False, True):
                    a = above[:]
                    if strip_blank:
                        while a and a[-1].strip() == "":
                            a.pop()
                    body = nl.join(x.rstrip("\r") for x in a) + (nl if trail else "")
                    h = hashlib.sha256(body.encode("utf-8")).hexdigest()
                    if h.startswith(want):
                        ok.append(f"{'CRLF' if nl == chr(13)+chr(10) else 'LF'}, trailing newline={trail}, blank lines stripped={strip_blank}")
        print(f"{name}:{i+1}: recorded {want[:16]}... -> {'MATCH (' + ok[0] + ')' if ok else 'no match under 8 conventions'}")
