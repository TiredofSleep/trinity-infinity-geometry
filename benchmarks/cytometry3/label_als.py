"""Labels for the third cytometry test (amendment A1 of PREREG_2026-12-13_size_switch.md).

For each of the 24 FCS files of experiments 3-5, FlowKit (1.3.2, in its own environment; flowkit_env.txt) applies the
experts' gates from that experiment's FlowJo workspace: the sample's own gates, compensation and transforms. Then:
  1. the check (A1 item 2): every gate of the label tree must count within 1% or 20 events (whichever is larger) of
     the count FlowJo stored in the workspace; each membership array must also sum to FlowKit's own count;
  2. the A1 rule (als_labels.assign) gives one label per cell;
  3. the labelled cells' compensated values on the 21 antibody channels are kept, untransformed (c3_lib applies
     arcsinh(x / 150)).
If FlowKit cannot apply a workspace, or any gate misses the check, no npz is written and the exit code is 2 (A1: the
test stops and the author decides). The npz stores labels and files as codes: population (int8) into `populations`,
file_code (int8) into `files`, with each file's experiment, donor and diagnosis.

  <flowkit python> -I -B label_als.py <workspace dir> <fcs dir> <out dir>
writes <out dir>/als_labelled.npz, and label_als.json and label_als.log here (counts only).
"""
import ctypes
import json
import os
import sys
import time
import traceback
import warnings

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

import als_labels as A  # noqa: E402
import workspaces as W  # noqa: E402

EXPERIMENTS = (3, 4, 5)
TOL_ABS, TOL_REL = 20, 0.01
CD45 = "cd45+, SSC-A subset"
N_POPULATIONS = 30


def low_priority():
    """below-normal priority (as atlas_lib.low_priority; that module needs packages this environment lacks)."""
    try:
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def norm(path, name=None):
    """a gate id as a tuple of stripped names, without "root"; FlowKit's paths may be tuples or "/"-joined strings."""
    parts = [x for x in path.split("/") if x] if isinstance(path, str) else list(path)
    if parts and parts[0] == "root":
        parts = parts[1:]
    if name is not None:
        parts.append(name)
    return tuple(str(x).strip() for x in parts)


def membership(gr, gname, gpath):
    """FlowKit's membership array for one gate; its raw results if the public call cannot resolve the path."""
    try:
        return np.asarray(gr.get_gate_membership(gname, gate_path=gpath), bool)
    except (KeyError, ValueError):
        want = norm(gpath, gname)
        for (rn, rp), res in gr._raw_results.items():
            if "events" in res:
                if norm(rp, rn) == want:
                    return np.asarray(res["events"], bool)
            else:
                for sub, sres in res.items():
                    if norm(rp, sub) == want:
                        return np.asarray(sres["events"], bool)
        raise


def main():
    import flowkit as fk
    low_priority()
    wdir, fdir, odir = (os.path.abspath(a) for a in sys.argv[1:4])
    log = open(os.path.join(HERE, "label_als.log"), "w", encoding="utf-8")

    def say(s=""):
        print(s, flush=True)
        log.write(s + "\n")
        log.flush()

    say(f"{time.strftime('%Y-%m-%d %H:%M')}: label_als (FlowKit {fk.__version__}); check: within "
        f"max({TOL_ABS} events, {100 * TOL_REL:.0f}%) of FlowJo's count, every gate of the label tree")
    zkeys = {f["key"] for f in json.load(open(os.path.join(HERE, "als_zenodo_files.json"), encoding="utf-8"))["files"]}
    chans = list(W.PANEL)
    rec = dict(flowkit=fk.__version__, tolerance=dict(events=TOL_ABS, relative=TOL_REL), samples={}, failures=[])
    pops, files, Xs, ys, fs = None, [], [], [], []
    for e in EXPERIMENTS:
        wpath = os.path.join(wdir, f"n{e}_Spectral.wsp")
        fj = {name: t for name, t, _ in W.samples(wpath)}
        for name in sorted(fj):
            t0 = time.time()
            assert name in zkeys, f"{name} is not a file of the Zenodo record"
            counts = {q: v[0] for q, v in fj[name].items()}
            tree, leaves = A.label_tree(list(counts))
            p = A.populations(leaves)
            pops = pops or p
            assert p == pops and len(p) == N_POPULATIONS, (name, p)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    wsp = fk.Workspace(wpath, fcs_samples=[os.path.join(fdir, name)], filename_as_id=True)
                    wsp.analyze_samples(sample_id=name, use_mp=False)
                gr = wsp.get_gating_results(name)
            except Exception:
                rec["failures"].append(dict(sample=name, error=traceback.format_exc(limit=4)[-1500:]))
                say(f"  e{e} {name}: FlowKit could not apply the workspace\n{rec['failures'][-1]['error']}")
                continue
            ids = {}
            for _, row in gr.report.iterrows():
                key = norm(row["gate_path"], row["gate_name"])
                assert key not in ids, f"{name}: two FlowKit gates at {key}"
                ids[key] = (row["gate_name"], row["gate_path"], int(row["count"]))
            worst, misses = 0.0, []
            for q in tree:
                fk_n = ids.get(norm(q), (None, None, None))[2]
                fj_n = counts[q]
                if fk_n is None or abs(fk_n - fj_n) > max(TOL_ABS, TOL_REL * fj_n):
                    misses.append(dict(gate=" / ".join(q), flowkit=fk_n, flowjo=fj_n))
                elif fj_n:
                    worst = max(worst, abs(fk_n - fj_n) / fj_n)
            members = {}
            for q in leaves + [next(q for q in tree if q[-1].strip() == CD45)]:
                gname, gpath, c = ids[norm(q)]
                m = membership(gr, gname, gpath)
                if int(m.sum()) != c:
                    misses.append(dict(gate=" / ".join(q), membership=int(m.sum()), flowkit=c))
                members[q] = m
            cd45 = members.pop(next(q for q in members if q[-1].strip() == CD45))
            lab, dropped = A.assign(members, within=cd45)
            s = wsp.get_sample(name)
            comp = wsp.get_comp_matrix(name)
            if comp is not None:
                s.apply_compensation(comp)
            E = s.get_events(source="comp" if comp is not None else "raw")
            assert E.shape[0] == len(lab), (name, E.shape, len(lab))
            cols = [list(s.pnn_labels).index(c) for c in chans]
            keep = lab != ""
            code = np.array([pops.index(x) for x in lab[keep]], dtype=np.int8)
            k = len(files)
            files.append(dict(file=name, experiment=e, donor=name[:-4].split()[1], dx=name[:-4].split()[2]))
            Xs.append(np.ascontiguousarray(E[keep][:, cols], dtype=np.float32))
            ys.append(code)
            fs.append(np.full(int(keep.sum()), k, dtype=np.int8))
            cm = None if comp is None else np.asarray(comp.matrix, dtype=float)
            r = dict(experiment=e, events=int(len(lab)), cd45=int(cd45.sum()), labelled=int(keep.sum()),
                     dropped=dropped, worst_relative_deviation=worst, misses=misses,
                     comp="none" if cm is None else ("identity" if np.allclose(cm, np.eye(len(cm))) else "matrix"),
                     per_population={pp: int((code == i).sum()) for i, pp in enumerate(pops)}, sec=time.time() - t0)
            rec["samples"][name] = r
            if misses:
                rec["failures"].append(dict(sample=name, misses=misses))
            say(f"  e{e} {name}: {r['events']} events, CD45+ {r['cd45']}, labelled {r['labelled']} "
                f"(dropped: doublet {dropped['doublet']}, two {dropped['two']}, CD45+ in no leaf "
                f"{dropped['none_within']}); check {'MISSED ' + str(len(misses)) if misses else 'passed'} "
                f"(largest deviation {100 * worst:.3f}%); comp {r['comp']}; {r['sec']:.0f} s")
            for x in misses:
                say(f"      MISS {x}")
            del wsp, gr, s, E, members, lab
    rec["populations"] = pops
    rec["files"] = files
    json.dump(rec, open(os.path.join(HERE, "label_als.json"), "w", encoding="utf-8"), indent=1)
    if rec["failures"] or len(files) != 24:
        say(f"\nSTOPPED (A1): {len(rec['failures'])} sample(s) failed; no npz written. The author decides.")
        sys.exit(2)
    y = np.concatenate(ys)
    tot = {pp: int((y == i).sum()) for i, pp in enumerate(pops)}
    os.makedirs(odir, exist_ok=True)
    np.savez(os.path.join(odir, "als_labelled.npz"), X=np.concatenate(Xs), population=y, file_code=np.concatenate(fs),
             populations=np.array(pops), files=np.array([f["file"] for f in files]),
             experiment=np.array([f["experiment"] for f in files], dtype=np.int8),
             donor=np.array([f["donor"] for f in files]), dx=np.array([f["dx"] for f in files]),
             channels=np.array(chans), markers=np.array([W.PANEL[c] for c in chans]))
    say(f"\nall 24 files passed the check; {len(y)} labelled cells in {len(pops)} populations:")
    for pp in sorted(pops, key=lambda x: tot[x]):
        say(f"   {pp}: {tot[pp]}")


if __name__ == "__main__":
    main()
