#!/bin/bash
# S1g (prereg v1.10): k3 -> k1 (8 processes) -> timing (sequential, alone) -> analyze. Conditional steps are started by hand.
cd "$(dirname "$0")/.." || exit 1
set -e
uv run python 05_experiments/s1g.py k3 8
uv run python 05_experiments/s1g.py k1 8
echo "$(date +%H:%M) TIMING START"
uv run python 05_experiments/s1g.py timing
uv run --with tabulate python 05_experiments/s1g.py analyze
echo "$(date +%H:%M) S1G CHAIN DONE"
