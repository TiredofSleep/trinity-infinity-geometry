"""Shapes, round 12, between stages 1 and 2: the curves of set X that go to stage 2.
As lab/frontiers/scripts/d1w_inputs.py did for set W, with set X's tables and range: every class from d1w_stage1.py
(each passed its checks: PARI's conductor = the table's, the model minimal, |Delta| = prod p^v_p with the table's
valuations and sign), less the prime conductors, which set P opened. A conductor is prime here when the table's own
list of bad primes is that one number; no test is run.
Usage: python -I thin_x_inputs.py S1_DIR   (reads s1_020.jsonl .. s1_049.jsonl there; writes x_in_020 .. x_in_049)
"""
import json
import os
import sys

d = sys.argv[1]
tot, prime, kept = 0, 0, 0
for k in range(20, 50):
    rows = [json.loads(s) for s in open(os.path.join(d, f"s1_{k:03d}.jsonl"), encoding="utf-8")]
    out = []
    for r in rows:
        tot += 1
        assert r["cond_ok"] and r["minimal"] and r["disc_ok"] and 2000000 <= r["N"] < 5000000
        if len(r["primes"]) == 1 and r["primes"][0] == r["N"]:      # prime conductor: opened in set P
            prime += 1
            continue
        out.append(r)
    kept += len(out)
    with open(os.path.join(d, f"x_in_{k:03d}.jsonl"), "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r) + "\n" for r in out))
print(f"rank-2 classes with N in [2000000, 5000000): {tot}; prime conductors left out (set P): {prime}; kept {kept}")
