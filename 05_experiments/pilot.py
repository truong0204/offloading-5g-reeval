"""T4 pilot (pre-registered in 05_experiments/prereg.md, section P). Do not change without amending prereg.

    H24_DATA_ROOT=... uv run python 05_experiments/pilot.py [--jobs 6] [--seeds 10]

Design (fixed): groups GV = Verizon 2021-01-20 {r197, r199}, GT = T-Mobile SA 2021-01-24 {r20078, r20079}.
For every test trace B (4 traces), the TEST SEGMENT is fixed: frames [0.6 T, T) of B.
  same-trace (ST):      training data = frames [0, 0.5 T) of B        (buffer [0.5 T, 0.6 T) unused)
  leave-trace-out (LTO): training data = both traces of the OTHER group (full length)
Policies (all plan with h_hat(t) = h(t-1); see h24/lyenv.py):
  DRL = LyDROO actor (MemoryDNN, original hyper-parameters), trained online for 10,000 frames on the training
        data (looped), then FROZEN on the test segment.
  H2  = greedy per-frame mode search on the drift-plus-penalty objective, V = 20 (original, untuned).
  H3  = same, V chosen on the training data from {5, 10, 20, 40, 80}: min p95 delay s.t. avg power <= 0.084 W.
Seeds: 10 (actor init + training arrivals); test arrivals for seed k are common to all policies/protocols.
Outputs: 05_experiments/results/pilot/runs.csv, summary.csv
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
from h24 import lyenv as L  # noqa: E402
from h24.traces import load_sigcomm21_mnwild  # noqa: E402

GROUPS = {"GV": [197, 199], "GT": [20078, 20079]}
TRAIN_FRAMES = 10_000
V_GRID = [5.0, 10.0, 20.0, 40.0, 80.0]
POWER_CAP = 0.08 * 1.05
OUT = H24 / "05_experiments" / "results" / "pilot"


def load():
    tr = {t.meta["run"]: t for t in load_sigcomm21_mnwild("UL")}
    for g in GROUPS.values():
        for r in g:
            assert r in tr and tr[r].meta["n_segments"] == 1, f"run {r} must be a single segment"
    return {r: tr[r].rate_mbps for g in GROUPS.values() for r in g}


def segments(rates: dict, test_run: int):
    x = rates[test_run]
    T = len(x)
    test = x[int(0.6 * T):]
    st_train = x[: int(0.5 * T)]
    other = [g for g, rr in GROUPS.items() if test_run not in rr][0]
    lto_train = np.concatenate([rates[r] for r in GROUPS[other]])
    return st_train, lto_train, test


def loop_to(x: np.ndarray, n: int) -> np.ndarray:
    return np.resize(x, n + 1)


def tune_V(train_rates: np.ndarray, seed: int) -> float:
    H = L.trace_to_h(train_rates)
    best, bestV = None, 20.0
    for V in V_GRID:
        log, _ = L.run("lyap", H, np.random.default_rng(10_000 + seed), V=V)
        s = L.summarize(log)
        if s["avg_power_W"] <= POWER_CAP and (best is None or s["p95_delay_s"] < best):
            best, bestV = s["p95_delay_s"], V
    return bestV


def job(args):
    test_run, proto, seed = args
    import torch
    torch.set_num_threads(1)
    rates = load()
    st_train, lto_train, test = segments(rates, test_run)
    train = st_train if proto == "ST" else lto_train
    H_test = L.trace_to_h(test)
    rows = []
    t0 = time.time()
    # DRL: online training on looped training data, then frozen test
    mem = L.new_actor(seed)
    _, mem = L.run("drl", L.trace_to_h(loop_to(train, TRAIN_FRAMES)), np.random.default_rng(seed), mem=mem, learn=True)
    np.random.seed(50_000 + seed)                       # OPN decoder noise at test time
    log, _ = L.run("drl", H_test, np.random.default_rng(90_000 + seed), mem=mem, learn=False)
    rows.append(dict(policy="DRL(LyDROO)", V=L.V_ORIG, **L.summarize(log)))
    # H2: untuned V
    log, _ = L.run("lyap", H_test, np.random.default_rng(90_000 + seed), V=L.V_ORIG)
    rows.append(dict(policy="H2(greedy-DPP,V=20)", V=L.V_ORIG, **L.summarize(log)))
    # H3: V tuned on training data only
    V = tune_V(train, seed)
    log, _ = L.run("lyap", H_test, np.random.default_rng(90_000 + seed), V=V)
    rows.append(dict(policy="H3(Lyapunov,V tuned)", V=V, **L.summarize(log)))
    for r in rows:
        r.update(test_run=test_run, protocol=proto, seed=seed, test_frames=len(test) - 1,
                 train_frames=len(train), wall_s=time.time() - t0)
    return rows


def boot_ci(df: pd.DataFrame, col: str, n_boot: int = 10_000, seed: int = 0) -> tuple[float, float, float]:
    """Stratified bootstrap: resample test traces, then seeds within each trace."""
    rng = np.random.default_rng(seed)
    traces = df.test_run.unique()
    by = {t: df[df.test_run == t][col].to_numpy() for t in traces}
    est = float(np.mean([by[t].mean() for t in traces]))
    bs = np.empty(n_boot)
    for b in range(n_boot):
        tt = rng.choice(traces, size=len(traces), replace=True)
        bs[b] = np.mean([rng.choice(by[t], size=len(by[t]), replace=True).mean() for t in tt])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return est, float(lo), float(hi)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--seeds", type=int, default=10)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = [(r, p, s) for g in GROUPS.values() for r in g for p in ("ST", "LTO") for s in range(a.seeds)]
    rows = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for k, res in enumerate(ex.map(job, tasks), 1):
            rows += res
            print(f"{k}/{len(tasks)} done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "runs.csv", index=False)

    # paired deltas per (test_run, seed, policy)
    key = ["test_run", "seed", "policy"]
    w = df.pivot_table(index=key, columns="protocol", values=["p95_delay_s", "energy_J_per_Mbit"]).reset_index()
    w.columns = ["_".join(c).strip("_") for c in w.columns]
    w["d_p95_rel"] = (w.p95_delay_s_LTO - w.p95_delay_s_ST) / w.p95_delay_s_ST
    w["d_energy_rel"] = (w.energy_J_per_Mbit_LTO - w.energy_J_per_Mbit_ST) / w.energy_J_per_Mbit_ST
    w.to_csv(OUT / "paired.csv", index=False)
    summ = []
    for pol, g in w.groupby("policy"):
        r = dict(policy=pol, n_traces=g.test_run.nunique(), n_seeds=g.seed.nunique())
        for col in ["p95_delay_s_ST", "p95_delay_s_LTO", "d_p95_rel", "energy_J_per_Mbit_ST", "energy_J_per_Mbit_LTO", "d_energy_rel"]:
            e, lo, hi = boot_ci(g, col)
            r[col], r[col + "_lo"], r[col + "_hi"] = e, lo, hi
        summ.append(r)
    S = pd.DataFrame(summ)
    S.to_csv(OUT / "summary.csv", index=False)
    stop = all((abs(r.d_p95_rel) < 0.05) and (r.d_p95_rel_lo <= 0 <= r.d_p95_rel_hi) for r in S.itertuples())
    meta = dict(G2_stop=bool(stop), python=sys.version.split()[0], numpy=np.__version__, platform=platform.platform(),
                cpu=platform.processor(), n_jobs=a.jobs, seeds=a.seeds)
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print(S.round(4).to_string())
    print("G2 STOP" if stop else "G2 PASS (effect present for >= 1 policy)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
