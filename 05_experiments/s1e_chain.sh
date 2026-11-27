#!/bin/bash
# S1e diagnostics (DECISIONS_S2d step 2; criteria in s1e_gates.md): dd4 -> stab (gate A) -> m3 (gate B)
set -u
cd "$(dirname "$0")/.." || exit 2
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore H24_DATA_ROOT="${H24_DATA_ROOT:-$HOME/Datasets}"
for step in dd4 stab m3; do
  echo "$(date '+%F %T') START $step"
  uv run python 05_experiments/s1e_diag.py "$step" --jobs 9 > "05_experiments/logs/s1e_$step.log" 2>&1
  rc=$?
  echo "$(date '+%F %T') END $step rc=$rc"
  if [ $rc -ne 0 ]; then echo "CHAIN STOPPED at $step"; exit $rc; fi
done
echo "S1E CHAIN DONE"
