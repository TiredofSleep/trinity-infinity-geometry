#!/usr/bin/env python3
"""Tests for coherence_router (the two-value version of 25 December 2026). Run: python test_coherence_router.py
The first version's tests imported a module that was not in the repository, so they never ran; they are in git
history. The full test record is in tests/."""
import math
import random
import sys

sys.path.insert(0, '.')
from coherence_router import classify

ok = fail = 0


def check(name, got, want):
    global ok, fail
    good = got == want
    ok += good
    fail += not good
    print(("  ok    " if good else "  FAIL  ") + f"{name}: {got}" + ("" if good else f" (expected {want})"))


def logistic(r, n=100, x=0.3):
    s = [x]
    for _ in range(n - 1):
        s.append(r * s[-1] * (1 - s[-1]))
    return s


print("coherence_router tests")
check("logistic map, r = 3.8 (chaos)", classify(logistic(3.8)), "MOLECULAR")
check("logistic map, r = 3.2 (period 2)", classify(logistic(3.2)), "CELLULAR")
check("constant series", classify([0.5] * 20), "CRYSTAL")
check("sine wave", classify([0.5 + 0.3 * math.sin(i * 0.3) for i in range(100)]), "CELLULAR")
random.seed(1)
check("white noise is refused", classify([random.random() for _ in range(200)]), "UNMODELLED")
s = logistic(3.8, 200)
check("the same chaos in other units (37 x + 50)", classify([37 * v + 50 for v in s]), classify(s))
print(f"{ok} passed, {fail} failed")
sys.exit(1 if fail else 0)
