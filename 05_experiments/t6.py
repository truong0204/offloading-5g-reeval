"""T6 phase A: full experiment on the LyDROO system model (pre-registered: 05_experiments/prereg.md, section M v1).

    H24_DATA_ROOT=... uv run python 05_experiments/t6.py run   [--jobs 9]     # resumable; one JSON per job
    H24_DATA_ROOT=... uv run python 05_experiments/t6.py plan                 # list units and job counts only

Every job writes 05_experiments/results/t6/jobs/<kind>/<key>.json when it finishes; re-running skips done jobs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
from h24 import lyenv as L  # noqa: E402
from h24.groups import config_group, session_group  # noqa: E402
from h24.traces import load_sigcomm21_mnwild, load_targetx_wzl  # noqa: E402

OUT = H24 / "05_experiments" / "results" / "t6"
SEEDS = list(range(10))
TRAIN_FRAMES = 10_000
TUNE_FRAMES = 2_000
MIN_TRACE_S = 250
V_GRID = [5.0, 10.0, 20.0, 40.0, 80.0]
ALPHA_GRID = [0.2, 0.5, 0.8]
POWER_CAP = 0.08 * 1.05
BURNED_SESSIONS = {"Verizon-DEFAULT-S20UPM-2021-01-20", "TMobile-SAonly-S20UPM-2021-01-24"}
ENV_NAMES = {"Verizon-DEFAULT": "E1_Verizon_walk", "TMobile-SA only": "E2_TMoSA_walk",
             "TMobile-NSA+LTE": "E3_TMoNSA_walk", "private 5G-ICE-private NSA FR1": "E4_private_static"}
HEUR = ["H1", "H2", "H3", "H4a", "H4b"]


# ------------------------------------------------------------------ data units
def units():
    tr = load_sigcomm21_mnwild("UL") + load_targetx_wzl("UL")
    U = []
    for t in tr:
        if t.duration_s < MIN_TRACE_S:
            continue
        T = t.duration_s
        U.append(dict(trace_id=t.trace_id, env=ENV_NAMES[config_group(t)], session=session_group(t),
                      burned=session_group(t) in BURNED_SESSIONS, T=T, rate=t.rate_mbps))
    return U


def train_sets(U):
    """name -> (rates array, list of test trace_ids evaluated with models trained on it)."""
    envs = sorted({u["env"] for u in U})
    sets = {}
    for u in U:
        sets[f"ST__{u['trace_id']}"] = (u["rate"][: int(0.5 * u["T"])], [u["trace_id"]])
    for e in envs:
        src = np.concatenate([u["rate"] for u in U if u["env"] == e])
        sets[f"LEO__{e}"] = (src, [u["trace_id"] for u in U if u["env"] != e])
    rng = np.random.default_rng(0)                       # fixed chunk order for domain randomisation
    for e in envs:
        chunks = [u["rate"][i:i + 100] for u in U if u["env"] != e for i in range(0, u["T"], 100)]
        order = rng.permutation(len(chunks))
        sets[f"DR__{e}"] = (np.concatenate([chunks[i] for i in order]), [u["trace_id"] for u in U if u["env"] == e])
    return sets


def test_segment(u):
    return u["rate"][int(0.6 * u["T"]):]


def stream(x, n):
    return np.resize(x, n + 1)


# ------------------------------------------------------------------ policies
def run_heur(name, H, rng, csi, V=L.V_ORIG, alpha=1.0):
    if name == "H1":
        return L.run("lyap", H, rng, V=L.V_ORIG, csi=csi, alpha=alpha)[0]
    if name == "H2":
        return L.run("lyap", H, rng, V=L.V_ORIG, csi=csi)[0]
    if name == "H3":
        return L.run("lyap", H, rng, V=V, csi=csi)[0]
    if name == "H4a":
        return L.run("all_local", H, rng, csi=csi)[0]
    if name == "H4b":
        return L.run("all_offload", H, rng, csi=csi)[0]
    raise ValueError(name)


def metrics(log):
    s = L.summarize(log)
    s["backlog_sum"] = float(log.Q.sum())
    s["max_wd_energy_ratio"] = float(log.energy.sum(0).max() / (L.ENERGY_THRESH * log.Q.shape[0]))
    return s


def key_hash(*parts):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:12]


def done(kind, key):
    return (OUT / "jobs" / kind / f"{key}.json").exists()


def save(kind, key, obj):
    p = OUT / "jobs" / kind / f"{key}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, p)


# ------------------------------------------------------------------ job kinds
def job_tune(set_name, csi):
    """Seed-independent: tune H1 alpha and H3 V on the first TUNE_FRAMES of the training set; select the best heuristic."""
    sets = train_sets(units())
    x, _ = sets[set_name]
    n = min(TUNE_FRAMES, len(x) - 1)                       # first TUNE_FRAMES of the training set (or all of it)
    H = L.trace_to_h(x[: n + 1])
    rng = lambda: np.random.default_rng(10_000)  # noqa: E731  fixed tuning arrivals
    res = {}
    for a in ALPHA_GRID:
        res[f"H1@{a}"] = metrics(run_heur("H1", H, rng(), csi, alpha=a))
    for V in V_GRID:
        res[f"H3@{V}"] = metrics(run_heur("H3", H, rng(), csi, V=V))
    for h in ["H2", "H4a", "H4b"]:
        res[h] = metrics(run_heur(h, H, rng(), csi))

    def ok(m):
        return m["avg_power_W"] <= POWER_CAP

    def pick(prefix):
        c = {k: v for k, v in res.items() if k.startswith(prefix) and ok(v)} or {k: v for k, v in res.items() if k.startswith(prefix)}
        return min(c, key=lambda k: c[k]["p95_delay_s"])
    a_star = float(pick("H1@").split("@")[1])
    V_star = float(pick("H3@").split("@")[1])
    cand = {"H1": res[f"H1@{a_star}"], "H2": res["H2"], "H3": res[f"H3@{V_star}"], "H4a": res["H4a"], "H4b": res["H4b"]}
    feas = {k: v for k, v in cand.items() if ok(v)} or cand
    best = min(feas, key=lambda k: feas[k]["p95_delay_s"])
    return dict(set=set_name, csi=csi, alpha_star=a_star, V_star=V_star, best_heuristic=best, tune=res,
                tune_frames=len(H) - 1)


def job_drl(set_name, seed, csi):
    import torch
    torch.set_num_threads(1)
    U = {u["trace_id"]: u for u in units()}
    sets = train_sets(list(U.values()))
    x, tests = sets[set_name]
    t0 = time.time()
    mem = L.new_actor(seed)
    _, mem = L.run("drl", L.trace_to_h(stream(x, TRAIN_FRAMES)), np.random.default_rng(seed), mem=mem, learn=True, csi=csi)
    rows = []
    for tid in tests:
        np.random.seed(50_000 + seed)
        log, _ = L.run("drl", L.trace_to_h(test_segment(U[tid])), np.random.default_rng(90_000 + seed), mem=mem, learn=False, csi=csi)
        rows.append(dict(test=tid, **metrics(log)))
    return dict(set=set_name, seed=seed, csi=csi, train_frames=TRAIN_FRAMES, rows=rows, wall_s=time.time() - t0)


def job_heur_eval(set_name, seed, csi, tune):
    """Training-dependent heuristics (H1 with alpha*, H3 with V*) on the test traces of this training set."""
    U = {u["trace_id"]: u for u in units()}
    _, tests = train_sets(list(U.values()))[set_name]
    rows = []
    for tid in tests:
        H = L.trace_to_h(test_segment(U[tid]))
        for h, kw in [("H1", dict(alpha=tune["alpha_star"])), ("H3", dict(V=tune["V_star"]))]:
            rows.append(dict(test=tid, policy=h, **metrics(run_heur(h, H, np.random.default_rng(90_000 + seed), csi, **kw))))
    return dict(set=set_name, seed=seed, csi=csi, rows=rows)


def job_static(tid, seed, csi):
    """Training-independent heuristics (H2, H4a, H4b) and the lower bound on one test trace."""
    from h24.relax import lower_bound
    U = {u["trace_id"]: u for u in units()}
    H = L.trace_to_h(test_segment(U[tid]))
    rows = []
    for h in ["H2", "H4a", "H4b"]:
        log = run_heur(h, H, np.random.default_rng(90_000 + seed), csi)
        rows.append(dict(policy=h, **metrics(log)))
    A = np.random.default_rng(90_000 + seed).exponential(L.LAMBDA, size=(len(H) - 1, L.N))  # same draw as run()
    assert np.allclose(A, log.arrivals)
    lb = lower_bound(H, A, budget_factor=1.05) if csi == "causal" else None
    return dict(test=tid, seed=seed, csi=csi, rows=rows, lb=lb)


def dispatch(kind, args):
    if kind == "tune":
        return job_tune(*args)
    if kind == "drl":
        return job_drl(*args)
    if kind == "heur":
        return job_heur_eval(*args)
    if kind == "static":
        return job_static(*args)
    raise ValueError(kind)


def worker(kind, key, args):
    res = dispatch(kind, args)
    save(kind, key, res)
    return kind, key


def plan():
    U = units()
    sets = train_sets(U)
    causal = list(sets)
    genie = [s for s in sets if s.startswith("LEO__")]
    return U, sets, causal, genie


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run"])
    ap.add_argument("--jobs", type=int, default=9)
    a = ap.parse_args()
    U, sets, causal, genie = plan()
    print(f"test units: {len(U)} (main set, non-burned: {sum(not u['burned'] for u in U)}); training sets: {len(sets)}")
    for e in sorted({u['env'] for u in U}):
        print(f"  {e}: {sum(u['env'] == e for u in U)} traces, {sum(u['T'] for u in U if u['env'] == e) / 3600:.2f} h")
    if a.cmd == "plan":
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "meta.json").write_text(json.dumps(dict(python=sys.version.split()[0], numpy=np.__version__, platform=platform.platform(),
                                                   cpu=platform.processor(), jobs=a.jobs, seeds=SEEDS), indent=1))
    # stage 1: tuning (needed by heur jobs) + DRL + static, all independent
    stage1 = []
    for csi, names in [("causal", causal), ("genie", genie)]:
        for s in names:
            stage1.append(("tune", key_hash("tune", s, csi), (s, csi)))
            for seed in SEEDS:
                stage1.append(("drl", key_hash("drl", s, seed, csi), (s, seed, csi)))
    for csi in ["causal", "genie"]:
        for u in U:
            for seed in SEEDS:
                stage1.append(("static", key_hash("static", u["trace_id"], seed, csi), (u["trace_id"], seed, csi)))
    todo = [j for j in stage1 if not done(j[0], j[1])]
    # tuning first (short, unblocks stage 2), then static, then DRL (longest)
    order = {"tune": 0, "static": 1, "drl": 2}
    todo.sort(key=lambda j: order[j[0]])
    print(f"stage 1: {len(todo)} of {len(stage1)} jobs to run", flush=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(worker, *j) for j in todo]
        for k, f in enumerate(as_completed(futs), 1):
            kind, key = f.result()
            if k % 20 == 0 or k == len(futs):
                print(f"stage1 {k}/{len(futs)} ({kind})", flush=True)
        # stage 2: training-dependent heuristics, needs tune results
        stage2 = []
        for csi, names in [("causal", causal), ("genie", genie)]:
            for s in names:
                tune = json.loads((OUT / "jobs" / "tune" / f"{key_hash('tune', s, csi)}.json").read_text())
                for seed in SEEDS:
                    stage2.append(("heur", key_hash("heur", s, seed, csi), (s, seed, csi, tune)))
        todo2 = [j for j in stage2 if not done(j[0], j[1])]
        print(f"stage 2: {len(todo2)} of {len(stage2)} jobs to run", flush=True)
        futs = [ex.submit(worker, *j) for j in todo2]
        for k, f in enumerate(as_completed(futs), 1):
            f.result()
            if k % 50 == 0 or k == len(futs):
                print(f"stage2 {k}/{len(futs)}", flush=True)
    print("T6 phase A DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
