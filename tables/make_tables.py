"""Regenerate the manuscript tables (and the numbers quoted in the text next to them) from 05_experiments/results/.
No experiment is re-run. Output: tables/tables.md (also printed).

    uv run python tables/make_tables.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "05_experiments" / "results"


def pct(x, lo=None, hi=None, sign=True):
    f = (lambda v: f"{100 * v:+.1f}") if sign else (lambda v: f"{100 * v:.1f}")
    return f(x) + ("" if lo is None else f" [{100 * lo:.1f}, {100 * hi:.1f}]")


def t_g3():
    r = pd.read_csv(RES / "repro_summary.csv")
    q = r[r.policy == "DROO"].Qhat
    ly = r[r.policy == "LyDROO"]
    return ["## Table 1 (reproduction)", "",
            f"DROO normalised rate Q̂: mean {q.mean():.5f}, SD {q.std():.5f}, n = {len(q)} seeds",
            f"LyDROO: {len(ly)} seeds; power {ly.power_W.mean():.4f} W, rate/WD {ly.rate_per_WD.mean():.3f}, "
            f"queue slope {ly.queue_slope_Mb_per_frame.mean():.4f} Mb/frame",
            "MRLCO: see 05_experiments/results/mrlco/G3_REPORT.md (671.3 vs 802.46 ms)", ""]


def t_k1():
    d = pd.read_csv(RES / "s1g" / "k1_paper_k1.csv")
    L = ["## Table 3 (K1, original i.i.d. channel, N = 10; Δ p95 vs H2, %)", "",
         "| channel state | test-time learning | paper-stated | released |", "|---|---|---|---|"]
    for csi, lab in (("genie", "current"), ("causal", "one frame old")):
        for drl, tl in (("DRL_frozen", "frozen"), ("DRL_learn", "continues")):
            r = d[(d.csi == csi) & (d.drl == drl)].iloc[0]
            L.append(f"| {lab} | {tl} | {pct(r.delta, r.ci_lo, r.ci_hi)} | {pct(r.delta_s1b1, r.ci_lo_s1b1, r.ci_hi_s1b1)} |")
    return L + [""]


def t_trace():
    r = pd.read_csv(RES / "s1b" / "s1b4_rref.csv")
    r = r[(r.ref == "H2") & r.env.isna()].set_index("rref")
    L = ["## Section 6.2 (headline and R_ref sensitivity; causal, ST, released)", ""]
    for k in ("median", "50", "25", "100"):
        L.append(f"R_ref = {k}: Δ = {pct(r.loc[k, 'delta'], r.loc[k, 'ci_lo'], r.loc[k, 'ci_hi'])}")
    e = pd.read_csv(RES / "s1b" / "s1b6_env_means.csv")
    e = e[(e.csi == "causal") & (e.arm == "T")]
    L.append("by environment (median): " + ", ".join(f"{x.env} {pct(x.delta)}" for x in e.itertuples()))
    return L + [""]


def t_k2():
    a = pd.read_csv(RES / "s1b" / "s1b6_tests.csv").query("csi == 'causal' and stratum == 'dynamic'").iloc[0]
    b = pd.read_csv(RES / "s1h" / "s1h_tests.csv").iloc[0]
    c = pd.read_csv(RES / "s1f" / "p3_stable.csv").query("subset == 'stable' and csi == 'causal' and stratum == 'dynamic'").iloc[0]
    L = ["## Table 4 (K2, walking environments, one-frame-old channel state)", "",
         "| training settings | Δ_T (%) | Δ_S (%) | d (pp) |", "|---|---|---|---|"]
    for lab, r in (("released", a), ("paper-stated", b), (f"released, stable traces ({int(c.n_traces)})", c)):
        L.append(f"| {lab} | {pct(r.T_est, r.T_lo, r.T_hi)} | {pct(r.S_est, r.S_lo, r.S_hi)} | {pct(r.d_est, r.d_lo, r.d_hi)} |")
    t = pd.read_csv(RES / "s1b" / "s1b6_tests.csv")
    for _, r in t.iterrows():
        L.append(f"S1b-6 {r.csi} {r.stratum}: d = {pct(r.d_est, r.d_lo, r.d_hi)}, Holm p = {r.p_holm:.4f}")
    l3 = pd.read_csv(RES / "s1d" / "l3_tests.csv")
    for csi in ("causal", "genie"):
        q = l3[l3.csi == csi].set_index("quantity")
        L.append(f"block shuffle ({csi}): " + ", ".join(f"{k} {pct(q.loc[k, 'est'], q.loc[k, 'ci_lo'], q.loc[k, 'ci_hi'])}"
                                                      for k in ("delta_L1", "delta_L5", "delta_L20", "delta_Linf", "slope")))
    return L + [""]


def t_a2():
    m = pd.read_csv(RES / "s1b" / "s1b2_means.csv")
    m = m[(m["map"] == "med") & (m.protocol == "LEO")].set_index("budget")
    l1 = pd.read_csv(RES / "s1d" / "l1_means.csv").query("N == 10").set_index("key").p95
    L = ["## Table 6 (mean p95 delay, s; N = 10, ST, one-frame-old, median normalisation)", "",
         "| B | trained (ST) | trained elsewhere (LEO) | untrained | CD-budget |", "|---|---|---|---|---|"]
    for B in (2, 4, 10, 20):
        cd = f"{l1[f'CD-budget_B{B}']:.1f}" if f"CD-budget_B{B}" in l1 else "--"
        L.append(f"| {B} | {m.loc[B, 'DRL-trained']:.1f} | {m.loc[B, 'p95']:.1f} | {m.loc[B, 'DRL-untrained']:.1f} | {cd} |")
    L.append(f"| H2 | | | | {l1['H2']:.1f} |")
    t = pd.read_csv(RES / "s1b" / "s1b2_tests.csv")
    L.append("S1b-2 paired tests (text of 6.4): " + "; ".join(
        f"{r['map']} {r.test} {pct(r.delta, r.ci_lo, r.ci_hi)}" for _, r in t.iterrows()))
    a2 = pd.read_csv(RES / "t6" / "phase_a2_tests.csv")
    L.append("Phase A2 paired tests (R_ref = 50): " + "; ".join(f"{r.test} {pct(r.delta_mean, r.ci_lo, r.ci_hi)}" for _, r in a2.iterrows()))
    l1t = pd.read_csv(RES / "s1d" / "l1_tests.csv")
    L.append("L1 paired tests (median): " + "; ".join(f"N={r.N} {r.test} {pct(r.delta, r.ci_lo, r.ci_hi)}" for _, r in l1t.iterrows()))
    return L + [""]


def t_k3():
    s = pd.read_csv(RES / "s1g" / "k3_summary.csv").set_index(["arm", "N"])
    v = pd.read_csv(RES / "s1f" / "k3_verdict.csv").query("cfg == 'paper' and mark == '30k'").set_index("N")
    L = ["## Table 7 (adaptive K, released script, 30 000 frames, last 2 000 frames, 5 seeds)", "",
         "| N | variant | K [min, max] | top-1 (%) | ΣQ | ms/frame (sequential, seed 0) |", "|---|---|---|---|---|---|"]
    for N in (30, 10):
        rows = [("released", s.loc[("A0", N)], "A0"), ("paper-stated settings", v.loc[N], None),
                ("standard Adam", s.loc[("A1", N)], "A1"), ("Eq. (28) as printed", s.loc[("A2", N)], "A2")]
        for lab, r, arm in rows:
            K, lo, hi = (r.K, r.K_min, r.K_max) if arm else (r.K_mean, r.K_min, r.K_max)
            ms = "n/m"
            if arm:
                f = RES / "s1g" / "timing" / f"{arm}_N{N}_s0.json"
                ms = f"{json.loads(f.read_text())['frame_ms_mean_30k']:.1f}"
            L.append(f"| {N} | {lab} | {K:.2f} [{lo:.2f}, {hi:.2f}] | {100 * r.top1:.1f} | {r.Q:.1f} | {ms} |")
    a3 = s.loc[("A0", 30)]
    L.append(f"regret A0 N=30: median {100 * a3.reg50:.1f} %, p95 {100 * a3.reg95:.1f} %, zero-regret frames {100 * a3.reg0:.1f} %")
    return L + [""]


def t_e9():
    """Table E.9. p95 column from the sources of Tables 3-4 and Sections 6.2-6.3 (one interval per quantity in the
    paper); the other columns from the post hoc results (results/s3f/, amendment v1.12, a different bootstrap seed)."""
    b3 = pd.read_csv(RES / "s3f" / "b3_secondary_metrics.csv")
    k1 = pd.read_csv(RES / "s1g" / "k1_paper_k1.csv")
    s4 = pd.read_csv(RES / "s1b" / "s1b4_rref.csv").query("rref == 'median' and ref == 'H2'")
    s4 = s4[s4.env.isna()].iloc[0]
    s6 = pd.read_csv(RES / "s1b" / "s1b6_tests.csv").query("stratum == 'dynamic'").set_index("csi")
    sh = pd.read_csv(RES / "s1h" / "s1h_tests.csv").iloc[0]

    def k1row(csi, released):
        r = k1[(k1.csi == csi) & (k1.drl == "DRL_frozen")].iloc[0]
        return (r.delta_s1b1, r.ci_lo_s1b1, r.ci_hi_s1b1) if released else (r.delta, r.ci_lo, r.ci_hi)
    rows = [("Original channel, released, current (%)", "Table 3 released genie DRL_frozen", k1row("genie", True)),
            ("Original channel, released, one frame old (%)", "Table 3 released causal DRL_frozen", k1row("causal", True)),
            ("Original channel, paper-stated, current (%)", "Table 3 paper genie DRL_frozen", k1row("genie", False)),
            ("Original channel, paper-stated, one frame old (%)", "Table 3 paper causal DRL_frozen", k1row("causal", False)),
            ("Traces, headline (%)", "headline (S1b-4 median, causal, ST, 23 traces)", (s4.delta, s4.ci_lo, s4.ci_hi)),
            ("d, released, one frame old (pp)", "Table 4 d released causal", (s6.loc["causal", "d_est"], s6.loc["causal", "d_lo"], s6.loc["causal", "d_hi"])),
            ("d, paper-stated, one frame old (pp)", "Table 4 d paper causal", (sh.d_est, sh.d_lo, sh.d_hi)),
            ("d, released, current (pp)", "Table 4 d released genie", (s6.loc["genie", "d_est"], s6.loc["genie", "d_lo"], s6.loc["genie", "d_hi"]))]
    L = ["## Table E.9 (secondary metrics; LyDROO vs H2, % or pp; processed data < 0: LyDROO processes less)", "",
         "| row | p95 delay | mean delay | mean backlog | processed data |", "|---|---|---|---|---|"]
    for lab, item, p95 in rows:
        cells = [pct(*p95, sign=False)]
        for met in ("mean delay", "mean backlog", "computation rate"):
            r = b3[(b3["item"] == item) & (b3.metric == met)].iloc[0]
            cells.append(pct(r.est, r.lo, r.hi, sign=False))
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    return L + ["", "p95 column: sources of Tables 3-4 and Sections 6.2-6.3; other columns: results/s3f/ (post hoc, v1.12).", ""]


def main():
    L = ["# Manuscript tables regenerated from 05_experiments/results/", ""]
    for f in (t_g3, t_k1, t_trace, t_k2, t_a2, t_k3, t_e9):
        L += f()
    out = Path(__file__).with_name("tables.md")
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
