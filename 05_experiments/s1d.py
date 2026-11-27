"""S1d runs (prereg v1.8, 05_experiments/prereg.md; Cowork DECISIONS_S2c): L1 (number of WDs) and L3 (block shuffle).

    H24_DATA_ROOT=... uv run python 05_experiments/s1d.py run3  [--jobs 9]   # L3: block shuffle L in {5, 20}, dynamic tier
    uv run python 05_experiments/s1d.py analyze3                               # + L = 1 (S1b-6 S) and L = inf (S1b-6 T)
    H24_DATA_ROOT=... uv run python 05_experiments/s1d.py run1  [--jobs 9]   # L1: reduced A2 at N = 10 and N = 30
    uv run python 05_experiments/s1d.py analyze1                               # needs 06_device/results/laptop_apple_m5_N*.json
    uv run python 05_experiments/s1d.py explore                                # exploratory: gap vs backlog (existing data)

Every job writes one JSON under 05_experiments/results/s1d/<part>/ (resumable).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
from h24 import lyenv as L  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "s1d"
SEEDS = list(range(10))
TRAIN_FRAMES = 10_000
BLOCKS = [5, 20]                  # new arms; L = 1 and L = inf come from S1b-6 (arms S and T)
L1_NS = [10, 30]
L1_EXTRA = {30: [10]}            # secondary arm at N = 30: the largest even B that fits T_f = 10 ms at p99 on the laptop


def l1_budgets(n):
    return [n, 2 * n] + L1_EXTRA.get(n, [])
TF_MS = [10.0, 100.0, 1000.0]


def save(part, name, obj):
    s1b.OUT, old = OUT, s1b.OUT
    try:
        s1b.save(part, name, obj)
    finally:
        s1b.OUT = old


def exists(part, name):
    return (OUT / part / f"{name}.json").exists()


def run_pool(tasks, jobs, label):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    print(f"{label}: {len(tasks)} jobs", flush=True)
    if not tasks:
        return
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(fn, *args): (part, name) for part, name, fn, args in tasks}
        for k, f in enumerate(as_completed(futs), 1):
            part, name = futs[f]
            save(part, name, f.result())
            if k % 10 == 0 or k == len(futs):
                print(f"{label} {k}/{len(futs)}", flush=True)


# ------------------------------------------------------------------ L3: block shuffle (dose-response)
def block_perm(n, Lb, rng):
    """Permutation of n frames that moves whole blocks of Lb consecutive frames (last block may be shorter)."""
    starts = np.arange(0, n, Lb)
    order = rng.permutation(len(starts))
    return np.concatenate([np.arange(starts[b], min(starts[b] + Lb, n)) for b in order])


def block_perms(tid, seed, Lb, n_train, n_test):
    rng = np.random.default_rng([60_000 + seed, zlib.crc32(tid.encode()), Lb])
    return block_perm(n_train, Lb, rng), block_perm(n_test, Lb, rng)


def job_l3(tid, seed, csi, Lb):
    """As s1b.job_s6 (median normalisation, S1b-4 code path, frozen DRL vs H2), with block shuffling of length Lb."""
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    rr = s1b.rref_value("median", u["env"])
    x = u["rate"][: int(0.5 * u["T"])]
    seg = t6.test_segment(u)
    px, ps = block_perms(tid, seed, Lb, len(x), len(seg))
    x, seg = x[px], seg[ps]
    kw = dict(r_ref=rr, s_max=s1b.S_CAP)
    mem = s1b.train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), seed, csi)
    H = L.trace_to_h(seg, **kw)
    rows = [dict(policy="DRL_frozen", **s1b.drl_eval(mem, H, seed, csi, False))]
    log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=L.V_ORIG, csi=csi)
    rows.append(dict(policy="H2", **s1b.metrics(log)))
    return dict(test=tid, env=u["env"], seed=seed, csi=csi, L=Lb, stats_test=s1b.series_stats(seg),
                stats_train=s1b.series_stats(x), rows=rows, wall_s=time.time() - t0)


def run3(jobs):
    dyn = [u for u in s1b.units_main() if u["env"] in s1b.DYNAMIC]
    tasks = [("l3", f"{u['trace_id']}__{s}__{c}__L{Lb}", job_l3, (u["trace_id"], s, c, Lb))
             for Lb in BLOCKS for u in dyn for s in SEEDS for c in ["causal", "genie"]]
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "L3")
    print("L3 DONE", flush=True)


def analyze3():
    import pandas as pd
    from analyze_t6 import md
    rows, st = [], []
    for f in (OUT / "l3").glob("*.json"):
        r = json.loads(f.read_text())
        st.append(dict(test=r["test"], env=r["env"], L=str(r["L"]), lag1=r["stats_test"]["lag1"]))
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], L=str(r["L"]), **x))
    for f in (s1b.OUT / "s1b6").glob("*.json"):                        # L = 1 (arm S) and L = inf (arm T)
        r = json.loads(f.read_text())
        if r["env"] not in s1b.DYNAMIC:
            continue
        Lb = "1" if r["arm"] == "S" else "inf"
        st.append(dict(test=r["test"], env=r["env"], L=Lb, lag1=r["stats_test"]["lag1"]))
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], L=Lb, **x))
    D = pd.DataFrame(rows)
    W = D.pivot_table(index=["test", "env", "seed", "csi", "L"], columns="policy", values="p95_delay_s").reset_index()
    W["delta"] = (W.DRL_frozen - W.H2) / W.H2
    P = W.pivot_table(index=["test", "env", "seed", "csi"], columns="L", values="delta").reset_index()
    order = ["1", "5", "20", "inf"]
    rank = np.arange(1, 5, dtype=float)
    rc = rank - rank.mean()
    P["slope"] = (P[order].to_numpy() * rc).sum(1) / (rc ** 2).sum()      # least-squares slope of delta on rank(L)
    P["inc_5_1"], P["inc_20_5"], P["inc_inf_20"] = P["5"] - P["1"], P["20"] - P["5"], P["inf"] - P["20"]
    P["d_inf_1"] = P["inf"] - P["1"]
    out = []
    for k, csi in enumerate(["causal", "genie"]):
        d = P[P.csi == csi]
        for j, col in enumerate(order + ["slope", "inc_5_1", "inc_20_5", "inc_inf_20", "d_inf_1"]):
            m, bs = s1b.boot_cell(d, col, seed=1000 + 100 * k + j)
            out.append(dict(csi=csi, quantity=col if col not in order else f"delta_L{col}", n_traces=d.test.nunique(),
                            n_seeds=d.seed.nunique(), est=m, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                            p_boot=s1b.pboot(bs)))
    R = pd.DataFrame(out)
    verdict = {}
    for csi in ["causal", "genie"]:
        r = R[R.csi == csi].set_index("quantity")
        trend = bool(r.loc["slope", "ci_lo"] > 0)
        mono = trend and all(r.loc[q, "est"] > 0 for q in ["inc_5_1", "inc_20_5", "inc_inf_20"])
        verdict[csi] = dict(trend=trend, monotone=mono)
    S = pd.DataFrame(st).groupby(["env", "L"]).lag1.mean().unstack("L")[order].round(3).reset_index()
    R.to_csv(OUT / "l3_tests.csv", index=False)
    S.to_csv(OUT / "l3_lag1.csv", index=False)
    txt = ("# L3: block shuffle, dose-response (prereg v1.8)\n\nDynamic tier (E1, E3; 13 traces × 10 seeds), median "
           "normalisation, frozen DRL vs H2. Δ_L = (p95_DRL − p95_H2)/p95_H2 with the trace shuffled in blocks of L frames; "
           "L = 1 is S1b-6 arm S, L = inf is S1b-6 arm T. slope = least-squares slope of Δ_L on rank(L) ∈ {1, 2, 3, 4} per "
           "(trace, seed). 95 % CI stratified bootstrap (environment → trace → seed), 10 000 resamples. Causal = primary.\n\n"
           + md(R.round(4), False) + "\n## Mean lag-1 autocorrelation of the test segment by L\n\n" + md(S, False)
           + "\n## Pre-registered reading\n\n"
           + "\n".join(f"- {c}: trend (slope CI > 0) **{v['trend']}**, monotone **{v['monotone']}**" for c, v in verdict.items())
           + "\n\nIf monotone (causal): mechanism 'long runs of bad channel'; otherwise K2 is reported as a contrast only.\n")
    (OUT / "L3_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ L1: reduced A2 at N = 10 and N = 30
def job_l1(n, tid, seed):
    """Median normalisation (S1b-2 'med' code path), ST, causal, N WDs (lambda_i = 30 / N, Table II of Bi et al.).
    DRL trained 10 000 frames (adaptive K, K_init = N); test frozen with fixed K = B/2 for B in {N, 2N} and with the
    original adaptive K; CD-budget at B in {N, 2N}; full CD (H2). Critic calls per frame recorded."""
    import t6
    import torch
    torch.set_num_threads(1)
    L.set_N(n)
    t0 = time.time()
    U = {u["trace_id"]: u for u in s1b.med_units()}
    u = U[tid]
    kw = dict(s_max=s1b.S_CAP)
    H = L.trace_to_h(t6.test_segment(u), **kw)
    x = u["rate"][: int(0.5 * u["T"])]
    mem = L.new_actor(seed)
    _, mem = L.run("drl", L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), np.random.default_rng(seed), mem=mem,
                   learn=True, K_init=L.N)
    t_train = time.time() - t0
    rows = []

    def rec(policy, B, log):
        s = L.summarize(log)
        c = log.calls
        rows.append(dict(policy=policy, budget=B, p95=s["p95_delay_s"], mean_delay=s["mean_delay_s"],
                         avg_power_W=s["avg_power_W"], backlog_norm=float(log.Q.sum() / log.Q.size),
                         calls_mean=float(c.mean()), calls_p99=float(np.percentile(c, 99)), calls_max=int(c.max()),
                         calls_hist={str(k): int(v) for k, v in zip(*np.unique(c, return_counts=True))}))
    for B in l1_budgets(n):
        np.random.seed(50_000 + seed)
        log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, fixed_K=B // 2, K_init=L.N)
        rec("DRL-trained", B, log)
        log, _ = L.run("cd_budget", H, np.random.default_rng(90_000 + seed), budget=B, K_init=L.N)
        rec("CD-budget", B, log)
    np.random.seed(50_000 + seed)
    log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, K_init=L.N)
    rec("DRL-adaptive", None, log)
    log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=L.V_ORIG, K_init=L.N)
    rec("H2", None, log)
    return dict(N=n, test=tid, env=u["env"], seed=seed, frames=len(H) - 1, rows=rows, train_s=t_train,
                wall_s=time.time() - t0)


def run1(jobs):
    tasks = [("l1", f"N{n}__{u['trace_id']}__{s}", job_l1, (n, u["trace_id"], s))
             for n in sorted(L1_NS, reverse=True) for u in s1b.units_main() for s in SEEDS]   # N = 30 (long) first
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "L1")
    print("L1 DONE", flush=True)


def frame_ms(calls, policy, budget, bench):
    """Decision time per frame (ms) from the laptop bench of the same N: calls x t_call(p50) (+ OPN decode for DRL)."""
    t = calls * bench["t_call"]["p50_ms"]
    if policy.startswith("DRL"):
        K = str(budget // 2) if budget else str(bench["N"])               # adaptive K <= N: upper bound with K = N
        t = t + bench["t_decode"][K]["p50_ms"]
    return t


def analyze1():
    import pandas as pd
    from analyze_t6 import md
    rows = []
    for f in (OUT / "l1").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(N=r["N"], test=r["test"], env=r["env"], seed=r["seed"], frames=r["frames"],
                             **{k: v for k, v in x.items() if k != "calls_hist"}, hist=x["calls_hist"]))
    D = pd.DataFrame(rows)
    D["key"] = D.policy + np.where(D.budget.notna(), "_B" + D.budget.fillna(0).astype(int).astype(str), "")
    W = D.pivot_table(index=["N", "test", "env", "seed"], columns="key", values="p95").reset_index()
    out = []
    for n in L1_NS:
        w = W[W.N == n].copy()
        fam = "primary" if n == 30 else "secondary"
        tests = [(f"S_B{B}", f"DRL-trained_B{B}", f"CD-budget_B{B}") for B in l1_budgets(n)]
        tests += [(f"F_B{B}", f"DRL-trained_B{B}", "H2") for B in l1_budgets(n)]
        tests += [("F_adaptive", "DRL-adaptive", "H2")]
        res = []
        for name, a, b in tests:
            w["d"] = (w[a] - w[b]) / w[b]
            m, bs = s1b.boot_cell(w, "d", seed=n)
            extra = name in ("F_adaptive",) or any(name.endswith(f"_B{B}") for B in L1_EXTRA.get(n, []))
            res.append(dict(N=n, test=name, a=a, b=b, family="secondary" if extra else fam,
                            n_traces=w.test.nunique(), n_seeds=w.seed.nunique(), delta=m,
                            ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p_boot=s1b.pboot(bs)))
        out += res
    R = pd.DataFrame(out)
    R["p_holm"] = np.nan
    for fam in ["primary", "secondary"]:
        k = R.family == fam
        R.loc[k, "p_holm"] = s1b.holm(R[k].p_boot.values)
    # decision time per frame from the bench of the same N (laptop, 1 thread)
    tm = []
    for n in L1_NS:
        f = H24 / "06_device" / "results" / f"laptop_apple_m5_N{n}.json"
        if not f.exists():
            continue
        bench = json.loads(f.read_text())
        for key, d in D[D.N == n].groupby("key"):
            hist = {}
            for h in d["hist"]:
                for c, v in h.items():
                    hist[int(c)] = hist.get(int(c), 0) + v
            cs = np.repeat(np.array(list(hist.keys()), float), list(hist.values()))
            pol, B = d.policy.iloc[0], d.budget.iloc[0]
            t = frame_ms(cs, pol, None if pd.isna(B) else int(B), bench)
            r = dict(N=n, policy=key, p95_mean_s=d.p95.mean(), calls_mean=cs.mean(), calls_p99=np.percentile(cs, 99),
                     ms_mean=t.mean(), ms_p99=np.percentile(t, 99))
            for tf in TF_MS:
                r[f"fits_{tf:g}ms"] = bool(np.percentile(t, 99) <= tf)
            tm.append(r)
    TM = pd.DataFrame(tm)
    # pre-registered reading at N = 30
    verdict = []
    if len(TM):
        t30 = TM[TM.N == 30].set_index("policy")
        for tf in TF_MS:
            col = f"fits_{tf:g}ms"
            h2_fits = bool(t30.loc["H2", col]) if "H2" in t30.index else None
            for B in l1_budgets(30):
                drl_fits = bool(t30.loc[f"DRL-trained_B{B}", col])
                s = R[(R.N == 30) & (R.test == f"S_B{B}")].iloc[0]
                fb = R[(R.N == 30) & (R.test == f"F_B{B}")].iloc[0]
                # best feasible CD: H2 if it fits, otherwise CD truncated at the same budget B
                win = drl_fits and ((h2_fits is False and s.ci_hi < 0) or (h2_fits is True and fb.ci_hi < 0))
                verdict.append(dict(T_f_ms=tf, B=B, H2_fits=h2_fits, DRL_B_fits=drl_fits, S_B=s.delta, S_ci_hi=s.ci_hi,
                                    F_B=fb.delta, F_ci_hi=fb.ci_hi, DRL_wins_within_feasible_budget=win))
    V = pd.DataFrame(verdict)
    rep = "S1b-2 med ST jobs not found."
    q = []
    for f in (s1b.OUT / "s1b2_med_st").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            if x["policy"] == "DRL-trained" and x["budget"] in (10, 20):
                q.append(dict(test=r["test"], seed=r["seed"], budget=x["budget"], p95_s1b2=x["p95"]))
    if q:
        m = D[(D.N == 10) & (D.policy == "DRL-trained")].merge(pd.DataFrame(q), on=["test", "seed", "budget"])
        dif = np.abs(m.p95 - m.p95_s1b2)
        rep = (f"Reproducibility N = 10 vs S1b-2 med ST (DRL-trained, B = 10, 20): {len(m)} rows, max |Δp95| = "
               f"{dif.max():.3g} s, identical in {(dif < 1e-9).mean() * 100:.1f} %.")
    R.to_csv(OUT / "l1_tests.csv", index=False)
    TM.to_csv(OUT / "l1_time.csv", index=False)
    V.to_csv(OUT / "l1_verdict.csv", index=False)
    means = D.groupby(["N", "key"])[["p95", "calls_mean", "calls_p99", "backlog_norm", "avg_power_W"]].mean().round(3).reset_index()
    means.to_csv(OUT / "l1_means.csv", index=False)
    any_win = bool(len(V) and V.DRL_wins_within_feasible_budget.any())
    txt = ("# L1: number of WDs (prereg v1.8)\n\nST, causal, median normalisation, λ_i = 30/N, 23 traces × 10 seeds. "
           "S_B = (p95 DRL-trained(B) − p95 CD-budget(B))/p95 CD-budget(B); F_B = (p95 DRL-trained(B) − p95 H2)/p95 H2. "
           "Primary family: N = 30, {S_N, S_2N, F_N, F_2N} (Holm); secondary: N = 10 and F_adaptive (Holm).\n\n"
           + rep + "\n\n## Means\n\n"
           + md(means, False) + "\n## Tests\n\n" + md(R.round(4), False)
           + "\n## Decision time per frame (laptop bench of the same N; calls × t_call p50 + decode p50)\n\n" + md(TM.round(3), False)
           + "\n## Pre-registered reading at N = 30\n\n" + md(V.round(4), False)
           + f"\nDRL wins within a feasible budget for some T_f: **{any_win}** → if True the story becomes 'the crossover "
           "depends on N and T_f'.\n")
    (OUT / "L1_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ exploratory: gap vs backlog (no new runs)
def explore():
    import pandas as pd
    from analyze_t6 import md
    rows = []
    for f in (s1b.OUT / "s1b4").glob("*.json"):
        r = json.loads(f.read_text())
        p = {x["policy"]: x for x in r["rows"]}
        rows.append(dict(src=f"S1b-4 R_REF {r['rref_label']}", test=r["test"], env=r["env"], seed=r["seed"],
                         delta=(p["DRL_frozen"]["p95_delay_s"] - p["H2"]["p95_delay_s"]) / p["H2"]["p95_delay_s"],
                         backlog_H2=p["H2"]["backlog_norm"]))
    for f in (s1b.OUT / "s1b6").glob("*.json"):
        r = json.loads(f.read_text())
        p = {x["policy"]: x for x in r["rows"]}
        rows.append(dict(src=f"S1b-6 {r['arm']} {r['csi']}", test=r["test"], env=r["env"], seed=r["seed"],
                         delta=(p["DRL_frozen"]["p95_delay_s"] - p["H2"]["p95_delay_s"]) / p["H2"]["p95_delay_s"],
                         backlog_H2=p["H2"]["backlog_norm"]))
    D = pd.DataFrame(rows)
    D["bin"] = pd.qcut(D.backlog_H2, 5, labels=False, duplicates="drop")
    B = D.groupby("bin").agg(backlog_lo=("backlog_H2", "min"), backlog_hi=("backlog_H2", "max"), n=("delta", "size"),
                             delta_mean=("delta", "mean"), delta_median=("delta", "median")).round(4).reset_index()
    S = D.groupby("src").agg(n=("delta", "size"), backlog_H2=("backlog_H2", "mean"), delta=("delta", "mean")).round(4).reset_index()
    rho = D[["delta", "backlog_H2"]].corr(method="spearman").iloc[0, 1]
    D.to_csv(OUT / "explore_gap_backlog.csv", index=False)
    txt = ("# Exploratory (NOT confirmatory, prereg v1.8): DRL − H2 gap vs H2 backlog\n\nUnits: (trace, seed) runs of "
           "S1b-4 (R_REF 25/100/median, causal) and S1b-6 (T/S, causal/genie). backlog_H2 = H2's mean queue (Mbit per "
           f"WD-frame). Spearman ρ(Δ, backlog_H2) = {rho:.3f} over {len(D)} runs (units not independent).\n\n"
           "## By quintile of H2 backlog\n\n" + md(B, False) + "\n## By source\n\n" + md(S, False))
    (OUT / "EXPLORE_REPORT.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run1", "analyze1", "run3", "analyze3", "explore"])
    ap.add_argument("--jobs", type=int, default=9)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"run1": lambda: run1(a.jobs), "analyze1": analyze1, "run3": lambda: run3(a.jobs), "analyze3": analyze3,
     "explore": explore}[a.cmd]()
