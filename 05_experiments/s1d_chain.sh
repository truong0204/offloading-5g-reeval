#!/bin/bash
# S1d chain (prereg v1.8): run3 -> analyze3 -> run1 -> analyze1 -> explore
set -u
cd "$(dirname "$0")/.." || exit 2
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore H24_DATA_ROOT="${H24_DATA_ROOT:-$HOME/Datasets}"
for step in run3 analyze3 run1 analyze1 explore; do
  echo "$(date '+%F %T') START $step"
  uv run python 05_experiments/s1d.py "$step" --jobs 9 > "05_experiments/logs/s1d_$step.log" 2>&1
  rc=$?
  echo "$(date '+%F %T') END $step rc=$rc"
  if [ $rc -ne 0 ]; then echo "CHAIN STOPPED at $step"; exit $rc; fi
done
echo "S1D CHAIN DONE"
