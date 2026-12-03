"""S4c post hoc analyses on stored results (prereg v1.14: A5, A7, A8, A10). No simulation.

    H24_DATA_ROOT=... uv run --with tabulate python 05_experiments/s4c_posthoc.py [a10|a5|a7|a8|all]   # -> results/s4c/

H24_DATA_ROOT is read only by A7 (trace statistics) and A8 (environment labels of DROO traces).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
from s1b import DYNAMIC, boot_cell, pboot  # noqa: E402
from s3f_posthoc import METRICS, delta_by_metric, load_jobs, s6  # noqa: E402

RES = H24 / "05_experiments" / "results"
OUT = RES / "s4c"


def ci(m, bs, scale=100.0):
    return dict(est=scale * m, lo=scale * float(np.percentile(bs, 2.5)), hi=scale * float(np.percentile(bs, 97.5)), p_boot=pboot(bs))


# ------------------------------------------------------------------ A10: Table E.9 with the bootstrap seeds of the p95 sources
def a10():
    out = []
    # Table 3 rows: s1b.delta_table uses seed 1 for the IID channel (s1b.py line 299); S1g K1-paper the same function
    for config, folder in (("released", RES / "s1b" / "s1b1" / "iid"), ("paper", RES / "s1g" / "k1_paper")):
        rows = []
        for f in folder.glob("*.json"):
            r = json.loads(f.read_text())
            for x in r["rows"]:
                rows.append(dict(test=f"W{x['window']:02d}", env="IID", seed=r["seed"], csi=r["csi"], **x))
        D = pd.DataFrame(rows).groupby(["test", "env", "seed", "csi", "policy"], as_index=False)[list(METRICS)].mean()
        for csi in ("genie", "causal"):
            d = D[(D.csi == csi) & D.policy.isin(["DRL_frozen", "H2"])].replace({"DRL_frozen": "DRL"})
            for met in METRICS:
                delta, w = delta_by_metric(d, met)
                m, bs = boot_cell(w.assign(delta=delta), "delta", seed=1)
                out.append(dict(row=f"original {config} {csi}", metric=METRICS[met], **ci(m, bs)))
    # headline: s1b4_rref uses boot_cell default seed 0 (s1b.py line 712)
    D = load_jobs(sorted((RES / "s1b" / "s1b4").glob("*__median.json"))).replace({"DRL_frozen": "DRL"})
    for met in METRICS:
        delta, w = delta_by_metric(D[D.policy.isin(["DRL", "H2"])], met)
        m, bs = boot_cell(w.assign(delta=delta), "delta", seed=0)
        out.append(dict(row="traces headline", metric=METRICS[met], **ci(m, bs)))
    # d rows: S1b-6 seed 100k + 10j + 2 (k = 0 causal, 1 genie; j = 1 dynamic); S1h uses 12 for the causal d
    for config, csi, seed in (("released", "causal", 12), ("paper", "causal", 12), ("released", "genie", 112)):
        D = s6(config).replace({"DRL_frozen": "DRL"})
        d0 = D[D.csi == csi]
        for met in METRICS:
            parts = []
            for arm in ("T", "S"):
                delta, w = delta_by_metric(d0[d0.arm == arm], met)
                parts.append(w[["test", "env", "seed"]].assign(**{arm: delta.values}))
            P = parts[0].merge(parts[1], on=["test", "env", "seed"])
            P["d"] = P["T"] - P["S"]
            m, bs = boot_cell(P, "d", seed=seed)
            out.append(dict(row=f"d {config} {csi}", metric=METRICS[met], **ci(m, bs)))
    R = pd.DataFrame(out)
    R.to_csv(OUT / "a10_e9.csv", index=False)
    return R


# ------------------------------------------------------------------ A5: per-trace numbers (S1b-6, released, causal)
def a5():
    D = s6("released")
    D = D[D.csi == "causal"]
    p = D.pivot_table(index=["test", "env", "seed", "arm"], columns="policy", values="p95_delay_s").reset_index()
    p["delta"] = (p.DRL_frozen - p.H2) / p.H2
    m = p.groupby(["env", "test", "arm"])[["DRL_frozen", "H2"]].mean().unstack("arm")
    m.columns = [f"{a}_{b}" for a, b in m.columns]
    dd = p.pivot_table(index=["test", "env", "seed"], columns="arm", values="delta").reset_index()
    dd["d"] = dd["T"] - dd["S"]
    m = m.join(dd.groupby(["env", "test"]).d.mean().mul(100).rename("d_pp")).reset_index()
    m.to_csv(OUT / "a5_per_trace.csv", index=False)
    return m


# ------------------------------------------------------------------ A7: trace characteristics by environment
def acf(x, lag):
    x = np.asarray(x, float)
    if lag >= len(x) - 2:
        return float("nan")
    a, b = x[:-lag] - x[:-lag].mean(), x[lag:] - x[lag:].mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else float("nan")


def a7():
    import t6
    rows, allv = [], {}
    main = {u["trace_id"] for u in s1b.units_main()}
    for u in t6.units():          # main set (not burned) for E1, E3, E4; E2 is a training source only (all its traces)
        if u["env"] != "E2_TMoSA_walk" and u["trace_id"] not in main:
            continue
        x = np.asarray(u["rate"], float)
        seg = t6.test_segment(u)
        lag_dev = len(seg) // 10
        rows.append(dict(env=u["env"], test=u["trace_id"], frames=len(x), acf1=acf(x, 1), acf20=acf(x, 20),
                         lag_dev=lag_dev, acf_dev_test=acf(seg, lag_dev)))
        allv.setdefault(u["env"], []).append(x)
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "a7_per_trace.csv", index=False)
    S = []
    for env, g in T.groupby("env"):
        v = np.concatenate(allv[env])
        S.append(dict(env=env, traces=len(g), hours=v.size / 3600, median_Mbps=np.median(v), q25=np.percentile(v, 25),
                      q75=np.percentile(v, 75), acf1_med=g.acf1.median(), acf20_med=g.acf20.median(),
                      lag_dev_range=f"{g.lag_dev.min()}-{g.lag_dev.max()}", acf_dev_test_med=g.acf_dev_test.median()))
    S = pd.DataFrame(S)
    S.to_csv(OUT / "a7_env.csv", index=False)
    return S


# ------------------------------------------------------------------ A8: DROO and MRLCO by environment
def a8():
    import t6
    env_of = {u["trace_id"]: u["env"] for u in t6.units()}
    B = RES / "t6" / "phase_b"
    opt = {json.loads(f.read_text())["test"]: np.asarray(json.loads(f.read_text())["opt"]) for f in (B / "opt").glob("*.json")}
    rows = []
    for f in (B / "fixed").glob("*.json"):
        r = json.loads(f.read_text())
        if "CD" in r["rows"]:
            qh = float(np.mean(np.asarray(r["rows"]["CD"]) / opt[r["test"]]))
            for proto in ("ST", "LEO", "DR"):
                for seed in range(10):
                    rows.append(dict(protocol=proto, csi=r["csi"], test=r["test"], seed=seed, policy="CD", qhat=qh))
    for f in (B / "drl").glob("*.json"):
        r = json.loads(f.read_text())
        for tid, q in r["rows"].items():
            rows.append(dict(protocol=r["set"].split("__")[0], csi=r["csi"], test=tid, seed=r["seed"], policy="DROO",
                             qhat=float(np.mean(np.asarray(q) / opt[tid]))))
    D = pd.DataFrame(rows)
    D["env"] = D.test.map(env_of)
    P = D.groupby(["protocol", "csi", "test", "env", "seed", "policy"], as_index=False).qhat.mean()
    out, sd = [], 900
    for proto in ("ST", "LEO", "DR"):
        w = P[(P.protocol == proto) & (P.csi == "causal")].pivot_table(index=["test", "env", "seed"], columns="policy",
                                                                        values="qhat").reset_index()
        w["dq"] = w.DROO - w.CD
        for env in ["all"] + sorted(w.env.unique()):
            x = w if env == "all" else w[w.env == env]
            m, bs = boot_cell(x, "dq", seed=sd)
            sd += 1
            out.append(dict(policy="DROO", metric="dQ = Qhat_DROO - Qhat_CD (x100)", train=proto, test="trace", env=env,
                            traces=x.test.nunique(), **ci(m, bs)))
    M = pd.read_csv(RES / "mrlco" / "v16" / "rows.csv")
    M["delta"] = (M.L20 - M.greedy) / M.greedy
    for model in ("const", "trace"):
        for kind in ("const", "tr"):
            x0 = M[(M.model == model) & (M.kind == kind)].rename(columns={"block": "test"})
            for env in (["all"] + sorted(x0.env.unique())) if kind != "const" else ["const"]:
                x = x0 if env in ("all", "const") else x0[x0.env == env]
                m, bs = boot_cell(x[["test", "env", "seed", "delta"]], "delta", seed=sd)
                sd += 1
                out.append(dict(policy="MRLCO", metric="(MRLCO - greedy)/greedy (%)", train=model,
                                test={"const": "constant 7 Mbit/s", "tr": "trace-scaled"}[kind], env=env,
                                traces=x.test.nunique(), **ci(m, bs)))
    R = pd.DataFrame(out)
    R.to_csv(OUT / "a8_droo_mrlco.csv", index=False)
    return R


def main():
    from analyze_t6 import md
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    L = ["# S4c post hoc analyses on stored results (prereg v1.14)", ""]
    for k, fn in (("a10", a10), ("a5", a5), ("a7", a7), ("a8", a8)):
        if what in (k, "all"):
            L += [f"## {k.upper()}", "", md(fn().round(4), False), ""]
    (OUT / f"S4C_POSTHOC_{what.upper()}.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
