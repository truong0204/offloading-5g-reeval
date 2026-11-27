#!/usr/bin/env bash
# Download the two uplink trace sources used in the paper into $H24_DATA_ROOT (default ./data_raw), read-only use.
#   SIGCOMM21_5G : git clone of github.com/SIGCOMM21-5G/artifact at the pinned commit (the repository carries no licence;
#                  we do not redistribute it - obtain it from the authors' repository)
#   TARGETX_WZL  : Zenodo record 10.5281/zenodo.17453716 (CC BY 4.0)
# Then verify against 02_data/sha256_manifest.csv with: uv run python 02_data/verify_data.py
set -euo pipefail
ROOT="${H24_DATA_ROOT:-$(pwd)/data_raw}"
mkdir -p "$ROOT"
SIG_COMMIT=35aaf2857550c7f4c736fe9b01e894253a777e4e
if [ ! -d "$ROOT/SIGCOMM21_5G/.git" ]; then
  git clone https://github.com/SIGCOMM21-5G/artifact.git "$ROOT/SIGCOMM21_5G"
fi
git -C "$ROOT/SIGCOMM21_5G" checkout -q "$SIG_COMMIT"
mkdir -p "$ROOT/TARGETX_WZL/raw" "$ROOT/TARGETX_WZL/extracted"
ZIP="$ROOT/TARGETX_WZL/raw/targetx.zip"
if [ ! -f "$ZIP" ]; then
  curl -L -o "$ZIP" "https://zenodo.org/api/records/17453716/files/5G_collected_data_network_evaluation_downlink_and_uplink.zip/content"
fi
python3 - "$ZIP" <<'PY'
import hashlib, sys
h = hashlib.md5(open(sys.argv[1], "rb").read()).hexdigest()
assert h == "32c1255765b6fe07f78aedd98b6d9554", f"md5 mismatch: {h}"
print("TARGET-X zip md5 OK (matches Zenodo)")
PY
unzip -q -o "$ZIP" -d "$ROOT/TARGETX_WZL/extracted"
echo "Data in $ROOT. Export H24_DATA_ROOT=$ROOT before running experiments."
