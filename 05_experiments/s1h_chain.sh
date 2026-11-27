#!/bin/bash
# S1h chain (prereg v1.11): 260 jobs + 1 check (8 processes) -> analyze
cd "$(dirname "$0")/.." || exit 2
export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore H24_DATA_ROOT="${H24_DATA_ROOT:-$HOME/Datasets}"
uv run python 05_experiments/s1h.py run 8
uv run --with tabulate python 05_experiments/s1h.py analyze; echo S1H CHAIN DONE
