#!/usr/bin/env bash
# MRLCO (github.com/linkpark/metarl-offloading) has no licence, so its code is not redistributed here.
# This fetches it at the commit used in the paper. H24 does not modify its files; the runner
# 04_code/repro/mrlco/run_mrlco.py imports it from --repo (Python 3.7, TensorFlow 1.15; see 04_code/third_party/PATCHES.md).
set -euo pipefail
DEST="${1:-04_code/third_party/metarl-offloading}"
COMMIT=a55094fba33627929b029db2022ce8cccce03649
[ -d "$DEST/.git" ] || git clone https://github.com/linkpark/metarl-offloading.git "$DEST"
git -C "$DEST" checkout -q "$COMMIT"
git -C "$DEST" log --oneline -1
