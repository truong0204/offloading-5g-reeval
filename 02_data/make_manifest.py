"""SHA256 manifest of every raw file under $H24_DATA_ROOT/<dataset>/ (read-only; nothing is copied).

Usage: H24_DATA_ROOT=... uv run python 02_data/make_manifest.py
Writes 02_data/sha256_manifest.csv (dataset, relative path, bytes, sha256) and prints per-dataset totals.
On the lab machine, re-run with H24_DATA_ROOT=D:\\Datasets and diff against the committed manifest.
"""
from __future__ import annotations

import csv
import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASETS = ["SIGCOMM21_5G", "DET6G_COTS5G", "Lumos5G", "UCC_5G_Raca2020", "TARGETX_WZL", "COMMECT_DK"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    root = Path(os.environ["H24_DATA_ROOT"])
    rows = []
    for ds in DATASETS:
        base = root / ds
        if not base.exists():
            print(f"{ds}: NOT PRESENT under {root}")
            continue
        n = size = 0
        for p in sorted(base.rglob("*")):
            if p.is_symlink() or not p.is_file() or ".git" in p.relative_to(base).parts:
                continue
            b = p.stat().st_size
            rows.append([ds, p.relative_to(base).as_posix(), b, sha256(p)])
            n += 1
            size += b
        print(f"{ds}: {n} files, {size/1e6:.1f} MB")
    with open(HERE / "sha256_manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "path", "bytes", "sha256"])
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
