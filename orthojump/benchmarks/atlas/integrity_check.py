"""Checks for the CPU faults of 5 December (hardware_faults_2026-12-05.log; the PREREG's "During the run").

  1. Lists every corrected hardware error Windows has logged (System log, WHEA-Logger). Also lists every panel or
     outside run whose window [t_fold, t_end], widened by 60 s on each side, contains one. Those runs are recomputed
     and compared.
  2. Recompute checks: for each pair of files, compares every key present in both.
     - Panels: every method's genes at every size, and the certificate.
     - Outside: the genes chosen by runs that are ok in both files.
  3. Lists outside runs that needed more than one attempt, with each attempt's status.
  4. Lists panels with fewer genes than their size.
  5. The recorded label-order check (ceil_orders.json, added 6 December): its order 0 must reproduce the registered
     scGeneFit panel in ceil_outside.json, key for key. Its runs are also in checks 1 and 3.

  python -I integrity_check.py                  (the faulty first hour against the main files, and the recompute files
                                                 ceil_*_check.json when they exist)
  python -I integrity_check.py A.json B.json    (two panel files, or two outside files)
Writes integrity_check.log. Reads no accuracy.
"""
import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
MARGIN = 60
LINES = []


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def whea_events():
    """(epoch seconds, event id, fields) for every WHEA-Logger event in the System log, oldest first"""
    q = "*[System[Provider[@Name='Microsoft-Windows-WHEA-Logger']]]"
    r = subprocess.run(["wevtutil", "qe", "System", f"/q:{q}", "/f:xml"], capture_output=True, text=True,
                       errors="replace")
    out = []
    for ev in ET.fromstring("<Events>" + r.stdout + "</Events>").findall("e:Event", NS):
        s = ev.find("e:System", NS)
        t = s.find("e:TimeCreated", NS).get("SystemTime")
        when = datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
        data = {d.get("Name"): d.text for d in ev.findall("e:EventData/e:Data", NS)}
        out.append((when, int(s.find("e:EventID", NS).text), data))
    return sorted(out, key=lambda e: e[0])


def local(t):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))


def load(path):
    return json.load(open(path)) if os.path.exists(path) else None


def kind(d):
    """'panels' or 'outside', from a file's records"""
    return "panels" if any("panels" in v for v in d.values()) else "outside"


def compare(pa, pb):
    a, b = load(pa), load(pb)
    if a is None or b is None:
        say(f"  {os.path.basename(pa)} vs {os.path.basename(pb)}: {'missing' if a is None else 'ok'} / "
            f"{'missing' if b is None else 'ok'} (no comparison)")
        return
    both = sorted(set(a) & set(b))
    same, diff, skipped = 0, [], 0
    for k in both:
        if kind(a) == "panels":
            ok = a[k]["panels"] == b[k]["panels"] and all(
                a[k]["cert"][n][f] == b[k]["cert"][n][f] for n in a[k]["cert"] for f in ("method", "value", "bound"))
        else:
            if a[k]["status"] != "ok" or b[k]["status"] != "ok":
                skipped += 1
                continue
            ok = a[k]["sel"] == b[k]["sel"]
        same += ok
        if not ok:
            diff.append(k)
    say(f"  {os.path.basename(pa)} vs {os.path.basename(pb)}: {len(both)} keys in both; identical {same}, "
        f"different {len(diff)}" + (f", not comparable (a failed run) {skipped}" if skipped else ""))
    for k in diff:
        say(f"    DIFFERENT: {k}")


def main():
    ev = whea_events()
    say(f"Corrected hardware errors in the System log: {len(ev)}")
    for t, i, d in ev:
        say(f"  {local(t)}  event {i}; APIC {d.get('ApicId')}; bank {d.get('MCABank')}; status {d.get('MciStat')}; "
            f"error type {d.get('ErrorType')}")
    panel_files = [os.path.join(HERE, f) for f in ("ceil_panels.json", "ceil_panels_check.json")]
    run_files = [os.path.join(HERE, f) for f in ("ceil_outside.json", "ceil_outside_check.json", "ceil_orders.json",
                                                  "ceil_orders_check.json")]
    files = panel_files + run_files
    say("")
    say(f"Runs whose window (fold data to panel, +/- {MARGIN} s) contains one:")
    hit = 0
    for p in files:
        d = load(p) or {}
        for k, v in d.items():
            if "t_fold" not in v:
                continue
            for t, _, _ in ev:
                if v["t_fold"] - MARGIN <= t <= v["t_end"] + MARGIN:
                    say(f"  {os.path.basename(p)}: {k} (made {local(v['t_fold'])} to {local(v['t_end'])}; error at {local(t)})")
                    hit += 1
                    break
    say(f"  {hit} run(s)")
    say("")
    say("Recompute checks:")
    pairs = [tuple(sys.argv[1:3])] if len(sys.argv) >= 3 else [
        ("ceil_panels_faulty_2026-12-05.json", "ceil_panels.json"),
        ("ceil_outside_faulty_2026-12-05.json", "ceil_outside.json"),
        ("ceil_panels.json", "ceil_panels_check.json"),
        ("ceil_outside.json", "ceil_outside_check.json"),
        ("ceil_orders.json", "ceil_orders_check.json")]
    for pa, pb in pairs:
        compare(os.path.join(HERE, pa), os.path.join(HERE, pb))
    say("")
    say("Outside runs with more than one attempt:")
    n = 0
    for p in run_files:
        for k, v in (load(p) or {}).items():
            if len(v.get("attempts", [])) > 1:
                n += 1
                say(f"  {os.path.basename(p)}: {k}: " + " | ".join(s.splitlines()[0][:90] for s in v["attempts"]))
    say(f"  {n} run(s)")
    say("")
    # orthojump 0.2.x (the 6 December handoff) fixed select(n) returning fewer than n picks when the exact ILP stops
    # early; this run is pinned to the 4 December library, so every saved panel is checked for its full size
    say("Panels with fewer genes than their size (the select(n) fault fixed in orthojump 0.2.x):")
    short, chosen = [], {}
    for p in panel_files:
        for k, v in (load(p) or {}).items():
            for size, P in v.get("panels", {}).items():
                for m, g in P.items():
                    for gg in (g if m == "random" else [g]):
                        if len(gg) != int(size):
                            short.append(f"{os.path.basename(p)}: {k} {m} at {size}: {len(gg)} genes")
            for c in v.get("cert", {}).values():
                chosen[c["method"]] = chosen.get(c["method"], 0) + 1
    for s in short:
        say("  " + s)
    say(f"  {len(short)} panel(s); frozen chosen by {chosen or 'nothing yet'}")
    say("")
    say("scGeneFit order 0 of the label-order check (ceil_orders.json) against the registered panel (ceil_outside.json):")
    R, O = load(os.path.join(HERE, "ceil_orders.json")) or {}, load(os.path.join(HERE, "ceil_outside.json")) or {}
    same, diff, skipped = 0, [], 0
    for k, v in R.items():
        reg = O.get(k[:-len("scgenefit_orders")] + "scgenefit")
        if v["status"] != "ok" or not reg or reg["status"] != "ok":
            skipped += 1
            continue
        if v["sel0"] == reg["sel"]:
            same += 1
        else:
            diff.append(k)
    say(f"  identical {same}, different {len(diff)}, not comparable (missing or failed) {skipped}")
    for k in diff:
        say(f"    DIFFERENT: {k}")
    with open(os.path.join(HERE, "integrity_check.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
