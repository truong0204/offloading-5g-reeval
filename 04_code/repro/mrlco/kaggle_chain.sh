#!/bin/bash
# Push a Kaggle kernel (optionally after waiting for a prerequisite kernel) and wait for it; download its output.
#   bash 04_code/repro/mrlco/kaggle_chain.sh <kernel-name> [<prerequisite-kernel-name>]
# Exits non-zero on any ERROR/CANCEL status. Requires ~/.kaggle/kaggle.json.
set -u
cd "$(dirname "$0")/../../.." || exit 2
USER_K=$(python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.kaggle/kaggle.json')))['username'])")
kg() { uvx --from kaggle==1.7.4.5 kaggle "$@"; }

wait_for() {   # $1 = kernel name; returns 0 on COMPLETE, 1 on ERROR/CANCEL
  local s
  while true; do
    s=$(kg kernels status "$USER_K/$1" 2>&1 | tail -1)
    echo "$(date +%H:%M) $1: $s"
    case "$s" in
      *COMPLETE*) return 0 ;;
      *ERROR*|*CANCEL*|*"Not found"*|*"error"*) return 1 ;;
    esac
    sleep 120
  done
}

NAME="$1"; PRE="${2:-}"
if [ -n "$PRE" ]; then wait_for "$PRE" || { echo "CHAIN_FAILED prerequisite $PRE"; exit 1; }; fi
kg kernels push -p "04_code/repro/mrlco/kaggle/$NAME" 2>&1 | tail -1
sleep 60
wait_for "$NAME"; rc=$?
mkdir -p "05_experiments/results/mrlco/$NAME"
kg kernels output "$USER_K/$NAME" -p "05_experiments/results/mrlco/$NAME" > /dev/null 2>&1
[ $rc -eq 0 ] && echo "CHAIN_OK $NAME" || echo "CHAIN_FAILED $NAME"
exit $rc
