"""Summarise original-setting reproductions (G3) from 05_experiments/repro/ and logs/.

DROO   : 'Averaged normalized computation rate' printed by mainPyTorch.py (DROO / CD benchmark on the 20 % test split).
LyDROO : criteria pre-registered in prereg.md (G3), computed from result_10.mat over the last 2,500 of 10,000 frames.
Writes 05_experiments/results/repro_summary.csv
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

H24 = Path(__file__).resolve().parents[1]
R = H24 / "05_experiments" / "repro"
LOGS = H24 / "05_experiments" / "logs"


def droo() -> pd.DataFrame:
    rows = []
    for d in sorted(R.glob("droo/seed*")):
        s = int(d.name[4:])
        txt = (LOGS / f"droo_seed{s}.log").read_text() if (LOGS / f"droo_seed{s}.log").exists() else ""
        m = re.search(r"Averaged normalized computation rate:\s*([0-9.]+)", txt)
        if m is None and (d / "rate_his_ratio.txt").exists():      # seed run in foreground without log
            r = np.loadtxt(d / "rate_his_ratio.txt")
            num_test = 6000
            val = r[-num_test:-1].sum() / num_test                      # same formula as mainPyTorch.py
        else:
            val = float(m.group(1)) if m else np.nan
        rows.append(dict(policy="DROO", seed=s, Qhat=val))
    return pd.DataFrame(rows)


def lydroo() -> pd.DataFrame:
    rows = []
    for d in sorted(R.glob("lydroo/seed*")):
        f = d / "result_10.mat"
        if not f.exists():
            continue
        r = sio.loadmat(f)
        Q, E, X, A = r["data_queue"], r["energy_consumption"], r["rate"], r["data_arrival"]
        last = slice(Q.shape[0] - 2500, Q.shape[0])
        x = np.arange(Q.shape[0])[last]
        rows.append(dict(policy="LyDROO", seed=int(d.name[4:]), frames=Q.shape[0],
                         power_W=E[last].mean(), rate_per_WD=X[last].mean(), arrival_per_WD=A[last].mean(),
                         queue_mean_Mb=Q[last].mean(), queue_slope_Mb_per_frame=np.polyfit(x, Q[last].mean(1), 1)[0],
                         queue_first2500_Mb=Q[:2500].mean()))
    return pd.DataFrame(rows)


def main() -> None:
    out = H24 / "05_experiments" / "results"
    out.mkdir(parents=True, exist_ok=True)
    a, b = droo(), lydroo()
    pd.concat([a, b]).to_csv(out / "repro_summary.csv", index=False)
    print(a.describe().round(5).to_string())
    print(b.describe().round(4).to_string())
    if len(b):
        ok = dict(power=(b.power_W <= 0.088).mean(), rate=(abs(b.rate_per_WD - 3) / 3 <= 0.10).mean(),
                  slope=(b.queue_slope_Mb_per_frame < 0.03).mean())
        print("LyDROO fraction of seeds meeting each criterion:", ok)


if __name__ == "__main__":
    main()
