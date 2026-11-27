"""S3k part B (prereg v1.13): share of censored delay samples, POST HOC, on stored per-job JSON only.

    uv run --with tabulate python 05_experiments/s3k_censored.py     # -> results/s3k/

`frac_unserved` of a run = share of (device, frame) batches still queued at the end of the test segment; their delay
enters the p95 as the lower bound T_test - t (h24.lyenv.fifo_delays). Families without this field: "not stored".
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
from s1b import DYNAMIC, boot_cell, pboot  # noqa: E402

RES = H24 / "05_experiments" / "results"
OUT = RES / "s3k"
POL = {"DRL_frozen": "LyDROO", "DRL_learn": "LyDROO (continues learning)", "H2": "H2"}


def rows_of(files, **fixed):
    out = []
    for f in files:
        r = json.loads(Path(f).read_text())
        for x in r["rows"]:
            if x.get("policy") not in POL:
                continue
            out.append(dict(test=r.get("test", f"W{x.get('window', 0):02d}"), env=r.get("env", "IID"), seed=r["seed"],
                            csi=r.get("csi", "causal"), arm=r.get("arm", "T"), L=r.get("L"),
                            policy=x["policy"], c=x["frac_unserved"], **fixed))
    return pd.DataFrame(out)


def summ(df, keys):
    g = df.groupby(keys).c
    return pd.DataFrame({"mean_pct": 100 * g.mean(), "max_pct": 100 * g.max(), "runs_gt5_pct": 100 * g.apply(lambda v: (v > 0.05).mean()),
                         "runs": g.size()}).reset_index()


def b1():
    parts = []
    # original channel (Table 3): runs = (window, seed); H2 rows of K1-paper are copied from S1b-1, so take H2 once
    iid = []
    for f in (RES / "s1b" / "s1b1" / "iid").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            if x["policy"] in POL:
                iid.append(dict(family="original channel", config="released", csi=r["csi"], test=f"W{x['window']:02d}",
                                env="IID", seed=r["seed"], policy=x["policy"], c=x["frac_unserved"]))
    for f in (RES / "s1g" / "k1_paper").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            if x["policy"] in ("DRL_frozen", "DRL_learn"):
                iid.append(dict(family="original channel", config="paper-stated", csi=r["csi"], test=f"W{x['window']:02d}",
                                env="IID", seed=r["seed"], policy=x["policy"], c=x["frac_unserved"]))
    I = pd.DataFrame(iid)
    parts.append(summ(I, ["family", "config", "csi", "policy"]).assign(env="IID", arm="–", L="–"))
    # headline (S1b-4, median mapping, causal, ST)
    h = rows_of(sorted((RES / "s1b" / "s1b4").glob("*__median.json")))
    parts.append(summ(h.assign(family="headline", config="released"), ["family", "config", "env", "csi", "policy"]).assign(arm="T", L="–"))
    # traces, shuffled twins: S1b-6 (released) and S1h (paper-stated)
    s6 = rows_of(sorted((RES / "s1b" / "s1b6").glob("*.json"))).assign(family="shuffled twins", config="released")
    sh = rows_of(sorted((RES / "s1h" / "s6_paper").glob("*.json"))).assign(family="shuffled twins", config="paper-stated")
    S = pd.concat([s6, sh], ignore_index=True)
    parts.append(summ(S, ["family", "config", "env", "csi", "arm", "policy"]).assign(L="–"))
    # block shuffling L3 (intermediate block lengths; L = 1 and L = inf are the S1b-6 arms)
    l3 = rows_of(sorted((RES / "s1d" / "l3").glob("*.json"))).assign(family="block shuffling", config="released")
    parts.append(summ(l3, ["family", "config", "env", "csi", "L", "policy"]).assign(arm="block"))
    T = pd.concat(parts, ignore_index=True)
    T["policy"] = T.policy.map(POL)
    T = T[["family", "config", "env", "csi", "arm", "L", "policy", "runs", "mean_pct", "max_pct", "runs_gt5_pct"]]
    nostore = pd.DataFrame([dict(family="budget-matched (Table 6)", config="released", env="all", csi="causal", arm="–", L="–",
                                 policy="all", runs=np.nan, mean_pct=np.nan, max_pct=np.nan, runs_gt5_pct=np.nan,
                                 note="not stored (S1b-2, L1, phase A2 JSON have no frac_unserved)")])
    T = pd.concat([T, nostore], ignore_index=True)
    orig = T[(T.family == "original channel")]
    rule = ("below 1 % in every row" if (orig.mean_pct < 1).all()
            else f"NOT below 1 %: original-channel means range {orig.mean_pct.min():.2f}-{orig.mean_pct.max():.2f} %")
    return T, S, rule


def wide(S, config, csi):
    d = S[(S.config == config) & (S.csi == csi) & S.env.isin(DYNAMIC)]
    return d.pivot_table(index=["test", "env", "seed"], columns=["policy", "arm"], values="c").reset_index()


def b2(S):
    out = []
    seed = 500
    for config in ("released", "paper-stated"):
        W = wide(S, config, "causal")
        W.columns = ["_".join(c).strip("_") if isinstance(c, tuple) else c for c in W.columns]
        W["dc"] = (W.DRL_frozen_T - W.H2_T) - (W.DRL_frozen_S - W.H2_S)
        seed += 1
        m, bs = boot_cell(W, "dc", seed=seed)
        out.append(dict(config=config, d_c_pp=100 * m, lo=100 * np.percentile(bs, 2.5), hi=100 * np.percentile(bs, 97.5),
                        p_boot=pboot(bs), pairs=len(W)))
    R = pd.DataFrame(out)
    r = R.iloc[0]
    rule = ("CI contains 0 -> 'similar on intact and shuffled traces'" if r.lo <= 0 <= r.hi
            else f"CI excludes 0 -> differ more on {'intact' if r.d_c_pp > 0 else 'shuffled'} traces")
    return R, rule


def b3(S):
    W = wide(S, "released", "causal")
    W.columns = ["_".join(c).strip("_") if isinstance(c, tuple) else c for c in W.columns]
    W["bounded"] = (W[["DRL_frozen_T", "H2_T", "DRL_frozen_S", "H2_S"]] < 0.05).all(axis=1)
    cnt = W.groupby("env").agg(pairs=("bounded", "size"), bounded_pairs=("bounded", "sum"),
                               traces_with_bounded=("test", lambda t: W.loc[t.index][W.loc[t.index, "bounded"]].test.nunique()))
    n_pairs, n_tr = int(W.bounded.sum()), int(W[W.bounded].test.nunique())
    per_trace = W.groupby(["env", "test"]).bounded.sum().reset_index()
    res = dict(bounded_pairs=n_pairs, of_pairs=len(W), traces=n_tr)
    if n_tr < 4:
        res["rule"] = f"< 4 traces: only counts (n = {n_pairs} of {len(W)})"
        return cnt, per_trace, res
    # d on bounded pairs, same estimator and bootstrap as S1b-6 (p95)
    D = rows_p95("released")
    P = D.merge(W[["test", "env", "seed", "bounded"]], on=["test", "env", "seed"])
    P = P[P.bounded]
    m, bs = boot_cell(P, "d", seed=600)
    res.update(d_pp=100 * m, lo=100 * np.percentile(bs, 2.5), hi=100 * np.percentile(bs, 97.5))
    res["rule"] = ("point estimate > 0: add a descriptive row to Table E.9" if m > 0 else "point estimate <= 0: STOP, report to Cowork")
    res["per_trace_d"] = P.groupby(["env", "test"]).d.agg(["mean", "size"]).reset_index().to_dict("records")
    return cnt, per_trace, res


def rows_p95(config):
    folder = RES / "s1b" / "s1b6" if config == "released" else RES / "s1h" / "s6_paper"
    rows = []
    for f in folder.glob("*__causal__*.json"):
        r = json.loads(f.read_text())
        if r["env"] not in DYNAMIC:
            continue
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], arm=r["arm"], policy=x["policy"], p95=x["p95_delay_s"]))
    D = pd.DataFrame(rows)
    W = D.pivot_table(index=["test", "env", "seed", "arm"], columns="policy", values="p95").reset_index()
    W["delta"] = (W.DRL_frozen - W.H2) / W.H2
    P = W.pivot_table(index=["test", "env", "seed"], columns="arm", values="delta").reset_index()
    P["d"] = P["T"] - P["S"]
    return P


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    T, S, r1 = b1()
    R2, r2 = b2(S)
    cnt, per_trace, r3 = b3(S)
    T.to_csv(OUT / "b1_censored_share.csv", index=False)
    R2.to_csv(OUT / "b2_dc.csv", index=False)
    cnt.reset_index().to_csv(OUT / "b3_bounded_counts.csv", index=False)
    per_trace.to_csv(OUT / "b3_bounded_per_trace.csv", index=False)
    L = ["# S3k part B: censored delays (prereg v1.13, post hoc)", "",
         "## B1. Share of censored batches (%), mean and max over runs; share of runs with > 5 % censored", "",
         T.round(2).to_markdown(index=False), "", f"**Original-channel rule:** {r1}", "",
         "## B2. d_c = (c_LyDROO,T - c_H2,T) - (c_LyDROO,S - c_H2,S), walking, one-frame-old (pp)", "",
         R2.round(3).to_markdown(index=False), "", f"**Reading rule (released):** {r2}", "",
         "## B3. Bounded pairs (all four runs < 5 % censored), released, one-frame-old", "",
         cnt.reset_index().to_markdown(index=False), "", "Per trace:", "", per_trace.to_markdown(index=False), "",
         "Result: " + json.dumps({k: v for k, v in r3.items() if k != "per_trace_d"}), ""]
    if "per_trace_d" in r3:
        L += ["d per trace on bounded pairs:", "", pd.DataFrame(r3["per_trace_d"]).round(4).to_markdown(index=False), ""]
    (OUT / "S3K_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
