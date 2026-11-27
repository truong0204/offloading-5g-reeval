"""S1b runs (prereg v1.5, 05_experiments/prereg.md): answers to the S2 review.

    H24_DATA_ROOT=... uv run python 05_experiments/s1b.py run1  [--jobs 9]   # S1b-1 control on the original channel
    uv run python 05_experiments/s1b.py analyze1                               # -> S1B1_REPORT.md + gate file
    H24_DATA_ROOT=... uv run python 05_experiments/s1b.py run2  [--jobs 9]   # S1b-2 (refuses to run if the gate says stop)
    uv run python 05_experiments/s1b.py analyze2
    H24_DATA_ROOT=... uv run python 05_experiments/s1b.py run3  [--jobs 9]   # S1b-3 phase D v2
    uv run python 05_experiments/s1b.py analyze3
    H24_DATA_ROOT=... uv run python 05_experiments/s1b.py run4  [--jobs 9]   # S1b-4 R_REF sensitivity
    uv run python 05_experiments/s1b.py analyze4

Every job writes one JSON under 05_experiments/results/s1b/<part>/ (resumable).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
from h24 import lyenv as L  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "s1b"
SEEDS = list(range(10))
TRAIN_FRAMES = 10_000
TUNE_FRAMES = 2_000
V_GRID = [5.0, 10.0, 20.0, 40.0, 80.0]
POWER_CAP = 0.08 * 1.05
BUDGETS = [2, 4, 10, 20]


# ------------------------------------------------------------------ helpers
def save(part, name, obj):
    p = OUT / part / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, p)


def exists(part, name):
    return (OUT / part / f"{name}.json").exists()


def load(part, name):
    return json.loads((OUT / part / f"{name}.json").read_text())


def metrics(log):
    s = L.summarize(log)
    T, n = log.Q.shape
    s["backlog_sum"] = float(log.Q.sum())
    s["backlog_norm"] = float(log.Q.sum() / (T * n))          # Mbit per WD-frame (S1b-4)
    s["frames"] = int(T)
    return s


def units_main():
    import t6
    return [u for u in t6.units() if not u["burned"]]


def tune_V(H, csi):
    """V* for H3 exactly as t6.job_tune: first TUNE_FRAMES frames, arrivals seed 10 000, min p95 among V with avg power
    <= POWER_CAP (all V if none feasible)."""
    n = min(TUNE_FRAMES, len(H) - 1)
    H = H[: n + 1]
    res = {}
    for V in V_GRID:
        log, _ = L.run("lyap", H, np.random.default_rng(10_000), V=V, csi=csi)
        res[V] = metrics(log)
    ok = {V: m for V, m in res.items() if m["avg_power_W"] <= POWER_CAP} or res
    return float(min(ok, key=lambda V: ok[V]["p95_delay_s"])), {str(k): v for k, v in res.items()}


def y_next(log):
    """Virtual energy queue after the last frame (same recursion as lyenv.run)."""
    Y = np.zeros(log.Q.shape[1])
    for t in range(log.Q.shape[0]):
        Y = np.maximum(Y + (log.energy[t] - L.ENERGY_THRESH) * L.NU, 0)
    return Y


def q_next(log):
    return np.maximum(log.Q[-1] + log.arrivals[-1] - log.served[-1], 0)


def drl_eval(mem, H, seed, csi, learn, **kw):
    m = copy.deepcopy(mem) if learn else mem
    np.random.seed(50_000 + seed)
    log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=m, learn=learn, csi=csi, **kw)
    return metrics(log)


def train_actor(H_train, seed, csi):
    import torch
    torch.set_num_threads(1)
    mem = L.new_actor(seed)
    _, mem = L.run("drl", H_train, np.random.default_rng(seed), mem=mem, learn=True, csi=csi)
    return mem


# ------------------------------------------------------------------ S1b-1
def iid_windows():
    import t6
    U = sorted(units_main(), key=lambda u: u["trace_id"])
    return [(k, u["trace_id"], len(t6.test_segment(u))) for k, u in enumerate(U)]


def job_tune(kind, key, csi):
    import t6
    if kind == "iid":
        H = L.iid_rician_h(TUNE_FRAMES + 1, np.random.default_rng(20_000))
    else:
        U = {u["trace_id"]: u for u in t6.units()}
        x, _ = t6.train_sets(list(U.values()))[key]
        H = L.trace_to_h(x[: min(TUNE_FRAMES, len(x) - 1) + 1])
    V, res = tune_V(H, csi)
    return dict(kind=kind, key=key, csi=csi, V_star=V, tune=res)


def tune_name(kind, key, csi):
    return f"{kind}__{key}__{csi}".replace("/", "_")


def job_iid(seed, csi):
    t0 = time.time()
    V3 = load("s1b1/tune", tune_name("iid", "iid", csi))["V_star"]
    mem = train_actor(L.iid_rician_h(TRAIN_FRAMES + 1, np.random.default_rng(30_000 + seed)), seed, csi)
    rows = []
    for k, tid, n in iid_windows():
        H = L.iid_rician_h(n, np.random.default_rng(40_000 + k))
        rows.append(dict(window=k, paired_trace=tid, policy="DRL_frozen", **drl_eval(mem, H, seed, csi, False)))
        rows.append(dict(window=k, paired_trace=tid, policy="DRL_learn", **drl_eval(mem, H, seed, csi, True)))
        for name, V in [("H2", L.V_ORIG), ("H3", V3)]:
            log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=V, csi=csi)
            rows.append(dict(window=k, paired_trace=tid, policy=name, **metrics(log)))
    return dict(channel="IID", seed=seed, csi=csi, V3=V3, rows=rows, wall_s=time.time() - t0)


def job_st(tid, seed, csi):
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    V3 = load("s1b1/tune", tune_name("trace", f"ST__{tid}", csi))["V_star"]
    x = u["rate"][: int(0.5 * u["T"])]
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES)), seed, csi)
    H = L.trace_to_h(t6.test_segment(u))
    rows = [dict(policy="DRL_frozen", start="empty", **drl_eval(mem, H, seed, csi, False)),
            dict(policy="DRL_learn", start="empty", **drl_eval(mem, H, seed, csi, True))]
    for name, V in [("H2", L.V_ORIG), ("H3", V3)]:
        log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=V, csi=csi)
        rows.append(dict(policy=name, start="empty", **metrics(log)))
    if csi == "causal":                                   # S1b-4: warm start from the buffer [0.5T, 0.6T)
        Hw = L.trace_to_h(u["rate"][int(0.5 * u["T"]): int(0.6 * u["T"])])
        for name in ["DRL_frozen", "H2", "H3"]:
            if name == "DRL_frozen":
                np.random.seed(50_000 + seed)
                lw, _ = L.run("drl", Hw, np.random.default_rng(95_000 + seed), mem=mem, learn=False, csi=csi)
                np.random.seed(50_000 + seed)
                log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, csi=csi,
                               q0=q_next(lw), y0=y_next(lw))
            else:
                V = L.V_ORIG if name == "H2" else V3
                lw, _ = L.run("lyap", Hw, np.random.default_rng(95_000 + seed), V=V, csi=csi)
                log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=V, csi=csi, q0=q_next(lw), y0=y_next(lw))
            rows.append(dict(policy=name, start="inherited", warm_frames=len(Hw) - 1,
                             warm_final_queue=float(q_next(lw).mean()), **metrics(log)))
    return dict(channel="TRACE", protocol="ST", test=tid, env=u["env"], seed=seed, csi=csi, V3=V3, rows=rows,
                wall_s=time.time() - t0)


def job_leo(set_name, seed, csi):
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    sets = t6.train_sets(list(U.values()))
    x, tests = sets[set_name]
    V3 = load("s1b1/tune", tune_name("trace", set_name, csi))["V_star"]
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES)), seed, csi)
    rows = []
    for tid in tests:
        if U[tid]["burned"]:
            continue
        H = L.trace_to_h(t6.test_segment(U[tid]))
        rows.append(dict(test=tid, env=U[tid]["env"], policy="DRL_frozen", **drl_eval(mem, H, seed, csi, False)))
        rows.append(dict(test=tid, env=U[tid]["env"], policy="DRL_learn", **drl_eval(mem, H, seed, csi, True)))
        log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=V3, csi=csi)
        rows.append(dict(test=tid, env=U[tid]["env"], policy="H3", **metrics(log)))
    return dict(channel="TRACE", protocol="LEO", set=set_name, seed=seed, csi=csi, V3=V3, rows=rows, wall_s=time.time() - t0)


def run_pool(tasks, jobs, label):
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


def run1(jobs):
    import t6
    main = units_main()
    sets = t6.train_sets(t6.units())
    leo = [s for s in sets if s.startswith("LEO__")]
    tune = [("s1b1/tune", tune_name("iid", "iid", c), job_tune, ("iid", "iid", c)) for c in ["genie", "causal"]]
    tune += [("s1b1/tune", tune_name("trace", f"ST__{u['trace_id']}", c), job_tune, ("trace", f"ST__{u['trace_id']}", c))
             for u in main for c in ["genie", "causal"]]
    tune += [("s1b1/tune", tune_name("trace", s, c), job_tune, ("trace", s, c)) for s in leo for c in ["genie", "causal"]]
    run_pool([t for t in tune if not exists(t[0], t[1])], jobs, "S1b-1 tune")
    big = [("s1b1/iid", f"iid__{s}__{c}", job_iid, (s, c)) for s in SEEDS for c in ["genie", "causal"]]
    big += [("s1b1/st", f"st__{u['trace_id']}__{s}__{c}", job_st, (u["trace_id"], s, c))
            for u in main for s in SEEDS for c in ["genie", "causal"]]
    big += [("s1b1/leo", f"leo__{st}__{s}__{c}", job_leo, (st, s, c)) for st in leo for s in SEEDS for c in ["genie", "causal"]]
    big.sort(key=lambda t: 0 if t[0].endswith("leo") or t[0].endswith("iid") else 1)   # long jobs first
    run_pool([t for t in big if not exists(t[0], t[1])], jobs, "S1b-1")
    print("S1B-1 DONE", flush=True)


# ------------------------------------------------------------------ statistics (shared)
def boot_cell(df, col, n_boot=10_000, seed=0):
    """Mean over traces of the mean over seeds of `col`; stratified bootstrap env -> trace -> seed (analyze_t6)."""
    from analyze_t6 import cube, strat_boot
    env, X = cube(df[["test", "env", "seed", col]].rename(columns={col: "d"}), ["d"])
    stat = lambda Xb: np.nanmean(np.nanmean(Xb[..., 0], axis=1))  # noqa: E731
    bs = strat_boot(env, X, stat, n_boot, seed=seed)
    return stat(X), bs


def holm(p):
    order = np.argsort(p)
    out, run = np.empty(len(p)), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(p) - k) * p[i]))
        out[i] = run
    return out


def pboot(bs):
    return float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean())))


def test_hours(df):
    """Test hours covered by the traces/windows of a table (each trace counted once)."""
    f = df.drop_duplicates("test")
    return float(f["frames"].sum() / 3600)


# ------------------------------------------------------------------ S1b-1 analysis
def long1():
    import pandas as pd
    rows = []
    for f in (OUT / "s1b1" / "iid").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(channel="IID", protocol="ST", csi=r["csi"], seed=r["seed"], test=f"W{x['window']:02d}",
                             env="IID", start="empty", **{k: v for k, v in x.items() if k not in ("window", "paired_trace")}))
    for f in (OUT / "s1b1" / "st").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(channel="TRACE", protocol="ST", csi=r["csi"], seed=r["seed"], test=r["test"], env=r["env"], **x))
    for f in (OUT / "s1b1" / "leo").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(channel="TRACE", protocol="LEO", csi=r["csi"], seed=r["seed"], start="empty", src=r["set"], **x))
    D = pd.DataFrame(rows)
    num = [c for c in ["p95_delay_s", "mean_delay_s", "backlog_norm", "avg_power_W", "frac_unserved", "frames"] if c in D]
    D = D.groupby(["channel", "protocol", "csi", "seed", "test", "env", "start", "policy"], as_index=False)[num].mean()
    # LEO has no H2 of its own: H2 depends only on (trace, seed, csi) -> take it from the ST jobs
    h2 = D[(D.channel == "TRACE") & (D.protocol == "ST") & (D.policy == "H2") & (D.start == "empty")]
    D = pd.concat([D, h2.assign(protocol="LEO")], ignore_index=True)
    return D


def delta_table(D, cells, ref="H2", metric="p95_delay_s"):
    import pandas as pd
    out, boots = [], {}
    for (channel, protocol, csi, branch, start) in cells:
        d = D[(D.channel == channel) & (D.protocol == protocol) & (D.csi == csi) & (D.start == start)]
        w = d.pivot_table(index=["test", "env", "seed"], columns="policy", values=metric).reset_index()
        if branch not in w or ref not in w:
            continue
        w["d"] = (w[branch] - w[ref]) / w[ref]
        m, bs = boot_cell(w, "d", seed=1 if channel == "IID" else 0)     # independent streams for the IID/TRACE diff
        boots[(channel, protocol, csi, branch, start)] = bs
        fr = d[d.policy == ref][["test", "frames"]]
        out.append(dict(channel=channel, protocol=protocol, csi=csi, drl=branch, start=start, ref=ref, metric=metric,
                        n_traces=w.test.nunique(), n_seeds=w.seed.nunique(), test_h=round(test_hours(fr), 3),
                        delta=m, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p_boot=pboot(bs)))
    return pd.DataFrame(out), boots


def analyze1():
    import pandas as pd
    from analyze_t6 import md
    D = long1()
    primary = [(c, "ST", "genie", b, "empty") for c in ["IID", "TRACE"] for b in ["DRL_frozen", "DRL_learn"]]
    P, bP = delta_table(D, primary)
    P["p_holm"] = holm(P.p_boot.values) if len(P) else []
    Pm, _ = delta_table(D, primary, metric="mean_delay_s")
    P3, _ = delta_table(D, primary, ref="H3")
    diff = []
    for b in ["DRL_frozen", "DRL_learn"]:
        kt, ki = ("TRACE", "ST", "genie", b, "empty"), ("IID", "ST", "genie", b, "empty")
        if kt in bP and ki in bP:
            dd = bP[kt] - bP[ki]                          # independent bootstraps of independent samples
            mt = P[(P.channel == "TRACE") & (P.drl == b)].delta.iloc[0]
            mi = P[(P.channel == "IID") & (P.drl == b)].delta.iloc[0]
            diff.append(dict(drl=b, delta_trace_minus_iid=mt - mi, ci_lo=np.percentile(dd, 2.5), ci_hi=np.percentile(dd, 97.5)))
    DF = pd.DataFrame(diff)
    secondary = [(c, p, csi, b, "empty") for c, p, csi in [("TRACE", "ST", "causal"), ("TRACE", "LEO", "causal"),
                                                           ("TRACE", "LEO", "genie"), ("IID", "ST", "causal")]
                 for b in ["DRL_frozen", "DRL_learn"]]
    S, _ = delta_table(D, secondary)
    Sm, _ = delta_table(D, secondary, metric="mean_delay_s")
    warm = [("TRACE", "ST", "causal", "DRL_frozen", s) for s in ["empty", "inherited"]]
    Wt, _ = delta_table(D, warm)
    Wt3, _ = delta_table(D, warm, ref="H3")
    # per environment (review item 12): means of p95 per policy
    E = (D[(D.start == "empty")].groupby(["channel", "protocol", "csi", "env", "policy"]).p95_delay_s.mean()
         .unstack("policy").round(2).reset_index())
    BN = (D[(D.start == "empty")].groupby(["channel", "protocol", "csi", "policy"]).backlog_norm.mean()
          .unstack("policy").round(3).reset_index())
    # reproducibility vs phase A (ST causal frozen DRL)
    rep = ""
    try:
        A = pd.read_csv(H24 / "05_experiments/results/t6/long_main.csv")
        a = A[(A.protocol == "ST") & (A.csi == "causal") & (A.policy == "DRL")][["test", "seed", "p95_delay_s"]]
        b = D[(D.channel == "TRACE") & (D.protocol == "ST") & (D.csi == "causal") & (D.policy == "DRL_frozen") & (D.start == "empty")]
        m = a.merge(b[["test", "seed", "p95_delay_s"]], on=["test", "seed"], suffixes=("_A", "_S1b"))
        rep = (f"Reproducibility of phase A (ST causal, frozen DRL): {len(m)} (trace, seed) pairs, "
               f"max |Δp95| = {np.abs(m.p95_delay_s_A - m.p95_delay_s_S1b).max():.6f} s, "
               f"identical in {(np.abs(m.p95_delay_s_A - m.p95_delay_s_S1b) < 1e-9).mean() * 100:.1f} % of pairs.\n")
    except Exception as e:  # noqa: BLE001
        rep = f"Reproducibility check failed to run: {e}\n"
    iid = P[P.channel == "IID"]
    stop = bool(((iid.delta >= 0.20) & (iid.ci_lo > 0)).any())
    gate = dict(stop=stop, rule="IID-genie, any DRL branch: delta_p95 >= 0.20 and CI lower bound > 0",
                iid=iid[["drl", "delta", "ci_lo", "ci_hi"]].to_dict("records"))
    (OUT / "S1B1_GATE.json").write_text(json.dumps(gate, indent=1))
    for n, t in [("s1b1_primary", P), ("s1b1_primary_mean", Pm), ("s1b1_primary_vsH3", P3), ("s1b1_diff", DF),
                 ("s1b1_secondary", S), ("s1b1_secondary_mean", Sm), ("s1b1_warm", Wt), ("s1b1_warm_vsH3", Wt3),
                 ("s1b1_env", E), ("s1b1_backlog_norm", BN)]:
        t.to_csv(OUT / f"{n}.csv", index=False)
    txt = ("# S1b-1: control on the original LyDROO channel (prereg v1.5)\n\n"
           "Δ = (DRL − H2)/H2, mean over traces (IID: windows) of the mean over 10 seeds; 95 % CI stratified bootstrap "
           "(TRACE: environment → trace → seed; IID: window → seed), 10 000 resamples. Holm over the 4 primary cells.\n\n"
           + rep + "\n## Primary 2×2 (genie CSI, ST), p95\n\n" + md(P.round(4), False)
           + "\n### Same cells, mean delay\n\n" + md(Pm.round(4), False)
           + "\n### Same cells, vs H3\n\n" + md(P3.round(4), False)
           + "\n### Trace-specific excess Δ_TRACE − Δ_IID\n\n" + md(DF.round(4), False)
           + "\n## Secondary cells (causal CSI and LEO), p95\n\n" + md(S.round(4), False)
           + "\n### Secondary, mean delay\n\n" + md(Sm.round(4), False)
           + "\n## S1b-4: start state of the test window (ST causal, frozen DRL)\n\n" + md(Wt.round(4), False)
           + "\n" + md(Wt3.round(4), False)
           + "\n## Mean p95 (s) by environment\n\n" + md(E, False)
           + "\n## Normalised backlog (Mbit per WD-frame)\n\n" + md(BN, False)
           + f"\n## Gate\n\nstop = **{stop}** (rule: {gate['rule']}).\n")
    (OUT / "S1B1_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ S1b-2
def job_a2x(set_name, seed):
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    x, tests = t6.train_sets(list(U.values()))[set_name]
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES)), seed, "causal")
    rows = []
    for tid in tests:
        if U[tid]["burned"]:
            continue
        H = L.trace_to_h(t6.test_segment(U[tid]))
        for B in BUDGETS:
            np.random.seed(50_000 + seed)
            log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, fixed_K=B // 2)
            rows.append(dict(test=tid, env=U[tid]["env"], budget=B, p95=L.summarize(log)["p95_delay_s"], frames=len(H) - 1))
    return dict(set=set_name, seed=seed, rows=rows, wall_s=time.time() - t0)


def env_medians():
    """prereg v1.7 (= S1b-4 'median'): per environment, median rate over the first 60 % of every trace of that env."""
    import t6
    return {e: rref_value("median", e) for e in sorted({u["env"] for u in t6.units()})}


def med_units():
    """Units with rates normalised to the original operating point: rate * 50 / median_env (prereg v1.7).
    trace_to_h depends on rate / r_ref only, so this equals r_ref = median_env up to float rounding; it is used where a
    training stream mixes environments (DR) and, for internal consistency, everywhere in S1b-2 'med'."""
    import t6
    med = env_medians()
    U = t6.units()
    for u in U:
        u["rate"] = u["rate"] * (L.R_REF_MBPS / med[u["env"]])
    return U


def job_a2x_med(set_name, seed):
    """S1b-2 on the median-normalised channel (prereg v1.7): actor trained under LEO / DR, test as A2."""
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in med_units()}
    x, tests = t6.train_sets(list(U.values()))[set_name]
    kw = dict(s_max=S_CAP)
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), seed, "causal")
    rows = []
    for tid in tests:
        if U[tid]["burned"]:
            continue
        H = L.trace_to_h(t6.test_segment(U[tid]), **kw)
        for B in BUDGETS:
            np.random.seed(50_000 + seed)
            log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, fixed_K=B // 2)
            rows.append(dict(test=tid, env=U[tid]["env"], budget=B, p95=L.summarize(log)["p95_delay_s"], frames=len(H) - 1))
    return dict(set=set_name, seed=seed, map="med", rows=rows, wall_s=time.time() - t0)


def job_a2st_med(tid, seed):
    """A2 references on the median-normalised channel (prereg v1.7): DRL-trained (ST) and DRL-untrained, as phase_a2.job."""
    import t6
    import torch
    torch.set_num_threads(1)
    t0 = time.time()
    U = {u["trace_id"]: u for u in med_units()}
    u = U[tid]
    kw = dict(s_max=S_CAP)
    H = L.trace_to_h(t6.test_segment(u), **kw)
    x = u["rate"][: int(0.5 * u["T"])]
    trained = L.new_actor(seed)
    _, trained = L.run("drl", L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), np.random.default_rng(seed), mem=trained,
                       learn=True)
    untrained = L.new_actor(seed)
    rows = []
    for B in BUDGETS:
        for name, mem in [("DRL-trained", trained), ("DRL-untrained", untrained)]:
            np.random.seed(50_000 + seed)
            log, _ = L.run("drl", H, np.random.default_rng(90_000 + seed), mem=mem, learn=False, fixed_K=B // 2)
            rows.append(dict(policy=name, budget=B, p95=L.summarize(log)["p95_delay_s"]))
    return dict(test=tid, env=u["env"], seed=seed, map="med", rows=rows, wall_s=time.time() - t0)


def run2(jobs, v17=False):
    import t6
    g = OUT / "S1B1_GATE.json"
    if not g.exists():
        raise SystemExit("S1b-1 gate missing: run analyze1 first")
    if json.loads(g.read_text())["stop"] and not v17:
        print("S1b-1 gate says STOP: S1b-2 is not run (prereg v1.5). Prereg v1.7 overrides this: use --v17.", flush=True)
        return
    sets = [s for s in t6.train_sets(t6.units()) if s.startswith(("LEO__", "DR__"))]
    tasks = [("s1b2", f"{st}__{s}", job_a2x, (st, s)) for st in sets for s in SEEDS]               # R_REF = 50
    tasks += [("s1b2_med", f"{st}__{s}", job_a2x_med, (st, s)) for st in sets for s in SEEDS]      # median (v1.7)
    tasks += [("s1b2_med_st", f"{u['trace_id']}__{s}", job_a2st_med, (u["trace_id"], s)) for u in units_main() for s in SEEDS]
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "S1b-2")
    print("S1B-2 DONE", flush=True)


def analyze2():
    import pandas as pd
    from analyze_t6 import md

    def gen(part):
        rows = []
        for f in (OUT / part).glob("*.json"):
            r = json.loads(f.read_text())
            for x in r["rows"]:
                rows.append(dict(protocol=r["set"].split("__")[0], seed=r["seed"], **x))
        return pd.DataFrame(rows).groupby(["protocol", "test", "env", "seed", "budget"], as_index=False)[["p95", "frames"]].mean()

    def refs(files):
        a2 = []
        for f in files:
            r = json.loads(f.read_text())
            for x in r["rows"]:
                if x["policy"] in ("DRL-trained", "DRL-untrained"):
                    a2.append(dict(test=r["test"], seed=r["seed"], budget=x["budget"], policy=x["policy"], p95=x["p95"]))
        return pd.DataFrame(a2).pivot_table(index=["test", "seed", "budget"], columns="policy", values="p95").reset_index()

    arms = {"med": (gen("s1b2_med"), refs((OUT / "s1b2_med_st").glob("*.json"))),
            "r50": (gen("s1b2"), refs((H24 / "05_experiments/results/t6/phase_a2").glob("*.json")))}
    allR, allmeans = [], []
    for mp, (X, A) in arms.items():
        M = X.merge(A, on=["test", "seed", "budget"])
        out = []
        for proto in ["LEO", "DR"]:
            for B in BUDGETS:
                d = M[(M.protocol == proto) & (M.budget == B)].copy()
                for ref, lab in [("DRL-trained", "G"), ("DRL-untrained", "vs_untrained")]:
                    d["d"] = (d.p95 - d[ref]) / d[ref]
                    m, bs = boot_cell(d, "d")
                    out.append(dict(map=mp, test=f"{lab}_{proto}_B{B}", protocol=proto, budget=B, ref=ref,
                                    n_traces=d.test.nunique(), n_seeds=d.seed.nunique(),
                                    test_h=round(float(d.drop_duplicates("test").frames.sum() / 3600), 3),
                                    delta=m, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p_boot=pboot(bs)))
        R = pd.DataFrame(out)
        prim = R.test.isin(["G_LEO_B4", "G_LEO_B10"])
        R["family"] = np.where(prim, "primary", "secondary")
        R["p_holm"] = np.nan
        R.loc[prim, "p_holm"] = holm(R[prim].p_boot.values)
        R.loc[~prim, "p_holm"] = holm(R[~prim].p_boot.values)
        allR.append(R)
        mm = M.groupby(["protocol", "budget"])[["p95", "DRL-trained", "DRL-untrained"]].mean().round(2).reset_index()
        allmeans.append(mm.assign(map=mp))
    R, means = pd.concat(allR, ignore_index=True), pd.concat(allmeans, ignore_index=True)
    pm = R[(R.map == "med") & (R.family == "primary")]
    cond2 = bool(((pm.ci_lo > 0) | (pm.ci_hi < 0)).any())
    R.to_csv(OUT / "s1b2_tests.csv", index=False)
    means.to_csv(OUT / "s1b2_means.csv", index=False)
    txt = ("# S1b-2: phase A2 under LEO and DR (prereg v1.5 design, run under v1.7)\n\n"
           "Run as a deliberate deviation from v1.5 (the S1b-1 gate fired at 0.2001), by Cowork decision of 24-11.\n\n"
           "G_B = (p95_trained-elsewhere − p95_trained-ST)/p95_trained-ST; vs_untrained = (p95_trained-elsewhere − "
           "p95_untrained)/p95_untrained. LEO averaged over source environments. Two channel maps: med = per-environment "
           "median normalisation (main number, v1.7), r50 = R_REF 50 Mbps (registered in v1). Per map: primary family "
           "{G_LEO_B4, G_LEO_B10} (Holm), secondary = the rest (Holm).\n\n## Mean p95 (s)\n\n" + md(means, False)
           + "\n## Tests\n\n" + md(R.round(4), False)
           + f"\n## D6 condition 2 (med map, primary: some 95 % CI excludes 0)\n\n**{cond2}**\n")
    (OUT / "S1B2_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ S1b-3 (phase D v2)
LAMBDAS = [0.5, 1.0, 1.5, 3.0]
DELTAS = [1.0, 0.5, 0.25]
EPS_J = 0.002
WIN = 120
D_SEEDS = range(5)
F_LEVELS = (0.0, 100.0, 200.0, 300.0)
P_LEVELS = (0.025, 0.05, 0.1)


def windows(n_frames):
    if n_frames < WIN:
        return [(0, n_frames)]
    return [(i * WIN, (i + 1) * WIN) for i in range(n_frames // WIN)]


def d_instances(rate, arr_unit, lam, delta, lo, hi):
    from h24.oracle import from_lydroo_single_wd
    H = L.trace_to_h(rate)
    s_true, s_pred = H[1:, 0] / L.N0, H[:-1, 0] / L.N0
    kw = dict(f_levels_mhz=F_LEVELS, p_levels_W=P_LEVELS, delta_mbit=delta, eps_J=EPS_J, tau_max=0.1)
    A = arr_unit[lo:hi] * lam
    return from_lydroo_single_wd(s_true[lo:hi], A, **kw), from_lydroo_single_wd(s_pred[lo:hi], A, **kw)


def job_d(tid, lam, delta):
    import t6
    from h24.onewd import dpp_chooser, fixed_chooser, run_policy
    from h24.oracle import service_capacity, solve
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    # V tuning on the ST training half of the same trace (arrivals seed 10 000), sum of J over its 120-frame windows
    xtr = u["rate"][: int(0.5 * u["T"])]
    a_tr = np.random.default_rng(10_000).exponential(1.0, size=(len(xtr) - 1, L.N))[:, 0]
    tw = windows(len(xtr) - 1)
    tune = {}
    for V in [5.0, 10.0, 20.0, 40.0, 80.0]:
        tot = 0.0
        for lo, hi in tw:
            it, ip = d_instances(xtr, a_tr, lam, delta, lo, hi)
            tot += run_policy(it, dpp_chooser(ip, V))["J"]
        tune[V] = tot
    V = min(tune, key=tune.get)
    seg = t6.test_segment(u)
    rows = []
    nf = len(F_LEVELS)
    for seed in D_SEEDS:
        a_unit = np.random.default_rng(90_000 + seed).exponential(1.0, size=(len(seg) - 1, L.N))[:, 0]
        for w, (lo, hi) in enumerate(windows(len(seg) - 1)):
            it, ip = d_instances(seg, a_unit, lam, delta, lo, hi)
            J, _, _ = solve(it, return_policy=False)
            c_lo, c_hi = service_capacity(it)
            r = dict(seed=seed, window=w, frames=hi - lo, J_star=J, Q_max=it.Q_max, E_max=it.E_max,
                     arrivals_units=int(it.arrivals.sum()), cap_lo=c_lo, cap_hi=c_hi)
            for name, ch in [("dpp_causal", dpp_chooser(ip, V)), ("dpp_genie", dpp_chooser(it, V)),
                             ("all_local", fixed_chooser(nf - 1)), ("all_offload", fixed_chooser(nf + len(P_LEVELS) - 1))]:
                res = run_policy(it, ch)
                assert res["J"] >= J - 1e-9, (tid, lam, delta, seed, w, name, res["J"], J)   # valid lower bound now
                assert res["energy_units"] <= it.E_max
                r[name] = res["J"]
            rows.append(r)
    return dict(test=tid, env=u["env"], lam=lam, delta=delta, eps_J=EPS_J, V_star=V, tune=tune, rows=rows,
                wall_s=time.time() - t0)


def run3(jobs):
    tasks = [("s1b3", f"{u['trace_id']}__{lam}__{d}", job_d, (u["trace_id"], lam, d))
             for u in units_main() for lam in LAMBDAS for d in DELTAS]
    tasks.sort(key=lambda t: -t[3][1] / t[3][2])          # heaviest (large lambda, small delta) first
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "S1b-3")
    print("S1B-3 DONE", flush=True)


def analyze3():
    import pandas as pd
    from analyze_t6 import cube, md, strat_boot
    rows = []
    for f in (OUT / "s1b3").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], lam=r["lam"], delta=r["delta"], V_star=r["V_star"], **x))
    D = pd.DataFrame(rows)
    D["stab"] = np.where(D.arrivals_units <= D.cap_lo, "stabilisable", np.where(D.arrivals_units > D.cap_hi, "not", "undetermined"))
    D["load_hi"] = D.arrivals_units / D.cap_lo.clip(lower=1e-9)
    st = (D.groupby(["lam", "delta"]).stab.value_counts(normalize=True).unstack().fillna(0).round(3).reset_index())
    pol = ["dpp_causal", "dpp_genie", "all_local", "all_offload"]
    out = []
    for (lam, delta), d in D.groupby(["lam", "delta"]):
        g = d.groupby(["test", "env", "seed"], as_index=False)[pol + ["J_star", "frames"]].sum()   # sum over windows
        for p in pol:
            for defn, den in [("over_Jstar", "J_star"), ("over_J", p)]:
                g["d"] = (g[p] - g.J_star) / g[den].clip(lower=1e-9)
                env, X = cube(g[["test", "env", "seed", "d"]], ["d"])
                stat = lambda Xb: np.nanmedian(np.nanmean(Xb[..., 0], axis=1))  # noqa: E731
                bs = strat_boot(env, X, stat, 10_000)
                out.append(dict(lam=lam, delta=delta, policy=p, gap_def=defn, n_traces=g.test.nunique(),
                                test_h=round(float(d[d.seed == d.seed.min()].frames.sum() / 3600), 3),
                                median_gap=stat(X), ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5)))
    R = pd.DataFrame(out)
    stable_lams = [lam for lam in LAMBDAS if st[(st.lam == lam) & (st.delta == 0.25)].get("stabilisable", pd.Series([0])).iloc[0] >= 0.8]
    g = R[(R.policy == "dpp_genie") & (R.gap_def == "over_Jstar") & (R.delta == 0.25) & (R.lam.isin(stable_lams))]
    appendix = bool(len(g) and (g.median_gap < 0.05).all())
    R.to_csv(OUT / "s1b3_gaps.csv", index=False)
    st.to_csv(OUT / "s1b3_stability.csv", index=False)
    txt = ("# S1b-3: phase D v2 (partial-service oracle, λ and Δ sweep, ε = 0.002 J; prereg v1.5)\n\n"
           "Gap per (trace, seed) = (ΣJ − ΣJ*) / ΣJ* or / ΣJ over the 120-frame windows; median over traces of the mean "
           "over seeds; 95 % CI stratified bootstrap (environment → trace → seed).\n\n## Stability (share of windows)\n\n"
           + md(st, False) + f"\nStable λ (≥ 80 % stabilisable at Δ = 0.25): {stable_lams}\n\n## Gaps\n\n" + md(R.round(4), False)
           + f"\n## Pre-registered rule\n\nDPP-genie gap (J − J*)/J* < 5 % at Δ = 0.25 for every stable λ → phase D to appendix: "
           f"**{appendix}**\n")
    (OUT / "S1B3_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ S1b-4 (R_REF)
S_CAP = 1e30          # overflow guard only (prereg v1.5): inactive at R_REF = 50 (max SNR ~1e22)
def rref_value(label, env):
    if label == "median":
        import t6
        x = np.concatenate([u["rate"][: int(0.6 * u["T"])] for u in t6.units() if u["env"] == env])
        return float(np.median(x))
    return float(label)


def job_rref(tid, seed, label):
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    rr = rref_value(label, u["env"])
    x = u["rate"][: int(0.5 * u["T"])]
    kw = dict(r_ref=rr, s_max=S_CAP)
    V3, _ = tune_V(L.trace_to_h(x[: min(TUNE_FRAMES, len(x) - 1) + 1], **kw), "causal")
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), seed, "causal")
    H = L.trace_to_h(t6.test_segment(u), **kw)
    snr = H / L.N0 * L.P_MAX
    snr_raw = L.trace_to_h(t6.test_segment(u), r_ref=rr) / L.N0 * L.P_MAX
    rows = [dict(policy="DRL_frozen", **drl_eval(mem, H, seed, "causal", False))]
    for name, V in [("H2", L.V_ORIG), ("H3", V3)]:
        log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=V, csi="causal")
        rows.append(dict(policy=name, **metrics(log)))
    return dict(test=tid, env=u["env"], seed=seed, rref_label=label, r_ref=rr, V3=V3,
                snr_gt_1e6=float((snr > 1e6).mean()), snr_capped=float((snr_raw > S_CAP).mean()), rows=rows, wall_s=time.time() - t0)


def run4(jobs):
    tasks = [("s1b4", f"{u['trace_id']}__{s}__{lab}", job_rref, (u["trace_id"], s, lab))
             for lab in ["25", "100", "median"] for u in units_main() for s in SEEDS]
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "S1b-4")
    print("S1B-4 DONE", flush=True)


def analyze4():
    import pandas as pd
    from analyze_t6 import md
    rows, snr = [], []
    for f in (OUT / "s1b4").glob("*.json"):
        r = json.loads(f.read_text())
        snr.append(dict(rref=r["rref_label"], env=r["env"], test=r["test"], r_ref=r["r_ref"], snr=r["snr_gt_1e6"],
                        capped=r["snr_capped"]))
        for x in r["rows"]:
            rows.append(dict(rref=r["rref_label"], test=r["test"], env=r["env"], seed=r["seed"], **x))
    # R_REF = 50 from the S1b-1 ST causal jobs (identical protocol)
    base = long1()
    b = base[(base.channel == "TRACE") & (base.protocol == "ST") & (base.csi == "causal") & (base.start == "empty")
             & base.policy.isin(["DRL_frozen", "H2", "H3"])]
    D = pd.concat([pd.DataFrame(rows), b.assign(rref="50")], ignore_index=True)
    out = []
    for lab in ["25", "50", "100", "median"]:
        d = D[D.rref == lab]
        w = d.pivot_table(index=["test", "env", "seed"], columns="policy", values="p95_delay_s").reset_index()
        for ref in ["H2", "H3"]:
            w["d"] = (w["DRL_frozen"] - w[ref]) / w[ref]
            m, bs = boot_cell(w, "d")
            out.append(dict(rref=lab, ref=ref, n_traces=w.test.nunique(), n_seeds=w.seed.nunique(),
                            test_h=round(float(d.drop_duplicates("test").frames.sum() / 3600), 3),
                            delta=m, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5)))
            for env, we in w.groupby("env"):
                out.append(dict(rref=lab, ref=ref, env=env, n_traces=we.test.nunique(), delta=we.groupby("test").d.mean().mean()))
    R = pd.DataFrame(out)
    S = pd.DataFrame(snr).groupby(["rref", "env"]).agg(r_ref=("r_ref", "mean"), snr_gt_1e6=("snr", "mean"), share_capped=("capped", "mean")).round(4).reset_index()
    R.to_csv(OUT / "s1b4_rref.csv", index=False)
    S.to_csv(OUT / "s1b4_snr.csv", index=False)
    txt = ("# S1b-4: R_REF sensitivity (ST causal, frozen DRL; prereg v1.5)\n\nΔ = (DRL − ref)/ref on p95; rows with an env "
           "are per-environment point estimates (no CI).\n\n" + md(R.round(4), False)
           + "\n## Share of test frames with SNR > 1e6 (R_REF = 50: see S1b-1)\n\n" + md(S, False))
    (OUT / "S1B4_REPORT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ S1b-6 (prereg v1.7): temporal structure vs operating point
DYNAMIC = ("E1_Verizon_walk", "E3_TMoNSA_walk")
STATIC = ("E4_private_static",)


def shuffle_perms(tid, seed, n_train, n_test):
    """Fixed frame permutations of the training half and of the test segment of one trace for one seed."""
    import zlib
    rng = np.random.default_rng([60_000 + seed, zlib.crc32(tid.encode())])
    return rng.permutation(n_train), rng.permutation(n_test)


def series_stats(x):
    x = np.asarray(x, float)
    a = x[:-1] - x[:-1].mean()
    b = x[1:] - x[1:].mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return dict(lag1=float((a * b).sum() / den) if den > 0 else float("nan"),
                cv=float(x.std() / x.mean()) if x.mean() > 0 else float("nan"), mean=float(x.mean()))


def job_s6(tid, seed, csi, arm):
    """arm T: measured trace; arm S: same trace with frame order shuffled (train half and test segment separately).
    Channel: per-environment median normalisation with the S1b-4 code path (r_ref = median_env, s_max = S_CAP), so arm T
    with causal CSI must reproduce the S1b-4 'median' job exactly. DRL frozen and H2 (V = 20)."""
    import t6
    t0 = time.time()
    U = {u["trace_id"]: u for u in t6.units()}
    u = U[tid]
    rr = rref_value("median", u["env"])
    x = u["rate"][: int(0.5 * u["T"])]
    seg = t6.test_segment(u)
    if arm == "S":
        px, ps = shuffle_perms(tid, seed, len(x), len(seg))
        x, seg = x[px], seg[ps]
    kw = dict(r_ref=rr, s_max=S_CAP)
    mem = train_actor(L.trace_to_h(t6.stream(x, TRAIN_FRAMES), **kw), seed, csi)
    H = L.trace_to_h(seg, **kw)
    rows = [dict(policy="DRL_frozen", **drl_eval(mem, H, seed, csi, False))]
    log, _ = L.run("lyap", H, np.random.default_rng(90_000 + seed), V=L.V_ORIG, csi=csi)
    rows.append(dict(policy="H2", **metrics(log)))
    return dict(test=tid, env=u["env"], seed=seed, csi=csi, arm=arm, r_ref=rr, stats_test=series_stats(seg),
                stats_train=series_stats(x), rows=rows, wall_s=time.time() - t0)


def run6(jobs):
    tasks = [("s1b6", f"{u['trace_id']}__{s}__{c}__{arm}", job_s6, (u["trace_id"], s, c, arm))
             for u in units_main() for s in SEEDS for c in ["causal", "genie"] for arm in ["T", "S"]]
    run_pool([t for t in tasks if not exists(t[0], t[1])], jobs, "S1b-6")
    print("S1B-6 DONE", flush=True)


def analyze6():
    import pandas as pd
    from analyze_t6 import md
    rows, st = [], []
    for f in (OUT / "s1b6").glob("*.json"):
        r = json.loads(f.read_text())
        st.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], arm=r["arm"],
                       **{f"test_{k}": v for k, v in r["stats_test"].items()},
                       **{f"train_{k}": v for k, v in r["stats_train"].items()}))
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], arm=r["arm"], **x))
    D = pd.DataFrame(rows)
    W = D.pivot_table(index=["test", "env", "seed", "csi", "arm"], columns="policy", values="p95_delay_s").reset_index()
    W["delta"] = (W.DRL_frozen - W.H2) / W.H2
    P = W.pivot_table(index=["test", "env", "seed", "csi"], columns="arm", values="delta").reset_index()
    P["d"] = P["T"] - P["S"]
    strata = {"pooled": None, "dynamic": DYNAMIC, "static": STATIC}
    out = []
    for k, csi in enumerate(["causal", "genie"]):
        res = []
        for j, (name, envs) in enumerate(strata.items()):
            d = P[P.csi == csi] if envs is None else P[(P.csi == csi) & P.env.isin(envs)]
            r = dict(csi=csi, stratum=name, n_traces=d.test.nunique(), n_seeds=d.seed.nunique())
            for col in ["T", "S", "d"]:
                m, bs = boot_cell(d, col, seed=100 * k + 10 * j + ["T", "S", "d"].index(col))
                r.update({f"{col}_est": m, f"{col}_lo": np.percentile(bs, 2.5), f"{col}_hi": np.percentile(bs, 97.5)})
                if col == "d":
                    r["p_boot"] = pboot(bs)
            res.append(r)
        R = pd.DataFrame(res)
        R["p_holm"] = holm(R.p_boot.values)
        R["family"] = "primary" if csi == "causal" else "secondary"
        out.append(R)
    R = pd.concat(out, ignore_index=True)
    # arm I (original i.i.d. Rician, S1b-1; frozen DRL vs H2, ST)
    I = []
    try:
        b = long1()
        for csi in ["causal", "genie"]:
            t, _ = delta_table(b, [("IID", "ST", csi, "DRL_frozen", "empty")])
            I.append(t.assign(csi=csi)[["csi", "delta", "ci_lo", "ci_hi"]])
        I = pd.concat(I, ignore_index=True)
    except Exception as e:  # noqa: BLE001
        I = pd.DataFrame([dict(note=f"S1b-1 IID not available: {e}")])
    # reproducibility: arm T causal vs S1b-4 'median' (same code path)
    rep = "S1b-4 median jobs not found."
    s4 = list((OUT / "s1b4").glob("*__median.json"))
    if s4:
        q = []
        for f in s4:
            r = json.loads(f.read_text())
            for x in r["rows"]:
                if x["policy"] in ("DRL_frozen", "H2"):
                    q.append(dict(test=r["test"], seed=r["seed"], policy=x["policy"], p95_s4=x["p95_delay_s"]))
        m = D[(D.csi == "causal") & (D.arm == "T")].merge(pd.DataFrame(q), on=["test", "seed", "policy"])
        dif = np.abs(m.p95_delay_s - m.p95_s4)
        rep = (f"Arm T causal vs S1b-4 'median': {len(m)} (trace, seed, policy) rows, max |Δp95| = {dif.max():.3g} s, "
               f"identical in {(dif < 1e-9).mean() * 100:.1f} %.")
    S = pd.DataFrame(st)
    ST = (S.groupby(["test", "env", "arm"])[["test_lag1", "test_cv", "train_lag1", "train_cv"]].mean().round(3)
          .unstack("arm").reset_index())
    ST.columns = ["_".join(c).strip("_") for c in ST.columns]
    prim = R[R.family == "primary"].set_index("stratum")
    rule_all_zero = {csi: bool(((R[R.csi == csi].d_lo <= 0) & (R[R.csi == csi].d_hi >= 0)).all()) for csi in ["causal", "genie"]}
    cond1 = bool(prim.loc["dynamic", "d_lo"] > 0 or prim.loc["dynamic", "d_hi"] < 0)
    R.to_csv(OUT / "s1b6_tests.csv", index=False)
    ST.to_csv(OUT / "s1b6_series_stats.csv", index=False)
    I.to_csv(OUT / "s1b6_iid_arm.csv", index=False)
    env_means = W.groupby(["csi", "arm", "env"])[["delta", "DRL_frozen", "H2"]].mean().round(4).reset_index()
    env_means.to_csv(OUT / "s1b6_env_means.csv", index=False)
    txt = ("# S1b-6: temporal structure vs operating point (prereg v1.7)\n\n"
           "Channel: per-environment median normalisation. Δ = (DRL frozen − H2)/H2 on p95; arm T = measured trace, arm S = "
           "same trace with frame order shuffled (train half and test segment, fixed permutation per (trace, seed)), arm I = "
           "original i.i.d. Rician (S1b-1). d = Δ_T − Δ_S paired by (trace, seed). Mean over traces of the mean over seeds; "
           "95 % CI stratified bootstrap (environment → trace → seed), 10 000 resamples; Holm over {pooled, dynamic, static} "
           "within each CSI (causal = primary family).\n\n" + rep + "\n\n## Tests\n\n" + md(R.round(4), False)
           + "\n## Arm I (S1b-1, original i.i.d. channel, ST, frozen DRL vs H2)\n\n" + md(I.round(4), False)
           + "\n## Mean by environment\n\n" + md(env_means, False)
           + "\n## Lag-1 autocorrelation and CV of each trace (rate domain; arm S averaged over seeds)\n\n" + md(ST, False)
           + f"\n## Pre-registered reading rule\n\nCI of Δ_T − Δ_S contains 0 in all three strata: causal **{rule_all_zero['causal']}**, "
           f"genie **{rule_all_zero['genie']}** → if True: 'the gap does not depend on the temporal structure of the measured "
           f"trace; it is a function of the operating point'.\n\nD6 condition 1 (causal, dynamic stratum, CI excludes 0): "
           f"**{cond1}**\n")
    (OUT / "S1B6_REPORT.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run1", "analyze1", "run2", "analyze2", "run3", "analyze3", "run4", "analyze4",
                                    "run6", "analyze6"])
    ap.add_argument("--jobs", type=int, default=9)
    ap.add_argument("--v17", action="store_true", help="run S1b-2 despite the S1b-1 gate (prereg v1.7)")
    a = ap.parse_args()
    {"run1": lambda: run1(a.jobs), "analyze1": analyze1, "run2": lambda: run2(a.jobs, a.v17), "analyze2": analyze2,
     "run3": lambda: run3(a.jobs), "analyze3": analyze3, "run4": lambda: run4(a.jobs), "analyze4": analyze4,
     "run6": lambda: run6(a.jobs), "analyze6": analyze6}[a.cmd]()
