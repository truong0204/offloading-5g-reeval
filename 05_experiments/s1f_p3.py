"""S1f P3 (DECISIONS_S2e §2 P3; post hoc, descriptive): S1b-6 contrast and the main number on the queue-stable trace subset.

    uv run python 05_experiments/s1f_p3.py

Stable set = traces with stable == True in results/s1e/stab_summary.csv at the main operating point (N = 10, lambda_i = 3),
which was computed on the train half only (H2, 10 000 frames), so the label uses no test-segment data.
Same per-job JSON, same Delta definition, same boot_cell / seeds as s1b.analyze6(); the full-set rows must reproduce
results/s1b/s1b6_tests.csv exactly (checked below). No Holm: this is not a preregistered test.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
from s1b import DYNAMIC, OUT, STATIC, boot_cell, pboot  # noqa: E402

RES = H24 / "05_experiments" / "results"
DST = RES / "s1f"


def load():
    rows = []
    for f in (OUT / "s1b6").glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], arm=r["arm"], **x))
    D = pd.DataFrame(rows)
    W = D.pivot_table(index=["test", "env", "seed", "csi", "arm"], columns="policy", values="p95_delay_s").reset_index()
    W["delta"] = (W.DRL_frozen - W.H2) / W.H2
    P = W.pivot_table(index=["test", "env", "seed", "csi"], columns="arm", values="delta").reset_index()
    P["d"] = P["T"] - P["S"]
    return P


def table(P, subset_name, keep):
    strata = {"pooled": None, "dynamic": DYNAMIC, "static": STATIC}
    out = []
    for k, csi in enumerate(["causal", "genie"]):
        for j, (name, envs) in enumerate(strata.items()):
            d = P[P.csi == csi] if envs is None else P[(P.csi == csi) & P.env.isin(envs)]
            d = d[d.test.isin(keep)]
            r = dict(subset=subset_name, csi=csi, stratum=name, n_traces=d.test.nunique(), n_seeds=d.seed.nunique())
            if r["n_traces"] < 2:
                out.append(r)
                continue
            for col in ["T", "S", "d"]:
                m, bs = boot_cell(d, col, seed=100 * k + 10 * j + ["T", "S", "d"].index(col))
                r.update({f"{col}_est": m, f"{col}_lo": np.percentile(bs, 2.5), f"{col}_hi": np.percentile(bs, 97.5)})
                if col == "d":
                    r["p_boot"] = pboot(bs)
            out.append(r)
    return pd.DataFrame(out)


def main():
    P = load()
    st = pd.read_csv(RES / "s1e" / "stab_summary.csv")
    st = st[(st.N == 10) & (st.lam_i == 3.0)]
    stable = set(st[st.stable].test)
    allt = set(P.test)
    assert stable <= allt, stable - allt
    R = pd.concat([table(P, "all", allt), table(P, "stable", stable)], ignore_index=True)
    # reproduction check against the committed S1b-6 table
    ref = pd.read_csv(RES / "s1b" / "s1b6_tests.csv")
    a = R[R.subset == "all"].merge(ref, on=["csi", "stratum"], suffixes=("", "_ref"))
    dev = max(np.abs(a[f"{c}_est"] - a[f"{c}_est_ref"]).max() for c in ["T", "S", "d"])
    DST.mkdir(parents=True, exist_ok=True)
    R.to_csv(DST / "p3_stable.csv", index=False)
    unstable = st[~st.stable][["test", "env", "r"]].sort_values(["env", "test"])

    def f(r, c):
        if pd.isna(r.get(f"{c}_est")):
            return "–"
        return f"{100 * r[f'{c}_est']:+.1f} [{100 * r[f'{c}_lo']:+.1f}; {100 * r[f'{c}_hi']:+.1f}]"

    lines = ["# S1f P3: S1b-6 on the queue-stable trace subset (post hoc, descriptive)", "",
             "DECISIONS_S2e §2 P3. Stable = gate A of S1e at N = 10, λ_i = 3 (H2 on the train half, 10 000 frames, "
             "r = mean backlog [7500, 10000) / [5000, 7500) ≤ 1.25); the label uses no test data. Same per-job JSON, Δ, "
             "bootstrap and seeds as S1b-6. **Not preregistered; no Holm; descriptive only.**", "",
             f"Reproduction of the committed S1b-6 table on the full set: max |Δ estimate| = {dev:.2e}.", "",
             f"Stable traces: {len(stable)}/{len(st)} (E1 {len(stable & set(st[st.env == 'E1_Verizon_walk'].test))}/8, "
             f"E3 {len(stable & set(st[st.env == 'E3_TMoNSA_walk'].test))}/5, "
             f"E4 {len(stable & set(st[st.env == 'E4_private_static'].test))}/10).", "",
             "| set | CSI | stratum | traces | Δ_T (%) | Δ_S (%) | d = T − S (pp) | p boot |", "|---|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        p = "–" if pd.isna(r.get("p_boot")) else f"{r['p_boot']:.4f}"
        lines.append(f"| {r.subset} | {r.csi} | {r.stratum} | {r.n_traces} | {f(r, 'T')} | {f(r, 'S')} | {f(r, 'd')} | {p} |")
    lines += ["", "Δ_T causal pooled is the main number of S1b-4 / S1b-6 (+23.1 % on the full set).", "",
              "Unstable traces (r > 1.25):", "", "| trace | env | r |", "|---|---|---|"]
    lines += [f"| {t.test} | {t.env} | {t.r:.3f} |" for t in unstable.itertuples()]
    (DST / "P3_REPORT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
