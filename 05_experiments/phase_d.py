"""T6 phase D (prereg v1): exact hindsight DP vs online policies on the discretised single-WD model.

    H24_DATA_ROOT=... uv run python 05_experiments/phase_d.py [--jobs 1]
Main-set test traces (23) x seeds 0-4. WD 0 of the trace mapping on the fixed test segment; arrivals = column 0 of
the test-arrival draw (seed 90000 + k) used in phase A. Grid: Delta = 1 Mbit, eps = 0.04 J.
Writes 05_experiments/results/t6/phase_d/<trace>__<seed>.json (resumable) and summary.csv.
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
from h24 import lyenv as L  # noqa: E402
from h24.oracle import from_lydroo_single_wd, solve  # noqa: E402
from h24.onewd import dpp_chooser, fixed_chooser, run_policy  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "t6" / "phase_d"
SEEDS = range(5)
V_GRID = [5.0, 10.0, 20.0, 40.0, 80.0]
GRID = dict(delta_mbit=1.0, eps_J=0.04, tau_max=0.1)   # tau_max = 1/N: amendment v1.1 (see prereg)
F_LEVELS = (0.0, 100.0, 200.0, 300.0)       # action order: 4 local levels, then 3 offload powers
P_LEVELS = (0.025, 0.05, 0.1)


def instances(rate_seg: np.ndarray, arrivals_col: np.ndarray):
    H = L.trace_to_h(rate_seg)                     # (T+1, N); frame t realises with H[t+1], sees H[t]
    s_true = H[1:, 0] / L.N0
    s_pred = H[:-1, 0] / L.N0
    kw = dict(f_levels_mhz=F_LEVELS, p_levels_W=P_LEVELS, **GRID)
    return (from_lydroo_single_wd(s_true, arrivals_col, **kw), from_lydroo_single_wd(s_pred, arrivals_col, **kw))


def tune_V(rate_train: np.ndarray) -> float:
    """V for causal DPP on the ST-training region of the same trace (fixed tuning arrivals, seed 10000)."""
    A = np.random.default_rng(10_000).exponential(L.LAMBDA, size=(len(rate_train) - 1, L.N))[:, 0]
    it, ip = instances(rate_train, A)
    best = min(V_GRID, key=lambda V: run_policy(it, dpp_chooser(ip, V))["J"])
    return float(best)


def job(args):
    tid, seed = args
    import t6
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    seg = t6.test_segment(u)
    A = np.random.default_rng(90_000 + seed).exponential(L.LAMBDA, size=(len(seg) - 1, L.N))[:, 0]
    it, ip = instances(seg, A)
    V = tune_V(u["rate"][: int(0.5 * u["T"])])
    J_star, _, _ = solve(it)
    nf = len(F_LEVELS)
    res = dict(test=tid, env=u["env"], seed=seed, T=len(A), V_star=V, J_star=J_star, Q_max=it.Q_max, E_max=it.E_max,
               dpp_causal=run_policy(it, dpp_chooser(ip, V)), dpp_genie=run_policy(it, dpp_chooser(it, V)),
               all_local=run_policy(it, fixed_chooser(nf - 1)), all_offload=run_policy(it, fixed_chooser(nf + len(P_LEVELS) - 1)))
    for k in ["dpp_causal", "dpp_genie", "all_local", "all_offload"]:
        assert res[k]["J"] >= J_star - 1e-9, (k, res[k]["J"], J_star)          # oracle is a lower bound in this model
        assert res[k]["energy_units"] <= it.E_max
    p = OUT / f"{tid}__{seed}.json"
    p.write_text(json.dumps(res))
    return tid, seed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    import t6
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = [(u["trace_id"], s) for u in t6.units() if not u["burned"] for s in SEEDS
             if not (OUT / f"{u['trace_id']}__{s}.json").exists()]
    print(f"phase D: {len(tasks)} jobs", flush=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        for k, _ in enumerate(ex.map(job, tasks), 1):
            if k % 10 == 0 or k == len(tasks):
                print(f"phase D {k}/{len(tasks)}", flush=True)
    rows = [json.loads(f.read_text()) for f in OUT.glob("*.json")]
    import pandas as pd
    df = pd.DataFrame([dict(test=r["test"], env=r["env"], seed=r["seed"], J_star=r["J_star"], V_star=r["V_star"],
                            **{f"gap_{k}": (r[k]["J"] - r["J_star"]) / r[k]["J"] for k in
                               ["dpp_causal", "dpp_genie", "all_local", "all_offload"]}) for r in rows])
    df.to_csv(OUT.parent / "phase_d_summary.csv", index=False)
    print(df.groupby("env")[[c for c in df.columns if c.startswith("gap_")]].median().round(3).to_string())
    print("PHASE D DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
