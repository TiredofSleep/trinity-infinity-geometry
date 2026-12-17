"""Merges the brightness-ceiling run's two extra files into the main files (PREREG_2026-12-05_brightness_ceiling.md,
"Two more processes", 7 December, before any accuracy was read).

From 7 December a third process made kidney's panels (ceil_panels_kidney.json) and a fourth ran mouse lung's SpaPROS
and scGeneFit (ceil_outside_lung.json), on atlases the main processes did not touch. Run this once every process of
the run has ended, before integrity_check.py and ceil_score.py:
  - a key may be in only one file. If a key is in two files with different records, the merge stops and writes
    nothing (the same record twice, as after a second merge, is fine);
  - writes ceil_panels.json and ceil_outside.json atomically; the extra files and their logs stay as they are.
Reads no accuracy.

  python -I ceil_merge.py            (in this folder)
  python -I ceil_merge.py DIR        (the same files in another folder: the smoke test)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

PAIRS = (("ceil_panels.json", ("ceil_panels_kidney.json",)),
         ("ceil_outside.json", ("ceil_outside_lung.json",)))


def main():
    where = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else HERE
    merged = []
    for main_name, extras in PAIRS:
        path = os.path.join(where, main_name)
        out = json.load(open(path))
        n0 = len(out)
        for name in extras:
            p = os.path.join(where, name)
            if not os.path.exists(p):
                sys.exit(f"{name} is missing; nothing written")
            add = json.load(open(p))
            both = sorted(set(out) & set(add))
            differ = [k for k in both if out[k] != add[k]]
            if differ:
                sys.exit(f"{len(differ)} key(s) in both {main_name} and {name} with different records, "
                         f"e.g. {differ[0]}; nothing written")
            out.update(add)
            print(f"{main_name}: {n0} keys, + {len(add) - len(both)} from {name}"
                  + (f" ({len(both)} already there, identical)" if both else ""))
        merged.append((path, out))
    for path, out in merged:
        L.save_json(out, path)
        print(f"wrote {os.path.basename(path)}: {len(out)} keys")


if __name__ == "__main__":
    main()
