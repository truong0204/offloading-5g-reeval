#!/bin/bash
# prereg v1.6 (S1b-M): run MRLCO pipelines on Kaggle, P at a time.  One pipeline = <channel> x <seed>:
#   h24-mrlco-v16-<ch>-s<k>-p1  ->  -p2  ->  -eval      (each step waits for the previous one; see kaggle_chain.sh)
#   bash 04_code/repro/mrlco/v16_pipeline.sh [P=5]      # resumable: a step whose output folder holds CHAIN_OK is skipped
# A push refused by Kaggle (e.g. concurrent-session limit) is retried every 10 min, at most 72 times.
set -u
cd "$(dirname "$0")/../../.." || exit 2
P="${1:-5}"
LOG=05_experiments/logs/mrlco_v16
mkdir -p "$LOG"

step() {   # $1 kernel, $2 prerequisite ("" for none)
  local ok="05_experiments/results/mrlco/$1/CHAIN_OK"
  [ -f "$ok" ] && { echo "$(date +%F' '%H:%M) skip $1 (done)"; return 0; }
  local n=0
  while [ $n -lt 72 ]; do
    bash 04_code/repro/mrlco/kaggle_chain.sh "$1" "$2" > "$LOG/$1.log" 2>&1
    if grep -q "CHAIN_OK" "$LOG/$1.log"; then touch "$ok"; echo "$(date +%F' '%H:%M) OK $1"; return 0; fi
    if grep -qiE "maximum|limit|429|too many" "$LOG/$1.log"; then n=$((n + 1)); sleep 600; continue; fi
    echo "$(date +%F' '%H:%M) FAILED $1 (see $LOG/$1.log)"; return 1
  done
  echo "$(date +%F' '%H:%M) FAILED $1 (push refused 72 times)"; return 1
}

pipeline() {   # $1 channel, $2 seed
  local b="h24-mrlco-v16-$1-s$2"
  step "$b-p1" "" && step "$b-p2" "$b-p1" && step "$b-eval" "$b-p2"
}
export -f step pipeline
export LOG

for k in 0 1 2 3 4 5 6 7 8 9; do echo "const $k"; echo "trace $k"; done \
  | xargs -P "$P" -L 1 bash -c 'pipeline "$0" "$1"'
echo "$(date +%F' '%H:%M) ALL PIPELINES RETURNED"
