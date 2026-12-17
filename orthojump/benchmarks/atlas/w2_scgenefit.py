"""W2, check before the run (PREREG_2026-12-05_brightness_ceiling.md; not a prediction): scGeneFit 1.0.2 works here.

The README's CITE-seq example as printed there: np.random.seed(0), load_example_data("CITEseq"), then
get_markers(data, labels, 25, method='centers', redundancy=0.25). It must report the README's LP size, 500 variables
and 45 constraints. Its training-set nearest-centroid accuracy is recorded next to the README's 0.786 (whole data
0.866).

Recorded only: the README's pairwise example (sampling_rate 0.1, n_neighbors 3, epsilon 1, max_constraints 1000), whose
settings scgenefit_pw uses. README: 500 variables and 1000 constraints, accuracy 0.771. In the README a t-SNE ran
between the two examples and drew from the same numpy generator, so its random draw cannot be matched; the seed is set
to 0 again here and only the LP size is compared.

  python -I w2_scgenefit.py      (writes w2_scgenefit.log)
"""
import contextlib
import io
import os
import re
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_lib as L  # noqa: E402

L.low_priority()
import numpy as np  # noqa: E402
import scipy  # noqa: E402
from sklearn.neighbors import NearestCentroid  # noqa: E402

import scGeneFit  # noqa: E402
from scGeneFit.functions import get_markers, load_example_data  # noqa: E402


def performance(X_train, y_train, X_test, y_test, clf):
    """the README's auxiliary function"""
    clf.fit(X_train, y_train)
    return clf.score(X_test, y_test)


def run(data, labels, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        markers = get_markers(data, labels, 25, **kw)
    m = re.search(r"(\d+) variables and (\d+) constraints", buf.getvalue())
    return markers, (int(m.group(1)), int(m.group(2))) if m else None


def main():
    out = []
    say = out.append
    say(f"scGeneFit {getattr(scGeneFit, '__version__', '1.0.2 (no __version__ attribute)')}, "
        f"scipy {scipy.__version__} (linprog default method: HiGHS), numpy {np.__version__}")
    np.random.seed(0)
    data, labels, names = load_example_data("CITEseq")
    N, d = data.shape
    say(f"CITE-seq example data: {N} cells, {d} genes, {len(set(labels.tolist()))} labels")
    clf = NearestCentroid()
    whole = performance(data, labels, data, labels, clf)

    markers, lp = run(data, labels, method="centers", redundancy=0.25)
    acc = performance(data[:, markers], labels, data[:, markers], labels, clf)
    ok = lp == (500, 45)
    say(f"centers, redundancy 0.25, seed 0: LP {lp[0]} variables and {lp[1]} constraints "
        f"(README: 500 and 45) -> {'PASS' if ok else 'FAIL'}")
    say(f"  accuracy, whole data ({d} genes): {whole:.4f} (README 0.8661)")
    say(f"  accuracy, 25 selected markers: {acc:.4f} (README 0.7864)")
    say(f"  markers: {sorted(int(i) for i in markers)}")

    np.random.seed(0)
    markers_pw, lp_pw = run(data, labels, method="pairwise", sampling_rate=0.1, n_neighbors=3, epsilon=1,
                            max_constraints=1000)
    acc_pw = performance(data[:, markers_pw], labels, data[:, markers_pw], labels, clf)
    say(f"pairwise (recorded): LP {lp_pw[0]} variables and {lp_pw[1]} constraints (README: 500 and 1000); "
        f"accuracy, 25 markers: {acc_pw:.4f} (README 0.7710; different random draw, see the docstring)")
    say(f"W2: {'PASS' if ok else 'FAIL'}")
    with open(os.path.join(HERE, "w2_scgenefit.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
