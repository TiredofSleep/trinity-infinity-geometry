"""Splits mouse lung's remaining panel keys across extra processes, and folds their keys into ceil_panels.json
afterwards (PREREG_2026-12-05_brightness_ceiling.md, the note of 7 December, about 9:30 pm).

ceil_panels.py computes, in order, every key missing from its --out file. So an extra process gets its own file, which
holds a placeholder for every key of the atlas except the ones left to it, and it computes exactly those:

  python -I ceil_split.py seed ceil_panels_lung2.json "mouse_lung|S|2" "mouse_lung|S|4"
  python -I ceil_panels.py --out=ceil_panels_lung2.json mouse_lung
  python -I ceil_split.py fold          (once every process writing panels has ended; before ceil_merge.py)

seed refuses, writing nothing, if the file exists, if a key is already in the run's files (ceil_panels.json,
ceil_panels_kidney.json), or if a key is already left to another extra file.

fold copies every computed record of the extra files (ceil_panels_lung*.json), never a placeholder, into
ceil_panels.json. A key the main file already has keeps the main file's record; if the two were computed separately
(different t_fold), their panels and certificates are compared as integrity_check.py compares the recompute check, and
the result is printed. It refuses, writing nothing, if a record is neither a placeholder nor complete, if the main file
holds a placeholder, if two extra files computed the same key, or if a process writing panels is still running. It
names the keys still missing afterwards. The extra files and their logs are kept. Reads no accuracy.

  python -I ceil_split.py --dir=DIR ...      (the same files in another folder: the smoke test; no process check)
"""
import fnmatch
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import atlas_lib as L  # noqa: E402

OPTS = L.pop_options()
WHERE = os.path.abspath(OPTS.get("dir", HERE))
MAIN, SHARD = "ceil_panels.json", "ceil_panels_kidney.json"
EXTRA = "ceil_panels_lung*.json"
FOLDS = 5                                       # atlas_lib.donor_folds: GroupKFold(5)
MARK = "placeholder"
FIELDS = ("types", "n_train", "n_test", "n_sub", "test_donors", "ceiling", "pool", "removed", "removed_symbols",
          "panels", "cert", "sec", "peak_gb", "t_fold", "t_end")      # every field ceil_panels.py writes


def load(name):
    p = os.path.join(WHERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def all_keys(name):
    """the atlas's keys in the order ceil_panels.py computes them"""
    return [f"{name}|{arm}|{f}" for f in range(FOLDS) for arm in L.ARMS[name]]


def is_placeholder(rec):
    return isinstance(rec, dict) and set(rec) == {MARK}


def complete(rec):
    return isinstance(rec, dict) and MARK not in rec and all(f in rec for f in FIELDS)


def extras():
    """{file name: records} of every extra file"""
    return {os.path.basename(p): json.load(open(p)) for p in sorted(glob.glob(os.path.join(WHERE, EXTRA)))}


def same_panels(a, b):
    """integrity_check.compare's test for panel records: every panel, and the certificate's method, value, bound"""
    return a["panels"] == b["panels"] and all(
        a["cert"][n][f] == b["cert"][n][f] for n in a["cert"] for f in ("method", "value", "bound"))


def panel_writers():
    """command lines of running ceil_panels.py processes that write the run's files or an extra file"""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
          "ForEach-Object { $_.CommandLine }")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        sys.exit("could not list running processes; nothing written")
    return [c for c in r.stdout.splitlines()
            if "ceil_panels.py" in c and "--out=ceil_panels_check.json" not in c]


def seed(fname, mine):
    if not mine or os.path.basename(fname) != fname or not fnmatch.fnmatch(fname, EXTRA):
        sys.exit("seed ceil_panels_lungN.json KEY ...")
    names = {k.split("|")[0] for k in mine}
    name = names.pop() if len(names) == 1 else None
    if name not in L.ARMS:
        sys.exit("the keys must belong to one atlas")
    keys = all_keys(name)
    bad = [k for k in mine if k not in keys]
    if bad:
        sys.exit(f"{bad[0]} is not a key of {name}; nothing written")
    path = os.path.join(WHERE, fname)
    if os.path.exists(path):
        sys.exit(f"{fname} exists; nothing written")
    made = {**(load(SHARD) or {}), **(load(MAIN) or {})}
    done = [k for k in mine if k in made]
    if done:
        sys.exit(f"{done[0]} is already in the run's files; nothing written")
    for other, d in extras().items():
        if not any(k.split("|")[0] == name for k in d):
            continue
        clash = [k for k in mine if not is_placeholder(d.get(k))]
        if clash:
            sys.exit(f"{clash[0]} is already left to {other}; nothing written")
    rec = {k: {MARK: "left to another process; see ceil_split.py"} for k in keys if k not in mine}
    L.save_json(rec, path)
    print(f"wrote {fname}: placeholders for {len(rec)} of {name}'s {len(keys)} keys; "
          f"it computes {', '.join(k for k in keys if k in mine)}")


def fold():
    if "dir" not in OPTS:
        running = panel_writers()
        if running:
            sys.exit(f"a process writing panels is still running ({running[0].strip()[-80:]}); nothing written")
    main = load(MAIN) or {}
    held = [k for k, v in main.items() if not isinstance(v, dict) or MARK in v]
    if held:
        sys.exit(f"{MAIN} holds a placeholder or a malformed record ({held[0]}); nothing written")
    ex = extras()
    if not ex:
        print("no extra files")
        return
    add, lines, seen = {}, [], {}
    for fname, d in ex.items():
        for k in sorted(d, key=lambda k: (k.split("|")[0], int(k.split("|")[2]), k.split("|")[1])):
            v = d[k]
            if is_placeholder(v):
                continue
            if not complete(v):
                sys.exit(f"{fname}: {k} is neither a placeholder nor a complete record; nothing written")
            if k in seen:
                sys.exit(f"{k} was computed in both {seen[k]} and {fname}; nothing written")
            seen[k] = fname
            if k not in main:
                add[k] = v
                lines.append(f"{k}: added from {fname}")
            elif main[k] == v:
                lines.append(f"{k}: already folded")
            elif main[k].get("t_fold") == v.get("t_fold"):
                sys.exit(f"{k}: {fname}'s record differs from {MAIN}'s but has the same t_fold; nothing written")
            else:
                lines.append(f"{k}: made twice ({MAIN} and {fname}): "
                             f"{'identical' if same_panels(main[k], v) else 'DIFFERENT'} panels and certificate; "
                             f"{MAIN}'s record kept")
    main.update(add)
    for name in sorted({k.split("|")[0] for k in seen}):
        keys = all_keys(name)
        missing = [k for k in keys if k not in main]
        lines.append(f"{name}: {len(keys) - len(missing)} of {len(keys)} keys in {MAIN}"
                     + (f"; missing {', '.join(missing)}" if missing else ""))
    if add:
        L.save_json(main, os.path.join(WHERE, MAIN))
    print("\n".join(lines))
    print(f"wrote {MAIN}: {len(main)} keys ({len(add)} added)" if add else f"{MAIN} unchanged")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["seed"] and len(args) > 2:
        seed(args[1], args[2:])
    elif args == ["fold"]:
        fold()
    else:
        sys.exit(__doc__)
