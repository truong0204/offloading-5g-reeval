"""S1b-M / prereg v1.6: choose the UL-trace blocks that drive MRLCO's per-DAG transmission rate.

    H24_DATA_ROOT=... uv run python 04_code/repro/mrlco/make_trace_inputs.py

Rules (prereg v1.6, fixed before any MRLCO trace run):
  * units = non-burned main-set UL traces (t6.units(), same as S1b); one DAG <-> one second of trace (1 s ~ greedy
    DAG latency at the nominal 7 Mbps, 0.80 s), so a 100-DAG set <-> a contiguous 100-s block.
  * train blocks: 19 (one per training DAG set of meta_trainer.py, in its listed order), candidates = aligned
    100-s blocks inside [0, floor(0.5 T)) of each trace; environments round-robin E1, E3, E4, E1, ... (7/6/6);
    drawn without replacement, rng seed 20261122.
  * test blocks: 12 (4 per environment), candidates = aligned 100-s blocks inside [ceil(0.6 T), T);
    drawn without replacement, rng seed 20261123. Used ONLY by the evaluation kernels after the prereg commit.
  * rate floor: raw rate -> max(raw, 0.01 * median of all train-portion seconds) (outages: 0 Mbps samples exist).
  * scale s = 7.0 / median(train-portion seconds) (primary channel keeps the paper's operating point, 7 Mbps);
    secondary evaluation uses raw Mbps (s = 1).
Outputs:
  05_experiments/results/mrlco/trace_inputs/blocks_manifest.json  (committed: block definitions + sha256, no rates)
  05_experiments/results/mrlco/trace_inputs/rates.json            (git-ignored: per-second raw rates, sent to the
                                                                    private Kaggle kernels only)
"""
from __future__ import annotations

import hashlib
import json
import sys
from math import ceil, floor
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(H24 / "05_experiments"))
import t6  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "mrlco" / "trace_inputs"
BLOCK = 100
ENVS = ["E1_Verizon_walk", "E3_TMoNSA_walk", "E4_private_static"]
N_TRAIN, N_TEST_PER_ENV = 19, 4
NOMINAL = 7.0
FLOOR_FRAC = 0.01


def candidates(U, env, lo_fn, hi_fn):
    c = []
    for u in sorted([u for u in U if u["env"] == env], key=lambda u: u["trace_id"]):
        lo, hi = lo_fn(u["T"]), hi_fn(u["T"])
        for s in range(lo, hi - BLOCK + 1, BLOCK):
            c.append((u["trace_id"], s))
    return c


def main():
    U = [u for u in t6.units() if not u["burned"]]
    assert sorted({u["env"] for u in U}) == ENVS, sorted({u["env"] for u in U})
    by_id = {u["trace_id"]: u for u in U}
    train_pool = np.concatenate([u["rate"][: floor(0.5 * u["T"])] for u in U])
    med = float(np.median(train_pool))
    floor_mbps = FLOOR_FRAC * med
    scale = NOMINAL / med

    rng = np.random.default_rng(20261122)
    need = {e: sum(1 for k in range(N_TRAIN) if ENVS[k % 3] == e) for e in ENVS}
    picked = {}
    for e in ENVS:
        c = candidates(U, e, lambda T: 0, lambda T: floor(0.5 * T))
        idx = rng.choice(len(c), size=need[e], replace=False)
        picked[e] = [c[i] for i in idx]
    train = [picked[ENVS[k % 3]].pop(0) for k in range(N_TRAIN)]

    rng = np.random.default_rng(20261123)
    test = []
    for e in ENVS:
        c = candidates(U, e, lambda T: ceil(0.6 * T), lambda T: T)
        idx = rng.choice(len(c), size=N_TEST_PER_ENV, replace=False)
        test += [c[i] for i in sorted(idx)]

    def block(tid, s):
        raw = np.asarray(by_id[tid]["rate"][s:s + BLOCK], dtype=float)
        assert len(raw) == BLOCK
        return raw

    rates = dict(scale=scale, floor_mbps=floor_mbps, train={}, test={})
    man = dict(rule="prereg v1.6 (S1b-M); see make_trace_inputs.py docstring", block_s=BLOCK, nominal_mbps=NOMINAL,
               train_median_mbps=med, floor_mbps=floor_mbps, scale=scale, train=[], test=[])
    for k, (tid, s) in enumerate(train):
        raw = block(tid, s)
        rates["train"][str(k)] = np.maximum(raw, floor_mbps).round(6).tolist()
        man["train"].append(dict(k=k, env=by_id[tid]["env"], trace_id=tid, start_s=s, floored=int((raw < floor_mbps).sum()),
                                 median_scaled=float(np.median(np.maximum(raw, floor_mbps)) * scale)))
    for b, (tid, s) in enumerate(test):
        raw = block(tid, s)
        rates["test"][str(b)] = np.maximum(raw, floor_mbps).round(6).tolist()
        man["test"].append(dict(b=b, env=by_id[tid]["env"], trace_id=tid, start_s=s, floored=int((raw < floor_mbps).sum())))
    OUT.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(rates, separators=(",", ":"))
    (OUT / "rates.json").write_text(txt)
    man["rates_json_sha256"] = hashlib.sha256(txt.encode()).hexdigest()
    (OUT / "blocks_manifest.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: man[k] for k in ["train_median_mbps", "floor_mbps", "scale", "rates_json_sha256"]}, indent=1))
    print("train:", [(m["env"][:2], m["trace_id"], m["start_s"]) for m in man["train"]])
    print("test :", [(m["env"][:2], m["trace_id"], m["start_s"]) for m in man["test"]])


if __name__ == "__main__":
    main()
