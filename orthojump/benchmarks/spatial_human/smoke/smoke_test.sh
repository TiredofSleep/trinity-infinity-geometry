#!/usr/bin/env bash
# Smoke test of the human spatial test on synthetic files in the real layout (NOT data; numbers mean nothing).
# usage: bash smoke_test.sh PYTHON SCRATCH_DIR     (writes SCRATCH_DIR/data, SCRATCH_DIR/out; log on stdout)
set -u
PY="$1"; S="$2"; HERE="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$S"; mkdir -p "$S/data" "$S/out" "$S/tmp"
run() { echo "== $*"; "$PY" -I -B -u "$@"; echo "   exit $?"; }
run "$HERE/smoke/make_smoke.py" "$S/data"
run "$HERE/human_panels.py" --data="$S/data" --out="$S/out/human_panels.json" plaque cah
run "$HERE/human_outside.py" --data="$S/data" --tmp="$S/tmp" --out="$S/out/human_outside.json" plaque cah
run "$HERE/human_score.py" --data="$S/data" --dir="$S/out" plaque
run "$HERE/human_score.py" --data="$S/data" --dir="$S/out" cah
run "$HERE/human_summary.py" --dir="$S/out"
