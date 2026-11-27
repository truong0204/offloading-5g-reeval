"""S1f K3' (prereg v1.9): does the adaptive K of the ORIGINAL LyDROO.py shrink?  Original i.i.d. Rician channel only.

    uv run python 05_experiments/s1f_k3.py run  <cfg> <N> <seed> [n]      # one run -> results/s1f/k3/<cfg>_N<N>_s<seed>.json
    uv run python 05_experiments/s1f_k3.py all  [workers]                  # the 20 preregistered runs (skips finished ones)
    uv run python 05_experiments/s1f_k3.py analyze                         # K3_REPORT.md, k3_runs.csv, k3_verdict.csv

The original `__main__` block of 04_code/third_party/LyDROO/LyDROO.py is exec'd with in-memory text substitutions only
(each asserted unique). Common to both configurations: N, n, lambda_i = 30/N, seeds, savemat/plots disabled,
seaborn style line removed, and three instrumentation lines (record K, record frame wall time) that do not change
the computation.  cfg = "code": everything else as released.  cfg = "paper": the training settings the paper states
and the code does not use (hidden 120/80, delta_T = 10, |S_t| = 32, training starts after > q/2 samples).
The K rule is the released one in both configurations (see prereg v1.9 and P4).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
SRC = H24 / "04_code" / "third_party" / "LyDROO" / "LyDROO.py"
OUT = H24 / "05_experiments" / "results" / "s1f"
RUNS = OUT / "k3"
N_FRAMES = 30_000
MARK = 10_000
LAST = 2_000
SEEDS = range(5)
CFGS = ("code", "paper")
NS = (10, 30)
LOAD = 30.0


def subs(cfg, N, n):
    s = [("    N =10 ", f"    N ={N} "), ("    n = 500 ", f"    n = {n} "),
         ("arrival_lambda = 3*np.ones((N))", f"arrival_lambda = {LOAD}/N*np.ones((N))"),
         ("sio.savemat(", "0 and sio.savemat("), ("mpl.style.use('seaborn')", "pass"),
         ("    mem.plot_cost()", "    pass"),
         ("    plot_rate(Q.sum(axis=1)/N, 100, 'Average Data Queue')", "    pass"),
         ("    plot_rate(energy.sum(axis=1)/N, 100, 'Average Energy Consumption')", "    pass"),
         # instrumentation (no effect on the computation)
         ("        i_idx = i\n", "        i_idx = i\n        _K_his.append(K); _t0 = _pc()\n"),
         ("        Obj[i_idx],rate[i_idx,:],energy[i_idx,:]  = r_list[k_idx_his[-1]]\n",
          "        Obj[i_idx],rate[i_idx,:],energy[i_idx,:]  = r_list[k_idx_his[-1]]\n        _T_his.append(_pc() - _t0)\n")]
    if cfg == "paper":
        s += [("net = [N*3, 256, 128, N]", "net = [N*3, 120, 80, N]"),
              ("training_interval=20,", "training_interval=10,"),
              ("batch_size=128,", "batch_size=32,")]
    return s


def run(cfg, N, seed, n=N_FRAMES, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import torch
    torch.set_num_threads(1)
    src = SRC.read_text()
    for a, b in subs(cfg, N, n):
        assert src.count(a) == 1, (cfg, a)
        src = src.replace(a, b)
    sys.path.insert(0, str(SRC.parent))
    import memory
    if cfg == "paper":                      # paper Sec. IV-C: start training after collecting more than q/2 samples
        _learn = memory.MemoryDNN.learn

        def learn(self):
            if self.memory_counter - 1 > self.memory_size // 2:
                _learn(self)
        memory.MemoryDNN.learn = learn
    torch.manual_seed(seed)
    np.random.seed(seed)
    g = {"__name__": "__main__", "__file__": str(SRC), "_K_his": [], "_T_his": [], "_pc": time.perf_counter}
    t0 = time.time()
    exec(compile(src, str(SRC), "exec"), g)
    wall = time.time() - t0
    Ks = np.array(g["_K_his"])
    T = np.array(g["_T_his"])
    k = np.array(g["k_idx_his"])
    ms = k % Ks
    assert len(Ks) == len(k) == len(T) == n
    cost = np.array(g["mem"].cost_his)
    Q = g["Q"].sum(1)

    def win(a, end):
        return a[max(0, end - LAST):end]
    r = dict(cfg=cfg, N=N, seed=seed, n=n, load=LOAD, net=g["mem"].net, training_interval=g["mem"].training_interval,
             batch_size=g["mem"].batch_size, memory_size=g["mem"].memory_size, Delta=g["Delta"], wall_s=wall,
             torch_threads=torch.get_num_threads(), n_learn=len(cost))
    for tag, end in (("10k", min(MARK, n)), ("30k", n)):
        r[f"K_mean_{tag}"] = float(win(Ks, end).mean())
        r[f"top1_{tag}"] = float((win(ms, end) == 0).mean())
        r[f"frame_ms_mean_{tag}"] = float(win(T, end).mean() * 1e3)
        r[f"frame_ms_p50_{tag}"] = float(np.median(win(T, end)) * 1e3)
        r[f"Q_mean_{tag}"] = float(win(Q, end).mean())
    r["K_by_1000"] = [float(Ks[i:i + 1000].mean()) for i in range(0, n, 1000)]
    r["top1_by_1000"] = [float((ms[i:i + 1000] == 0).mean()) for i in range(0, n, 1000)]
    r["frame_ms_by_1000"] = [float(T[i:i + 1000].mean() * 1e3) for i in range(0, n, 1000)]
    r["loss_by_10pct"] = [float(c.mean()) for c in np.array_split(cost, 10)] if len(cost) >= 10 else []
    r["loss_first10pct"], r["loss_last10pct"] = (r["loss_by_10pct"][0], r["loss_by_10pct"][-1]) if r["loss_by_10pct"] else (None, None)
    out = Path(out) if out else RUNS / f"{cfg}_N{N}_s{seed}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r))
    print("DONE", out.name, f"{wall:.0f}s", flush=True)
    return r


def _sub(args):
    cfg, N, seed = args
    f = RUNS / f"{cfg}_N{N}_s{seed}.json"
    if f.exists():
        return f.name, 0
    p = subprocess.run([sys.executable, __file__, "run", cfg, str(N), str(seed)], capture_output=True, text=True)
    if p.returncode:
        (RUNS / f"{cfg}_N{N}_s{seed}.err").write_text(p.stdout[-3000:] + p.stderr[-5000:])
    return f.name, p.returncode


def run_all(workers):
    RUNS.mkdir(parents=True, exist_ok=True)
    jobs = [(c, N, s) for N in sorted(NS, reverse=True) for c in CFGS for s in SEEDS]   # N = 30 first (longest)
    with ProcessPoolExecutor(workers) as ex:
        for name, rc in ex.map(_sub, jobs):
            print(time.strftime("%H:%M"), "OK" if rc == 0 else f"FAIL rc={rc}", name, flush=True)


def analyze():
    import pandas as pd
    rows = [json.loads(f.read_text()) for f in sorted(RUNS.glob("*.json"))]
    D = pd.DataFrame([{k: v for k, v in r.items() if not isinstance(v, list)} for r in rows])
    D.to_csv(OUT / "k3_runs.csv", index=False)
    V = []
    for (cfg, N), d in D.groupby(["cfg", "N"]):
        for tag in ("10k", "30k"):
            k = d[f"K_mean_{tag}"].values
            no_shrink, shrink = int((k >= N / 2).sum()), int((k < 5).sum())
            verdict = "K does not shrink" if no_shrink >= 4 else "K shrinks as in the paper" if shrink >= 4 else "inconclusive"
            V.append(dict(cfg=cfg, N=N, mark=tag, n_seeds=len(d), K_mean=k.mean(), K_min=k.min(), K_max=k.max(),
                          seeds_K_ge_N2=no_shrink, seeds_K_lt5=shrink, verdict=verdict if len(d) == 5 else "incomplete",
                          top1=d[f"top1_{tag}"].mean(), frame_ms=d[f"frame_ms_mean_{tag}"].mean(),
                          Q=d[f"Q_mean_{tag}"].mean(), loss_first=d.loss_first10pct.mean(), loss_last=d.loss_last10pct.mean()))
    V = pd.DataFrame(V)
    V.to_csv(OUT / "k3_verdict.csv", index=False)
    p = V[(V.N == 30) & (V.mark == "30k")].set_index("cfg").verdict.to_dict()
    if p.get("code") == p.get("paper") == "K does not shrink":
        rule = "K does not shrink in both configurations -> K3' stands; venue JNCA (DECISIONS_S2e §3)."
    elif p.get("paper") == "K shrinks as in the paper":
        rule = ("K shrinks in the paper configuration -> result in favour of the original paper; report it; "
                "sensitivity check of K1 with the paper configuration before writing; venue JNSM.")
    else:
        rule = "Any other case -> JNSM."
    L = ["# S1f K3': adaptive K of the original LyDROO.py (prereg v1.9)", "",
         f"Runs: {len(D)}/20. Primary reading: N = 30 at 30 000 frames, K mean over the last {LAST} frames; "
         "'does not shrink' = K ≥ N/2 in ≥ 4/5 seeds; 'shrinks as in the paper' = K < 5 in ≥ 4/5 seeds.", "",
         f"**Preregistered rule outcome:** N = 30 code: {p.get('code')}; paper: {p.get('paper')}. {rule}", "",
         "| cfg | N | mark | seeds | K mean [min, max] | seeds K ≥ N/2 | seeds K < 5 | verdict | top-1 | frame ms | ΣQ | loss first → last 10 % |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in V.itertuples():
        L.append(f"| {r.cfg} | {r.N} | {r.mark} | {r.n_seeds} | {r.K_mean:.2f} [{r.K_min:.2f}, {r.K_max:.2f}] | {r.seeds_K_ge_N2} | "
                 f"{r.seeds_K_lt5} | {r.verdict} | {100 * r.top1:.1f} % | {r.frame_ms:.1f} | {r.Q:.1f} | {r.loss_first:.3f} → {r.loss_last:.3f} |")
    L += ["", "Frame time = wall time of one frame (actor decode + 2K critic calls + memory update / training), measured "
          "inside the loop, 1 torch thread, with several runs in parallel on the laptop: descriptive only.", "",
          "Per run:", "", D[["cfg", "N", "seed", "K_mean_10k", "K_mean_30k", "top1_30k", "frame_ms_mean_30k", "Q_mean_30k",
                              "loss_first10pct", "loss_last10pct", "wall_s"]].round(3).to_markdown(index=False)]
    (OUT / "K3_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else N_FRAMES,
            out=sys.argv[6] if len(sys.argv) > 6 else None)
    elif cmd == "all":
        run_all(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    elif cmd == "analyze":
        analyze()
