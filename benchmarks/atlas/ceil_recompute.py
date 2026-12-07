"""Prepares and tidies the brightness-ceiling run's recompute check (PREREG_2026-12-05_brightness_ceiling.md, "Recompute
check, chosen now", and the note of 7 December, evening): fold 0 of arm P on each atlas is computed a second time into
ceil_panels_check.json and ceil_outside_check.json, and integrity_check.py compares those keys with the run's.

ceil_panels.py and ceil_outside.py compute every key missing from their --out file, in order. So:
  - outside: before a check run, every other key of the atlas is copied into the check file from the run's own files
    ("seed"). The check run then computes exactly fold 0, arm P: nine runs per atlas;
  - panels: a panel key takes well over half an hour, so a panel check runs with --hours=0.5, which stops it before the
    key after fold 0, arm P. For fetal gut, whose arm U comes first, fetal_gut|U|0 is copied in beforehand ("seed");
  - after the check runs, "strip" removes the copies again, so that each check file holds only keys computed twice
    and integrity_check.py compares only those. It first checks that each of them really was computed again (its
    t_fold differs from the original's); if one was not, it stops and writes nothing.
The run's own files are only read. Reads no accuracy.

  python -I ceil_recompute.py seed outside fetal_gut mouse_lung
  python -I ceil_recompute.py seed panels fetal_gut
  python -I ceil_recompute.py strip
  python -I ceil_recompute.py --dir=DIR ...      (the same files in another folder: the smoke test)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas_lib as L  # noqa: E402

OPTS = L.pop_options()
import ceil_outside as CO  # noqa: E402  (its plan() and retry rule; importing it runs nothing)

WHERE = os.path.abspath(OPTS.get("dir", HERE))
SOURCES = {"panels": ("ceil_panels.json", "ceil_panels_kidney.json"),
           "outside": ("ceil_outside.json", "ceil_outside_lung.json")}
CHECK = {"panels": "ceil_panels_check.json", "outside": "ceil_outside_check.json"}
FOLDS = 5                                       # atlas_lib.donor_folds: GroupKFold(5)


def load(name):
    p = os.path.join(WHERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def sources(kind):
    """every key of the run's files of one kind (the main file and the extra process's)"""
    out = {}
    for name in SOURCES[kind]:
        d = load(name) or {}
        clash = [k for k in d if k in out and out[k] != d[k]]
        if clash:
            sys.exit(f"{clash[0]} differs between the run's files; nothing written")
        out.update(d)
    return out


def target(key):
    """fold 0 of arm P: the keys the check computes again"""
    p = key.split("|")
    return p[1] == "P" and p[2] == "0"


def expected(kind, name):
    if kind == "panels":
        return [f"{name}|{arm}|{f}" for f in range(FOLDS) for arm in L.ARMS[name]]
    return [f"{name}|{arm}|{f}|{n}|{m}" for f in range(FOLDS) for arm, ms in CO.plan(name) for m in ms for n in L.SIZES]


def seed(kind, names):
    assert kind in CHECK and names and all(n in L.ARMS for n in names), "seed panels|outside ATLAS ..."
    src, chk = sources(kind), load(CHECK[kind]) or {}
    add = {}
    for name in names:
        if kind == "outside":
            need = [k for k in expected(kind, name) if not target(k)]
            unfinished = [k for k in need if k not in src or CO.needs_run(src[k])]
        else:                                   # only the keys before fold 0, arm P: --hours=0.5 stops the rest
            arms = L.ARMS[name]
            need = [f"{name}|{arm}|0" for arm in arms[:arms.index("P")]]
            unfinished = [k for k in need if k not in src]
        if unfinished:
            sys.exit(f"{name}: {len(unfinished)} key(s) not finished in the run's files, e.g. {unfinished[0]}; "
                     f"nothing written")
        clash = [k for k in need if k in chk and chk[k] != src[k]]
        if clash:
            sys.exit(f"{clash[0]} is already in {CHECK[kind]} with a different record; nothing written")
        again = [k for k in expected(kind, name) if target(k) and k in chk]
        add.update({k: src[k] for k in need})
        print(f"{name}: {len(need)} key(s) to copy into {CHECK[kind]}" + (" (arm P comes first: none)" if not need else "")
              + (f"; {len(again)} key(s) of fold 0, arm P already computed again there" if again else ""))
    chk.update(add)
    L.save_json(chk, os.path.join(WHERE, CHECK[kind]))
    print(f"wrote {CHECK[kind]}: {len(chk)} keys")


def strip():
    out = []
    for kind in ("panels", "outside"):
        chk = load(CHECK[kind])
        if chk is None:
            print(f"{CHECK[kind]}: not there")
            continue
        src = sources(kind)
        keep = {k: v for k, v in chk.items() if target(k)}
        copies = [k for k in chk if not target(k) and src.get(k) == chk[k]]
        extra = [k for k in chk if not target(k) and src.get(k) != chk[k]]
        stale = [k for k in keep if k in src and keep[k].get("t_fold") == src[k].get("t_fold")]
        if stale:
            sys.exit(f"{CHECK[kind]}: {stale[0]} was not computed again (same t_fold as the run's); nothing written")
        new = [k for k in keep if k not in src]
        print(f"{CHECK[kind]}: keeps {len(keep)} key(s) computed again (fold 0, arm P)"
              + (f", {len(new)} of them not in the run's files yet" if new else "")
              + f"; removes {len(copies)} copied key(s)"
              + (f" and {len(extra)} key(s) the check computed beyond fold 0, arm P: " + ", ".join(extra) if extra else ""))
        out.append((os.path.join(WHERE, CHECK[kind]), keep))
    for path, keep in out:
        L.save_json(keep, path)
        print(f"wrote {os.path.basename(path)}: {len(keep)} keys")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["seed"]:
        seed(args[1] if len(args) > 1 else None, args[2:])
    elif args == ["strip"]:
        strip()
    else:
        sys.exit(__doc__)
