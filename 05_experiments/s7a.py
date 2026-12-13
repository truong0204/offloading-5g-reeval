"""S7a part B (prereg v1.18): per-frame regret of LyDROO against coordinate descent (CD) at LyDROO's own states,
on the intact trace (T), the joint twin (J) and the shuffled twin (S), in the three conditions of v1.17.

Phase 1 (`run`): LyDROO test runs with lyenv.run unchanged; lyenv.lyap_value is wrapped to record the state and the
candidate values of every frame. Actors are retrained as in s5a.job7, except (gain, load) x (T, S), whose stored
weights (results/s4c/b4, b3) are loaded.
Gate (`gate`): every run's p95, mean delay and backlog_sum must equal the stored JSON; otherwise STOP.
Phase 2 (`regret`, only after the gate passed): CD (3 sweeps, V = 20) at each recorded state; per-run regret.
`analyze`: stratified bootstrap and the reading rules of v1.18.

    H24_DATA_ROOT=... uv run python 05_experiments/s7a.py run {orig,gain,load} --jobs 9
    uv run python 05_experiments/s7a.py gate
    uv run python 05_experiments/s7a.py regret --jobs 9
    uv run --with tabulate python 05_experiments/s7a.py analyze

Per-run states (.npz) and JSON in results/s7a/<cond>_<arm>/ are not committed.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
sys.path.insert(0, str(H24 / "05_experiments"))
import s1b  # noqa: E402
import s5a  # noqa: E402
from h24 import lyenv as L  # noqa: E402

RES = H24 / "05_experiments" / "results"
OUT = RES / "s7a"
SEEDS = list(range(10))
CONDS = ("orig", "gain", "load")
ARMS = ("T", "J", "S")
STORED_PT = {"gain": RES / "s4c" / "b4", "load": RES / "s4c" / "b3"}
GATE_KEYS = ("p95_delay_s", "mean_delay_s", "backlog_sum")


# ------------------------------------------------------------------ phase 1
def _actor(cond, tid, seed, arm, Htr):
    if cond in STORED_PT and arm in ("T", "S"):
        import torch
        torch.set_num_threads(1)
        mem = L.new_actor(seed)
        mem.model.load_state_dict(torch.load(STORED_PT[cond] / f"{tid}__{seed}__{arm}.pt"))
        return mem, "loaded"
    return s1b.train_actor(Htr, seed, "causal"), "retrained"


def job_run(cond, tid, seed, arm):
    mapping, lam = s5a.COND[cond]
    L.LAMBDA = float(lam)
    t0 = time.time()
    u = s5a.unit(tid)
    rr = s1b.rref_value("median", u["env"])
    x, seg = s5a.parts(u)
    px, ps = s1b.shuffle_perms(tid, seed, len(x), len(seg))
    Htr, Hte = s5a.matrices(s5a.to_h_for(mapping, rr), x, seg, px, ps, arm, tid, seed)
    mem, how = _actor(cond, tid, seed, arm, Htr)
    rec = []
    orig = L.lyap_value

    def wrapped(mode, h, Q, Y, V):
        r = orig(mode, h, Q, Y, V)
        rec.append((np.array(mode, dtype=int), float(r[0]), np.array(h, float), np.array(Q, float), np.array(Y, float)))
        return r

    np.random.seed(50_000 + seed)
    L.lyap_value = wrapped
    try:
        log, _ = L.run("drl", Hte, np.random.default_rng(90_000 + seed), mem=mem, learn=False, csi="causal")
    finally:
        L.lyap_value = orig
    calls = np.asarray(log.calls, dtype=int)
    assert calls.sum() == len(rec) and (calls > 0).all()
    T = len(calls)
    h, Q, Y = np.zeros((T, L.N)), np.zeros((T, L.N)), np.zeros((T, L.N))
    mode, G = np.zeros((T, L.N), dtype=np.int8), np.zeros(T)
    i = 0
    for t, c in enumerate(calls):
        fr = rec[i:i + c]
        i += c
        k = int(np.argmax([r[1] for r in fr]))
        h[t], Q[t], Y[t] = fr[0][2], fr[0][3], fr[0][4]
        assert all(np.array_equal(r[3], Q[t]) and np.array_equal(r[4], Y[t]) for r in fr)
        mode[t], G[t] = fr[k][0], fr[k][1]
    assert np.allclose(Q, log.Q)
    d = OUT / f"{cond}_{arm}"
    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"{tid}__{seed}.npz", h=h, Q=Q, Y=Y, mode_ly=mode, G_ly=G)
    return dict(cond=cond, test=tid, env=u["env"], seed=seed, arm=arm, actor=how, metrics=s1b.metrics(log),
                frames=T, wall_s=time.time() - t0, prereg="v1.18")


def _pool(tasks, jobs, label, fn):
    todo = [t for t in tasks if not (OUT / t[0] / f"{t[1]}.json").exists()]
    print(f"{label}: {len(todo)} of {len(tasks)} jobs", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(fn, *t[2]): t for t in todo}
        for k, f in enumerate(as_completed(futs), 1):
            part, name = futs[f][:2]
            (OUT / part / f"{name}.json").write_text(json.dumps(f.result()))
            if k % 10 == 0 or k == len(futs):
                print(f"{label} {k}/{len(futs)} {time.strftime('%H:%M:%S')}", flush=True)


def run(cond, jobs):
    # loaded-weight arms first (fast), so a failure of weight loading shows early
    arms = ("T", "S", "J") if cond in STORED_PT else ARMS
    tasks = [(f"{cond}_{a}", f"{u['trace_id']}__{s}", (cond, u["trace_id"], s, a))
             for a in arms for u in s5a.walking() for s in SEEDS]
    for a in arms:
        (OUT / f"{cond}_{a}").mkdir(parents=True, exist_ok=True)
    _pool(tasks, jobs, f"S7a run {cond}", job_run)


# ------------------------------------------------------------------ gate
def stored(cond, tid, seed, arm):
    if arm == "J":
        js = json.loads((RES / "s5a" / f"j_{cond}" / f"{tid}__{seed}.json").read_text())
    else:
        js = s5a.stored7(cond, tid, seed, arm)
    return next(r for r in js["rows"] if r["policy"] == "DRL_frozen")


def gate():
    rows, missing = [], []
    for cond in CONDS:
        for a in ARMS:
            for u in s5a.walking():
                for s in SEEDS:
                    f = OUT / f"{cond}_{a}" / f"{u['trace_id']}__{s}.json"
                    if not f.exists():
                        missing.append(f.name)
                        continue
                    m = json.loads(f.read_text())["metrics"]
                    ref = stored(cond, u["trace_id"], s, a)
                    diff = max(abs(m[k] - ref[k]) / max(1.0, abs(ref[k])) for k in GATE_KEYS)
                    rows.append((cond, a, u["trace_id"], s, m["p95_delay_s"], ref["p95_delay_s"], diff))
    bad = [r for r in rows if r[6] > 1e-9]
    ok = not missing and not bad and len(rows) == len(CONDS) * len(ARMS) * 13 * len(SEEDS)
    lines = ["# S7a gate: LyDROO runs vs stored JSON (prereg v1.18)", "",
             f"Runs compared: {len(rows)} of {len(CONDS) * len(ARMS) * 13 * len(SEEDS)}; missing: {len(missing)}.",
             f"Keys: {', '.join(GATE_KEYS)} (relative difference, tolerance 1e-9). Max difference: "
             f"{max((r[6] for r in rows), default=float('nan')):.3g}.", ""]
    for cond in CONDS:
        for a in ARMS:
            sub = [r for r in rows if r[0] == cond and r[1] == a]
            lines.append(f"- {cond} {a}: {len(sub)} runs, mismatches {sum(r[6] > 1e-9 for r in sub)}, "
                         f"max diff {max((r[6] for r in sub), default=float('nan')):.3g}")
    if bad:
        lines += ["", "Mismatches (first 20): cond, arm, trace, seed, p95 new, p95 stored, rel diff"]
        lines += [f"- {r}" for r in bad[:20]]
    lines += ["", "**GATE PASS**" if ok else "**GATE FAIL: STOP, no regret is computed**"]
    (OUT / "S7A_GATE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return ok


# ------------------------------------------------------------------ phase 2
def job_regret(cond, arm, tid, seed):
    z = np.load(OUT / f"{cond}_{arm}" / f"{tid}__{seed}.npz")
    h, Q, Y, mode_ly, G_ly = z["h"], z["Q"], z["Y"], z["mode_ly"], z["G_ly"]
    T = len(G_ly)
    G_cd, mode_cd = np.zeros(T), np.zeros_like(mode_ly)
    for t in range(T):
        m, r = L.mode_coordinate_descent(h[t], Q[t], Y[t], L.V_ORIG)
        G_cd[t], mode_cd[t] = r[0], m
    ok = G_cd > 0
    r = np.full(T, np.nan)
    r[ok] = 100 * (G_cd[ok] - G_ly[ok]) / G_cd[ok]
    B = Q.sum(axis=1)
    q1, q2 = np.quantile(B, [1 / 3, 2 / 3])
    lev = np.where(B <= q1, 0, np.where(B <= q2, 1, 2))
    terc = [float(np.nanmean(r[lev == k])) if np.isfinite(r[lev == k]).any() else np.nan for k in range(3)]
    return dict(cond=cond, arm=arm, test=tid, seed=seed, R=float(np.nanmean(r)), R_low=terc[0], R_mid=terc[1],
                R_high=terc[2], disagree=float((mode_cd != mode_ly).any(axis=1).mean()), excluded=int((~ok).sum()),
                frames=T, neg_share=float((r[ok] < 0).mean()))


def regret(jobs):
    g = OUT / "S7A_GATE.md"
    if not g.exists() or "**GATE PASS**" not in g.read_text():
        raise SystemExit("gate missing or failed: STOP (prereg v1.18)")
    tasks = [(c, a, u["trace_id"], s) for c in CONDS for a in ARMS for u in s5a.walking() for s in SEEDS]
    env = {u["trace_id"]: u["env"] for u in s5a.walking()}
    rows = []
    with ProcessPoolExecutor(jobs) as ex:
        for f in as_completed([ex.submit(job_regret, *t) for t in tasks]):
            d = f.result()
            d["env"] = env[d["test"]]
            rows.append(d)
    import pandas as pd
    pd.DataFrame(rows).sort_values(["cond", "arm", "test", "seed"]).to_csv(OUT / "s7a_runs.csv", index=False)
    print(f"regret: {len(rows)} runs -> s7a_runs.csv")


# ------------------------------------------------------------------ analysis
def analyze():
    import pandas as pd
    D = pd.read_csv(OUT / "s7a_runs.csv")
    b7 = pd.read_csv(RES / "s5a" / "s5a_b7_tests.csv")
    out, seed = [], 1200

    def cell(df, col, cond, name):
        nonlocal seed
        est, bs = s1b.boot_cell(df, col, seed=seed)
        seed += 1
        out.append(dict(cond=cond, quantity=name, est=est, lo=float(np.percentile(bs, 2.5)),
                        hi=float(np.percentile(bs, 97.5)), p_boot=s1b.pboot(bs)))

    for cond in CONDS:
        P = D[D.cond == cond].pivot_table(index=["test", "env", "seed"], columns="arm", values="R").reset_index()
        for a in ARMS:
            cell(D[(D.cond == cond) & (D.arm == a)], "R", cond, f"R_{a}")
        P["dR"] = P["T"] - P["J"]
        P["JS"] = P["J"] - P["S"]
        cell(P, "dR", cond, "d_R = R_T - R_J")
        cell(P, "JS", cond, "R_J - R_S")
        for lv in ("R_low", "R_mid", "R_high"):
            for a in ARMS:
                cell(D[(D.cond == cond) & (D.arm == a)], lv, cond, f"{lv}_{a}")
        for a in ARMS:
            cell(D[(D.cond == cond) & (D.arm == a)], "disagree", cond, f"disagree_{a}")
    R = pd.DataFrame(out)
    R.to_csv(OUT / "s7a_b_tests.csv", index=False)

    def q(cond, name):
        return R[(R.cond == cond) & (R.quantity == name)].iloc[0]

    rules = []
    for cond in CONDS:
        dR = q(cond, "d_R = R_T - R_J")
        do = b7[(b7.cond == cond) & (b7.metric == "p95") & (b7.quantity == "d_order")].iloc[0]
        if dR.lo > 0:
            rules.append(f"{cond}: rule 1 (CI of d_R above 0): temporal order makes per-frame decisions worse")
        elif dR.lo <= 0 <= dR.hi and do.lo > 0:
            rules.append(f"{cond}: rule 2 (CI of d_R contains 0, d_order > 0): per-frame decisions equally poor on "
                         "both arms; the gap widens through queue dynamics")
        else:
            rules.append(f"{cond}: rules 1-2 do not apply (d_R [{dR.lo:.3g}, {dR.hi:.3g}], d_order CI "
                         f"[{do.lo:.3g}, {do.hi:.3g}])")
    rs = all(q(c, "R_S").lo > 0 for c in CONDS)
    rules.append(f"rule 3 (R_S CI above 0 in every condition): {'yes' if rs else 'no'}")
    agg = D.groupby(["cond", "arm"]).agg(runs=("R", "size"), excluded_frames=("excluded", "sum"),
                                         frames=("frames", "sum"), neg_share=("neg_share", "mean")).reset_index()
    per = D.groupby(["cond", "arm", "env", "test"])[["R", "disagree"]].mean().round(3).reset_index()
    per.to_csv(OUT / "s7a_b_per_trace.csv", index=False)
    txt = ("# S7a part B: per-frame regret of LyDROO against CD at LyDROO's states (prereg v1.18, exploratory)\n\n"
           "r_t = 100 (G_CD - G_Ly) / G_CD over frames with G_CD > 0 (positive: LyDROO worse); R = run mean; "
           "terciles of total backlog within each run; disagree = share of frames with a different offloading set. "
           "Stratified bootstrap env -> trace -> seed, 10 000 resamples, seeds from 1200; CIs are descriptive.\n\n"
           + R.round(4).to_markdown(index=False) + "\n\n**Reading rules:**\n\n" + "\n".join(f"- {r}" for r in rules)
           + "\n\n## Bookkeeping\n\n" + agg.to_markdown(index=False) + "\n")
    (OUT / "S7A_B_REPORT.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "gate", "regret", "analyze"])
    ap.add_argument("cond", nargs="?", choices=CONDS)
    ap.add_argument("--jobs", type=int, default=9)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.cond, a.jobs)
    elif a.cmd == "gate":
        gate()
    elif a.cmd == "regret":
        regret(a.jobs)
    else:
        analyze()
