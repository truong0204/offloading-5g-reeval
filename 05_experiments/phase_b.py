"""T6 phase B (prereg v1.3): DROO on its original WPMEC model with trace-driven fading. Main-set test traces only.

    H24_DATA_ROOT=... uv run python 05_experiments/phase_b.py {opt|rest} [--jobs N]
  opt  : per-frame hindsight optimum (enumeration of 2^10 modes, true channel) for every main-set test frame
  rest : DROO (10 seeds; ST / LEO / DR; causal + genie for LEO) and fixed rules (CD, all-local, all-offload)
Resumable: one JSON per job in 05_experiments/results/t6/phase_b/<kind>/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
from h24 import wpmec as W  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "t6" / "phase_b"
SEEDS = list(range(10))
TRAIN_FRAMES = 10_000


def main_units():
    import t6
    return [u for u in t6.units() if not u["burned"]]


def sets_b():
    import t6
    allu = t6.units()
    main_ids = {u["trace_id"] for u in main_units()}
    S = t6.train_sets(allu)
    out = {}
    for name, (x, tests) in S.items():
        tests = [t for t in tests if t in main_ids]
        if tests:
            out[name] = (x, tests)
    return out


def seg(u):
    import t6
    return t6.test_segment(u)


def kh(*p):
    return hashlib.sha1("|".join(map(str, p)).encode()).hexdigest()[:12]


def save(kind, key, obj):
    p = OUT / kind / f"{key}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, p)


def job_opt(tid):
    U = {u["trace_id"]: u for u in main_units()}
    Hs = W.trace_to_h(seg(U[tid]))
    return dict(test=tid, opt=[W.frame_optimum(Hs[t + 1]) for t in range(len(Hs) - 1)])


def job_fixed(tid, csi):
    U = {u["trace_id"]: u for u in main_units()}
    Hs = W.trace_to_h(seg(U[tid]))
    return dict(test=tid, csi=csi, rows={r: W.run_fixed(Hs, r, csi).tolist() for r in ["CD", "all_local", "all_offload"]})


def job_drl(set_name, seed, csi):
    import torch
    torch.set_num_threads(1)
    U = {u["trace_id"]: u for u in main_units()}
    x, tests = sets_b()[set_name]
    mem = W.new_actor(seed)
    W.run_droo(mem, W.trace_to_h(np.resize(x, TRAIN_FRAMES + 1)), learn=True, csi=csi)
    rows = {}
    for tid in tests:
        np.random.seed(50_000 + seed)
        rows[tid] = W.run_droo(mem, W.trace_to_h(seg(U[tid])), learn=False, csi=csi).tolist()
    return dict(set=set_name, seed=seed, csi=csi, rows=rows)


def worker(kind, key, args):
    fn = {"opt": job_opt, "fixed": job_fixed, "drl": job_drl}[kind]
    save(kind, key, fn(*args))
    return kind


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["opt", "rest"])
    ap.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    jobs = []
    if a.cmd == "opt":
        jobs = [("opt", kh("opt", u["trace_id"]), (u["trace_id"],)) for u in main_units()]
    else:
        for u in main_units():
            for csi in ["causal", "genie"]:
                jobs.append(("fixed", kh("fixed", u["trace_id"], csi), (u["trace_id"], csi)))
        for s in sets_b():
            for seed in SEEDS:
                jobs.append(("drl", kh("drl", s, seed, "causal"), (s, seed, "causal")))
                if s.startswith("LEO__"):
                    jobs.append(("drl", kh("drl", s, seed, "genie"), (s, seed, "genie")))
    todo = [j for j in jobs if not (OUT / j[0] / f"{j[1]}.json").exists()]
    print(f"phase B {a.cmd}: {len(todo)} of {len(jobs)} jobs", flush=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(worker, *j) for j in todo]
        for k, f in enumerate(as_completed(futs), 1):
            f.result()
            if k % 10 == 0 or k == len(futs):
                print(f"phase B {a.cmd} {k}/{len(futs)}", flush=True)
    print(f"PHASE B {a.cmd.upper()} DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
