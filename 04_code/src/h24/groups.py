"""Group assignment for leave-trace-out (fixed before any experiment).

Unit of independence = measurement SESSION = (provider, network_type, device, local date).
All segments of the same iPerf run are always in the same group. Groups never split across train/test.
"""
from __future__ import annotations

import pandas as pd

from .traces import Trace


def session_group(tr: Trace) -> str:
    m = tr.meta
    nt = m.get("network_type", "NA").replace(" ", "").replace("+", "")
    return f"{m.get('provider','NA')}-{nt}-{m.get('device','NA')[:6]}-{m.get('date','NA')}"


def config_group(tr: Trace) -> str:
    m = tr.meta
    return f"{m.get('provider','NA')}-{m.get('network_type','NA')}"


def group_table(traces: list[Trace]) -> pd.DataFrame:
    rows = [dict(session=session_group(t), config=config_group(t), run=t.meta.get("run"), dur=t.duration_s,
                 mean=t.rate_mbps.mean(), zero=(t.rate_mbps == 0).mean()) for t in traces]
    d = pd.DataFrame(rows)
    g = d.groupby(["config", "session"]).agg(runs=("run", "nunique"), segments=("run", "size"),
                                             hours=("dur", lambda x: x.sum() / 3600),
                                             mean_mbps=("mean", "mean"), zero_frac=("zero", "mean"))
    return g.reset_index()
