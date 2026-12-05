"""S4i (prereg v1.16): CD-budget at B = 2, 4 under median normalisation, N = 10, causal, on the L1 traces, seeds and
test segments. CD-only path: no actor is trained; CD-budget is deterministic and draws no global random numbers, so the
call is the one of s1d.job_l1.

    H24_DATA_ROOT=... uv run python 05_experiments/s4i.py check --jobs 9    # B = 10, 20 against results/s1d/l1 (must match)
    H24_DATA_ROOT=... uv run python 05_experiments/s4i.py run --jobs 9      # B = 2, 4
    uv run --with tabulate python 05_experiments/s4i.py analyze

Per-job JSON in results/s1d/l1_v116/ (not committed, as the L1 JSON); results/s1d/l1_v116_means.csv, L1_V116_REPORT.md.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
from h24 import lyenv as L  # noqa: E402

RES = H24 / "05_experiments" / "results" / "s1d"
OUT = RES / "l1_v116"
SEEDS = list(range(10))
N = 10


def job_cd(tid, seed, budgets):
    """CD-budget rows exactly as s1d.job_l1 (N = 10) records them, plus frac_unserved."""
    import t6
    L.set_N(N)
    t0 = time.time()
    U = {u["trace_id"]: u for u in s1b.med_units()}
    u = U[tid]
    H = L.trace_to_h(t6.test_segment(u), s_max=s1b.S_CAP)
    rows = []
    for B in budgets:
        log, _ = L.run("cd_budget", H, np.random.default_rng(90_000 + seed), budget=B, K_init=L.N)
        s = L.summarize(log)
        c = log.calls
        rows.append(dict(policy="CD-budget", budget=B, p95=s["p95_delay_s"], mean_delay=s["mean_delay_s"],
                         avg_power_W=s["avg_power_W"], backlog_norm=float(log.Q.sum() / log.Q.size),
                         frac_unserved=s["frac_unserved"], calls_mean=float(c.mean()),
                         calls_p99=float(np.percentile(c, 99)), calls_max=int(c.max())))
    return dict(N=N, test=tid, env=u["env"], seed=seed, frames=len(H) - 1, rows=rows, wall_s=time.time() - t0,
                prereg="v1.16")


def _pool(budgets, jobs, save):
    tasks = [(u["trace_id"], s) for u in s1b.units_main() for s in SEEDS]
    out = []
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(job_cd, t, s, budgets): (t, s) for t, s in tasks}
        for k, f in enumerate(as_completed(futs), 1):
            r = f.result()
            out.append(r)
            if save:
                OUT.mkdir(parents=True, exist_ok=True)
                (OUT / f"N10__{r['test']}__{r['seed']}.json").write_text(json.dumps(r))
            if k % 46 == 0 or k == len(futs):
                print(f"{budgets} {k}/{len(futs)} {time.strftime('%H:%M:%S')}", flush=True)
    return out


def check(jobs):
    """Reproduction: CD-only at B = 10, 20 against the stored L1 values, per trace and seed."""
    new = _pool([10, 20], jobs, save=False)
    ref = {}
    for f in (RES / "l1").glob("N10__*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            if x["policy"] == "CD-budget":
                ref[(r["test"], r["seed"], x["budget"])] = x
    diffs, n = [], 0
    for r in new:
        for x in r["rows"]:
            y = ref[(r["test"], r["seed"], x["budget"])]
            n += 1
            diffs.append(max(abs(x[k] - y[k]) for k in ("p95", "mean_delay", "avg_power_W", "backlog_norm", "calls_mean")))
    d = float(max(diffs))
    ok = d <= 1e-9 and n == len(ref)
    txt = f"Reproduction (prereg v1.16): {n} CD-budget rows (B = 10, 20) vs L1, stored rows {len(ref)}, max |diff| = {d:.3g} -> {'MATCH' if ok else 'NO MATCH: STOP'}"
    (RES / "L1_V116_CHECK.txt").write_text(txt + "\n")
    print(txt)
    return ok


def run(jobs):
    chk = RES / "L1_V116_CHECK.txt"
    if not chk.exists() or "-> MATCH" not in chk.read_text():
        raise SystemExit("reproduction check missing or failed: STOP (prereg v1.16)")
    _pool([2, 4], jobs, save=True)


def analyze():
    import pandas as pd
    from analyze_t6 import md
    D = pd.DataFrame([dict(test=r["test"], env=r["env"], seed=r["seed"], **x)
                      for f in OUT.glob("N10__*.json") for r in [json.loads(f.read_text())] for x in r["rows"]])
    assert len(D) == 23 * 10 * 2, len(D)
    M = D.groupby("budget").agg(p95=("p95", "mean"), mean_delay=("mean_delay", "mean"), backlog_norm=("backlog_norm", "mean"),
                                frac_unserved_pct=("frac_unserved", lambda v: 100 * v.mean()),
                                calls_mean=("calls_mean", "mean"), runs=("p95", "size")).reset_index()
    M.to_csv(RES / "l1_v116_means.csv", index=False)
    T = D.groupby(["env", "test", "budget"]).p95.mean().unstack("budget").round(2).reset_index()
    T.columns = [str(c) if not isinstance(c, (int, np.integer)) else f"CD_B{c}" for c in T.columns]
    T.to_csv(RES / "l1_v116_per_trace.csv", index=False)
    txt = ("# CD-budget at B = 2, 4, median normalisation, N = 10 (prereg v1.16, post hoc, descriptive)\n\n"
           + (RES / "L1_V116_CHECK.txt").read_text() + "\n## Means over 23 traces x 10 seeds\n\n" + md(M.round(3), False)
           + "\n## Per trace (p95, mean over seeds, s)\n\n" + md(T, False))
    (RES / "L1_V116_REPORT.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    what = sys.argv[1]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 9
    if what == "check":
        sys.exit(0 if check(jobs) else 1)
    {"run": lambda: run(jobs), "analyze": analyze}[what]()
