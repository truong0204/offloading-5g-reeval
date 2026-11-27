"""Phase D analysis (prereg v1 + v1.1): exact 1-WD hindsight DP vs online policies on the same discretised model.
Per trace: mean gap over seeds; report median over traces with stratified bootstrap CI (env -> trace -> seed).
    uv run python 05_experiments/analyze_d.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
from analyze_t6 import cube, md, strat_boot  # noqa: E402

D = H24 / "05_experiments" / "results" / "t6" / "phase_d"
POL = ["dpp_causal", "dpp_genie", "all_local", "all_offload"]


def main() -> int:
    rows = []
    for f in D.glob("*.json"):
        r = json.loads(f.read_text())
        rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], T=r["T"], J_star=r["J_star"], V_star=r["V_star"],
                         **{p: (r[p]["J"] - r["J_star"]) / r[p]["J"] for p in POL}))
    df = pd.DataFrame(rows)
    out = []
    for scope, d in [("all", df), ("dynamic (E1,E3)", df[df.env != "E4_private_static"]), ("static (E4)", df[df.env == "E4_private_static"])]:
        env, X = cube(d, POL)
        for k, p in enumerate(POL):
            stat = lambda Xb, k=k: np.nanmedian(np.nanmean(Xb[..., k], axis=1))  # noqa: E731
            bs = strat_boot(env, X, stat, 10_000)
            out.append(dict(scope=scope, policy=p, n_traces=d.test.nunique(), n_seeds=d.seed.nunique(),
                            median_gap=stat(X), ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5)))
    R = pd.DataFrame(out)
    R.to_csv(D.parent / "phase_d_results.csv", index=False)
    txt = ("# Phase D: exact single-WD hindsight optimum (prereg v1 + v1.1)\n\n"
           f"Traces = {df.test.nunique()}, seeds = {df.seed.nunique()}, frames per trace (median) = {int(df['T'].median())}. "
           "Gap = (J_policy - J*) / J_policy, J = sum of backlog; median over traces of the per-trace mean over seeds; "
           "95 % CI stratified bootstrap (environment -> trace -> seed), 10 000 resamples.\n\n" + md(R.round(3), False))
    (D.parent / "PHASE_D_REPORT.md").write_text(txt)
    print(R.round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
