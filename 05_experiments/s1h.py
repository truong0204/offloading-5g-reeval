"""S1h (prereg v1.11, DECISIONS_S2g §2-3): K2 (S1b-6, dynamic tier, causal CSI) with the 'paper' actor of S1g K1-paper.

    H24_DATA_ROOT=... uv run python 05_experiments/s1h.py run     [workers]   # 260 jobs + 1 code-check job (resumable)
    uv run python 05_experiments/s1h.py analyze                              # S1H_REPORT.md, s1h_tests.csv, ...
    uv run python 05_experiments/s1h.py ktraj                                # A2/A3 K trajectories from S1g JSON (no run)

Each job is s1b.job_s6 UNCHANGED (prereg v1.7: median normalisation, train half 10 000 frames, test segment, arm T =
measured, arm S = same fixed permutation per (trace, seed) as S1b-6, DRL frozen and H2 with V = 20); the only change is
the actor factory `L.new_actor`, replaced in the job process by the 'paper' actor exactly as in s1g.k1_job:
MemoryDNN(net=[3N, 120, 80, N], lr 0.01, training_interval 10, batch 32, memory 1024), training only after > q/2 = 512
samples (s1g.patch_memory('paper')); released Adam and released K rule.
H2 does not depend on the actor; its rows are recomputed and must equal the S1b-6 JSON (checked in analyze).
Per-job JSON (contains per-trace series statistics) is NOT committed, as for S1b-6.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "05_experiments"))
RES = H24 / "05_experiments" / "results"
OUT = RES / "s1h"
JOBS = OUT / "s6_paper"
CHECK = OUT / "s6_code_check"
S1B6 = RES / "s1b" / "s1b6"
CSI = "causal"


def install_actor(variant):
    import s1b
    from s1g import patch_memory
    L = s1b.L
    memory = patch_memory(variant)
    if variant == "paper":                     # identical to s1g.k1_job
        def new_actor(seed):
            import torch
            torch.manual_seed(seed)
            np.random.seed(seed)
            return memory.MemoryDNN(net=[L.N * 3, 120, 80, L.N], learning_rate=0.01, training_interval=10, batch_size=32,
                                    memory_size=1024)
        L.new_actor = new_actor
    return s1b


def job(variant, tid, seed, arm, out):
    s1b = install_actor(variant)
    r = s1b.job_s6(tid, seed, CSI, arm)
    r["variant"] = variant
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(r))
    print("DONE", Path(out).name, f"{r['wall_s']:.0f}s", flush=True)


def jobs():
    import s1b
    U = sorted((u for u in s1b.units_main() if u["env"] in s1b.DYNAMIC), key=lambda u: u["trace_id"])
    J = [("paper", u["trace_id"], s, arm, JOBS / f"{u['trace_id']}__{s}__{CSI}__{arm}.json")
         for u in U for s in s1b.SEEDS for arm in ("T", "S")]
    J.insert(0, ("code", U[0]["trace_id"], 0, "T", CHECK / f"{U[0]['trace_id']}__0__{CSI}__T.json"))
    return J


def _sub(j):
    variant, tid, seed, arm, out = j
    if out.exists():
        return out.name, 0
    p = subprocess.run([sys.executable, __file__, "job", variant, tid, str(seed), arm, str(out)], capture_output=True, text=True)
    if p.returncode:
        Path(str(out) + ".err").write_text(p.stdout[-3000:] + p.stderr[-5000:])
    return out.name, p.returncode


def run(workers):
    J = jobs()
    assert len(J) == 261, len(J)
    with ProcessPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(_sub, j) for j in J]):
            name, rc = f.result()
            print(time.strftime("%H:%M"), "OK" if rc == 0 else f"FAIL rc={rc}", name, flush=True)
    print("S1H RUN DONE", flush=True)


# ------------------------------------------------------------------ analysis
def load(files):
    import pandas as pd
    rows = []
    for f in files:
        r = json.loads(Path(f).read_text())
        for x in r["rows"]:
            rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], csi=r["csi"], arm=r["arm"], **x))
    return pd.DataFrame(rows)


def paired(D):
    W = D.pivot_table(index=["test", "env", "seed", "csi", "arm"], columns="policy", values="p95_delay_s").reset_index()
    W["delta"] = (W.DRL_frozen - W.H2) / W.H2
    P = W.pivot_table(index=["test", "env", "seed", "csi"], columns="arm", values="delta").reset_index()
    P["d"] = P["T"] - P["S"]
    return W, P


def ktraj():
    import pandas as pd
    R = []
    for f in sorted((RES / "s1g" / "k3").glob("A[23]_*.json")):
        r = json.loads(f.read_text())
        k = np.array(r["K_by_1000"])
        final = k[-1]
        same = np.isclose(k, final)
        first_final = int(len(k) - np.argmin(same[::-1])) if not same.all() else 0   # first 1000-block of the final plateau
        R.append(dict(arm=f.stem.split("_")[0], N=r["N"], seed=r["seed"], K_1k=k[0], K_10k=k[9], K_20k=k[19], K_30k=final,
                      K_min_block=k.min(), plateau_start_frame=1000 * first_final,
                      frames_on_final_K=r["n"] - 1000 * first_final, drop_last_5k=float(k[-6] - k[-1])))
    T = pd.DataFrame(R)
    T.to_csv(OUT / "a2_ktraj.csv", index=False)
    return T


def analyze():
    import pandas as pd
    import s1b
    OUT.mkdir(parents=True, exist_ok=True)
    L = ["# S1h: K2 with the 'paper' actor (prereg v1.11)", ""]
    # checks
    ref = load(sorted(S1B6.glob(f"*__{CSI}__*.json")))
    ref = ref[ref.env.isin(s1b.DYNAMIC)]
    chk = list(CHECK.glob("*.json"))
    if chk:
        c = load(chk)
        m = c.merge(ref, on=["test", "seed", "csi", "arm", "policy"], suffixes=("", "_ref"))
        L.append(f"Pipeline check (released actor, {c.test.iloc[0]}, seed 0, causal, T) vs S1b-6: {len(m)} rows, "
                 f"max |Δp95| = {np.abs(m.p95_delay_s - m.p95_delay_s_ref).max():.3g} s.")
    D = load(sorted(JOBS.glob("*.json")))
    h = D[D.policy == "H2"].merge(ref[ref.policy == "H2"], on=["test", "seed", "csi", "arm", "policy"], suffixes=("", "_ref"))
    L += [f"H2 rows recomputed in the S1h jobs vs S1b-6: {len(h)} rows, max |Δp95| = "
          f"{np.abs(h.p95_delay_s - h.p95_delay_s_ref).max():.3g} s.", ""]
    n_jobs = len(list(JOBS.glob("*.json")))
    _, P = paired(D)
    _, Pr = paired(ref)
    # S1b-6 bootstrap seeds of the causal (k = 0) dynamic (j = 1) cell: T 10, S 11, d 12
    out = []
    for name, X in (("paper (S1h)", P), ("released (S1b-6)", Pr)):
        r = dict(actor=name, n_traces=X.test.nunique(), n_seeds=X.seed.nunique(), n_pairs=int(X.d.notna().sum()))
        for i, col in enumerate(["T", "S", "d"]):
            est, bs = s1b.boot_cell(X, col, seed=10 + i)
            r.update({f"{col}_est": est, f"{col}_lo": np.percentile(bs, 2.5), f"{col}_hi": np.percentile(bs, 97.5)})
            if col == "d":
                r["p_boot"] = s1b.pboot(bs)
        out.append(r)
    # descriptive: paired difference of d between actors
    M = P.merge(Pr, on=["test", "env", "seed", "csi"], suffixes=("_p", "_r"))
    M["dd"] = M.d_p - M.d_r
    est, bs = s1b.boot_cell(M, "dd", seed=13)
    R = pd.DataFrame(out)
    R.to_csv(OUT / "s1h_tests.csv", index=False)
    ref_d = float(R.loc[R.actor == "released (S1b-6)", "d_est"].iloc[0])
    p = R.iloc[0]
    if n_jobs < 260:
        rule = f"INCOMPLETE ({n_jobs}/260 jobs): no reading."
    elif p.d_lo > 0:
        rule = "CI of d_paper excludes 0 (positive) → **\"K2 holds under both training settings\"**; report both values."
    elif p.d_lo <= 0 <= p.d_hi and p.d_est >= 0.5 * ref_d:
        rule = (f"CI of d_paper contains 0, point estimate ≥ half of the S1b-6 value ({100 * 0.5 * ref_d:.2f} pp) → "
                "**\"same direction, not significant under the paper-stated settings\"**.")
    else:
        rule = "Neither → **K2 depends on the training configuration**; write so in the abstract."

    def f(r, c):
        return f"{100 * r[f'{c}_est']:+.2f} [{100 * r[f'{c}_lo']:+.2f}; {100 * r[f'{c}_hi']:+.2f}]"
    L += [f"Jobs: {n_jobs}/260. Dynamic tier (E1 + E3), causal CSI, DRL frozen vs H2 on p95, d = Δ_T − Δ_S paired by "
          "(trace, seed); mean over traces of the mean over seeds; CI stratified bootstrap env → trace → seed, 10 000 "
          "resamples, S1b-6 seeds. One preregistered test (no Holm family).", "",
          f"**Preregistered reading (v1.11 H-3):** {rule}", "",
          "| actor | traces | seeds | Δ_T (%) | Δ_S (%) | d = T − S (pp) | p boot |", "|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        L.append(f"| {r.actor} | {r.n_traces} | {r.n_seeds} | {f(r, 'T')} | {f(r, 'S')} | {f(r, 'd')} | {r.p_boot:.4f} |")
    L += ["", f"Descriptive (not preregistered as a test): d_paper − d_released paired by (trace, seed) = "
          f"{100 * est:+.2f} pp [{100 * np.percentile(bs, 2.5):+.2f}; {100 * np.percentile(bs, 97.5):+.2f}].", "",
          "## By environment (mean over traces of the mean over seeds; descriptive)", "",
          "| actor | env | Δ_T (%) | Δ_S (%) | d (pp) |", "|---|---|---|---|---|"]
    for name, X in (("paper", P), ("released", Pr)):
        E = X.groupby(["env", "test"])[["T", "S", "d"]].mean().groupby("env").mean()
        for env, e in E.iterrows():
            L.append(f"| {name} | {env} | {100 * e['T']:+.2f} | {100 * e.S:+.2f} | {100 * e.d:+.2f} |")
    T = ktraj()
    L += ["", "## A2/A3 K trajectories (S1g JSON, DECISIONS_S2g §3 fix 1; descriptive, no run)", "",
          "K = mean over 1 000-frame blocks. `frames on final K` = frames since the start of the final constant plateau "
          "(block resolution).", "", T.round(2).to_markdown(index=False)]
    (OUT / "S1H_REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "job":
        job(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6])
    elif cmd == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    elif cmd == "analyze":
        analyze()
    elif cmd == "ktraj":
        OUT.mkdir(parents=True, exist_ok=True)
        print(ktraj().round(2).to_string())
