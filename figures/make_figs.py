"""Figures of the manuscript, generated only from committed result files (no new runs).

    uv run python figures/make_figs.py        # -> figures/f1_rref.pdf ... f5_pertrace.pdf

F1  Δ_DRL vs R_REF ∈ {25, 50, median, 100}      results/s1b/s1b4_rref.csv (ref = H2, pooled over 23 traces)
F2  Δ_DRL vs block length L ∈ {1, 5, 20, ∞}       results/s1d/l3_tests.csv (walking environments, 13 traces)
F3  p95 vs critic budget B, two normalisation constants          med: results/s1b/s1b2_means.csv + results/s1d/l1_means.csv (CD-budget, H2)
                                                  R_REF 50: results/t6/phase_a2_means.csv + results/s1b/s1b2_means.csv (LEO)
F5  per walking trace: p95 by policy and arm, and d   results/s4c/a5_per_trace.csv
F4  adaptive K per 1 000 frames, every seed       results/s1g/k3 (released = A0, standard Adam = A1, Eq. (28) as printed = A2)
                                                  results/s1f/k3 (paper-stated settings)
Palette: four categorical colours, checked (CVD ΔE ≥ 9.1); identity is
also carried by marker shape and line style, because two slots are below 3:1 contrast on white.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

H24 = Path(__file__).resolve().parents[1]
RES = H24 / "05_experiments" / "results"
OUT = Path(__file__).resolve().parent
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3df"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "lines.linewidth": 2, "lines.markersize": 6, "pdf.fonttype": 42})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)


def f1():
    """A9 (S4c): points with error bars, no connecting line; the per-environment median normalisation is a separate symbol,
    set apart from the numeric R_ref values."""
    d = pd.read_csv(RES / "s1b" / "s1b4_rref.csv")
    d = d[(d.ref == "H2") & d.env.isna()].set_index("rref")
    fig, ax = plt.subplots(figsize=(3.6, 2.5))
    num = d.loc[["25", "50", "100"]]
    x = np.array([0, 1, 2])
    ax.errorbar(x, 100 * num.delta, yerr=[100 * (num.delta - num.ci_lo), 100 * (num.ci_hi - num.delta)], color=C[0],
                marker="o", linestyle="none", capsize=3, linewidth=1.5)
    med = d.loc["median"]
    ax.errorbar([3.4], [100 * med.delta], yerr=[[100 * (med.delta - med.ci_lo)], [100 * (med.ci_hi - med.delta)]],
                color=C[1], marker="D", linestyle="none", capsize=3, linewidth=1.5)
    ax.axvline(2.7, color=GRID, linewidth=1.2)
    ax.set_xticks([0, 1, 2, 3.4], ["25", "50\n(pre-specified)", "100", "environment\nmedian\n(headline)"])
    ax.set_xlim(-0.5, 3.9)
    ax.set_xlabel(r"$R_{\mathrm{ref}}$ (Mbit/s)")
    ax.set_ylabel(r"$\Delta_{\mathrm{DRL}}$ vs H2, p95 (%)")
    ax.axhline(0, color=MUTED, linewidth=0.8)
    save(fig, "f1_rref")


def f5():
    """A5 (S4c, prereg v1.14): per walking trace, p95 (mean over 10 seeds) of LyDROO and H2 on intact (T) and shuffled (S)
    arms, and the trace's d; released settings, one-frame-old channel state. results/s4c/a5_per_trace.csv.
    S4d: right panel adds the trace's d under the gain-proportional mapping (B4, results/s4c/b4_per_trace.csv).
    S4e: and under the rate mapping at the lower load (B3, results/s4c/b3_per_trace.csv)."""
    d = pd.read_csv(RES / "s4c" / "a5_per_trace.csv").sort_values(["env", "test"]).reset_index(drop=True)
    def short(e, t):
        parts = t.split("_")
        tail = "_".join(parts[-2:]) if parts[-1].startswith("s") and parts[-1][1:].isdigit() else parts[-1]
        return ("E1 " if e.startswith("E1") else "E3 ") + tail.replace("_", " ")
    lab = [short(e, t) for e, t in zip(d.env, d.test)]
    y = np.arange(len(d))[::-1]
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.8, 3.7), sharey=True, gridspec_kw={"width_ratios": [2.2, 1]})
    for pol, col, mk, name in (("DRL_frozen", C[0], "o", "LyDROO"), ("H2", C[1], "s", "H2")):
        a.scatter(d[f"{pol}_T"], y + 0.12, color=col, marker=mk, s=26, label=f"{name}, intact (T)", zorder=3)
        a.scatter(d[f"{pol}_S"], y - 0.12, facecolors="white", edgecolors=col, marker=mk, s=26, linewidths=1.3,
                  label=f"{name}, shuffled (S)", zorder=3)
    a.set_xscale("log")
    a.set_xticks([10, 20, 50, 100, 200], ["10", "20", "50", "100", "200"])
    a.minorticks_off()
    a.set_xlabel("p95 delay (s), mean over seeds")
    a.set_yticks(y, lab, fontsize=7.5)
    g = pd.read_csv(RES / "s4c" / "b4_per_trace.csv")[["env", "test", "d"]].rename(columns={"d": "d_gain"})
    d = d.merge(g, on=["env", "test"], how="left")       # S4d: B4 per-trace d (gain-proportional mapping)
    l3 = pd.read_csv(RES / "s4c" / "b3_per_trace.csv")[["env", "test", "d"]].rename(columns={"d": "d_load"})
    d = d.merge(l3, on=["env", "test"], how="left")      # S4e: B3 per-trace d (rate mapping, lower load)
    b.scatter(d.d_pp, y + 0.2, color=INK, marker="o", s=22, zorder=3, label="$d$, rate mapping, original load")
    b.scatter(d.d_gain, y, facecolors="white", edgecolors=INK, marker="D", s=20, linewidths=1.2, zorder=3,
              label="$d$, gain-proportional, original load")
    b.scatter(d.d_load, y - 0.2, color=MUTED, marker="^", s=24, zorder=3, label="$d$, rate mapping, lower load")
    b.axvline(0, color=MUTED, linewidth=0.8)
    b.set_xlabel("$d$ (pp)")
    h, l = a.get_legend_handles_labels()
    h2, l2 = b.get_legend_handles_labels()
    fig.legend(h + h2, l + l2, loc="lower center", ncol=3, fontsize=7)
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(OUT / "f5_pertrace.pdf")
    fig.savefig(OUT / "f5_pertrace.png", dpi=200)
    plt.close(fig)


def f2():
    d = pd.read_csv(RES / "s1d" / "l3_tests.csv")
    Ls = ["L1", "L5", "L20", "Linf"]
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    for i, (csi, lab, m, ls) in enumerate([("causal", "one frame old", "o", "-"), ("genie", "current", "s", "--")]):
        r = d[(d.csi == csi)].set_index("quantity").loc[[f"delta_{L}" for L in Ls]]
        ax.errorbar(x + (i - 0.5) * 0.08, 100 * r.est, yerr=[100 * (r.est - r.ci_lo), 100 * (r.ci_hi - r.est)], color=C[i],
                    marker=m, linestyle=ls, capsize=3, label=f"channel state {lab}")
    ax.set_xticks(x, ["1", "5", "20", r"$\infty$ (intact)"])
    ax.set_xlabel("block length $L$ (frames)")
    ax.set_ylabel(r"$\Delta_{\mathrm{DRL}}$ vs H2, p95 (%)")
    ax.legend(loc="lower right", fontsize=7.5)
    save(fig, "f2_block")


def f3():
    m = pd.read_csv(RES / "s1b" / "s1b2_means.csv")
    l1 = pd.read_csv(RES / "s1d" / "l1_means.csv")
    l1 = l1[l1.N == 10].set_index("key").p95
    a2 = pd.read_csv(RES / "t6" / "phase_a2_means.csv").set_index("policy")
    B = [2, 4, 10, 20]
    v116 = pd.read_csv(RES / "s1d" / "l1_v116_means.csv").set_index("budget").p95   # S4i: CD-budget B = 2, 4 (prereg v1.16)
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.9), sharey=True)   # S4i: panel spans 65.5 and 77.9 s (16 % apart) -> shared axis
    for ax, mp, title in ((axes[0], "med", "median normalisation"), (axes[1], "r50", r"$R_{\mathrm{ref}} = 50$ Mbit/s")):
        leo = m[(m.protocol == "LEO") & (m["map"] == mp)].set_index("budget").loc[B]
        st, un = leo["DRL-trained"], leo["DRL-untrained"]
        if mp == "med":
            cdB = B
            cd = [v116[2], v116[4]] + [l1[f"CD-budget_B{b}"] for b in (10, 20)]
            h2 = l1["H2"]
        else:
            cdB = B
            cd = [a2.loc["CD-budget", str(b)] for b in B]
            h2 = a2.loc["H2-full", "30"]
        ax.plot(B, st.values, color=C[0], marker="o", label="trained (ST)")
        ax.plot(B, leo.p95.values, color=C[1], marker="s", linestyle="--", label="trained elsewhere (LEO)")
        ax.plot(B, un.values, color=C[2], marker="^", linestyle=":", label="untrained")
        ax.plot(cdB, cd, color=C[3], marker="D", linestyle="-.", label="CD-budget")
        ax.axhline(h2, color=MUTED, linewidth=1, linestyle=(0, (1, 2)))
        ax.annotate("H2 (about 30 calls)", (2, h2), xytext=(0, 3), textcoords="offset points", color=MUTED, fontsize=7.5)
        ax.set_xscale("log")
        ax.set_xticks(B, [str(b) for b in B])
        ax.minorticks_off()
        ax.set_xlabel("critic calls per frame $B$")
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("mean p95 delay (s)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=4, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "f3_budget.pdf")
    fig.savefig(OUT / "f3_budget.png", dpi=200)
    plt.close(fig)


def f4():
    arms = [("released", RES / "s1g" / "k3", "A0"), ("paper-stated", RES / "s1f" / "k3", "paper"),
            ("standard Adam", RES / "s1g" / "k3", "A1"), ("Eq. (28) as printed", RES / "s1g" / "k3", "A2")]
    styles = ["-", "--", ":", "-."]
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.0))
    for ax, N in zip(axes, (10, 30)):
        for i, (lab, d, pre) in enumerate(arms):
            for s in range(5):
                r = json.loads((d / f"{pre}_N{N}_s{s}.json").read_text())
                k = np.array(r["K_by_1000"])
                ax.plot(np.arange(len(k)) + 0.5, k, color=C[i], linestyle=styles[i], linewidth=1.2, alpha=0.85,
                        label=lab if s == 0 else None)
        ax.set_ylim(0, N + 1)
        ax.axhline(5, color=MUTED, linewidth=0.8, linestyle=(0, (1, 2)))
        ax.set_xlabel("frame (thousands)")
        ax.set_title(f"$N = {N}$", fontsize=9, color=INK)
    axes[0].set_ylabel("$K$ (mean per 1 000 frames)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=4, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "f4_ktraj.pdf")
    fig.savefig(OUT / "f4_ktraj.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    for f in (f1, f2, f3, f4, f5):
        f()
        print("done", f.__name__)
