#!/bin/bash
# S1c chain (prereg v1.7): run2 --v17 -> analyze2 -> run6 -> analyze6
set -u
cd "$(dirname "$0")/.." || exit 2
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore H24_DATA_ROOT="${H24_DATA_ROOT:-$HOME/Datasets}"
for step in run2 analyze2 run6 analyze6; do
  echo "$(date '+%F %T') START $step"
  uv run python 05_experiments/s1b.py "$step" --jobs 9 --v17 > "05_experiments/logs/s1c_$step.log" 2>&1
  rc=$?
  echo "$(date '+%F %T') END $step rc=$rc"
  if [ $rc -ne 0 ]; then echo "CHAIN STOPPED at $step"; exit $rc; fi
done
echo "S1C CHAIN DONE"
