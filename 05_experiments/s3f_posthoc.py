"""S3f part B (prereg v1.12): POST HOC, descriptive analyses on stored results, per internal review R2.

    H24_DATA_ROOT=... uv run --with tabulate python 05_experiments/s3f_posthoc.py     # -> results/s3f/

No training, no new evaluation on test segments: only per-job JSON and CSV already on disk. H24_DATA_ROOT is needed
only to read trace lengths and session labels (t6.units()).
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

RES = H24 / "05_experiments" / "results"
OUT = RES / "s3f"
METRICS = {"p95_delay_s": "p95 delay", "mean_delay_s": "mean delay", "backlog_norm": "mean backlog",
           "throughput_Mbps": "computation rate"}
SEED0 = [300]


def nxt():
    SEED0[0] += 1
    return SEED0[0]


def ci(est, bs):
    return dict(est=est, lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), p_boot=pboot(bs))


def load_jobs(files, extra=()):
    rows = []
    for f in files:
        r = json.loads(Path(f).read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r.get("csi", "causal"), arm=r.get("arm", "T"),
                             **{k: r[k] for k in extra}, **x))
    return pd.DataFrame(rows)


def s6(config):
    if config == "released":
        D = load_jobs(sorted((RES / "s1b" / "s1b6").glob("*.json")))
    else:
        D = load_jobs(sorted((RES / "s1h" / "s6_paper").glob("*.json")))
    return D[D.env.isin(DYNAMIC)]


# ------------------------------------------------------------------ B1
def b1():
    out = []
    for config in ("released", "paper"):
        D = s6(config)
        for csi in ("causal", "genie"):
            d = D[D.csi == csi]
            if d.empty:
                out.append(dict(config=config, csi=csi, quantity="(not run)"))
                continue
            W = d.pivot_table(index=["test", "env", "seed", "policy"], columns="arm", values="p95_delay_s").reset_index()
            W["c"] = (W["T"] - W["S"]) / W["S"]
            for pol, lab in (("H2", "H2"), ("DRL_frozen", "LyDROO")):
                w = W[W.policy == pol]
                for col, q in (("T", "p95_T (s)"), ("S", "p95_S (s)")):
                    m, bs = boot_cell(w, col, seed=nxt())
                    out.append(dict(config=config, csi=csi, quantity=f"{q} {lab}", **ci(m, bs)))
                m, bs = boot_cell(w, "c", seed=nxt())
                out.append(dict(config=config, csi=csi, quantity=f"c_{lab}", **ci(m, bs)))
            P = W.pivot_table(index=["test", "env", "seed"], columns="policy", values="c").reset_index()
            P["diff"] = P["DRL_frozen"] - P["H2"]
            m, bs = boot_cell(P, "diff", seed=nxt())
            out.append(dict(config=config, csi=csi, quantity="c_LyDROO - c_H2", **ci(m, bs)))
    R = pd.DataFrame(out)

    def g(q):
        return R[(R.config == "released") & (R.csi == "causal") & (R.quantity == q)].iloc[0]
    cH, cL, df = g("c_H2"), g("c_LyDROO"), g("c_LyDROO - c_H2")
    excl0 = lambda r: r.lo > 0 or r.hi < 0  # noqa: E731
    if cH.hi < 0 and cL.est >= cH.est and excl0(df):
        rule = "R1"
    elif cL.lo > 0 and not excl0(cH):
        rule = "R2"
    elif cH.lo > 0 and cL.lo > 0 and df.lo > 0:
        rule = "R3"
    else:
        rule = "Khác (không tách được)"
    return R, rule


# ------------------------------------------------------------------ B3
def delta_by_metric(W, metric):
    w = W.pivot_table(index=["test", "env", "seed"], columns="policy", values=metric).reset_index()
    return (w["DRL"] - w["H2"]) / w["H2"], w


def b3():
    out = []
    # Table 3: original i.i.d. channel, released (S1b-1) and paper-stated (S1g K1-paper)
    for config, folder in (("released", RES / "s1b" / "s1b1" / "iid"), ("paper", RES / "s1g" / "k1_paper")):
        rows = []
        for f in folder.glob("*.json"):
            r = json.loads(f.read_text())
            for x in r["rows"]:
                rows.append(dict(test=f"W{x['window']:02d}", env="IID", seed=r["seed"], csi=r["csi"], **x))
        D = pd.DataFrame(rows).groupby(["test", "env", "seed", "csi", "policy"], as_index=False)[list(METRICS)].mean()
        for csi in ("genie", "causal"):
            for drl in ("DRL_frozen", "DRL_learn"):
                d = D[(D.csi == csi) & D.policy.isin([drl, "H2"])].replace({drl: "DRL"})
                for met in METRICS:
                    delta, w = delta_by_metric(d, met)
                    w = w.assign(delta=delta)
                    m, bs = boot_cell(w, "delta", seed=1 if met == "p95_delay_s" else nxt())  # p95: same seed as s1b.delta_table (reproduction check)
                    out.append(dict(item=f"Table 3 {config} {csi} {drl}", metric=METRICS[met], **ci(m, bs)))
    # headline: S1b-4 median, causal, ST, 23 traces
    D = load_jobs(sorted((RES / "s1b" / "s1b4").glob("*__median.json"))).replace({"DRL_frozen": "DRL"})
    for met in METRICS:
        delta, w = delta_by_metric(D[D.policy.isin(["DRL", "H2"])], met)
        m, bs = boot_cell(w.assign(delta=delta), "delta", seed=nxt())
        out.append(dict(item="headline (S1b-4 median, causal, ST, 23 traces)", metric=METRICS[met], **ci(m, bs)))
    # Table 4 d, walking stratum
    for config in ("released", "paper"):
        D = s6(config).replace({"DRL_frozen": "DRL"})
        for csi in ("causal", "genie"):
            d0 = D[D.csi == csi]
            if d0.empty:
                continue
            for met in METRICS:
                parts = []
                for arm in ("T", "S"):
                    delta, w = delta_by_metric(d0[d0.arm == arm], met)
                    parts.append(w[["test", "env", "seed"]].assign(**{arm: delta.values}))
                P = parts[0].merge(parts[1], on=["test", "env", "seed"])
                P["d"] = P["T"] - P["S"]
                m, bs = boot_cell(P, "d", seed=nxt())
                out.append(dict(item=f"Table 4 d {config} {csi}", metric=METRICS[met], **ci(m, bs)))
    R = pd.DataFrame(out)

    def worse(r):
        return r.est < 0 if r.metric == "computation rate" else r.est > 0
    flips = []
    for item, g in R.groupby("item"):
        base = g[g.metric == "p95 delay"].iloc[0]
        for _, r in g[g.metric != "p95 delay"].iterrows():
            if worse(r) != worse(base):
                flips.append(f"{item}: {r.metric} est {100 * r.est:+.2f} % ({'DRL worse' if worse(r) else 'DRL better'}) "
                             f"vs p95 {100 * base.est:+.2f} %")
    return R, flips


# ------------------------------------------------------------------ B4
def sessions():
    import t6
    return pd.DataFrame([dict(test=u["trace_id"], env=u["env"], session=u["session"], T=u["T"], burned=u["burned"])
                         for u in t6.units()])


def session_boot(df, col, sess, n_boot=10_000, seed=0, by_env=False):
    """Mean over traces of the mean over seeds; resample sessions -> traces within session -> seeds within trace."""
    d = df.merge(sess[["test", "session"]], on="test")
    tm = {t: g[col].values for t, g in d.groupby("test")}
    s2t = {s: sorted(g.test.unique()) for s, g in d.groupby("session")}
    env_of = d.groupby("session").env.first().to_dict()
    groups = ([sorted(s for s in s2t if env_of[s] == e) for e in sorted(set(env_of.values()))] if by_env
              else [sorted(s2t)])
    est = float(np.mean([v.mean() for v in tm.values()]))
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    for b in range(n_boot):
        vals = []
        for grp in groups:
            for s in rng.choice(grp, len(grp)):
                ts = s2t[s]
                for t in rng.choice(ts, len(ts)):
                    v = tm[t]
                    vals.append(rng.choice(v, len(v)).mean())
        bs[b] = np.mean(vals)
    return est, bs


def b4():
    S = sessions()
    main = S[~S.burned]
    T = main.groupby(["env", "session"]).test.apply(lambda x: ", ".join(sorted(x))).reset_index()
    T["n_traces"] = main.groupby(["env", "session"]).test.count().values
    out, loso = [], []
    for config in ("released", "paper"):
        D = s6(config)
        d = D[D.csi == "causal"]
        W = d.pivot_table(index=["test", "env", "seed", "arm"], columns="policy", values="p95_delay_s").reset_index()
        W["delta"] = (W.DRL_frozen - W.H2) / W.H2
        P = W.pivot_table(index=["test", "env", "seed"], columns="arm", values="delta").reset_index()
        P["d"] = P["T"] - P["S"]
        m, bs = boot_cell(P, "d", seed=nxt())
        out.append(dict(quantity=f"d {config} causal", resampling="env-trace-seed (paper)", **ci(m, bs)))
        for by_env, lab in ((False, "session-trace-seed (primary)"), (True, "env-stratified session-trace-seed")):
            m, bs = session_boot(P, "d", S, seed=nxt(), by_env=by_env)
            out.append(dict(quantity=f"d {config} causal", resampling=lab, **ci(m, bs)))
        PS = P.merge(S[["test", "session"]], on="test")
        for s in sorted(PS.session.unique()):
            q = PS[PS.session != s]
            loso.append(dict(config=config, dropped=s, d=float(q.groupby("test").d.mean().mean()), n_traces=q.test.nunique()))
    # headline (S1b-4 median, causal, ST, 23 traces)
    D = load_jobs(sorted((RES / "s1b" / "s1b4").glob("*__median.json")))
    w = D.pivot_table(index=["test", "env", "seed"], columns="policy", values="p95_delay_s").reset_index()
    w["delta"] = (w.DRL_frozen - w.H2) / w.H2
    m, bs = boot_cell(w, "delta", seed=nxt())
    out.append(dict(quantity="headline Δ (23 traces)", resampling="env-trace-seed (paper)", **ci(m, bs)))
    for by_env, lab in ((False, "session-trace-seed (primary)"), (True, "env-stratified session-trace-seed")):
        m, bs = session_boot(w, "delta", S, seed=nxt(), by_env=by_env)
        out.append(dict(quantity="headline Δ (23 traces)", resampling=lab, **ci(m, bs)))
    R, L = pd.DataFrame(out), pd.DataFrame(loso)
    walk_sessions = main[main.env.isin(DYNAMIC)].session.nunique()
    r = R[(R.quantity == "d released causal") & (R.resampling == "session-trace-seed (primary)")].iloc[0]
    if walk_sessions < 4:
        rule = "< 4 phiên: bootstrap theo cụm không có nghĩa; in số phiên, khoảng LOSO, mục hạn chế"
    elif r.lo > 0 or r.hi < 0:
        rule = "≥ 4 phiên và CI theo phiên của d không chứa 0 → C2 giữ, in cả hai CI"
    else:
        rule = "CI theo phiên chứa 0 → C2 hạ xuống 'suggestive'"
    return T, R, L, walk_sessions, rule


# ------------------------------------------------------------------ B6
def b6():
    import t6
    S = sessions()
    main = S[~S.burned]
    U = {u["trace_id"]: u for u in t6.units()}
    rows = []
    for t in main.test:
        n = len(t6.test_segment(U[t]))
        rows.append(dict(test=t, env=U[t]["env"], test_segment_len=n))
    D = pd.DataFrame(rows)
    # cross-check against stored jobs (frames field of S1b-6 H2 rows)
    J = load_jobs(sorted((RES / "s1b" / "s1b6").glob("*__0__causal__T.json")))
    j = J[J.policy == "H2"].set_index("test").frames
    D["evaluated_frames"] = D.test.map(j)            # the first frame of the segment only provides h(t-1)
    D["delay_samples"] = D.evaluated_frames * 10      # one batch per WD and frame (exponential arrivals > 0), N = 10
    summ = D.groupby("env").evaluated_frames.agg(["count", "min", "median", "max"]).reset_index()
    return D, summ


def md(df):
    return df.to_markdown(index=False, floatfmt=".4g")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    R1, rule1 = b1()
    R3, flips = b3()
    T4, R4, L4, nsess, rule4 = b4()
    D6, S6 = b6()
    for name, df in (("b1_ab_p95.csv", R1), ("b3_secondary_metrics.csv", R3), ("b4_sessions.csv", T4),
                     ("b4_session_bootstrap.csv", R4), ("b4_loso.csv", L4), ("b6_test_length.csv", D6)):
        df.to_csv(OUT / name, index=False)
    L = ["# S3f part B: post hoc analyses on stored results (prereg v1.12)", "",
         "Descriptive, post hoc. CI: 95 % percentile, 10 000 resamples.", "",
         "## B1. Absolute p95 in the two arms (walking stratum)", "", md(R1), "",
         f"**Reading rule (released, causal):** {rule1}", "",
         "## B3. Secondary metrics (Δ = (DRL − H2)/H2; computation rate: Δ > 0 = DRL better)", "", md(R3), "",
         "**Sign flips vs p95:** " + ("; ".join(flips) if flips else "none"), "",
         "## B4. Session-level bootstrap", "", md(T4), "", f"Walking sessions: {nsess}", "", md(R4), "",
         "Leave-one-session-out (d point estimate):", "", md(L4), "",
         "LOSO range: " + "; ".join(f"{c}: [{100 * g.d.min():+.2f}, {100 * g.d.max():+.2f}] pp" for c, g in L4.groupby("config")),
         "", f"**Reading rule:** {rule4}", "",
         "## B6. Test-segment length", "", md(S6), "", md(D6), ""]
    (OUT / "S3F_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
