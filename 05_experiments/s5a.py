"""S5a (prereg v1.17): joint twin J (B7) for LyDROO vs H2 in three conditions, and the T/S twin for DROO (B6).

J keeps every row (the N-device vector of one frame) of the intact arm T and permutes only the order of the rows.
Test: H_J = H_T[pi] with the permutation pi of arm S (s1b.shuffle_perms). Training (prereg v1.17a): H_J = H_T[rho],
rho a permutation of all 10 001 rows of the T training matrix (the T stream is not n-periodic: the circular shift by
1000 i over L = 10 001 wraps), rho = default_rng([70 000 + seed, crc32(trace)]).permutation(L).

    H24_DATA_ROOT=... uv run python 05_experiments/s5a.py checks                 # three J checks (no policy run)
    H24_DATA_ROOT=... uv run python 05_experiments/s5a.py checkT --jobs 3         # arm T re-run vs stored JSON
    H24_DATA_ROOT=... uv run python 05_experiments/s5a.py run7 {orig,gain,load} --jobs 9
    H24_DATA_ROOT=... uv run python 05_experiments/s5a.py run6 --jobs 9 [--arms T,S]
    uv run --with tabulate python 05_experiments/s5a.py analyze7 | analyze6

Per-job JSON in results/s5a/<part>/ (not committed); reports and CSV in results/s5a/.
"""
from __future__ import annotations

import hashlib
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
import s4c  # noqa: E402
from h24 import lyenv as L  # noqa: E402

RES = H24 / "05_experiments" / "results"
OUT = RES / "s5a"
SEEDS = list(range(10))
TRAIN = s1b.TRAIN_FRAMES
COND = {"orig": ("median", 3.0), "gain": ("linear", 3.0), "load": ("median", 2.0)}


def walking():
    return s4c.walking_units()


def unit(tid):
    import t6
    return {u["trace_id"]: u for u in t6.units()}[tid]


def parts(u):
    import t6
    return u["rate"][: int(0.5 * u["T"])], t6.test_segment(u)


def j_rho(tid, seed, n_rows):
    """prereg v1.17a: permutation of all rows of the T training matrix."""
    import zlib
    return np.random.default_rng([70_000 + seed, zlib.crc32(tid.encode())]).permutation(n_rows)


def matrices(to_h, x, seg, px, ps, arm, tid=None, seed=None):
    """(training matrix, test matrix) of one arm under the mapping to_h; T and S exactly as s1b.job_s6 / s4c.job_twin."""
    import t6
    if arm == "S":
        x, seg = x[px], seg[ps]
    Htr = to_h(t6.stream(x, TRAIN))
    Hte = to_h(seg)
    if arm == "J":
        Htr = Htr[j_rho(tid, seed, len(Htr))]
        Hte = Hte[ps]
    return Htr, Hte


def to_h_for(mapping, rr):
    if mapping == "median":
        return lambda r: L.trace_to_h(r, r_ref=rr, s_max=s1b.S_CAP)
    return lambda r: s4c.trace_to_h_linear(r, rr)


# ------------------------------------------------------------------ B7 jobs
def job7(cond, tid, seed, arm):
    mapping, lam = COND[cond]
    L.LAMBDA = float(lam)
    t0 = time.time()
    u = unit(tid)
    rr = s1b.rref_value("median", u["env"])
    x, seg = parts(u)
    px, ps = s1b.shuffle_perms(tid, seed, len(x), len(seg))
    Htr, Hte = matrices(to_h_for(mapping, rr), x, seg, px, ps, arm, tid, seed)
    mem = s1b.train_actor(Htr, seed, "causal")
    np.random.seed(50_000 + seed)
    log_d, _ = L.run("drl", Hte, np.random.default_rng(90_000 + seed), mem=mem, learn=False, csi="causal")
    log_h, _ = L.run("lyap", Hte, np.random.default_rng(90_000 + seed), V=L.V_ORIG, csi="causal")
    rows = [dict(policy="DRL_frozen", **s1b.metrics(log_d)), dict(policy="H2", **s1b.metrics(log_h))]
    return dict(cond=cond, test=tid, env=u["env"], seed=seed, arm=arm, mapping=mapping, lam=lam, rows=rows,
                wall_s=time.time() - t0, prereg="v1.17")


def stored7(cond, tid, seed, arm):
    if cond == "orig":
        f = RES / "s1b" / "s1b6" / f"{tid}__{seed}__causal__{arm}.json"
    else:
        f = RES / "s4c" / {"gain": "b4", "load": "b3"}[cond] / f"{tid}__{seed}__{arm}.json"
    return json.loads(f.read_text())


# ------------------------------------------------------------------ B6 jobs (DROO, WPMEC model)
def kh(*p):
    return hashlib.sha1("|".join(map(str, p)).encode()).hexdigest()[:12]


def job6(tid, seed, arm):
    import torch
    from h24 import wpmec as W
    torch.set_num_threads(1)
    t0 = time.time()
    u = unit(tid)
    x, seg = parts(u)
    px, ps = s1b.shuffle_perms(tid, seed, len(x), len(seg))
    xa, sa = (x[px], seg[ps]) if arm == "S" else (x, seg)
    Htr = W.trace_to_h(np.resize(xa, TRAIN + 1))       # as phase_b.job_drl
    Hs = W.trace_to_h(sa)
    if arm == "J":
        Htr = Htr[j_rho(tid, seed, len(Htr))]
        Hs = Hs[ps]
    mem = W.new_actor(seed)
    W.run_droo(mem, Htr, learn=True, csi="causal")
    np.random.seed(50_000 + seed)
    q_droo = W.run_droo(mem, Hs, learn=False, csi="causal")
    q_cd = W.run_fixed(Hs, "CD", "causal")
    if arm == "T":
        # the arm-T test matrix does not depend on the seed: reuse the per-frame optimum stored by phase B (same
        # wpmec.trace_to_h of the same test segment), and recompute the first three frames as a spot check
        opt = np.asarray(json.loads((RES / "t6" / "phase_b" / "opt" / f"{kh('opt', tid)}.json").read_text())["opt"])
        assert len(opt) == len(Hs) - 1
        assert all(abs(W.frame_optimum(Hs[t + 1]) - opt[t]) <= 1e-12 for t in range(3)), "stored optimum differs"
    else:
        opt = np.array([W.frame_optimum(Hs[t + 1]) for t in range(len(Hs) - 1)])
    return dict(test=tid, env=u["env"], seed=seed, arm=arm, qhat_DROO=float(np.mean(q_droo / opt)),
                qhat_CD=float(np.mean(q_cd / opt)), q_droo=q_droo.tolist(), q_cd=q_cd.tolist(), opt=opt.tolist(),
                wall_s=time.time() - t0, prereg="v1.17")


# ------------------------------------------------------------------ pool
def _pool(tasks, jobs, label):
    todo = [t for t in tasks if not (OUT / t[0] / f"{t[1]}.json").exists()]
    print(f"{label}: {len(todo)} of {len(tasks)} jobs", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(t[2], *t[3]): t for t in todo}
        for k, f in enumerate(as_completed(futs), 1):
            part, name = futs[f][:2]
            (OUT / part).mkdir(parents=True, exist_ok=True)
            (OUT / part / f"{name}.json").write_text(json.dumps(f.result()))
            if k % 10 == 0 or k == len(futs):
                print(f"{label} {k}/{len(futs)} {time.strftime('%H:%M:%S')}", flush=True)


def run7(cond, jobs):
    chk = OUT / "S5A_CHECKS.md"
    if not chk.exists() or "ALL CHECKS PASS" not in chk.read_text():
        raise SystemExit("J checks missing or failed: STOP (prereg v1.17)")
    t = OUT / "S5A_CHECKT.md"
    if not t.exists() or "ALL MATCH" not in t.read_text():
        raise SystemExit("arm-T code-path check missing or failed: STOP (prereg v1.17)")
    tasks = [(f"j_{cond}", f"{u['trace_id']}__{s}", job7, (cond, u["trace_id"], s, "J")) for u in walking() for s in SEEDS]
    _pool(tasks, jobs, f"B7 {cond}")


def run6(jobs, arms):
    tasks = [("droo", f"{u['trace_id']}__{s}__{a}", job6, (u["trace_id"], s, a))
             for a in arms for u in walking() for s in SEEDS]
    _pool(tasks, jobs, f"B6 {''.join(arms)}")


# ------------------------------------------------------------------ checks
def _acf1(c):
    a, b = c[:-1] - c[:-1].mean(), c[1:] - c[1:].mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else np.nan


def _corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else np.nan


def checks():
    """Three J checks under each mapping (rate, gain-proportional), every walking trace x seed, both parts."""
    import pandas as pd
    rows = []
    for u in walking():
        tid = u["trace_id"]
        rr = s1b.rref_value("median", u["env"])
        x, seg = parts(u)
        for mapping in ("median", "linear"):
            to_h = to_h_for(mapping, rr)
            for s in SEEDS:
                px, ps = s1b.shuffle_perms(tid, s, len(x), len(seg))
                M = {a: matrices(to_h, x, seg, px, ps, a, tid, s) for a in ("T", "S", "J")}
                for part, k, ref in (("test", 1, lambda A: A), ("train", 0, lambda A: A)):
                    T_, S_, J_ = (ref(M["T"][k]), ref(M["S"][k]), ref(M["J"][k]))
                    ms = all(np.array_equal(np.sort(T_[:, i]), np.sort(J_[:, i])) for i in range(L.N))
                    T_, S_, J_ = np.log(T_), np.log(S_), np.log(J_)   # correlations on log h (h > 0; tames the exponential tail)
                    cT = np.mean([_corr(T_[:, i], T_[:, i + 1]) for i in range(L.N - 1)])
                    cJ = np.mean([_corr(J_[:, i], J_[:, i + 1]) for i in range(L.N - 1)])
                    cS = np.mean([_corr(S_[:, i], S_[:, i + 1]) for i in range(L.N - 1)])
                    aT = np.nanmean([_acf1(T_[:, i]) for i in range(L.N)])
                    aJ = np.nanmean([_acf1(J_[:, i]) for i in range(L.N)])
                    aS = np.nanmean([_acf1(S_[:, i]) for i in range(L.N)])
                    rows.append(dict(env=u["env"], test=tid, seed=s, mapping=mapping, part=part, multiset_equal=ms,
                                     corr_T=cT, corr_J=cJ, corr_S=cS, corr_absdiff_JT=abs(cJ - cT),
                                     acf1_T=aT, acf1_J=aJ, acf1_S=aS))
    D = pd.DataFrame(rows)
    ok_ms = bool(D.multiset_equal.all())
    ok_c = bool((D.corr_absdiff_JT < 1e-9).all())
    grp = D.groupby(["mapping", "part", "env"])
    ok_cs = bool((grp.corr_S.median().abs() < 0.1).all())
    ok_a = bool((grp.acf1_J.median().abs() < 0.1).all())
    S = (D.groupby(["mapping", "part", "env"])
         .agg(pairs=("seed", "size"), multiset_equal=("multiset_equal", "all"), corr_T_med=("corr_T", "median"),
              corr_J_med=("corr_J", "median"), corr_S_med=("corr_S", "median"), max_abs_JT=("corr_absdiff_JT", "max"),
              max_abs_corr_S=("corr_S", lambda v: v.abs().max()), acf1_T_med=("acf1_T", "median"),
              acf1_J_med=("acf1_J", "median"), acf1_S_med=("acf1_S", "median"),
              max_abs_acf1_J=("acf1_J", lambda v: v.abs().max())).reset_index())
    OUT.mkdir(parents=True, exist_ok=True)
    S.to_csv(OUT / "s5a_checks_env.csv", index=False)
    from analyze_t6 import md
    verdict = ("ALL CHECKS PASS" if (ok_ms and ok_c and ok_cs and ok_a) else
               f"CHECK FAILED: multiset {ok_ms}, corr J=T {ok_c}, |median corr S|<0.1 {ok_cs}, |median acf1 J|<0.1 {ok_a} -> STOP")
    txt = ("# S5a: three checks of the joint twin J (prereg v1.17)\n\n"
           f"{len(D)} (trace, seed, mapping, part) cells. Criteria: multiset identical and |corr_J - corr_T| < 1e-9 in every "
           "cell (exact properties of J); 'near zero' for corr_S and acf1_J read as |median| < 0.1 per (mapping, part, "
           "environment), with the maxima reported (a single correlation over ~105-519 frames has a sampling SD near 0.05-0.1). "
           "Correlations are computed on log h (monotone; under the rate mapping h is exponential in throughput and a few "
           "extreme values would dominate a Pearson coefficient).\n\n"
           + md(S.round(4), False) + "\nTraining part: all 10 001 rows of the T training matrix (prereg v1.17a).\n"
           + f"\n**{verdict}**\n")
    (OUT / "S5A_CHECKS.md").write_text(txt)
    print(txt)


def check_t(jobs):
    """Arm T through this script's code path, one (trace, seed) per condition, against the stored JSON."""
    tid, seed = walking()[0]["trace_id"], 0
    out, ok = [], True
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(job7, c, tid, seed, "T"): c for c in COND}
        for f in as_completed(futs):
            c = futs[f]
            new, old = f.result(), stored7(c, tid, seed, "T")
            for a, b in zip(new["rows"], old["rows"]):
                d = max(abs(a[k] - b[k]) for k in ("p95_delay_s", "mean_delay_s", "backlog_norm"))
                ok &= d <= 1e-9 and a["policy"] == b["policy"]
                out.append(f"| {c} | {a['policy']} | {a['p95_delay_s']:.4f} | {b['p95_delay_s']:.4f} | {d:.3g} |")
    txt = (f"# S5a: arm T through s5a.py vs stored JSON ({tid}, seed {seed})\n\n| cond | policy | p95 new | p95 stored | max diff |\n|---|---|---|---|---|\n"
           + "\n".join(sorted(out)) + f"\n\n**{'ALL MATCH' if ok else 'MISMATCH: STOP'}**\n")
    (OUT / "S5A_CHECKT.md").write_text(txt)
    print(txt)


# ------------------------------------------------------------------ analysis
def _delta_table(cond):
    import pandas as pd
    rows = []
    for u in walking():
        for s in SEEDS:
            for arm in ("T", "S", "J"):
                r = (json.loads((OUT / f"j_{cond}" / f"{u['trace_id']}__{s}.json").read_text()) if arm == "J"
                     else stored7(cond, u["trace_id"], s, arm))
                m = {x["policy"]: x for x in r["rows"]}
                for met, key in (("p95", "p95_delay_s"), ("backlog", "backlog_norm")):
                    rows.append(dict(test=u["trace_id"], env=u["env"], seed=s, arm=arm, metric=met,
                                     delta=(m["DRL_frozen"][key] - m["H2"][key]) / m["H2"][key]))
    D = pd.DataFrame(rows)
    return D.pivot_table(index=["metric", "test", "env", "seed"], columns="arm", values="delta").reset_index()


def holm(ps):
    order = np.argsort(ps)
    adj, run = np.empty(len(ps)), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def analyze7():
    import pandas as pd
    from analyze_t6 import md
    out, per, ident = [], [], []
    for ci, cond in enumerate(COND):
        if not (OUT / f"j_{cond}").exists() or len(list((OUT / f"j_{cond}").glob("*.json"))) < 130:
            continue
        P = _delta_table(cond)
        P["d_order"], P["d_dep"], P["d"] = P["T"] - P["J"], P["J"] - P["S"], P["T"] - P["S"]
        ident.append(float((P.d - P.d_order - P.d_dep).abs().max()))
        for mi, met in enumerate(("p95", "backlog")):
            w = P[P.metric == met]
            for qi, q in enumerate(("T", "J", "S", "d_order", "d_dep", "d")):
                m, bs = s1b.boot_cell(w, q, seed=1000 + 100 * ci + 10 * mi + qi)
                out.append(dict(cond=cond, metric=met, quantity=q, est=100 * m, lo=100 * np.percentile(bs, 2.5),
                                hi=100 * np.percentile(bs, 97.5), p_boot=s1b.pboot(bs)))
            g = w.groupby(["env", "test"])[["T", "J", "S", "d_order", "d_dep"]].mean().mul(100).round(2).reset_index()
            per.append(g.assign(cond=cond, metric=met))
    R = pd.DataFrame(out)
    R["p_holm"] = np.nan
    fam = (R.cond == "orig") & (R.metric == "p95") & R.quantity.isin(["d_order", "d_dep"])
    if fam.sum() == 2:
        R.loc[fam, "p_holm"] = holm(R.loc[fam, "p_boot"].to_numpy())
    R.to_csv(OUT / "s5a_b7_tests.csv", index=False)
    Pt = pd.concat(per)
    Pt.to_csv(OUT / "s5a_b7_per_trace.csv", index=False)
    rules = []
    o = R[(R.cond == "orig") & (R.metric == "p95")].set_index("quantity")
    if len(o):
        if o.loc["d_order", "lo"] <= 0 <= o.loc["d_order", "hi"]:
            rules.append("R2 FIRES: CI of d_order (orig, p95) contains 0 -> STOP, report to Cowork, do not edit the paper")
        for c in R.cond.unique():
            for met in ("p95", "backlog"):
                r = R[(R.cond == c) & (R.metric == met) & (R.quantity == "d_dep")].iloc[0]
                if r.lo <= 0 <= r.hi:
                    rules.append(f"R1 ({c}, {met}): CI of d_dep contains 0 -> 'contributed nothing measurable'")
    txt = ("# S5a B7: joint twin J (prereg v1.17)\n\nDelta = (LyDROO frozen - H2)/H2 (%) per arm; d_order = Delta_T - Delta_J, "
           "d_dep = Delta_J - Delta_S, d = d_order + d_dep (pp). Bootstrap env -> trace -> seed, 10 000 resamples, seeds from 1000. "
           "T and S from the stored runs; J new. Holm over {d_order, d_dep} of the original condition, p95 (family v1.17).\n\n"
           f"Identity check max |d - d_order - d_dep| per (trace, seed): {max(ident) if ident else 'n/a'}\n\n"
           + md(R.round(4), False) + "\n**Rules:** " + ("; ".join(rules) if rules else "none") + "\n\n## Per trace (mean over seeds, %)\n\n"
           + md(Pt, False))
    (OUT / "S5A_B7_REPORT.md").write_text(txt)
    print(txt)


def analyze6():
    import pandas as pd
    from analyze_t6 import md
    rows = []
    for f in (OUT / "droo").glob("*.json"):
        r = json.loads(f.read_text())
        rows.append(dict(test=r["test"], env=r["env"], seed=r["seed"], arm=r["arm"], dq=r["qhat_DROO"] - r["qhat_CD"],
                         qd=r["qhat_DROO"], qc=r["qhat_CD"], wall=r["wall_s"]))
    D = pd.DataFrame(rows)
    P = D.pivot_table(index=["test", "env", "seed"], columns="arm", values="dq").reset_index()
    P["d"] = P["T"] - P["S"]
    arms = [a for a in ("T", "S", "J") if a in P]
    if "J" in P:
        P["d_order"], P["d_dep"] = P["T"] - P["J"], P["J"] - P["S"]
    out = []
    for qi, q in enumerate(arms + ["d"] + (["d_order", "d_dep"] if "J" in P else [])):
        m, bs = s1b.boot_cell(P, q, seed=1100 + qi)
        out.append(dict(quantity=("dQ_" + q) if q in arms else q, est=m, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5),
                        p_boot=s1b.pboot(bs)))
    R = pd.DataFrame(out)
    R.to_csv(OUT / "s5a_b6_tests.csv", index=False)
    means = D.groupby("arm")[["qd", "qc"]].mean().rename(columns={"qd": "Qhat_DROO", "qc": "Qhat_CD"}).reset_index()
    g = P.groupby(["env", "test"])[arms + ["d"]].mean().round(5).reset_index()
    g.to_csv(OUT / "s5a_b6_per_trace.csv", index=False)
    r = R[R.quantity == "d"].iloc[0]
    rule = "CI of d contains 0 -> write exactly that" if r.lo <= 0 <= r.hi else "CI of d excludes 0"
    txt = ("# S5a B6: T/S twin for DROO on its WPMEC model (prereg v1.17)\n\nQhat = mean over test frames of Q/frame optimum; "
           "dQ = Qhat_DROO - Qhat_CD (absolute); d = dQ_T - dQ_S. ST, causal, 13 walking traces x 10 seeds; bootstrap seeds from 1100.\n\n"
           + md(means.round(5), False) + "\n" + md(R.round(5), False) + f"\n**Rule:** {rule}\n\nMedian job time: {D.wall.median():.0f} s\n\n"
           "## Per trace (mean over seeds)\n\n" + md(g, False))
    (OUT / "S5A_B6_REPORT.md").write_text(txt)
    print(txt)


def check6():
    """DROO and CD on arm T through job6 vs stored phase B (ST causal), per trace and seed (from finished T jobs)."""
    B = RES / "t6" / "phase_b"
    worst, n = 0.0, 0
    for f in (OUT / "droo").glob("*__T.json"):
        r = json.loads(f.read_text())
        old = json.loads((B / "drl" / f"{kh('drl', 'ST__' + r['test'], r['seed'], 'causal')}.json").read_text())["rows"][r["test"]]
        fx = json.loads((B / "fixed" / f"{kh('fixed', r['test'], 'causal')}.json").read_text())["rows"]["CD"]
        op = json.loads((B / "opt" / f"{kh('opt', r['test'])}.json").read_text())["opt"]
        worst = max(worst, float(np.max(np.abs(np.array(r["q_droo"]) - old))), float(np.max(np.abs(np.array(r["q_cd"]) - fx))),
                    float(np.max(np.abs(np.array(r["opt"]) - op))))
        n += 1
    txt = f"B6 arm T vs stored phase B: {n} jobs, max |diff| over per-frame Q (DROO, CD, optimum) = {worst:.3g} -> {'MATCH' if worst <= 1e-9 else 'MISMATCH: STOP'}"
    (OUT / "S5A_CHECK6.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 9
    if a[0] == "checks":
        checks()
    elif a[0] == "checkT":
        check_t(jobs)
    elif a[0] == "run7":
        run7(a[1], jobs)
    elif a[0] == "run6":
        arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else ["T", "S"]
        run6(jobs, arms)
    elif a[0] == "check6":
        check6()
    elif a[0] == "analyze7":
        analyze7()
    elif a[0] == "analyze6":
        analyze6()
