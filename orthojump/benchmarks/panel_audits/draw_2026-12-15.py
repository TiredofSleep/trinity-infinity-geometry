"""The registered draw (PREREG_2026-12-15_published_panels.md; final list in CANDIDATES_2026-12-15.md, section B).

Reads the qualifying panels in draw order from section B, checks the order rule (OMIPs by number, then the standard
tubes by Python sorted() on their names), and draws 6 with
numpy.random.default_rng(20261215).choice(n, size=min(6, n), replace=False).

Usage: python -I draw_2026-12-15.py CANDIDATES_2026-12-15.md
"""
import re
import sys

import numpy as np


def panels(path):
    text = open(path, encoding="utf-8").read()
    sec = text.split("### (B) Qualifying panels in draw order", 1)[1].split("\n### ", 1)[0]
    rows = re.findall(r"^(\d+)\. \*\*(.+?)\*\*", sec, flags=re.M)
    assert [int(i) for i, _ in rows] == list(range(len(rows))), "indices must run 0..n-1"
    return [name for _, name in rows]


def main():
    names = panels(sys.argv[1])
    omips = [n for n in names if n.startswith("OMIP-")]
    rest = names[len(omips):]
    assert names[:len(omips)] == omips and not any(n.startswith("OMIP-") for n in rest), "OMIPs come first"
    numbers = [int(re.match(r"OMIP-(\d+)", n).group(1)) for n in omips]
    assert numbers == sorted(numbers), "OMIPs must be in number order"
    assert rest == sorted(rest), "the standard tubes must be in sorted() order"
    n = len(names)
    drawn = np.random.default_rng(20261215).choice(n, size=min(6, n), replace=False)
    print(f"numpy {np.__version__}; n = {n}; drawn indices, in draw order: {[int(i) for i in drawn]}")
    for i in drawn:
        print(f"  {int(i):2d}  {names[int(i)]}")


if __name__ == "__main__":
    main()
