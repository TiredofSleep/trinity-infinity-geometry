"""Set W, between stages 1 and 2: the curves that go to stage 2. Every class from d1w_stage1.py (all passed its checks:
PARI's conductor = the table's, the model minimal, |Delta| = prod p^v_p with the table's valuations and sign), less
the prime conductors, which set P opened. A conductor is prime here when the table's own list of bad primes is that
one number (the list Stein and Watkins give and stage 1 checked against PARI's ellglobalred); no test is run.
Usage: python d1w_inputs.py   (in the folder that holds s1_005.jsonl .. s1_019.jsonl; writes w_in_005 .. w_in_019)
Stage 2 then ran as: d1w_stage2.py w_in_0XX.jsonl s2_0XX.jsonl, five tables at a time, each at below-normal priority.
"""
import json

tot, prime, kept = 0, 0, 0
for k in range(5, 20):
    rows = [json.loads(s) for s in open(f"s1_{k:03d}.jsonl", encoding="utf-8")]
    out = []
    for r in rows:
        tot += 1
        assert r["cond_ok"] and r["minimal"] and r["disc_ok"] and r["N"] >= 500000
        if len(r["primes"]) == 1 and r["primes"][0] == r["N"]:      # prime conductor: opened in set P
            prime += 1
            continue
        out.append(r)
    kept += len(out)
    open(f"w_in_{k:03d}.jsonl", "w", encoding="utf-8").write("".join(json.dumps(r) + "\n" for r in out))
print(f"rank-2 classes with N in [500000, 2000000): {tot}; prime conductors left out (set P): {prime}; kept {kept}")
