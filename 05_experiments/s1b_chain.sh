#!/bin/bash
# S1b chain (prereg v1.5): run1 -> analyze1 (gate) -> run2 (refuses if gate says stop) -> analyze2 -> run3 -> analyze3 -> run4 -> analyze4
set -u
cd "$(dirname "$0")/.." || exit 2
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore H24_DATA_ROOT="${H24_DATA_ROOT:-$HOME/Datasets}"
for step in run1 analyze1 run2 analyze2 run3 analyze3 run4 analyze4; do
  echo "$(date '+%F %T') START $step"
  uv run python 05_experiments/s1b.py "$step" --jobs 9 > "05_experiments/logs/s1b_$step.log" 2>&1
  rc=$?
  echo "$(date '+%F %T') END $step rc=$rc"
  if [ $rc -ne 0 ] && [ "$step" != "analyze2" ]; then echo "CHAIN STOPPED at $step"; exit $rc; fi
done
echo "S1B CHAIN DONE"
