#!/bin/bash
# End-to-end smoke test of the spatial scripts on synthetic files in the real layout. Reads no real data.
#   bash smoke/smoke_test.sh WORKDIR        (WORKDIR: a scratch folder outside the repo; emptied first)
# Writes WORKDIR/smoke_test.log with WORKDIR shortened to <work> and the home folder to ~.
# No number in it is a result: the data are random.
WORK="$1"; [ -n "$WORK" ] || { echo "usage: bash smoke_test.sh WORKDIR"; exit 2; }
SPD="$(cd "$(dirname "$0")/.." && pwd)"
SMK="$SPD/smoke"
PY="${PY:-$HOME/.venvs/orthojump/Scripts/python.exe}"
mkdir -p "$WORK" && cd "$WORK" || exit 1
rm -rf data out out_z tmp smoke_test.log smoke_test.raw.log && mkdir -p out
run() { echo "\$ $*" | sed "s|$WORK|<work>|g; s|$SPD/||g; s|$PY|python|g"; "$@" 2>&1 | grep -v -i "warning"; echo "(exit ${PIPESTATUS[0]})"; }
{
echo "== synthetic data"
run "$PY" -I -B "$SMK/synth_spatial.py" "$WORK/data"
echo; echo "== loaders against the source files"
run "$PY" -I -B "$SMK/check_loaders.py" "$SPD" "$WORK/data"
echo; echo "== panels: fold 0 alone (its own file), then every fold (fold 0 again: the readers must find the two equal)"
run "$PY" -I "$SPD/spatial_panels.py" --data="$WORK/data" --folds=0 --out="$WORK/out/spatial_panels_f0.json" zhuang
run "$PY" -I "$SPD/spatial_panels.py" --data="$WORK/data" --out="$WORK/out/spatial_panels.json" zhuang moffitt
echo; echo "== panels again: resumes, nothing left to do"
run "$PY" -I "$SPD/spatial_panels.py" --data="$WORK/data" --out="$WORK/out/spatial_panels.json" zhuang moffitt
echo; echo "== SpaPROS and scGeneFit"
run "$PY" -I "$SPD/spatial_outside.py" --data="$WORK/data" --tmp="$WORK/tmp" --out="$WORK/out/spatial_outside.json" zhuang moffitt
echo; echo "== scores: Z split over two files (as separate processes would write them), M whole"
run "$PY" -I "$SPD/spatial_score.py" --data="$WORK/data" --dir="$WORK/out" --folds=0 zhuang
run "$PY" -I "$SPD/spatial_score.py" --data="$WORK/data" --dir="$WORK/out" --folds=1,2 zhuang
run "$PY" -I "$SPD/spatial_score.py" --data="$WORK/data" --dir="$WORK/out" moffitt
echo; echo "== summary"
run "$PY" -I "$SPD/spatial_summary.py" --dir="$WORK/out"
echo; echo "== summary with Z alone (as when M is not downloaded): the same files without M"
"$PY" -I -B - "$WORK/out" "$WORK/out_z" <<'PYEOF'
import glob, json, os, shutil, sys
src, dst = sys.argv[1:3]
os.makedirs(dst, exist_ok=True)
for p in glob.glob(os.path.join(src, "spatial_*.json")):
    d = json.load(open(p))
    if os.path.basename(p).startswith("spatial_scores_"):
        if d["data"] == "zhuang":
            shutil.copy(p, dst)
        continue
    d = {k: v for k, v in d.items() if not k.startswith("moffitt|")}
    if "_load" in d:
        d["_load"] = {k: v for k, v in d["_load"].items() if k != "moffitt"}
    json.dump(d, open(os.path.join(dst, os.path.basename(p)), "w"))
PYEOF
run "$PY" -I "$SPD/spatial_summary.py" --dir="$WORK/out_z"
} > "$WORK/smoke_test.raw.log" 2>&1
"$PY" -I -B "$SMK/scrub_log.py" "$WORK" "$SPD" "$WORK/smoke_test.raw.log" "$WORK/smoke_test.log"
echo "wrote $WORK/smoke_test.log"
