"""T6 phase A2 (prereg v1.4): compute-matched comparison on the LyDROO model.

    H24_DATA_ROOT=... uv run python 05_experiments/phase_a2.py run [--jobs 8]
    uv run python 05_experiments/phase_a2.py analyze

Main-set test traces (23) x seeds 0-9, ST protocol (DRL trained on the first half of the same trace: its best case).
For every critic budget B in {2, 4, 10, 20} calls/frame, all with V = 20 and causal CSI:
  DRL-trained   : LyDROO actor after 10 000 training frames (original adaptive K during training), test with fixed K = B/2
  DRL-untrained : the SAME initialisation (new_actor(seed)) without any training, fixed K = B/2
  Random        : best of B uniformly random modes            (search rng seed 70 000 + 100 seed + B)
  CD-budget     : coordinate descent stopped after B calls
Reference: H2 (full coordinate descent, ~30 calls/frame). Test arrivals seed 90 000 + seed for every policy.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
from h24 import lyenv as L  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "t6" / "phase_a2"
SEEDS = list(range(10))
BUDGETS = [2, 4, 10, 20]
TRAIN_FRAMES = 10_000
EXPLORATORY = ["S21MN_UL_S20UPM_r77", "S21MN_UL_S20UPM_r20085", "TGX_UL_r3"]   # used in the exploratory ablation (prereg v1.4)


def job(tid, seed):
    import t6
    import torch
    torch.set_num_threads(1)
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    H = L.trace_to_h(t6.test_segment(u))
    x = u["rate"][: int(0.5 * u["T"])]
    trained = L.new_actor(seed)
    _, trained = L.run("drl", L.trace_to_h(t6.stream(x, TRAIN_FRAMES)), np.random.default_rng(seed), mem=trained, learn=True)
    untrained = L.new_actor(seed)                     # identical initialisation, no training
    rows = []

    def rec(policy, B, log):
        s = L.summarize(log)
        rows.append(dict(policy=policy, budget=B, p95=s["p95_delay_s"], backlog=float(log.Q.sum()),
                         energy_J_per_Mbit=s["energy_J_per_Mbit"], avg_power_W=s["avg_power_W"]))
    for B in BUDGETS:
        for name, mem in [("DRL-trained", trained), ("DRL-untrained", untrained)]:
            np.random.seed(50_000 + seed)             # OPN decoder noise
            log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, fixed_K=B // 2)
            rec(name, B, log)
        log, _ = L.run("random_search", H, np.random.default_rng(90_000 + seed), budget=B,
                       search_rng=np.random.default_rng(70_000 + 100 * seed + B))
        rec("Random", B, log)
        log, _ = L.run("cd_budget", H, np.random.default_rng(90_000 + seed), budget=B)
        rec("CD-budget", B, log)
    log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed))
    rec("H2-full", 30, log)
    res = dict(test=tid, env=u["env"], seed=seed, rows=rows)
    p = OUT / f"{tid}__{seed}.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    os.replace(tmp, p)
    return tid, seed


def run(jobs: int) -> None:
    import t6
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = [(u["trace_id"], s) for u in t6.units() if not u["burned"] for s in SEEDS
             if not (OUT / f"{u['trace_id']}__{s}.json").exists()]
    print(f"phase A2: {len(tasks)} jobs", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        futs = [ex.submit(job, *t) for t in tasks]
        for k, f in enumerate(as_completed(futs), 1):
            f.result()
            if k % 10 == 0 or k == len(futs):
                print(f"phase A2 {k}/{len(futs)}", flush=True)
    print("PHASE A2 DONE", flush=True)


def analyze() -> None:
    import pandas as pd
    from analyze_t6 import cube, md, strat_boot
    rows = []
    for f in OUT.glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], **x))
    D = pd.DataFrame(rows)
    R = tests_for(D, cube, strat_boot)
    R_ex = tests_for(D[~D.test.isin(EXPLORATORY)], cube, strat_boot)
    means = D.groupby(["policy", "budget"]).p95.mean().unstack("budget").round(2)
    R.to_csv(OUT.parent / "phase_a2_tests.csv", index=False)
    R_ex.to_csv(OUT.parent / "phase_a2_tests_excl_exploratory.csv", index=False)
    means.to_csv(OUT.parent / "phase_a2_means.csv")
    (OUT.parent / "PHASE_A2_REPORT.md").write_text(
        "# Phase A2: compute-matched comparison (prereg v1.4)\n\n"
        f"Traces = {D.test.nunique()}, seeds = {D.seed.nunique()}, ST protocol, V = 20, causal CSI.\n\n"
        "## Mean p95 (s) by policy and critic budget B (calls/frame)\n\n" + md(means) +
        "\n## Paired tests (Δ = relative p95 difference; Holm over the 8 tests)\n\n" + md(R.round(4), False) +
        f"\n## Same tests without the {len(EXPLORATORY)} traces of the exploratory ablation (pre-registered sensitivity)\n\n"
        + md(R_ex.round(4), False))
    print(means.to_string()); print(R.round(4).to_string()); print(R_ex.round(4).to_string())


def tests_for(D, cube, strat_boot):
    import pandas as pd
    W = D.pivot_table(index=["test", "env", "seed"], columns=["policy", "budget"], values="p95").reset_index()
    W.columns = ["_".join(map(str, c)).strip("_") for c in W.columns]
    tests = []
    for B in BUDGETS:
        tr, un, cd = W[f"DRL-trained_{B}"], W[f"DRL-untrained_{B}"], W[f"CD-budget_{B}"]
        tests.append((f"actor_B{B}", (tr - un) / un))          # < 0: training helps
        tests.append((f"search_B{B}", (tr - cd) / cd))         # < 0: trained DRL beats equal-budget CD
    out = []
    for name, delta in tests:
        x = W[["test", "env", "seed"]].assign(delta=delta.values)
        env, X = cube(x, ["delta"])
        stat = lambda Xb: np.nanmean(np.nanmean(Xb[..., 0], axis=1))  # noqa: E731
        bs = strat_boot(env, X, stat, 10_000)
        out.append(dict(test=name, n_traces=x.test.nunique(), n_seeds=x.seed.nunique(), delta_mean=stat(X),
                        ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                        p_boot=min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))))
    R = pd.DataFrame(out).sort_values("p_boot").reset_index(drop=True)
    m, run_max, adj = len(R), 0.0, []
    for k, p in enumerate(R.p_boot):
        run_max = max(run_max, min(1.0, (m - k) * p))
        adj.append(run_max)
    R["p_holm"] = adj
    return R


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "analyze"])
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    run(a.jobs) if a.cmd == "run" else analyze()
