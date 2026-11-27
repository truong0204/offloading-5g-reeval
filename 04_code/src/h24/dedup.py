"""Near-duplicate detection between traces (run BEFORE any split).

Three independent checks for every pair (a, b):
  1. exact_run: longest run of consecutive *identical* samples between a[i:] and b[j:] over all lags,
     ignoring runs that are constant (e.g. all zeros). Independent radio measurements essentially never
     share >= EXACT_RUN_MIN identical consecutive values; such a run indicates copied / re-processed data.
  2. max_win_corr: maximum Pearson correlation between any window of length WIN in a and any window
     of length WIN in b (all lags, step STEP). High values indicate the same channel realisation.
  3. wallclock_overlap_s: overlap of the [start, end] wall-clock intervals (simultaneous sessions).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from .traces import Trace

EXACT_RUN_MIN = 20
WIN = 120
STEP = 10
CORR_FLAG = 0.9


def longest_identical_run(a: np.ndarray, b: np.ndarray) -> int:
    """Longest run of consecutive equal samples between a and b over all lags; runs whose values are
    constant (zeros, held values) are not counted."""
    best = 0
    na, nb = len(a), len(b)
    for lag in range(-(nb - 1), na):
        i0, j0 = max(lag, 0), max(-lag, 0)
        n = min(na - i0, nb - j0)
        if n <= max(best, 1):
            continue
        x, y = a[i0:i0 + n], b[j0:j0 + n]
        eq = np.concatenate([[False], x == y, [False]])
        d = np.diff(eq.astype(np.int8))
        starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
        if len(starts) == 0:
            continue
        lens = ends - starts
        for k in np.argsort(-lens):
            if lens[k] <= best:
                break
            seg = x[starts[k]:ends[k]]
            if np.ptp(seg) > 0:
                best = int(lens[k])
                break
    return best


def max_window_corr(a: np.ndarray, b: np.ndarray, win: int = WIN, step: int = STEP) -> float:
    def windows(x):
        idx = np.arange(0, len(x) - win + 1, step)
        if len(idx) == 0:
            return np.empty((0, win))
        W = np.stack([x[i:i + win] for i in idx])
        W = W - W.mean(1, keepdims=True)
        s = np.linalg.norm(W, axis=1, keepdims=True)
        s[s == 0] = 1.0  # constant window -> zero vector -> corr 0
        return W / s
    A, B = windows(a), windows(b)
    if len(A) == 0 or len(B) == 0:
        return float("nan")
    with np.errstate(all="ignore"):  # spurious FP warnings from Apple Accelerate BLAS; result checked finite
        v = float((A @ B.T).max())
    assert np.isfinite(v)
    return v


def pairwise_report(traces: list[Trace]) -> pd.DataFrame:
    rows = []
    for x, y in itertools.combinations(traces, 2):
        ov = np.nan
        if "start_utc" in x.meta and "start_utc" in y.meta:
            xs = pd.Timestamp(x.meta["start_utc"]) + pd.Timedelta(seconds=x.meta.get("start_offset_s", 0))
            ys = pd.Timestamp(y.meta["start_utc"]) + pd.Timedelta(seconds=y.meta.get("start_offset_s", 0))
            xe, ye = xs + pd.Timedelta(seconds=x.duration_s), ys + pd.Timedelta(seconds=y.duration_s)
            ov = max(0.0, (min(xe, ye) - max(xs, ys)).total_seconds())
        rows.append(dict(a=x.trace_id, b=y.trace_id,
                         exact_run=longest_identical_run(x.rate_mbps, y.rate_mbps),
                         max_win_corr=max_window_corr(x.rate_mbps, y.rate_mbps),
                         wallclock_overlap_s=ov))
    df = pd.DataFrame(rows)
    df["flag"] = (df.exact_run >= EXACT_RUN_MIN) | (df.max_win_corr >= CORR_FLAG) | (df.wallclock_overlap_s > 0)
    return df
