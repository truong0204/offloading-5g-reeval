"""S1e diagnostics (DECISIONS_S2d step 2; criteria fixed in 05_experiments/s1e_gates.md, committed before running).

No new simulation on test segments. Subcommands:
  m1     KS(train marginal, test marginal) by block length L (shuffles exactly as S1b-6 / L3)
  stab   gate A: H2 queue stability on the TRAINING half, N = 30, lambda_i = 3 (+ reference points)
  m3     gate B: actor convergence diagnostics while TRAINING (K trajectory, best index, loss)
  dd3    bad-run lengths on test segments (rate series only) vs existing S1b-6 deltas
  dd4    bench: CD with 3 sweeps vs CD to convergence (iid training states, as bench.py)
  dd1    continuous metrics from existing L1 JSON
  report write results/s1e/S1E_DIAG_REPORT.md from the saved parts
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "05_experiments"), str(ROOT / "04_code" / "src"), str(ROOT / "06_device")]
from h24 import lyenv as L  # noqa: E402
import s1b  # noqa: E402
import s1d  # noqa: E402

OUT = ROOT / "05_experiments" / "results" / "s1e"
TRAIN_FRAMES = 10_000


def save(part, name, obj):
    d = OUT / part
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps(obj))


def exists(part, name):
    return (OUT / part / f"{name}.json").exists()


def load_part(part):
    return [json.loads(f.read_text()) for f in sorted((OUT / part).glob("*.json"))]


def run_pool(tasks, jobs, label):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    tasks = [t for t in tasks if not exists(t[0], t[1])]
    print(f"{label}: {len(tasks)} jobs", flush=True)
    if not tasks:
        return
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(fn, *args): (part, name) for part, name, fn, args in tasks}
        for k, f in enumerate(as_completed(futs), 1):
            part, name = futs[f]
            save(part, name, f.result())
            print(f"{label} {k}/{len(futs)} {name}", flush=True)


def perms(tid, seed, Lb, n_train, n_test):
    if Lb == 1:
        return s1b.shuffle_perms(tid, seed, n_train, n_test)
    if Lb is None:
        return np.arange(n_train), np.arange(n_test)
    return s1d.block_perms(tid, seed, Lb, n_train, n_test)


def dyn_units():
    return [u for u in s1b.units_main() if u["env"] in s1b.DYNAMIC]


# ------------------------------------------------------------------ M1
def m1():
    from scipy.stats import ks_2samp
    import t6
    rows = []
    for u in dyn_units():
        x0 = u["rate"][: int(0.5 * u["T"])]
        s0 = t6.test_segment(u)
        for Lb in (1, 5, 20, None):
            for seed in range(10):
                px, ps = perms(u["trace_id"], seed, Lb, len(x0), len(s0))
                x, s = x0[px], s0[ps]
                rows.append(dict(test=u["trace_id"], env=u["env"], L="inf" if Lb is None else Lb, seed=seed,
                                 ks=float(ks_2samp(x, s).statistic), mean_train=float(x.mean()), mean_test=float(s.mean())))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "m1_ks.json").write_text(json.dumps(rows))
    print("M1 DONE", len(rows))


# ------------------------------------------------------------------ gate A
def job_stab(n, lam_total, tid, seed):
    import t6
    L.set_N(n, lam_total)
    U = {u["trace_id"]: u for u in s1b.med_units()}
    u = U[tid]
    x = u["rate"][: int(0.5 * u["T"])]
    H = L.trace_to_h(t6.stream(x, TRAIN_FRAMES), s_max=s1b.S_CAP)
    t0 = time.time()
    log, _ = L.run("lyap", H, np.random.default_rng(seed), V=L.V_ORIG, K_init=L.N)
    b = log.Q.sum(axis=1)
    mid, last = float(b[5000:7500].mean()), float(b[7500:10000].mean())
    return dict(N=n, lam_total=lam_total, lam_i=lam_total / n, test=tid, env=u["env"], seed=seed, mid=mid, last=last,
                r=last / mid if mid > 0 else float("nan"), b_1000=[float(v) for v in b[::1000]],
                served_over_arrived=float(log.served.sum() / log.arrivals.sum()), wall_s=time.time() - t0)


def stab(jobs):
    tasks = []
    for n, lam in ((30, 90.0), (30, 30.0), (10, 30.0)):
        for u in s1b.units_main():
            tasks.append(("stab", f"N{n}_L{int(lam)}__{u['trace_id']}", job_stab, (n, lam, u["trace_id"], 0)))
    run_pool(tasks, jobs, "STAB")


# ------------------------------------------------------------------ gate B (M3)
def instrument(mem):
    """Record the index of the chosen candidate among the 2K OPN candidates without changing behaviour."""
    rec = dict(last=None, idx=[], K=[])
    dec, enc = mem.decode, mem.encode

    def decode(x, k=1, mode="OP"):
        m_list = dec(x, k, mode)
        rec["last"] = (m_list, k)
        return m_list

    def encode(x, m):
        m_list, k = rec["last"]
        i = next(j for j, c in enumerate(m_list) if np.array_equal(np.asarray(c), np.asarray(m)))
        rec["idx"].append(i)
        rec["K"].append(k)
        return enc(x, m)

    mem.decode, mem.encode = decode, encode
    return rec


def job_m3(chan, n, lam_total, tid, seed):
    import torch
    import t6
    torch.set_num_threads(1)
    L.set_N(n, lam_total)
    t0 = time.time()
    if chan == "trace":
        U = {u["trace_id"]: u for u in s1b.med_units()}
        u = U[tid]
        x = u["rate"][: int(0.5 * u["T"])]
        H = L.trace_to_h(t6.stream(x, TRAIN_FRAMES), s_max=s1b.S_CAP)
        env, csi = u["env"], "causal"
    else:
        H = L.iid_rician_h(TRAIN_FRAMES + 1, np.random.default_rng(30_000 + seed))
        env, csi = "iid", ("genie" if chan == "iidg" else "causal")   # iidg = original paper setting (current CSI)
    mem = L.new_actor(seed)
    rec = instrument(mem)
    log, mem = L.run("drl", H, np.random.default_rng(seed), mem=mem, learn=True, K_init=L.N, csi=csi)
    idx, K = np.array(rec["idx"]), np.array(rec["K"])
    mstar = idx % K
    cost = np.asarray(mem.cost_his, float)
    nc = len(cost)
    k10 = max(nc // 10, 1)
    b1 = float(cost[-k10:].mean()) <= 1.10 * float(cost[-2 * k10:-k10].mean())
    top1_last = float((mstar[-2000:] == 0).mean())
    return dict(chan=chan, N=n, lam_total=lam_total, lam_i=lam_total / n, test=tid, env=env, seed=seed,
                K_by_500=[float(K[i:i + 500].mean()) for i in range(0, len(K), 500)],
                top1_by_500=[float((mstar[i:i + 500] == 0).mean()) for i in range(0, len(K), 500)],
                mstar_hist_last2000={str(a): int(b) for a, b in zip(*np.unique(mstar[-2000:], return_counts=True))},
                K_last2000_mean=float(K[-2000:].mean()), K_last2000_median=float(np.median(K[-2000:])),
                top1_last2000=top1_last,
                cost_by_10pct=[float(c.mean()) for c in np.array_split(cost, 10)],
                B1=bool(b1), B2=bool(top1_last >= 0.50), backlog_last2000=float(log.Q[-2000:].sum(1).mean()),
                wall_s=time.time() - t0)


def m3_units():
    U = s1b.units_main()
    out = []
    for e in ("E1_Verizon_walk", "E3_TMoNSA_walk", "E4_private_static"):
        out += [u["trace_id"] for u in U if u["env"] == e][:2]
    return out


def m3(jobs):
    tasks = []
    for tid in m3_units():
        for seed in (0, 1):
            tasks.append(("m3", f"trace_N30_L90__{tid}__{seed}", job_m3, ("trace", 30, 90.0, tid, seed)))
            tasks.append(("m3", f"trace_N30_L30__{tid}__{seed}", job_m3, ("trace", 30, 30.0, tid, seed)))
            tasks.append(("m3", f"trace_N10_L30__{tid}__{seed}", job_m3, ("trace", 10, 30.0, tid, seed)))
    for seed in (0, 1):
        tasks.append(("m3", f"iid_N10_L30__{seed}", job_m3, ("iid", 10, 30.0, "iid", seed)))
        tasks.append(("m3", f"iid_N30_L30__{seed}", job_m3, ("iid", 30, 30.0, "iid", seed)))
        # supplement (added after the first pass, descriptive only): iid with genie CSI = the original paper's setting
        tasks.append(("m3", f"iidg_N10_L30__{seed}", job_m3, ("iidg", 10, 30.0, "iid", seed)))
        tasks.append(("m3", f"iidg_N30_L30__{seed}", job_m3, ("iidg", 30, 30.0, "iid", seed)))
    tasks.sort(key=lambda t: 0 if "N30" in t[1] else 1)       # long jobs first
    run_pool(tasks, jobs, "M3")


# ------------------------------------------------------------------ D-d3
def runs_of_bad(x, thr):
    bad = x < thr
    lens, c = [], 0
    for b in bad:
        if b:
            c += 1
        elif c:
            lens.append(c)
            c = 0
    if c:
        lens.append(c)
    return np.array(lens, int), float(bad.mean())


def dd3():
    import t6
    from scipy.stats import spearmanr
    med = s1b.env_medians()
    rows = []
    for u in dyn_units():
        x0 = u["rate"][: int(0.5 * u["T"])]
        s0 = t6.test_segment(u)
        thr = 0.5 * med[u["env"]]
        for Lb in (1, 5, 20, None):
            for seed in range(10):
                _, ps = perms(u["trace_id"], seed, Lb, len(x0), len(s0))
                lens, fbad = runs_of_bad(s0[ps], thr)
                tot = lens.sum()
                rows.append(dict(test=u["trace_id"], env=u["env"], L="inf" if Lb is None else Lb, seed=seed, frac_bad=fbad,
                                 wlen=float((lens ** 2).sum() / tot) if tot else 0.0,
                                 **{f"frac_in_ge{k}": float(lens[lens >= k].sum() / len(s0)) for k in (5, 10, 20)}))
    # deltas from existing S1b-6 JSON (causal): d = Delta_T - Delta_S per (trace, seed)
    d = {}
    for f in (ROOT / "05_experiments/results/s1b/s1b6").glob("*__causal__*.json"):
        r = json.loads(f.read_text())
        p = {x["policy"]: x["p95_delay_s"] for x in r["rows"]}
        d.setdefault(r["test"], {}).setdefault(r["seed"], {})[r["arm"]] = (p["DRL_frozen"] - p["H2"]) / p["H2"]
    per = []
    for u in dyn_units():
        t = u["trace_id"]
        dd = np.mean([v["T"] - v["S"] for v in d[t].values()])
        w = np.mean([r["wlen"] for r in rows if r["test"] == t and r["L"] == "inf"])
        g = np.mean([r["frac_in_ge10"] for r in rows if r["test"] == t and r["L"] == "inf"])
        per.append(dict(test=t, env=u["env"], d_inf_1=float(dd), wlen_inf=float(w), frac_in_ge10_inf=float(g)))
    rho_w = spearmanr([p["wlen_inf"] for p in per], [p["d_inf_1"] for p in per])
    rho_g = spearmanr([p["frac_in_ge10_inf"] for p in per], [p["d_inf_1"] for p in per])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dd3.json").write_text(json.dumps(dict(rows=rows, per_trace=per,
                                                  rho_wlen=[float(rho_w.statistic), float(rho_w.pvalue)],
                                                  rho_ge10=[float(rho_g.statistic), float(rho_g.pvalue)])))
    print("DD3 DONE")


# ------------------------------------------------------------------ D-d4
def job_dd4(n):
    import torch
    import bench
    torch.set_num_threads(1)
    L.set_N(n)
    states, _ = bench.training_states(seed=0)
    V = L.V_ORIG
    out = dict(N=n, sweeps=[], calls3=[], callsc=[], diff=[], relgap=[], t3=[], tc=[])
    for h, Q, Y in states:
        c0 = L.CALLS[0]
        t0 = time.perf_counter_ns()
        m3_, b3 = L.mode_coordinate_descent(h, Q, Y, V, max_iter=3)
        out["t3"].append((time.perf_counter_ns() - t0) / 1e6)
        out["calls3"].append(L.CALLS[0] - c0)
        c0 = L.CALLS[0]
        t0 = time.perf_counter_ns()
        mc, bc = L.mode_coordinate_descent(h, Q, Y, V, max_iter=100)
        out["tc"].append((time.perf_counter_ns() - t0) / 1e6)
        cc = L.CALLS[0] - c0
        out["callsc"].append(cc)
        out["sweeps"].append((cc - 1) // n)          # includes the final non-improving sweep
        out["diff"].append(bool(not np.array_equal(m3_, mc)))
        out["relgap"].append(float((bc[0] - b3[0]) / abs(bc[0])) if bc[0] != 0 else 0.0)
    return out


def dd4(jobs):
    run_pool([("dd4", f"N{n}", job_dd4, (n,)) for n in (10, 20, 30)], jobs, "DD4")


# ------------------------------------------------------------------ D-d1
def dd1():
    import pandas as pd
    rows = []
    for f in (ROOT / "05_experiments/results/s1d/l1").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(N=r["N"], key=x["policy"] + ("" if x["budget"] is None else f"_B{x['budget']}"),
                             p95=x["p95"], mean_delay=x["mean_delay"], backlog=x["backlog_norm"]))
    D = pd.DataFrame(rows).groupby(["N", "key"])[["p95", "mean_delay", "backlog"]].mean().reset_index()
    OUT.mkdir(parents=True, exist_ok=True)
    D.to_csv(OUT / "dd1_l1_continuous.csv", index=False)
    print(D.to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--jobs", type=int, default=9)
    a = ap.parse_args()
    os.environ.setdefault("PYTHONWARNINGS", "ignore")
    {"m1": m1, "dd3": dd3, "dd1": dd1, "stab": lambda: stab(a.jobs), "m3": lambda: m3(a.jobs),
     "dd4": lambda: dd4(a.jobs)}[a.cmd]()
