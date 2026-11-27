#!/bin/bash
# Run phase B after the pre-registered order: optimum denominators after phase D, the rest after phase A.
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
until grep -q "PHASE D DONE" 05_experiments/logs/t6_phaseD.log 2>/dev/null; do sleep 30; done
uv run python 05_experiments/phase_b.py opt --jobs 1 > 05_experiments/logs/t6_phaseB_opt.log 2>&1 &
until grep -q "T6 phase A DONE" 05_experiments/logs/t6_phaseA.log 2>/dev/null; do sleep 60; done
uv run python 05_experiments/phase_b.py rest --jobs 8 > 05_experiments/logs/t6_phaseB_rest.log 2>&1
wait
echo CHAIN_B_DONE
