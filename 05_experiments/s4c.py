"""S4c runs (prereg v1.14, 05_experiments/prereg.md): shuffled-twin design (S1b-6) under the gain-proportional mapping (named 'linear' in prereg v1.14; renamed in v1.15)
(B4) and at a lower arrival load (B3). Released settings, one-frame-old channel state, median R_ref, 13 walking traces x
10 seeds x arms T/S, DRL frozen at test vs H2 (V = 20). Only the channel mapping (B4) or the arrival load (B3) differs
from s1b.job_s6.

    H24_DATA_ROOT=... uv run python 05_experiments/s4c.py run4 [--jobs 9]      # B4
    uv run python 05_experiments/s4c.py analyze4
    H24_DATA_ROOT=... uv run python 05_experiments/s4c.py select3 [--jobs 9]   # B3 step 1: lambda' on training halves only
    H24_DATA_ROOT=... uv run python 05_experiments/s4c.py run3 --lam X [--jobs 9]  # B3 step 2 (after lambda' is committed)
    uv run python 05_experiments/s4c.py analyze3

Per job: JSON (metrics, as S1b-6) under results/s4c/<part>/, plus <name>.npz (per-batch delays and per-frame queues of
both policies) and <name>.pt (frozen actor weights). npz/pt files are git-ignored.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
from h24 import lyenv as L  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "s4c"
SEEDS = list(range(10))
LAM_ORIG = 3.0
LAM_GRID = [2.5, 2.0, 1.5]          # B3: largest value with mean H2 censored share < 1 % on training-half windows


def walking_units():
    return [u for u in s1b.units_main() if u["env"] in s1b.DYNAMIC]


def trace_to_h_linear(rate_mbps, r_ref):
    """B4 gain-proportional mapping (Eq. 11; 'linear' in prereg v1.14): h_i(t) = hbar_i * r(t + o_i) / r_ref, same circular offsets as
    lyenv.trace_to_h and the same SNR floor S_MIN (h >= S_MIN * N0 / P_MAX)."""
    T = len(rate_mbps)
    off = (np.arange(L.N) * (T // L.N)) % T
    idx = (np.arange(T)[:, None] + off[None, :]) % T
    h = L.h0_original()[None, :] * rate_mbps[idx] / r_ref
    return np.maximum(h, L.S_MIN * L.N0 / L.P_MAX)


def _save_extra(part, name, logs, mem):
    import torch
    d = OUT / part
    d.mkdir(parents=True, exist_ok=True)
    arr = {}
    for pol, log in logs.items():
        dl, _ = L.fifo_delays(log)
        arr[f"{pol}_delays"] = dl.astype(np.float32)
        arr[f"{pol}_Q"] = log.Q.astype(np.float32)
    np.savez_compressed(d / f"{name}.npz", **arr)
    torch.save(mem.model.state_dict(), d / f"{name}.pt")


def job_twin(part, name, tid, seed, arm, mapping, lam):
    """As s1b.job_s6 (csi = causal), with mapping in {'median', 'linear'} and arrival rate lam (Mbit per frame per WD)."""
    import t6
    L.LAMBDA = float(lam)                       # module global read by lyenv.run at call time (workers are reused)
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    rr = s1b.rref_value("median", u["env"])
    x = u["rate"][: int(0.5 * u["T"])]
    seg = t6.test_segment(u)
    if arm == "S":
        px, ps = s1b.shuffle_perms(tid, seed, len(x), len(seg))
        x, seg = x[px], seg[ps]
    if mapping == "median":
        to_h = lambda r: L.trace_to_h(r, r_ref=rr, s_max=s1b.S_CAP)  # noqa: E731
    else:
        to_h = lambda r: trace_to_h_linear(r, rr)  # noqa: E731
    mem = s1b.train_actor(to_h(t6.stream(x, s1b.TRAIN_FRAMES)), seed, "causal")
    H = to_h(seg)
    np.random.seed(50_000 + seed)
    log_d, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, csi="causal")
    log_h, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=L.V_ORIG, csi="causal")
    _save_extra(part, name, {"DRL_frozen": log_d, "H2": log_h}, mem)
    rows = [dict(policy="DRL_frozen", **s1b.metrics(log_d)), dict(policy="H2", **s1b.metrics(log_h))]
    return dict(test=tid, env=u["env"], seed=seed, csi="causal", arm=arm, mapping=mapping, lam=float(lam), r_ref=rr,
                rows=rows, wall_s=time.time() - t0)


def job_select(tid, seed, lam):
    """B3 step 1: H2 on a window of the TRAINING half with the length of the test segment (first len(seg) frames of
    the training half), rate mapping with median normalisation, causal; returns its censored share. No test-segment frame is read beyond its length."""
    import t6
    L.LAMBDA = float(lam)
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    rr = s1b.rref_value("median", u["env"])
    n_test = len(u["rate"]) - int(0.6 * u["T"])
    x = u["rate"][: int(0.5 * u["T"])][: n_test]
    H = L.trace_to_h(x, r_ref=rr, s_max=s1b.S_CAP)
    log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=L.V_ORIG, csi="causal")
    m = s1b.metrics(log)
    return dict(test=tid, env=u["env"], seed=seed, lam=float(lam), window=len(x), frac_unserved=m["frac_unserved"],
                p95=m["p95_delay_s"])


def _save(part, name, obj):
    p = OUT / part / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, p)


def _pool(tasks, jobs, label):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    tasks = [t for t in tasks if not (OUT / t[0] / f"{t[1]}.json").exists()]
    print(f"{label}: {len(tasks)} jobs", flush=True)
    if not tasks:
        return
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(fn, *args): (part, name) for part, name, fn, args in tasks}
        for k, f in enumerate(as_completed(futs), 1):
            part, name = futs[f]
            _save(part, name, f.result())
            if k % 10 == 0 or k == len(futs):
                print(f"{label} {k}/{len(futs)} {time.strftime('%H:%M:%S')}", flush=True)


def twin_tasks(part, mapping, lam):
    return [(part, f"{u['trace_id']}__{s}__{arm}", job_twin, (part, f"{u['trace_id']}__{s}__{arm}", u["trace_id"], s, arm,
                                                              mapping, lam))
            for u in walking_units() for s in SEEDS for arm in ("T", "S")]


# ------------------------------------------------------------------ analysis
def load_part(part):
    import pandas as pd
    rows = []
    for f in (OUT / part).glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], arm=r["arm"], policy=x["policy"],
                             p95=x["p95_delay_s"], backlog=x["backlog_norm"], cens=x["frac_unserved"], mean=x["mean_delay_s"]))
    return pd.DataFrame(rows)


def analyze(part, label, seed0):
    import pandas as pd
    from analyze_t6 import md
    D = load_part(part)
    assert len(D) == 13 * 10 * 2 * 2, len(D)
    out, per = [], []
    for k, met in enumerate(["p95", "backlog", "mean"]):
        W = D.pivot_table(index=["test", "env", "seed", "arm"], columns="policy", values=met).reset_index()
        W["delta"] = (W.DRL_frozen - W.H2) / W.H2
        P = W.pivot_table(index=["test", "env", "seed"], columns="arm", values="delta").reset_index()
        P["d"] = P["T"] - P["S"]
        for j, col in enumerate(["T", "S", "d"]):
            m, bs = s1b.boot_cell(P, col, seed=seed0 + 10 * k + j)
            out.append(dict(metric=met, quantity="Delta_" + col if col != "d" else "d", est=100 * m,
                            lo=100 * np.percentile(bs, 2.5), hi=100 * np.percentile(bs, 97.5), p_boot=s1b.pboot(bs)))
        if met == "p95":
            per = P.groupby(["env", "test"])[["T", "S", "d"]].mean().mul(100).round(2).reset_index()
    R = pd.DataFrame(out)
    C = D.groupby(["env", "arm", "policy"]).cens.agg(["mean", "max"]).mul(100).round(2).reset_index()
    H2p = D[(D.policy == "H2") & (D.arm == "T")].groupby("test").p95.mean()
    floor = dict(traces_H2_p95_below_4=int((H2p < 4).sum()), traces=len(H2p))
    r = R[(R.metric == "p95") & (R.quantity == "d")].iloc[0]
    rule = "R1: d (p95) > 0 and CI excludes 0" if (r.est > 0 and r.lo > 0) else "R2: CI contains 0 or d <= 0 -> STOP, report to Cowork"
    if floor["traces_H2_p95_below_4"] > floor["traces"] / 2:
        rule += "; R3: H2 p95 < 4 frames on more than half of the traces -> mean backlog is the main number"
    R.to_csv(OUT / f"{part}_tests.csv", index=False)
    per.to_csv(OUT / f"{part}_per_trace.csv", index=False)
    C.to_csv(OUT / f"{part}_censored.csv", index=False)
    txt = (f"# {label} (prereg v1.14)\n\nDelta = (DRL frozen - H2)/H2 (%), d = Delta_T - Delta_S (pp); bootstrap env -> trace -> "
           f"seed, 10 000 resamples, seeds from {seed0}.\n\n" + md(R.round(3), False)
           + f"\n**Rule:** {rule}\n\nFloor check (R3): {json.dumps(floor)}\n\n## Per trace (p95, mean over seeds, %)\n\n"
           + md(per, False) + "\n## Censored share (%)\n\n" + md(C, False))
    (OUT / f"{part.upper()}_REPORT.md").write_text(txt)
    print(txt)


def analyze_select():
    import pandas as pd
    from analyze_t6 import md
    D = pd.DataFrame([json.loads(f.read_text()) for f in (OUT / "b3_select").glob("*.json")])
    S = D.groupby("lam").agg(mean_cens_pct=("frac_unserved", lambda v: 100 * v.mean()), max_cens_pct=("frac_unserved", lambda v: 100 * v.max()),
                             median_p95=("p95", "median"), runs=("p95", "size")).reset_index().sort_values("lam", ascending=False)
    ok = S[S.mean_cens_pct < 1.0]
    lam = float(ok.lam.max()) if len(ok) else None
    txt = ("# B3 step 1: lambda' on training-half windows (H2, rate mapping, median normalisation, causal; prereg v1.14)\n\n" + md(S.round(3), False)
           + f"\n**lambda' = {lam}**" + ("" if lam else " (no value qualifies: STOP, report to Cowork)") + "\n")
    (OUT / "B3_SELECT_REPORT.md").write_text(txt)
    print(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--jobs", type=int, default=9)
    ap.add_argument("--lam", type=float)
    a = ap.parse_args()
    if a.cmd == "run4":
        _pool(twin_tasks("b4", "linear", LAM_ORIG), a.jobs, "B4")
    elif a.cmd == "analyze4":
        analyze("b4", "B4: shuffled twin under the gain-proportional mapping", 700)
    elif a.cmd == "select3":
        _pool([("b3_select", f"{u['trace_id']}__{s}__{lam}", job_select, (u["trace_id"], s, lam))
               for u in walking_units() for s in SEEDS for lam in LAM_GRID], a.jobs, "B3 select")
        analyze_select()
    elif a.cmd == "run3":
        assert a.lam in LAM_GRID, a.lam
        _pool(twin_tasks("b3", "median", a.lam), a.jobs, "B3")
    elif a.cmd == "analyze3":
        analyze("b3", "B3: shuffled twin at a lower arrival load", 800)
    else:
        raise SystemExit(a.cmd)


if __name__ == "__main__":
    main()
