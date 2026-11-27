"""Common trace loader: every source -> Trace(t [s], rate_mbps [Mbps], rtt_ms or None) on a 1 Hz grid.

Raw data is READ-ONLY and lives outside H24/. Its root is given by the environment variable
H24_DATA_ROOT (on the lab Windows machine: D:\\Datasets). Expected sub-folders:
  SIGCOMM21_5G/      clone of github.com/SIGCOMM21-5G/artifact
  UCC_5G_Raca2020/   clone of github.com/uccmisl/5Gdataset (zip extracted to 5G-production-dataset/)

Gap policy (fixed before any experiment, see 02_data/DATASETS.md):
  * duplicated 1-s intervals (same integer second) -> keep the first
  * gaps of <= MAX_HOLD_GAP_S missing seconds -> zero-order hold of the last observed rate
  * longer gaps -> the trace is split into separate segments (suffix _sK); segments shorter than
    MIN_SEGMENT_S are dropped.
No smoothing, no normalisation here (normalisation statistics must come from training data only).
"""
from __future__ import annotations

import glob
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

MAX_HOLD_GAP_S = 5          # chosen after inspecting gap histogram (1-2 s typical, 4 s: 38x, >5 s: 6x)
MIN_SEGMENT_S = 120


@dataclass
class Trace:
    trace_id: str
    t: np.ndarray                    # seconds since trace start, integer grid 0..T-1
    rate_mbps: np.ndarray            # throughput (Mbps) observed in [t, t+1)
    direction: str                   # "UL" or "DL"
    rtt_ms: np.ndarray | None = None
    meta: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        assert self.t.shape == self.rate_mbps.shape
        assert np.all(np.diff(self.t) == 1), "trace must be on a contiguous 1 Hz grid"
        assert np.all(np.isfinite(self.rate_mbps)) and np.all(self.rate_mbps >= 0)

    @property
    def duration_s(self) -> int:
        return int(len(self.t))


def data_root() -> Path:
    root = os.environ.get("H24_DATA_ROOT")
    if not root:
        raise RuntimeError("Set H24_DATA_ROOT to the read-only dataset folder (e.g. D:\\Datasets)")
    p = Path(root)
    if not p.is_dir():
        raise FileNotFoundError(p)
    return p


def to_1hz(sec: np.ndarray, rate: np.ndarray, base_id: str, direction: str, meta: dict,
           rtt: np.ndarray | None = None) -> list[Trace]:
    """Place samples (integer-second index, rate) on a 1 Hz grid with the documented gap policy."""
    sec = np.asarray(sec, dtype=np.int64)
    rate = np.asarray(rate, dtype=float)
    order = np.argsort(sec, kind="stable")
    sec, rate = sec[order], rate[order]
    rtt = None if rtt is None else np.asarray(rtt, dtype=float)[order]
    keep = np.concatenate([[True], np.diff(sec) > 0])          # drop duplicated seconds, keep first
    sec, rate = sec[keep], rate[keep]
    rtt = None if rtt is None else rtt[keep]
    ok = np.isfinite(rate)
    sec, rate = sec[ok], np.clip(rate[ok], 0.0, None)
    rtt = None if rtt is None else rtt[ok]
    if len(sec) == 0:
        return []
    # split where the gap is too long
    breaks = np.where(np.diff(sec) > MAX_HOLD_GAP_S + 1)[0] + 1
    pieces = np.split(np.arange(len(sec)), breaks)
    out = []
    n_filled_total = 0
    for k, idx in enumerate(pieces):
        s = sec[idx] - sec[idx][0]
        T = int(s[-1]) + 1
        if T < MIN_SEGMENT_S:
            continue
        grid = np.full(T, np.nan)
        grid[s] = rate[idx]
        filled = int(np.isnan(grid).sum())
        n_filled_total += filled
        grid = pd.Series(grid).ffill().to_numpy()                # zero-order hold
        g_rtt = None
        if rtt is not None:
            g_rtt = np.full(T, np.nan)
            g_rtt[s] = rtt[idx]
            g_rtt = pd.Series(g_rtt).ffill().to_numpy()
        tid = base_id if len(pieces) == 1 else f"{base_id}_s{k}"
        m = dict(meta, segment=k, n_segments=len(pieces), held_seconds=filled, start_offset_s=int(sec[idx][0] - sec[0]))
        out.append(Trace(tid, np.arange(T), grid, direction, g_rtt, m))
    return out


# ---------------------------------------------------------------- SIGCOMM21: MN-Wild (main UL source)
def load_sigcomm21_mnwild(direction: str = "UL", root: Path | None = None) -> list[Trace]:
    """Walking loops at 'Loc A', Minneapolis; iPerf3 TCP with parallel streams (backlogged).

    Uses data-processed/iperf-logs/*.csv, rows with iperf_type == 'parallel-merged' (sum over streams),
    column Throughput (Mbps) for interval [_start, _end). Grouping fields come from data/Loc-A-Wild-Summary.csv.
    """
    root = root or data_root()
    M = root / "SIGCOMM21_5G" / "Power-Model" / "MN-Wild"
    summ = pd.read_csv(M / "data" / "Loc-A-Wild-Summary.csv")
    want = {"UL": "uplink", "DL": "downlink"}[direction]
    out: list[Trace] = []
    for _, r in summ[summ["Direction"] == want].iterrows():
        run, dev = int(r["Iperf run number"]), r["Device"]
        f = M / "data-processed" / "iperf-logs" / f"{dev}-run{run}-iPerf.csv"
        if not f.exists():
            continue
        d = pd.read_csv(f)
        d = d[d["iperf_type"] == "parallel-merged"] if (d["iperf_type"] == "parallel-merged").any() else d
        ts = pd.to_datetime(d["Fixedtimestamp"], utc=True, format="ISO8601")
        t0 = ts.min()
        sec = np.floor(d["_start"].to_numpy(dtype=float)).astype(int)   # iPerf interval start (s since run start)
        rtt = d["rtt"].to_numpy(dtype=float)
        rtt = None if np.all(rtt < 0) else np.where(rtt < 0, np.nan, rtt)
        local = t0.tz_convert("US/Central")
        meta = dict(source="SIGCOMM21/MN-Wild", city="Minneapolis MN", route="Loc-A walking loop",
                    mobility="walking", provider=str(r["Provider"]), network_type=str(r["Network Type"]),
                    device=str(dev), run=run, protocol=str(d["protocol"].iloc[0]), date=local.strftime("%Y-%m-%d"),
                    start_local=local.strftime("%Y-%m-%d %H:%M:%S"), start_utc=t0.isoformat(),
                    rate_capped=False, file=str(f.relative_to(root)))
        out += to_1hz(sec, d["Throughput"].to_numpy(), f"S21MN_{direction}_{dev}_r{run}", direction, meta, rtt)
    return out


# ---------------------------------------------------------------- SIGCOMM21: MI-Wild (UDP with target rate)
def load_sigcomm21_miwild(direction: str = "UL", root: Path | None = None) -> list[Trace]:
    """Ann Arbor MI, Verizon high-band, iPerf3 UDP with a FIXED target rate (file name, Mbps).

    Throughput is upper-bounded by the target rate, i.e. a right-censored capacity proxy
    (meta rate_capped=True, cap_mbps). NOT used for the main results.
    """
    root = root or data_root()
    P = root / "SIGCOMM21_5G" / "Power-Model" / "MI-Wild" / "data-processed" / "merged_mi-vz-hb"
    cols = ["Timestamp", "nrStatus", "LTE_RSRP", "nr_ssRsrp", "nr_ssSinr", "downlink_Mbps", "uplink_Mbps",
            "software_power", "hardware_power", "hardware_power_full"]
    tag = {"UL": "_ul_", "DL": "_dl_"}[direction]
    out: list[Trace] = []
    for f in sorted(P.glob(f"mi_*{tag}*.csv")):
        parts = f.stem.split("_")             # mi_0106_ul_udp_100_1
        d = pd.read_csv(f, names=cols)
        col = "uplink_Mbps" if direction == "UL" else "downlink_Mbps"
        sec = np.floor(d["Timestamp"].to_numpy(dtype=float)).astype(int)
        proto = parts[3]
        cap = float(parts[4]) if proto == "udp" else None
        meta = dict(source="SIGCOMM21/MI-Wild", city="Ann Arbor MI", mobility="walking", provider="Verizon",
                    network_type="NSA mmWave (high-band)", date=f"2021-{parts[1][:2]}-{parts[1][2:]}",
                    protocol=proto.upper(), rate_capped=cap is not None, cap_mbps=cap, file=str(f.relative_to(root)))
        out += to_1hz(sec, d[col].to_numpy(), f"S21MI_{direction}_{f.stem}", direction, meta)
    return out


# ---------------------------------------------------------------- Lumos5G traces shipped in the SIGCOMM21 artifact (DL)
def load_lumos5g_dl(root: Path | None = None) -> list[Trace]:
    """Video-Streaming/Network-Traces/Lumous5G/{4G,5G}/*: '[timestamp(s) throughput(Mbps)]' per line. Downlink only."""
    root = root or data_root()
    base = root / "SIGCOMM21_5G" / "Video-Streaming" / "Network-Traces" / "Lumous5G"
    out: list[Trace] = []
    for f in sorted(p for p in base.rglob("*") if p.is_file() and not p.name.startswith(".")):
        try:
            a = np.loadtxt(f, ndmin=2)
        except ValueError:
            continue
        if a.shape[1] < 2:
            continue
        sec = np.floor(a[:, 0] - a[0, 0]).astype(int)
        meta = dict(source="Lumos5G (via SIGCOMM21 artifact)", radio=f.parent.name, city="Minneapolis MN",
                    rate_capped=False, file=str(f.relative_to(root)))
        out += to_1hz(sec, a[:, 1], f"LUMOS_DL_{f.parent.name}_{f.stem}", "DL", meta)
    return out


# ---------------------------------------------------------------- Raca 2020 (Cork, Ireland), DL only
def load_raca2020(direction: str = "DL", root: Path | None = None) -> list[Trace]:
    """G-NetTrack logs, 1 Hz; DL_bitrate/UL_bitrate in kbps. UL is ACK traffic of download/video apps, so
    direction='UL' is provided only for documentation (it is NOT a capacity proxy)."""
    root = root or data_root()
    base = root / "UCC_5G_Raca2020" / "5G-production-dataset"
    col = {"DL": "DL_bitrate", "UL": "UL_bitrate"}[direction]
    out: list[Trace] = []
    for f in sorted(base.rglob("*.csv")):
        if "__MACOSX" in f.parts:
            continue
        d = pd.read_csv(f)
        ts = pd.to_datetime(d["Timestamp"], format="%Y.%m.%d_%H.%M.%S")
        sec = (ts - ts.min()).dt.total_seconds().to_numpy().astype(int)
        rel = f.relative_to(base).parts
        meta = dict(source="Raca2020", city="Cork IE", app=rel[0], mobility=rel[1], provider=str(d["Operatorname"].iloc[0]),
                    date=ts.min().strftime("%Y-%m-%d"), rate_capped=False, file=str(f.relative_to(root)))
        out += to_1hz(sec, d[col].to_numpy(dtype=float) / 1000.0, f"RACA_{direction}_{'_'.join(rel)[:-4]}", direction, meta)
    return out


def trace_table(traces: list[Trace]) -> pd.DataFrame:
    rows = []
    for tr in traces:
        r = dict(trace_id=tr.trace_id, direction=tr.direction, duration_s=tr.duration_s,
                 mean_mbps=float(tr.rate_mbps.mean()), median_mbps=float(np.median(tr.rate_mbps)),
                 p05_mbps=float(np.percentile(tr.rate_mbps, 5)), zero_frac=float((tr.rate_mbps == 0).mean()))
        r.update({k: v for k, v in tr.meta.items()})
        rows.append(r)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- TARGET-X / WZL (Zenodo 10.5281/zenodo.17453716), UL
def load_targetx_wzl(direction: str = "UL", root: Path | None = None) -> list[Trace]:
    """Private 5G NSA (FR1 3.7-3.8 GHz), RWTH Aachen WZL testbed, 2025-08-28, stationary robot, iPerf3 TCP
    (backlogged), 0.1-s intervals. Aggregated to 1 s by averaging the ten 0.1-s bitrates of each second
    (equivalent to bytes/second). Only per-interval sender lines are parsed; summary lines are skipped.
    License CC BY 4.0."""
    import re
    root = root or data_root()
    base = root / "TARGETX_WZL" / "extracted" / "5G_collected_data_network_evaluation_downlink_and_uplink"
    tag = {"UL": "uplink", "DL": "downlink"}[direction]
    pat = re.compile(r"\[\s*\d+\]\s+([\d.]+)-([\d.]+)\s+sec\s+[\d.]+\s+\w?Bytes\s+([\d.]+)\s+(\w?)bits/sec")
    scale = {"": 1e-6, "K": 1e-3, "M": 1.0, "G": 1e3}
    out: list[Trace] = []
    def run_no(p: Path) -> int:                    # 'iperf3_uplink10' -> 10 (do not pick up the '3' of iperf3)
        return int(re.search(r"(\d+)$", p.stem).group(1))
    for f in sorted(base.glob(f"iperf3_{tag}*.txt"), key=run_no):
        st, rate = [], []
        for line in f.read_text(errors="ignore").splitlines():
            m = pat.search(line)
            if not m or "sender" in line or "receiver" in line:
                continue
            a, b = float(m.group(1)), float(m.group(2))
            if b - a > 0.5:          # skip whole-run summaries
                continue
            st.append(a)
            rate.append(float(m.group(3)) * scale[m.group(4)])
        if not st:
            continue
        st, rate = np.asarray(st), np.asarray(rate)
        sec = np.floor(st + 1e-9).astype(int)
        T = sec.max() + 1
        agg = np.bincount(sec, weights=rate, minlength=T) / np.maximum(np.bincount(sec, minlength=T), 1)
        have = np.bincount(sec, minlength=T) > 0
        run = run_no(f)
        meta = dict(source="TARGET-X/WZL", city="Aachen DE", mobility="static", provider="private 5G-ICE",
                    network_type="private NSA FR1", device="robot", run=run, protocol="TCP", date="2025-08-28",
                    rate_capped=False, file=str(f.relative_to(root)))
        out += to_1hz(np.nonzero(have)[0], agg[have], f"TGX_{direction}_r{run}", direction, meta)
    return out
