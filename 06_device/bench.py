"""T7 / S1b-5 (prereg v1.5): wall-clock cost of the LyDROO decision pipeline on the device it runs on.

    python 06_device/bench.py --out 06_device/results/<host>.json [--runs 10] [--calls 1000]

Measures, on inputs taken from the TRAINING phase of one LyDROO run (never from a test segment):
  t_call   : one critic call  Algo1_NUM(mode, h, w, Q, Y, V)  (ResourceAllocation.py, unchanged)
  t_actor  : one actor forward pass (MemoryDNN of the original LyDROO repo, CPU torch)
  t_decode : OPN decoding of the actor output into 2K candidate modes, K in {1, 2, 5, 10}
Each quantity: `runs` independent runs x `calls` calls; per run the mean per-call time; across runs p50 / p99 of the
per-call times (pooled), mean of run means, and expanded uncertainty U = 2 s / sqrt(runs) (k = 2).
Output: JSON with platform info and, for every frame length T_f in {10 ms, 100 ms, 1 s},
  B_max(T_f) = floor((T_f - t_actor - t_decode(K)) / t_call)   using p50 and p99 (worst case).
Energy: on Jetson run 06_device/power_jetson.sh alongside (VDD_IN rail), see README.md.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def platform_info():
    info = dict(platform=platform.platform(), machine=platform.machine(), python=sys.version.split()[0],
                numpy=np.__version__, cpu_count=os.cpu_count())
    try:
        import torch
        info["torch"] = torch.__version__
        info["torch_threads"] = torch.get_num_threads()
    except Exception:  # noqa: BLE001
        pass
    if Path("/etc/nv_tegra_release").exists():                       # Jetson
        info["nv_tegra_release"] = Path("/etc/nv_tegra_release").read_text().strip()
        info["jetpack"] = sh("dpkg-query --show nvidia-jetpack 2>/dev/null")
        info["nvpmodel"] = sh("nvpmodel -q 2>/dev/null")
        info["cpu_freq_khz"] = sh("cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq 2>/dev/null")
        info["jetson_clocks"] = sh("jetson_clocks --show 2>/dev/null | head -20")
    elif sys.platform == "darwin":
        info["cpu"] = sh("sysctl -n machdep.cpu.brand_string")
    else:
        info["cpu"] = sh("lscpu | grep 'Model name'")
    return info


def training_states(n_frames=600, seed=0):
    """Real (h, Q, Y) states visited while TRAINING LyDROO on its original i.i.d. channel (no test data)."""
    from h24 import lyenv as L
    H = L.iid_rician_h(n_frames + 1, np.random.default_rng(30_000 + seed))
    mem = L.new_actor(seed)
    log, mem = L.run("drl", H, np.random.default_rng(seed), mem=mem, learn=True, csi="genie", K_init=L.N)
    Y = np.zeros(L.N)
    states = []
    for t in range(n_frames):
        states.append((H[t + 1], log.Q[t], Y.copy()))
        Y = np.maximum(Y + (log.energy[t] - L.ENERGY_THRESH) * L.NU, 0)
    return states[100:], mem          # skip the first frames (empty queues)


def time_calls(fn, args_list, runs, calls):
    per_call, run_means = [], []
    for r in range(runs):
        ts = np.empty(calls)
        for k in range(calls):
            a = args_list[(r * calls + k) % len(args_list)]
            t0 = time.perf_counter_ns()
            fn(*a)
            ts[k] = (time.perf_counter_ns() - t0) / 1e6           # ms
        per_call.append(ts)
        run_means.append(ts.mean())
    allc = np.concatenate(per_call)
    rm = np.asarray(run_means)
    return dict(mean_ms=float(rm.mean()), U_k2_ms=float(2 * rm.std(ddof=1) / np.sqrt(runs)) if runs > 1 else None,
                p50_ms=float(np.percentile(allc, 50)), p99_ms=float(np.percentile(allc, 99)), runs=runs, calls=calls)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--calls", type=int, default=1000)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--N", type=int, default=10, help="number of WDs (prereg v1.8, L1); 10 = original")
    a = ap.parse_args()
    import torch
    torch.set_num_threads(a.threads)
    from h24 import lyenv as L
    L.set_N(a.N)
    states, mem = training_states()
    rng = np.random.default_rng(0)
    modes = [rng.integers(0, 2, size=L.N) for _ in range(len(states))]
    crit_args = [(m, h, L.WEIGHTS, Q, Y, L.V_ORIG) for m, (h, Q, Y) in zip(modes, states)]
    xs = [np.concatenate((h, Q / 10000, Y / 10000)) for h, Q, Y in states]
    res = dict(info=platform_info(), started=time.strftime("%Y-%m-%d %H:%M:%S"), threads=a.threads, N=L.N)
    from ResourceAllocation import Algo1_NUM
    for _ in range(50):                                            # warm-up
        Algo1_NUM(*crit_args[0])
    res["t_call"] = time_calls(Algo1_NUM, crit_args, a.runs, a.calls)
    net = mem.model.eval() if hasattr(mem, "model") else None

    def actor(x):
        with torch.no_grad():
            return net(torch.Tensor(x[None, :]))
    res["t_actor"] = time_calls(actor, [(x,) for x in xs], a.runs, a.calls) if net is not None else None
    # prereg v1.8 (L1): full coordinate descent (H2 = mode_coordinate_descent) timed directly, and its critic calls
    cd_args = [(h, Q, Y, L.V_ORIG) for h, Q, Y in states]
    calls = []
    for h, Q, Y, V in cd_args:
        c0 = L.CALLS[0]
        L.mode_coordinate_descent(h, Q, Y, V)
        calls.append(L.CALLS[0] - c0)
    calls = np.asarray(calls)
    res["cd_full_calls"] = dict(mean=float(calls.mean()), p50=float(np.percentile(calls, 50)),
                                p99=float(np.percentile(calls, 99)), max=int(calls.max()), bound=1 + 3 * L.N)
    res["t_cd_full"] = time_calls(L.mode_coordinate_descent, cd_args, a.runs, max(a.calls // 10, 100))
    Ks = sorted({1, 2, 5, 10, L.N // 2, L.N})
    res["t_decode"] = {}
    for K in Ks:
        np.random.seed(0)
        res["t_decode"][str(K)] = time_calls(lambda x, K=K: mem.decode(x, K, "OPN"), [(x,) for x in xs], a.runs,
                                             max(a.calls // 10, 100))   # decode includes its own actor forward
    bmax = {}
    for tf in [10.0, 100.0, 1000.0]:
        for K in [str(k) for k in Ks]:
            for q in ["p50_ms", "p99_ms"]:
                spare = tf - res["t_decode"][K][q]
                bmax[f"Tf={tf:g}ms,K={K},{q[:3]}"] = int(max(spare, 0) // res["t_call"][q])
        for q in ["p50_ms", "p99_ms"]:
            bmax[f"Tf={tf:g}ms,CD_full_fits,{q[:3]}"] = bool(res["t_cd_full"][q] <= tf)
    res["B_max"] = bmax
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["t_call", "t_actor"]}, indent=1))
    print(json.dumps(bmax, indent=1))


if __name__ == "__main__":
    main()
