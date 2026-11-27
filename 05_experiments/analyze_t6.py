"""Analysis of T6 phase A exactly as pre-registered (prereg.md, section M v1, commit fcc5e66).

    uv run python 05_experiments/analyze_t6.py [--set main|full]
Reads 05_experiments/results/t6/jobs/**.json, writes 05_experiments/results/t6/{long.csv, e1.csv, e2.csv, r2.csv, report.md}.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
J = H24 / "05_experiments" / "results" / "t6" / "jobs"
OUT = H24 / "05_experiments" / "results" / "t6"
POLICIES = ["DRL", "H1", "H2", "H3", "H4a", "H4b"]
BURNED = {"Verizon-DEFAULT-S20UPM-2021-01-20", "TMobile-SAonly-S20UPM-2021-01-24"}


def load_units():
    import t6
    return {u["trace_id"]: dict(env=u["env"], session=u["session"], burned=u["burned"]) for u in t6.units()}


def long_table(U) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    rows = []
    tune = {}
    for f in (J / "tune").glob("*.json"):
        r = json.loads(f.read_text())
        tune[(r["set"], r["csi"])] = r
    for f in (J / "drl").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(set=r["set"], seed=r["seed"], csi=r["csi"], policy="DRL", **x))
    for f in (J / "heur").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(set=r["set"], seed=r["seed"], csi=r["csi"], **x))
    static, lbs = [], []
    for f in (J / "static").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            static.append(dict(test=r["test"], seed=r["seed"], csi=r["csi"], **x))
        if r.get("lb"):
            lbs.append(dict(test=r["test"], seed=r["seed"], lb=r["lb"]["lb_backlog"], lb_status=r["lb"]["status"]))
    D = pd.DataFrame(rows)
    S = pd.DataFrame(static)
    # replicate training-independent heuristics into every (set, test) pair that exists for the same csi
    pairs = D[["set", "test", "seed", "csi"]].drop_duplicates()
    if len(S):
        D = pd.concat([D, pairs.merge(S, on=["test", "seed", "csi"])], ignore_index=True)
    D["protocol"] = D["set"].str.split("__").str[0]
    D["env"] = D["test"].map(lambda t: U[t]["env"])
    D["burned"] = D["test"].map(lambda t: U[t]["burned"])
    return D, tune, pd.DataFrame(lbs)


def per_trace(D: pd.DataFrame, col: str) -> pd.DataFrame:
    """One value per (protocol, csi, test, seed, policy): LEO averaged over source environments."""
    return D.groupby(["protocol", "csi", "test", "env", "seed", "policy"], as_index=False)[col].mean()


def cube(df: pd.DataFrame, cols: list[str]):
    """-> (envs per trace, array (n_traces, n_seeds, len(cols))) with NaN for missing (trace, seed)."""
    traces = sorted(df.test.unique())
    seeds = sorted(df.seed.unique())
    X = np.full((len(traces), len(seeds), len(cols)), np.nan)
    ti = {t: k for k, t in enumerate(traces)}
    si = {s_: k for k, s_ in enumerate(seeds)}
    for r in df.itertuples(index=False):
        X[ti[r.test], si[r.seed]] = [getattr(r, c) for c in cols]
    env = df.drop_duplicates("test").set_index("test").env.reindex(traces).to_numpy()
    return env, X


def strat_boot(env: np.ndarray, X: np.ndarray, stat, n: int, seed: int = 0) -> np.ndarray:
    """Stratified bootstrap over (environment -> trace within environment -> seed within trace).
    stat(Xb) with Xb of shape (m_traces, n_seeds, k) -> float."""
    rng = np.random.default_rng(seed)
    envs = np.unique(env)
    idx_by_env = {e: np.nonzero(env == e)[0] for e in envs}
    ns = X.shape[1]
    out = np.empty(n)
    for b in range(n):
        tr = np.concatenate([rng.choice(idx_by_env[e], size=len(idx_by_env[e]), replace=True)
                             for e in rng.choice(envs, size=len(envs), replace=True)])
        sd = rng.integers(0, ns, size=(len(tr), ns))
        out[b] = stat(X[tr[:, None], sd])
    return out


def ranking(df: pd.DataFrame) -> pd.Series:
    return df.groupby("policy").p95_delay_s.mean().reindex(POLICIES)


def e1(P: pd.DataFrame, n_boot: int) -> pd.DataFrame:
    res = []
    st = P[(P.protocol == "ST") & (P.csi == "causal")]
    for other in ["LEO", "DR"]:
        ot = P[(P.protocol == other) & (P.csi == "causal")]
        common = sorted(set(st.test) & set(ot.test))
        a, b = st[st.test.isin(common)], ot[ot.test.isin(common)]
        w = (pd.concat([a.assign(c="A_" + a.policy), b.assign(c="B_" + b.policy)])
             .pivot_table(index=["test", "env", "seed"], columns="c", values="p95_delay_s").reset_index())
        cols = [f"A_{p}" for p in POLICIES] + [f"B_{p}" for p in POLICIES]
        env, X = cube(w, cols)

        def stat(Xb):
            m = np.nanmean(Xb.reshape(-1, Xb.shape[-1]), axis=0)
            return kendalltau(m[:6], m[6:]).statistic
        tau = stat(X)
        bs = strat_boot(env, X, stat, n_boot)
        ra, rb = ranking(a), ranking(b)
        res.append(dict(comparison=f"ST vs {other}", n_traces=len(common), n_envs=len(np.unique(env)), tau_b=tau,
                        ci_lo=np.nanpercentile(bs, 2.5), ci_hi=np.nanpercentile(bs, 97.5),
                        rank_ST=" < ".join(ra.sort_values().index), rank_other=" < ".join(rb.sort_values().index)))
    return pd.DataFrame(res)


def e2(D: pd.DataFrame, tune: dict, csi: str, n_boot: int) -> pd.DataFrame:
    res = []
    for proto in ["ST", "LEO", "DR"]:
        d = D[(D.protocol == proto) & (D.csi == csi)]
        if d.empty:
            continue
        best = {s: tune[(s, csi)]["best_heuristic"] for s in d.set.unique() if (s, csi) in tune}
        drl = d[d.policy == "DRL"].set_index(["set", "test", "seed"]).p95_delay_s
        bh = d[d.apply(lambda r: r.policy == best.get(r.set), axis=1)].set_index(["set", "test", "seed"]).p95_delay_s
        x = pd.DataFrame(dict(drl=drl, best=bh)).dropna().reset_index()
        x["delta"] = (x.drl - x.best) / x.best
        x = x.groupby(["test", "seed"], as_index=False).delta.mean()           # LEO: average over source envs
        x["env"] = x.test.map(dict(zip(d.test, d.env)))
        for scope, xx in [("all", x), ("dynamic", x[x.env != "E4_private_static"]), ("static", x[x.env == "E4_private_static"])]:
            if xx.empty:
                continue
            env, X = cube(xx, ["delta"])
            stat = lambda Xb: np.nanmean(np.nanmean(Xb[..., 0], axis=1))  # noqa: E731  mean over traces of seed-means
            est = stat(X)
            bs = strat_boot(env, X, stat, n_boot)
            p = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
            res.append(dict(protocol=proto, csi=csi, scope=scope, n_traces=xx.test.nunique(), n_seeds=xx.seed.nunique(),
                            delta_mean=est, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p_boot=p,
                            best_heuristics=",".join(sorted(set(best.values())))))
    R = pd.DataFrame(res)
    if R.empty:
        return R
    fam = R[(R.scope == "all") & (R.csi == "causal")].sort_values("p_boot")
    m = len(fam)
    adj, run = {}, 0.0
    for k, (i, r) in enumerate(fam.iterrows()):
        run = max(run, min(1.0, (m - k) * r.p_boot))
        adj[i] = run
    R["p_holm"] = R.index.map(adj)
    return R


def r2(D: pd.DataFrame, LB: pd.DataFrame) -> pd.DataFrame:
    d = D.merge(LB, on=["test", "seed"])
    d = d[d.lb_status == "optimal"]
    d["gap"] = (d.backlog_sum - d.lb) / d.backlog_sum
    d["energy_ok"] = d.max_wd_energy_ratio <= 1.05
    out = []
    for (proto, csi, pol), g in d.groupby(["protocol", "csi", "policy"]):
        ok = g[g.energy_ok]
        out.append(dict(protocol=proto, csi=csi, policy=pol, n_runs=len(g), n_energy_over=int((~g.energy_ok).sum()),
                        gap_median=ok.gap.median() if len(ok) else np.nan, gap_mean=ok.gap.mean() if len(ok) else np.nan,
                        lb_violations=int((g.backlog_sum < g.lb - 1e-6).sum())))
    return pd.DataFrame(out)


def md(df: pd.DataFrame, index: bool = True) -> str:
    """Minimal markdown table (avoids the optional 'tabulate' dependency)."""
    d = df.reset_index() if index else df
    head = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return head + "".join("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r) + " |\n"
                          for r in d.itertuples(index=False))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["main", "full"], default="main")
    ap.add_argument("--boot-e1", type=int, default=2000)
    ap.add_argument("--boot-e2", type=int, default=10000)
    a = ap.parse_args()
    U = load_units()
    D, tune, LB = long_table(U)
    if a.set == "main":
        D = D[~D.burned]
        LB = LB[LB.test.map(lambda t: not U[t]["burned"])]
    D.to_csv(OUT / f"long_{a.set}.csv", index=False)
    P = per_trace(D, "p95_delay_s")
    E1 = e1(P, a.boot_e1)
    E2 = pd.concat([e2(D, tune, "causal", a.boot_e2), e2(D, tune, "genie", a.boot_e2)], ignore_index=True)
    R2 = r2(D, LB)
    for name, t in [("e1", E1), ("e2", E2), ("r2", R2)]:
        t.to_csv(OUT / f"{name}_{a.set}.csv", index=False)
    pt = P.groupby(["csi", "protocol", "policy"]).p95_delay_s.mean().unstack("policy").reindex(columns=POLICIES)
    with open(OUT / f"report_{a.set}.md", "w") as f:
        f.write(f"# T6 phase A ({a.set} set)\n\nn traces = {D.test.nunique()}, seeds = {D.seed.nunique()}\n\n")
        f.write("## Mean p95 (s) by protocol\n\n" + md(pt.round(2)) + "\n\n")
        f.write("## E1\n\n" + md(E1.round(3), False) + "\n\n")
        f.write("## E2\n\n" + md(E2.round(4), False) + "\n\n")
        f.write("## R2 (LB gap, energy-feasible runs)\n\n" + md(R2.round(3), False) + "\n")
    print(pt.round(2).to_string())
    print(E1.round(3).to_string())
    print(E2.round(4).to_string())
    print(R2.round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
