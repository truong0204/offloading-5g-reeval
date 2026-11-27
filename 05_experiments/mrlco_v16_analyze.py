"""prereg v1.6 (S1b-M): analysis of MRLCO on measured UL traces.

    uv run python 05_experiments/mrlco_v16_analyze.py [--allow-partial]

Reads the downloaded outputs of the evaluation kernels h24-mrlco-v16-{const,trace}-s<k>-eval
(05_experiments/results/mrlco/<kernel>/mrlco_results.zip) and writes to 05_experiments/results/mrlco/v16/:
  rows.csv (one row per model x seed x condition), tests.csv, MRLCO_V16_REPORT.md.
Endpoint: latency after the 20th adaptation iteration (Itr 20 of meta_evaluator.py, as in G3), mean over the 100
DAGs of offload_random20_12; Delta = (MRLCO - greedy) / greedy with greedy from the same evaluator run
(task_finish_time_batch, the value G3 used). Primary tests (Holm over 3), stratified bootstrap env -> block -> seed:
  M1  Delta(model const, test trace-scaled)                                    vs 0
  M2  Delta(model const, trace-scaled) - Delta(model const, const 7 Mbps)      vs 0   (paired by seed)
  M3  Delta(model trace, trace-scaled) - Delta(model const, trace-scaled)      vs 0   (paired by seed x block)
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
from s1b import boot_cell, holm, pboot  # noqa: E402

R = H24 / "05_experiments" / "results" / "mrlco"
OUT = R / "v16"
SEEDS = list(range(10))
G3 = {0: 661.3, 1: 653.1, 2: 699.6}       # G3_REPORT.md, Itr 20, const model, const channel
N_BOOT = 10_000


def read_progress(txt):
    lines = txt.replace("latency,", "latency").replace("reward,", "reward").replace("reward, ", "reward").splitlines()
    df = pd.read_csv(io.StringIO("\n".join(lines)))
    df.columns = [c.strip() for c in df.columns]
    lat = [c for c in df.columns if c.lower().startswith("average latency")][0]
    return df.set_index("Itr")[lat]


def read_eval_log(txt):
    g = [float(x) for x in re.findall(r"avg greedy solution:\s+([-\d.eE+]+)", txt)]
    rem = float(re.findall(r"avg all remote solution:\s+([-\d.eE+]+)", txt)[0])
    loc = float(re.findall(r"avg all local solution:\s+([-\d.eE+]+)", txt)[0])
    return dict(greedy=g[1], greedy_ft=g[2], remote=rem, local=loc)


def load(allow_partial):
    man = json.loads((R / "trace_inputs" / "blocks_manifest.json").read_text())
    env_of = {str(m["b"]): m["env"] for m in man["test"]}
    rows, missing = [], []
    for ch in ["const", "trace"]:
        for k in SEEDS:
            z = R / f"h24-mrlco-v16-{ch}-s{k}-eval" / "mrlco_results.zip"
            if not z.exists():
                missing.append(z.parent.name)
                continue
            with zipfile.ZipFile(z) as Z:
                names = Z.namelist()
                for n in [n for n in names if re.search(r"/eval_[a-z_0-9]+\.log$", n)]:
                    cond = re.search(r"/eval_([a-z_0-9]+)\.log$", n).group(1)
                    prog = [p for p in names if p.endswith(f"h24_eval/{cond}/progress.csv")]
                    if not prog:
                        continue
                    lat = read_progress(Z.read(prog[0]).decode())
                    if 20 not in lat.index:
                        continue
                    r = dict(model=ch, seed=k, cond=cond, L0=float(lat.loc[0]), L20=float(lat.loc[20]),
                             **read_eval_log(Z.read(n).decode()))
                    kind, _, b = cond.partition("_b")
                    r.update(kind=kind, block=b if b else "const", env=env_of.get(b, "const"))
                    rows.append(r)
    if missing and not allow_partial:
        raise SystemExit(f"missing {len(missing)} evaluation outputs: {missing[:4]} ... (use --allow-partial)")
    D = pd.DataFrame(rows)
    D["delta"] = (D.L20 - D.greedy) / D.greedy
    D["delta0"] = (D.L0 - D.greedy) / D.greedy
    D["delta_remote"] = (D.L20 - D.remote) / D.remote
    return D, missing


def md(df, fmt="{:.3f}"):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(fmt.format(v) if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


def cell(df, col, seed=0):
    t = df.rename(columns={"block": "test"})[["test", "env", "seed", col]]
    est, bs = boot_cell(t, col, N_BOOT, seed)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(est=est, lo=lo, hi=hi, p=pboot(bs), n=len(df))


def paired(D, a, b, col="delta"):
    """a, b: (model, kind). Rows of a joined to b on seed (and block when both have blocks)."""
    A = D[(D.model == a[0]) & (D.kind == a[1])]
    B = D[(D.model == b[0]) & (D.kind == b[1])]
    on = ["seed"] if b[1] == "const" else ["seed", "block"]
    J = A.merge(B[on + [col]], on=on, suffixes=("", "_b"))
    J["d"] = J[col] - J[col + "_b"]
    return J


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-partial", action="store_true")
    a = ap.parse_args()
    D, missing = load(a.allow_partial)
    OUT.mkdir(parents=True, exist_ok=True)
    D.to_csv(OUT / "rows.csv", index=False)
    sel = lambda m, k: D[(D.model == m) & (D.kind == k)]  # noqa: E731
    tests = []
    prim = [("M1", sel("const", "tr"), "delta"),
            ("M2", paired(D, ("const", "tr"), ("const", "const")), "d"),
            ("M3", paired(D, ("trace", "tr"), ("const", "tr")), "d")]
    sec = [("S_M1_raw", sel("const", "raw"), "delta"),
           ("S_M2_raw", paired(D, ("const", "raw"), ("const", "const")), "d"),
           ("S_M3_raw", paired(D, ("trace", "raw"), ("const", "raw")), "d"),
           ("S_M1_itr0", sel("const", "tr"), "delta0"),
           ("S_M3_itr0", paired(D, ("trace", "tr"), ("const", "tr"), "delta0"), "d"),
           ("S_trace_on_const", paired(D, ("trace", "const"), ("const", "const")), "d"),
           ("S_const_vs_remote_tr", sel("const", "tr"), "delta_remote")]
    for fam, lst in [("primary", prim), ("secondary", sec)]:
        res = []
        for i, (name, df, col) in enumerate(lst):
            if len(df) == 0:
                continue
            res.append(dict(family=fam, test=name, **cell(df, col, seed=i)))
        if res:
            ph = holm(np.array([r["p"] for r in res]))
            for r, h in zip(res, ph):
                r["p_holm"] = float(h)
        tests += res
    T = pd.DataFrame(tests)
    T.to_csv(OUT / "tests.csv", index=False)

    # 2x2 (+ raw column): mean Delta with CI
    grid = []
    for m in ["const", "trace"]:
        for k in ["const", "tr", "raw"]:
            df = sel(m, k)
            if len(df):
                c = cell(df, "delta", seed=7)
                grid.append(dict(train=m, test=k, **c, L20=df.L20.mean(), greedy=df.greedy.mean()))
    G = pd.DataFrame(grid)
    env_tab = (D[D.kind != "const"].groupby(["model", "kind", "env"])[["delta", "L20", "greedy", "remote", "local"]]
               .mean().reset_index())
    rep = D[(D.model == "const") & (D.kind == "const") & (D.seed.isin(G3))][["seed", "L20", "greedy", "remote", "local"]]
    rep = rep.assign(G3_L20=rep.seed.map(G3), diff=lambda x: x.L20 - x.seed.map(G3))
    base_ok = bool(np.allclose(D[D.kind == "const"].greedy, 802.46, atol=0.01)) if (D.kind == "const").any() else None

    f = lambda x: f"{100 * x:+.1f} %"  # noqa: E731
    L = ["# MRLCO trên trace UL đo được (prereg v1.6, S1b-M)", "",
         f"Seed có kết quả: {sorted(D.seed.unique().tolist())}; thiếu: {missing if missing else 'không'}.",
         f"Kiểm baseline điều kiện const (greedy = 802,46 ở mọi lượt): {base_ok}.", "",
         "## Bảng 2x2: Δ = (MRLCO vòng 20 − greedy) / greedy, CI 95 % bootstrap phân tầng env → khối → seed", "",
         "| Train \\ Test | n | Δ | CI 95 % | latency MRLCO (ms) | greedy (ms) |", "|---|---|---|---|---|---|"]
    for r in grid:
        L.append(f"| {r['train']} → {r['test']} | {r['n']} | {f(r['est'])} | [{f(r['lo'])}, {f(r['hi'])}] | "
                 f"{r['L20']:.1f} | {r['greedy']:.1f} |")
    L += ["", "test: const = 7 Mbps hằng (G3); tr = trace đã chuẩn hoá (median train → 7 Mbps); raw = trace Mbps gốc.", "",
          "## Kiểm định", "", "| Họ | Test | n | ước lượng | CI 95 % | p | p Holm |", "|---|---|---|---|---|---|---|"]
    for r in tests:
        L.append(f"| {r['family']} | {r['test']} | {r['n']} | {f(r['est'])} | [{f(r['lo'])}, {f(r['hi'])}] | "
                 f"{r['p']:.4f} | {r['p_holm']:.4f} |")
    L += ["", "## Theo môi trường (trung bình)", "", md(env_tab), "",
          "## Tái lập G3 (model const, kênh const, seed 0–2)", "", md(rep, "{:.1f}"), ""]
    (OUT / "MRLCO_V16_REPORT.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
