"""Smoke test of the cytometry scripts on synthetic data shaped like Levine_32dim (no download): 14 populations with
on/off marker patterns over 32 type markers (plus 7 'none' channels), two donors with a small shift, uneven population
sizes and ungated cells. Writes DIR/levine32.npz, then runs cyto_panels, cyto_outside, cyto_score and cyto_summary on it.

  python -I cyto_smoke.py DIR
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402


def make(path, seed=7):
    rng = np.random.default_rng(seed)
    k, m, extra = 14, 32, 7
    pops = [f"pop{j:02d}" for j in range(k)]
    on = rng.random((k, m)) < 0.25                      # each population: about 8 positive markers
    for j in range(k):                                   # every population differs from every other somewhere
        on[j, j % m] = True
    sizes = np.r_[rng.integers(60, 400, 3), rng.integers(800, 6000, k - 3)]
    X, pop, donor = [], [], []
    for dn, shift in (("H1", 0.0), ("H2", 0.15)):
        for j, s in enumerate(sizes):
            s = int(s * (0.6 if dn == "H2" else 1.0))
            mu = np.where(on[j], 3.0 + 0.5 * rng.standard_normal(m), 0.4) + shift
            a = mu + 0.6 * rng.standard_normal((s, m))
            X.append(np.c_[np.sinh(a) * 5.0, rng.random((s, extra)) * 100]); pop += [pops[j]] * s; donor += [dn] * s
        s = 3000                                          # ungated cells
        a = rng.choice([0.4, 3.0], size=(s, m)) + 0.8 * rng.standard_normal((s, m))
        X.append(np.c_[np.sinh(a) * 5.0, rng.random((s, extra)) * 100]); pop += ["unassigned"] * s; donor += [dn] * s
    X = np.vstack(X).astype(np.float32)
    markers = [f"CD{100 + i}" for i in range(m)] + ["Time", "Cell_length", "DNA1", "DNA2", "Viability",
                                                     "file_number", "event_number"]
    np.savez_compressed(path, X=X, channels=np.array([f"{x}(Di)" for x in markers]), markers=np.array(markers),
                        marker_class=np.array(["type"] * m + ["none"] * extra), population=np.array(pop),
                        donor=np.array(donor))
    return X.shape


def main():
    d = os.path.abspath(sys.argv[1])
    os.makedirs(d, exist_ok=True)
    shape = make(os.path.join(d, "levine32.npz"))
    print(f"synthetic levine32.npz: {shape}")
    py = sys.executable
    for s in ("cyto_panels.py", "cyto_outside.py", "cyto_score.py", "cyto_summary.py"):
        r = subprocess.run([py, "-I", os.path.join(HERE, s), f"--data={d}", f"--dir={d}", "levine32"])
        print(f"{s}: exit {r.returncode}")
        if r.returncode:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
