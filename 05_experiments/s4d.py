"""S4d descriptive checks (prereg v1.15). No policy is run.

    H24_DATA_ROOT=... uv run --with tabulate python 05_experiments/s4d.py f2   # rate variability under the two mappings
    H24_DATA_ROOT=... uv run --with tabulate python 05_experiments/s4d.py g2   # hours per environment, two definitions

Outputs in results/s4d/: f2_env.csv (environment medians; may be released), f2_per_trace.csv (per-trace series
statistics; NOT for the release repo), g2_hours.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
import s4c  # noqa: E402
from h24 import lyenv as L  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "s4d"


def acf1(x):
    a, b = x[:-1] - x[:-1].mean(), x[1:] - x[1:].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def rates(H):
    return L.W / L.VU * np.log2(1 + H * L.P_MAX / L.N0)


def f2():
    import t6
    U = {u["trace_id"]: u for u in t6.units()}
    rows = []
    for w in s4c.walking_units():
        u = U[w["trace_id"]]
        seg = t6.test_segment(u)
        rr = s1b.rref_value("median", u["env"])
        for mapping, H in (("rate", L.trace_to_h(seg, r_ref=rr, s_max=s1b.S_CAP)),
                           ("gain-proportional", s4c.trace_to_h_linear(seg, rr))):
            R = rates(H)
            cv = [R[:, i].std() / R[:, i].mean() for i in range(L.N)]
            q = [np.percentile(R[:, i], 90) / np.percentile(R[:, i], 10) for i in range(L.N)]
            a = [acf1(R[:, i]) for i in range(L.N)]
            rows.append(dict(env=u["env"], test=u["trace_id"], mapping=mapping, frames=len(seg),
                             cv=float(np.mean(cv)), p90_p10=float(np.mean(q)), acf1=float(np.mean(a))))
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "f2_per_trace.csv", index=False)
    S = (T.groupby(["env", "mapping"])
         .agg(traces=("test", "nunique"), cv_med=("cv", "median"), cv_min=("cv", "min"), cv_max=("cv", "max"),
              p90_p10_med=("p90_p10", "median"), acf1_med=("acf1", "median"))
         .reset_index())
    S.to_csv(OUT / "f2_env.csv", index=False)
    return S


def g2():
    import t6
    main = {u["trace_id"] for u in s1b.units_main()}
    rows = []
    for u in t6.units():
        rows.append(dict(env=u["env"], test=u["trace_id"], frames=len(u["rate"]), main=u["trace_id"] in main))
    T = pd.DataFrame(rows)
    S = (T.groupby("env").apply(lambda g: pd.Series(dict(
        traces_all=len(g), hours_all=g.frames.sum() / 3600,
        traces_main=int(g.main.sum()), hours_main=g.frames[g.main].sum() / 3600)), include_groups=False)
        .reset_index())
    S.loc[len(S)] = dict(env="total", traces_all=S.traces_all.sum(), hours_all=S.hours_all.sum(),
                         traces_main=S.traces_main.sum(), hours_main=S.hours_main.sum())
    S.to_csv(OUT / "g2_hours.csv", index=False)
    return S


def f3tab():
    """prereg v1.15a: Delta_T, Delta_S (and d, as a check) for mean delay and mean backlog under the rate mapping,
    from the stored S1b-6 JSON (released, causal, walking); bootstrap seed 12 as the d rows of Table E.9 (A10)."""
    from s1b import boot_cell, pboot
    from s3f_posthoc import delta_by_metric, s6
    D = s6("released").replace({"DRL_frozen": "DRL"})
    D = D[D.csi == "causal"]
    out = []
    for met in ("p95_delay_s", "mean_delay_s", "backlog_norm"):
        parts = []
        for arm in ("T", "S"):
            delta, w = delta_by_metric(D[D.arm == arm], met)
            parts.append(w[["test", "env", "seed"]].assign(**{arm: delta.values}))
        P = parts[0].merge(parts[1], on=["test", "env", "seed"])
        P["d"] = P["T"] - P["S"]
        for q in ("T", "S", "d"):
            m, bs = boot_cell(P, q, seed=12)
            out.append(dict(mapping="rate", metric=met, quantity=q, est=100 * m, lo=100 * np.percentile(bs, 2.5),
                            hi=100 * np.percentile(bs, 97.5), p_boot=pboot(bs)))
    R = pd.DataFrame(out)
    R.to_csv(OUT / "f3_rate_mapping.csv", index=False)
    return R


def main():
    from analyze_t6 import md
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1]
    S = {"f2": f2, "g2": g2, "f3tab": f3tab}[what]()
    txt = f"# S4d {what.upper()} (prereg v1.15)\n\n" + md(S.round(4), False) + "\n"
    (OUT / f"S4D_{what.upper()}.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
