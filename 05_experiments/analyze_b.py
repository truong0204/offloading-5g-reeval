"""Phase B analysis exactly as pre-registered (prereg v1.3): DROO on its original WPMEC model, metric Qhat.

    uv run python 05_experiments/analyze_b.py
Qhat(t) = Q(policy, h(t)) / max_m Q(m, h(t)); per (trace, seed) mean over test frames.
E1-B: Kendall tau_b between rankings of {DROO, CD, all_local, all_offload} by mean Qhat, ST vs LEO and ST vs DR.
E2-B: dQ = Qhat_DROO - Qhat_CD (absolute), paired by (trace, seed); LEO averaged over source environments;
      stratified bootstrap (env -> trace -> seed), 10 000; Holm family {ST, LEO, DR} (separate from phase A).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
from analyze_t6 import cube, md, strat_boot  # noqa: E402

B = H24 / "05_experiments" / "results" / "t6" / "phase_b"
POL = ["DROO", "CD", "all_local", "all_offload"]


def main() -> int:
    import t6
    env_of = {u["trace_id"]: u["env"] for u in t6.units()}
    opt = {}
    for f in (B / "opt").glob("*.json"):
        r = json.loads(f.read_text())
        opt[r["test"]] = np.asarray(r["opt"])
    rows = []
    for f in (B / "fixed").glob("*.json"):
        r = json.loads(f.read_text())
        for pol, q in r["rows"].items():
            qh = float(np.mean(np.asarray(q) / opt[r["test"]]))
            for proto in ["ST", "LEO", "DR"]:
                for seed in range(10):                      # deterministic rules: same value for every seed
                    rows.append(dict(protocol=proto, csi=r["csi"], test=r["test"], seed=seed, policy=pol, qhat=qh, set=proto))
    for f in (B / "drl").glob("*.json"):
        r = json.loads(f.read_text())
        proto = r["set"].split("__")[0]
        for tid, q in r["rows"].items():
            rows.append(dict(protocol=proto, csi=r["csi"], test=tid, seed=r["seed"], policy="DROO",
                             qhat=float(np.mean(np.asarray(q) / opt[tid])), set=r["set"]))
    D = pd.DataFrame(rows)
    D["env"] = D.test.map(env_of)
    P = D.groupby(["protocol", "csi", "test", "env", "seed", "policy"], as_index=False).qhat.mean()  # LEO: mean over sources
    P = P[~((P.csi == "genie") & (P.protocol != "LEO"))]
    means = P.groupby(["csi", "protocol", "policy"]).qhat.mean().unstack("policy").reindex(columns=POL)

    # E1-B
    e1 = []
    st = P[(P.protocol == "ST") & (P.csi == "causal")]
    for other in ["LEO", "DR"]:
        ot = P[(P.protocol == other) & (P.csi == "causal")]
        common = sorted(set(st.test) & set(ot.test))
        w = (pd.concat([st[st.test.isin(common)].assign(c="A_" + st.policy), ot[ot.test.isin(common)].assign(c="B_" + ot.policy)])
             .pivot_table(index=["test", "env", "seed"], columns="c", values="qhat").reset_index())
        cols = [f"A_{p}" for p in POL] + [f"B_{p}" for p in POL]
        if not set(cols) <= set(w.columns):
            print(f"E1-B ST vs {other}: incomplete results, skipped", flush=True)
            continue
        env, X = cube(w, cols)

        def stat(Xb):
            m = np.nanmean(Xb.reshape(-1, Xb.shape[-1]), axis=0)
            return kendalltau(-m[:4], -m[4:]).statistic
        bs = strat_boot(env, X, stat, 2000)
        e1.append(dict(comparison=f"ST vs {other}", n_traces=len(common), tau_b=stat(X),
                       ci_lo=np.nanpercentile(bs, 2.5), ci_hi=np.nanpercentile(bs, 97.5)))
    E1 = pd.DataFrame(e1)

    # E2-B
    out = []
    for csi in ["causal", "genie"]:
        for proto in ["ST", "LEO", "DR"]:
            d = P[(P.protocol == proto) & (P.csi == csi)]
            if d.empty:
                continue
            w = d.pivot_table(index=["test", "env", "seed"], columns="policy", values="qhat").reset_index()
            if not {"DROO", "CD"} <= set(w.columns):
                continue
            w["dq"] = w["DROO"] - w["CD"]
            env, X = cube(w, ["dq"])
            stat = lambda Xb: np.nanmean(np.nanmean(Xb[..., 0], axis=1))  # noqa: E731
            bs = strat_boot(env, X, stat, 10_000)
            out.append(dict(protocol=proto, csi=csi, n_traces=w.test.nunique(), n_seeds=w.seed.nunique(), dQ_mean=stat(X),
                            ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                            p_boot=min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))))
    E2 = pd.DataFrame(out)
    fam = E2[E2.csi == "causal"].sort_values("p_boot")
    run_max, adj = 0.0, {}
    for k, (i, r) in enumerate(fam.iterrows()):
        run_max = max(run_max, min(1.0, (len(fam) - k) * r.p_boot))
        adj[i] = run_max
    E2["p_holm"] = E2.index.map(adj)
    for n, t in [("phase_b_means", means), ("phase_b_e1", E1), ("phase_b_e2", E2)]:
        t.to_csv(B.parent / f"{n}.csv")
    (B.parent / "PHASE_B_REPORT.md").write_text(
        "# Phase B: DROO on its original WPMEC model (prereg v1.3)\n\n"
        f"Main set: {P.test.nunique()} traces; DROO 10 seeds; CD/all-local/all-offload deterministic.\n"
        "Qhat = per-frame computation rate / per-frame hindsight optimum (enumeration of 2^10 modes, true channel).\n\n"
        "## Mean Qhat\n\n" + md(means.round(4)) + "\n## E1-B\n\n" + md(E1.round(3), False) +
        "\n## E2-B (dQ = Qhat_DROO − Qhat_CD; Holm over causal {ST, LEO, DR})\n\n" + md(E2.round(4), False))
    print(means.round(4).to_string()); print(E1.round(3).to_string()); print(E2.round(4).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
