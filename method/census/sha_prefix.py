import hashlib, sys
from pathlib import Path
lines = Path(sys.argv[1]).read_bytes().decode("utf-8").split("\n")
want = sys.argv[2]
for k in range(1, len(lines) + 1):
    for trail in ("", "\n"):
        body = "\n".join(lines[:k]) + trail
        if hashlib.sha256(body.encode()).hexdigest().startswith(want):
            print("prefix match: lines 1 to", k, "trailing newline" if trail else "no trailing newline", "| line", k, "=", lines[k-1][:100])
print("done")
