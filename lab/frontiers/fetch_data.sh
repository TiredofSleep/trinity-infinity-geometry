#!/bin/sh
# Public inputs. Nothing here is in the zip (about 620 MB once built).
# Usage: sh fetch_data.sh ; then: python3 scripts/d1_traces.py data 10 20   (about 10 minutes on 2 cores)
mkdir -p data && cd data
for k in 10 11 12 13 14 15 16 17 18 19; do
  curl -sS -o cd$k https://raw.githubusercontent.com/JohnCremona/ecdata/master/curvedata/curvedata.${k}0000-${k}9999
done
git clone -q --depth 1 https://github.com/teorth/erdosproblems.git ep   # then: python3 scripts/d4_erdos_shortlist.py data/ep/data/problems.yaml
# Held-out range for the registered test: blocks 20..49 (same URL pattern). Do not open them before registering.
