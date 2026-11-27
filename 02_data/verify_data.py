"""Check the raw files used by the paper against 02_data/sha256_manifest.csv (SIGCOMM21_5G, TARGETX_WZL).

    H24_DATA_ROOT=... uv run python 02_data/verify_data.py
"""
import csv, hashlib, os, sys
from pathlib import Path

root = Path(os.environ.get("H24_DATA_ROOT", "data_raw"))
want = ("SIGCOMM21_5G", "TARGETX_WZL")
bad = ok = missing = 0
for r in csv.DictReader(open(Path(__file__).with_name("sha256_manifest.csv"))):
    if r["dataset"] not in want:
        continue
    p = root / r["dataset"] / r["path"]
    if not p.exists():
        missing += 1
        continue
    if hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]:
        ok += 1
    else:
        bad += 1
        print("MISMATCH", p)
print(f"ok {ok}, mismatched {bad}, missing {missing}")
sys.exit(1 if bad else 0)
