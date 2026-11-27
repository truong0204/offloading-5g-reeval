"""S1g (prereg v1.10, DECISIONS_S2f §2): why does K not shrink?  Original i.i.d. channel except the conditional S1b-6 run.

    uv run python 05_experiments/s1g.py k3      [workers]   # arms A0-A3 (35 runs)  -> results/s1g/k3/
    uv run python 05_experiments/s1g.py k1      [workers]   # K1 with the 'paper' actor (+ 1 reproduction job)  -> results/s1g/k1_paper/
    uv run python 05_experiments/s1g.py timing              # sequential, one process: 7 runs  -> results/s1g/timing/
    uv run python 05_experiments/s1g.py k1a1    [workers]   # CONDITIONAL (G-a): K1 with the A1 actor  -> results/s1g/k1_a1/
    uv run python 05_experiments/s1g.py s6a1    [workers]   # CONDITIONAL (G-a and K1 moved): S1b-6 dynamic tier, A1 actor
    uv run python 05_experiments/s1g.py analyze

Actor variants (patches of the ORIGINAL LyDROO MemoryDNN class, in memory only):
  code    : as released.
  adamfix : learn() identical except Adam betas (0.9, 0.999) and ONE optimizer kept across learn() calls
            (released: betas (0.09, 0.999), optimizer re-created at every call). Same RNG consumption.
  paper   : hidden 120/80, delta_T = 10, |S_t| = 32, training only after > q/2 = 512 samples (as S1f 'paper').
K rule: released (+2) except arms A2/A3, which use eq. (28) as printed (+1): `K = min(max_k, N)` with max_k = max m* + 1.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
SRC = H24 / "04_code" / "third_party" / "LyDROO" / "LyDROO.py"
OUT = H24 / "05_experiments" / "results" / "s1g"
N_FRAMES, MARK, LAST, LOAD = 30_000, 10_000, 2_000, 30.0
SEEDS5 = range(5)
ARMS = {"A0": dict(adamfix=False, eq28=False), "A1": dict(adamfix=True, eq28=False),
        "A2": dict(adamfix=False, eq28=True), "A3": dict(adamfix=True, eq28=True)}
ARM_N = {"A0": (10, 30), "A1": (10, 30), "A2": (10, 30), "A3": (30,)}
TIMING = [("A0", 30), ("A1", 30), ("A2", 30), ("A3", 30), ("A0", 10), ("A1", 10), ("A2", 10)]


# ------------------------------------------------------------------ actor patches
def patch_memory(variant):
    sys.path.insert(0, str(SRC.parent))
    import memory
    import torch
    import torch.nn as nn
    import torch.optim as optim
    M = memory.MemoryDNN
    if not hasattr(M, "_orig_learn"):
        M._orig_learn = M.learn
    if variant == "code":
        M.learn = M._orig_learn
    elif variant == "paper":
        def learn(self):
            if self.memory_counter - 1 > self.memory_size // 2:
                M._orig_learn(self)
        M.learn = learn
    elif variant == "adamfix":
        def learn(self):
            if self.memory_counter > self.memory_size:
                sample_index = np.random.choice(self.memory_size, size=self.batch_size)
            else:
                sample_index = np.random.choice(self.memory_counter, size=self.batch_size)
            batch_memory = self.memory[sample_index, :]
            h_train = torch.Tensor(batch_memory[:, 0: self.net[0]])
            m_train = torch.Tensor(batch_memory[:, self.net[0]:])
            if getattr(self, "_opt", None) is None:
                self._opt = optim.Adam(self.model.parameters(), lr=self.lr, betas=(0.9, 0.999), weight_decay=0.0001)
            criterion = nn.BCELoss()
            self.model.train()
            self._opt.zero_grad()
            loss = criterion(self.model(h_train), m_train)
            loss.backward()
            self._opt.step()
            self.cost = loss.item()
            assert self.cost > 0
            self.cost_his.append(self.cost)
        M.learn = learn
    else:
        raise ValueError(variant)
    return memory


# ------------------------------------------------------------------ K arms on the original LyDROO.py
def subs(arm, N, n):
    from s1f_k3 import subs as s1f_subs
    s = s1f_subs("code", N, n)
    s.append(("        k_idx_his.append(np.argmax(v_list))\n",
              "        k_idx_his.append(np.argmax(v_list))\n        _V0_his.append(v_list[0]); _VB_his.append(max(v_list))\n"))
    if ARMS[arm]["eq28"]:
        s.append(("            K = min(max_k +1, N)", "            K = min(max_k, N)"))
    return s


def run_k(arm, N, seed, n=N_FRAMES, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import torch
    torch.set_num_threads(1)
    src = SRC.read_text()
    for a, b in subs(arm, N, n):
        assert src.count(a) == 1, (arm, a)
        src = src.replace(a, b)
    patch_memory("adamfix" if ARMS[arm]["adamfix"] else "code")
    torch.manual_seed(seed)
    np.random.seed(seed)
    g = {"__name__": "__main__", "__file__": str(SRC), "_K_his": [], "_T_his": [], "_V0_his": [], "_VB_his": [],
         "_pc": time.perf_counter}
    t0 = time.time()
    exec(compile(src, str(SRC), "exec"), g)
    wall = time.time() - t0
    Ks, T, k = np.array(g["_K_his"]), np.array(g["_T_his"]), np.array(g["k_idx_his"])
    v0, vb = np.array(g["_V0_his"]), np.array(g["_VB_his"])
    assert len(Ks) == len(T) == len(k) == len(v0) == n
    ms = k % Ks
    reg = (vb - v0) / np.maximum(np.abs(vb), 1e-12)          # relative regret of candidate 0 vs best of the 2K candidates
    cost = np.array(g["mem"].cost_his)
    Q = g["Q"].sum(1)
    rate = g["rate"].sum(1)
    wrate = (g["rate"] * np.asarray(g["w"])).sum(1)

    def win(a, end):
        return a[max(0, end - LAST):end]
    r = dict(arm=arm, N=N, seed=seed, n=n, load=LOAD, wall_s=wall, torch_threads=torch.get_num_threads(), n_learn=len(cost))
    for tag, end in (("10k", min(MARK, n)), ("30k", n)):
        r[f"K_mean_{tag}"] = float(win(Ks, end).mean())
        r[f"top1_{tag}"] = float((win(ms, end) == 0).mean())
        r[f"frame_ms_mean_{tag}"] = float(win(T, end).mean() * 1e3)
        r[f"frame_ms_p50_{tag}"] = float(np.median(win(T, end)) * 1e3)
        r[f"Q_mean_{tag}"] = float(win(Q, end).mean())
        r[f"rate_mean_{tag}"] = float(win(rate, end).mean())
        r[f"wrate_mean_{tag}"] = float(win(wrate, end).mean())
        rg = win(reg, end)
        r[f"regret_p50_{tag}"] = float(np.median(rg))
        r[f"regret_p95_{tag}"] = float(np.percentile(rg, 95))
        r[f"regret_mean_{tag}"] = float(rg.mean())
        r[f"regret_zero_{tag}"] = float((rg <= 1e-12).mean())
        r[f"cand0_best_{tag}"] = float((win(k, end) == 0).mean())
    r["K_by_1000"] = [float(Ks[i:i + 1000].mean()) for i in range(0, n, 1000)]
    r["top1_by_1000"] = [float((ms[i:i + 1000] == 0).mean()) for i in range(0, n, 1000)]
    r["regret_p50_by_1000"] = [float(np.median(reg[i:i + 1000])) for i in range(0, n, 1000)]
    r["frame_ms_by_1000"] = [float(T[i:i + 1000].mean() * 1e3) for i in range(0, n, 1000)]
    r["loss_by_10pct"] = [float(c.mean()) for c in np.array_split(cost, 10)] if len(cost) >= 10 else []
    out = Path(out) if out else OUT / "k3" / f"{arm}_N{N}_s{seed}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r))
    print("DONE", out.name, f"{wall:.0f}s", flush=True)
    return r


def _sub(args):
    sub, arm, N, seed, out = args
    if Path(out).exists():
        return Path(out).name, 0
    p = subprocess.run([sys.executable, __file__, sub, arm, str(N), str(seed), str(out)], capture_output=True, text=True)
    if p.returncode:
        Path(str(out) + ".err").write_text(p.stdout[-3000:] + p.stderr[-5000:])
    return Path(out).name, p.returncode


def pool(jobs, workers):
    with ProcessPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(_sub, j) for j in jobs]):
            name, rc = f.result()
            print(time.strftime("%H:%M"), "OK" if rc == 0 else f"FAIL rc={rc}", name, flush=True)


def k3_jobs():
    jobs = [("runk", a, N, s, OUT / "k3" / f"{a}_N{N}_s{s}.json") for a in ARMS for N in ARM_N[a] for s in SEEDS5]
    return sorted(jobs, key=lambda j: -j[2])                     # N = 30 first


# ------------------------------------------------------------------ K1 (S1b-1 IID arm) with another actor
def k1_job(variant, seed, csi, out):
    """S1b-1 job_iid with the actor variant, DRL rows only; H2 rows copied from the S1b-1 job (identical: H2 does not
    depend on the actor, same windows and RNG)."""
    import s1b
    L = s1b.L
    memory = patch_memory(variant)
    if variant == "paper":
        def new_actor(seed):
            import torch
            torch.manual_seed(seed)
            np.random.seed(seed)
            return memory.MemoryDNN(net=[L.N * 3, 120, 80, L.N], learning_rate=0.01, training_interval=10, batch_size=32,
                                    memory_size=1024)
        L.new_actor = new_actor
    t0 = time.time()
    mem = s1b.train_actor(L.iid_rician_h(s1b.TRAIN_FRAMES + 1, np.random.default_rng(30_000 + seed)), seed, csi)
    ref = s1b.load("s1b1/iid", f"iid__{seed}__{csi}")
    rows = []
    for k, tid, n in s1b.iid_windows():
        H = L.iid_rician_h(n, np.random.default_rng(40_000 + k))
        rows.append(dict(window=k, paired_trace=tid, policy="DRL_frozen", **s1b.drl_eval(mem, H, seed, csi, False)))
        rows.append(dict(window=k, paired_trace=tid, policy="DRL_learn", **s1b.drl_eval(mem, H, seed, csi, True)))
        rows += [dict(x, source="s1b1") for x in ref["rows"] if x["window"] == k and x["policy"] == "H2"]
    r = dict(channel="IID", seed=seed, csi=csi, variant=variant, rows=rows, wall_s=time.time() - t0)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(r))
    print("DONE", Path(out).name, flush=True)


def k1_jobs(variant, part):
    jobs = [("runk1", variant, 0, s, OUT / part / f"iid__{s}__{c}.json") for s in range(10) for c in ("genie", "causal")]
    if variant == "paper":            # reproduction check of the pipeline: released actor, seed 0, genie
        jobs.append(("runk1", "code", 0, 0, OUT / "k1_code_check" / "iid__0__genie.json"))
    return jobs


# ------------------------------------------------------------------ conditional: S1b-6 dynamic tier with the A1 actor
def s6_job(tid, seed, csi, arm, out):
    import s1b
    patch_memory("adamfix")
    r = s1b.job_s6(tid, seed, csi, arm)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(r))


def s6_jobs():
    import s1b
    return [("runs6", f"{u['trace_id']}|{s}|{c}", arm, 0, OUT / "s1b6_a1" / f"{u['trace_id']}__{s}__{c}__{arm}.json")
            for u in s1b.units_main() if u["env"] in s1b.DYNAMIC for s in s1b.SEEDS for c in ("causal", "genie")
            for arm in ("T", "S")]


# ------------------------------------------------------------------ analysis
def k1_table(part):
    import pandas as pd
    import s1b
    rows = []
    for f in (OUT / part).glob("*.json"):
        r = json.loads(f.read_text())
        for x in r["rows"]:
            rows.append(dict(channel="IID", protocol="ST", csi=r["csi"], seed=r["seed"], test=f"W{x['window']:02d}", env="IID",
                             start="empty", **{k: v for k, v in x.items() if k not in ("window", "paired_trace", "source")}))
    if not rows:
        return None
    D = pd.DataFrame(rows)
    num = ["p95_delay_s", "mean_delay_s", "backlog_norm", "frames"]
    D = D.groupby(["channel", "protocol", "csi", "seed", "test", "env", "start", "policy"], as_index=False)[num].mean()
    t, _ = s1b.delta_table(D, [("IID", "ST", c, b, "empty") for c in ("genie", "causal") for b in ("DRL_frozen", "DRL_learn")])
    return t


def analyze():
    import pandas as pd
    import s1b
    L = ["# S1g: why K does not shrink (prereg v1.10)", ""]
    runs = [json.loads(f.read_text()) for f in sorted((OUT / "k3").glob("*.json"))]
    D = pd.DataFrame([{k: v for k, v in r.items() if not isinstance(v, list)} for r in runs])
    D.to_csv(OUT / "k3_runs.csv", index=False)
    # reproduction: A0 vs S1f K3' 'code'
    old = {(r["N"], r["seed"]): r for r in (json.loads(f.read_text()) for f in (H24 / "05_experiments/results/s1f/k3").glob("code_*.json"))}
    a0 = D[D.arm == "A0"]
    dev = max(abs(x.K_mean_30k - old[(x.N, x.seed)]["K_mean_30k"]) + abs(x.top1_30k - old[(x.N, x.seed)]["top1_30k"])
              for x in a0.itertuples()) if len(a0) else float("nan")
    L += [f"A0 reproduces S1f K3' 'code' (K mean + top-1 at 30k): max |dev| = {dev:.3g} over {len(a0)} runs.", ""]
    S = (D.groupby(["arm", "N"]).agg(seeds=("seed", "count"), K=("K_mean_30k", "mean"), K_min=("K_mean_30k", "min"),
                                     K_max=("K_mean_30k", "max"), top1=("top1_30k", "mean"), Q=("Q_mean_30k", "mean"),
                                     rate=("rate_mean_30k", "mean"), wrate=("wrate_mean_30k", "mean"),
                                     reg50=("regret_p50_30k", "mean"), reg95=("regret_p95_30k", "mean"),
                                     reg0=("regret_zero_30k", "mean"), K10=("K_mean_10k", "mean"))
         .reset_index())
    S.to_csv(OUT / "k3_summary.csv", index=False)
    L += ["## Arms (N, 30 000 frames; last 2 000 frames; mean over seeds)", "",
          "| arm | N | seeds | K [min, max] | K @10k | top-1 | ΣQ | Σ rate | Σ w·rate | regret p50 | regret p95 | frac regret = 0 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in S.itertuples():
        L.append(f"| {r.arm} | {r.N} | {r.seeds} | {r.K:.2f} [{r.K_min:.2f}, {r.K_max:.2f}] | {r.K10:.2f} | {100 * r.top1:.1f} % | "
                 f"{r.Q:.1f} | {r.rate:.3g} | {r.wrate:.3g} | {100 * r.reg50:.3f} % | {100 * r.reg95:.3f} % | {100 * r.reg0:.1f} % |")
    L += ["", "Regret = (best of the 2K candidates − candidate 0) / |best|, objective of (P2), per frame; candidate 0 = the "
          "actor's own rounded output. Descriptive (G-c).", ""]
    # rules
    V = {}
    d1 = D[(D.arm == "A1") & (D.N == 30)]
    if len(d1) == 5:
        hit = int(((d1.top1_30k >= 0.20) | (d1.K_mean_30k < 15)).sum())
        V["G-a"] = (f"A1, N = 30: seeds with top-1 ≥ 20 % or K < 15: {hit}/5 → "
                    + ("'the released Adam setting is the cause' (K1 with A1 required)" if hit >= 4 else "not triggered"))
    d2, d0 = D[(D.arm == "A2") & (D.N == 30)], D[(D.arm == "A0") & (D.N == 30)]
    if len(d2) == 5 and len(d0) == 5:
        hit = int((d2.K_mean_30k < 5).sum())
        q2, q0 = d2.Q_mean_30k.mean(), d0.Q_mean_30k.mean()
        if hit >= 4:
            V["G-b"] = (f"A2, N = 30: seeds K < 5: {hit}/5; ΣQ A2/A0 = {q2 / q0:.3f} → "
                        + ("'claims reproduce under (28) as printed; not under the released code'" if q2 <= 1.05 * q0
                           else "'K shrinks but at a cost in quality' (report both)"))
        else:
            V["G-b"] = f"A2, N = 30: seeds K < 5: {hit}/5 → condition 'K < 5 in ≥ 4/5' not met; ΣQ A2/A0 = {q2 / q0:.3f}"
    L += ["## Preregistered readings", ""] + [f"- **{k}:** {v}" for k, v in V.items()] + [""]
    # K1
    for part, title in (("k1_paper", "K1 with the 'paper' actor"), ("k1_a1", "K1 with the A1 actor (conditional)")):
        t = k1_table(part)
        if t is None:
            continue
        ref = s1b.delta_table(s1b.long1(), [("IID", "ST", c, b, "empty") for c in ("genie", "causal")
                                             for b in ("DRL_frozen", "DRL_learn")])[0]
        t = t.merge(ref[["csi", "drl", "delta", "ci_lo", "ci_hi"]], on=["csi", "drl"], suffixes=("", "_s1b1"))
        t.to_csv(OUT / f"{part}_k1.csv", index=False)
        L += [f"## {title} (i.i.d. channel; Δ = (DRL − H2)/H2 on p95, CI stratified bootstrap window → seed)", "",
              "| CSI | DRL | n seeds | Δ (this actor) | CI 95 % | Δ S1b-1 (released actor) | CI 95 % | change (pp) |", "|---|---|---|---|---|---|---|---|"]
        for r in t.itertuples():
            L.append(f"| {r.csi} | {r.drl} | {r.n_seeds} | {100 * r.delta:+.1f} % | [{100 * r.ci_lo:+.1f}; {100 * r.ci_hi:+.1f}] | "
                     f"{100 * r.delta_s1b1:+.1f} % | [{100 * r.ci_lo_s1b1:+.1f}; {100 * r.ci_hi_s1b1:+.1f}] | {100 * (r.delta - r.delta_s1b1):+.1f} |")
        L.append("")
    chk = OUT / "k1_code_check" / "iid__0__genie.json"
    if chk.exists():
        a = {(x["window"], x["policy"]): x["p95_delay_s"] for x in json.loads(chk.read_text())["rows"]}
        b = {(x["window"], x["policy"]): x["p95_delay_s"] for x in s1b.load("s1b1/iid", "iid__0__genie")["rows"]}
        common = [k for k in a if k in b and k[1].startswith("DRL")]
        L += [f"K1 pipeline check (released actor, seed 0, genie) vs S1b-1: {len(common)} DRL rows, "
              f"max |Δp95| = {max(abs(a[k] - b[k]) for k in common):.3g} s.", ""]
    # timing
    tm = [json.loads(f.read_text()) for f in sorted((OUT / "timing").glob("*.json"))]
    if tm:
        L += ["## Frame time, sequential, one process (no other job running)", "",
              "| arm | N | seed | K last 2 000 | ms/frame mean | ms/frame p50 | same K as parallel run |", "|---|---|---|---|---|---|---|"]
        for r in tm:
            par = OUT / "k3" / f"{r['arm']}_N{r['N']}_s{r['seed']}.json"
            same = json.loads(par.read_text())["K_mean_30k"] == r["K_mean_30k"] if par.exists() else None
            L.append(f"| {r['arm']} | {r['N']} | {r['seed']} | {r['K_mean_30k']:.2f} | {r['frame_ms_mean_30k']:.1f} | "
                     f"{r['frame_ms_p50_30k']:.1f} | {same} |")
        L.append("")
    s6 = list((OUT / "s1b6_a1").glob("*.json"))
    if s6:
        L += [f"S1b-6 dynamic tier with A1: {len(s6)} jobs present (analysis: separate section, see handoff).", ""]
    (OUT / "S1G_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 and cmd in ("k3", "k1", "k1a1", "s6a1") else 8
    if cmd == "runk":
        run_k(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), out=sys.argv[5])
    elif cmd == "runk1":
        k1_job(sys.argv[2], int(sys.argv[4]), sys.argv[5].split("__")[-1].removesuffix(".json"), sys.argv[5])
    elif cmd == "runs6":
        tid, s, c = sys.argv[2].split("|")
        s6_job(tid, int(s), c, sys.argv[3], sys.argv[5])
    elif cmd == "k3":
        pool(k3_jobs(), w)
    elif cmd == "k1":
        pool(k1_jobs("paper", "k1_paper"), w)
    elif cmd == "k1a1":
        pool([j for j in k1_jobs("adamfix", "k1_a1") if j[1] == "adamfix"], w)
    elif cmd == "s6a1":
        pool(s6_jobs(), w)
    elif cmd == "timing":
        for a, N in TIMING:
            f = OUT / "timing" / f"{a}_N{N}_s0.json"
            if not f.exists():
                subprocess.run([sys.executable, __file__, "runk", a, str(N), "0", str(f)], check=True)
    elif cmd == "analyze":
        analyze()
