"""Shorten paths in the smoke-test log: the work folder to <work>, the spatial folder to ., the home folder to ~.
Called by smoke/smoke_test.sh:  python -I -B smoke/scrub_log.py WORK SPATIAL_DIR RAW.log OUT.log"""
import os
import re
import sys


def forms(p):
    """the spellings a Windows path takes in this log: C:/x, C:\\x and Git Bash's /c/x (longest first)"""
    p = p.replace("\\", "/").rstrip("/")
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    if m:
        p = f"{m.group(1).upper()}:/{m.group(2)}"
    out = {p, p.replace("/", "\\")}
    m = re.match(r"^([A-Za-z]):/(.*)$", p)
    if m:
        for d in (m.group(1).upper(), m.group(1).lower()):
            out |= {f"{d}:/{m.group(2)}", f"{d}:\\{m.group(2)}".replace("/", "\\"), f"/{d.lower()}/{m.group(2)}"}
    return sorted(out, key=len, reverse=True)


work, spd, src, dst = sys.argv[1:5]
s = open(src, encoding="utf-8", errors="replace").read()
for p in forms(work):
    s = s.replace(p, "<work>")
for p in forms(spd):
    s = s.replace(p + "/", "").replace(p + "\\", "").replace(p, ".")
for p in forms(os.path.expanduser("~")):
    s = s.replace(p, "~")
s = re.sub(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s'\"]+", "~", s)        # any other user folder
s = re.sub(r"/[a-z]/Users/[^/\s'\"]+", "~", s)
HEADER = ("SMOKE TEST ON SYNTHETIC (RANDOM) DATA. No number or verdict below is a result of the spatial test.\n"
          "It shows only that the scripts run end to end on files in the real layout (smoke/smoke_test.sh).\n\n")
s = HEADER + s
open(dst, "w", encoding="utf-8", newline="\n").write(s)
print(f"wrote {os.path.basename(dst)}")
