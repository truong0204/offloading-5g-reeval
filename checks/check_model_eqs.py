"""Numerical check that the equations of Section "System model and metric" match the code that produced the results.

    uv run python checks/check_model_eqs.py

Random states only (no trace, no test segment). Three checks:
  (a) data-queue update, eq. (eq:queue): Q_i(t+1) = max(Q_i(t) + A_i(t) - D_i(t), 0), Q_i(1) = 0, D_i(t) <= Q_i(t),
      against the queues logged by h24.lyenv.run over 1 000 frames (H2 policy, synthetic i.i.d. channel);
  (b) per-frame objective, eq. (eq:p2): sum_i (Q_i + V w_i) D_i - sum_i 10 Y_i e_i, against the value returned by the
      released critic Algo1_NUM for 1 000 random (mode, channel, Q, Y);
  (c) FIFO delay, eq. (eq:delay): delta_i(t) = max(k*_i(t) - t, 1), k*_i(t) = min{k : S_i(k) >= C_i(t)}, censored at
      T - t when k* does not exist, against h24.lyenv.fifo_delays on 100 random arrival / service sequences.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H24 / "04_code" / "src"))
from h24 import lyenv as L  # noqa: E402


def check_queue():
    rng = np.random.default_rng(1)
    H = L.iid_rician_h(1001, rng)
    log, _ = L.run("lyap", H, np.random.default_rng(2), V=L.V_ORIG, csi="causal")
    A, D, Q = log.arrivals, log.served, log.Q
    Qf = np.zeros_like(Q)
    for t in range(1, len(Q)):
        Qf[t] = np.maximum(Qf[t - 1] + A[t - 1] - D[t - 1], 0)
    return float(np.abs(Qf - Q).max()), bool((D <= Q + 1e-9).all()), len(Q)


def check_objective():
    rng = np.random.default_rng(3)
    worst = 0.0
    for _ in range(1000):
        mode = rng.integers(0, 2, L.N)
        h = L.iid_rician_h(1, rng)[0]
        Q = rng.uniform(0, 50, L.N)
        Y = rng.uniform(0, 5, L.N) * (rng.random(L.N) < 0.7)
        f, D, e = L.Algo1_NUM(mode, h, L.WEIGHTS, Q, Y, L.V_ORIG)
        mine = float(np.sum((Q + L.V_ORIG * L.WEIGHTS) * D) - np.sum(10.0 * Y * e))
        worst = max(worst, abs(mine - f) / max(1.0, abs(f)))
    return worst


def fifo_formula(A, S):
    """Eq. (eq:delay) written from the paper, independent of the code."""
    T, n = A.shape
    out = []
    for i in range(n):
        C = np.cumsum(A[:, i])          # C_i(t): data arrived up to and including frame t
        Sc = np.cumsum(S[:, i])         # S_i(k): data served up to and including frame k
        for t in range(T):
            if A[t, i] <= 0:
                continue
            ks = [k for k in range(T) if Sc[k] >= C[t] - 1e-9]
            out.append(max(ks[0] - t, 1) if ks else T - t)
    return np.array(out, float)


def check_delay():
    rng = np.random.default_rng(4)
    worst = 0.0
    for _ in range(100):
        T, n = int(rng.integers(20, 120)), int(rng.integers(1, 5))
        A = rng.exponential(3.0, (T, n))
        S = np.zeros_like(A)
        q = np.zeros(n)
        for t in range(T):                       # serve what is queued (arrivals join the queue at t + 1)
            S[t] = np.minimum(q, rng.uniform(0, 6, n))
            q = q - S[t] + A[t]
        log = L.EpisodeLog(arrivals=A, served=S, energy=np.zeros_like(A), Q=np.zeros_like(A))
        d_code, _ = L.fifo_delays(log)
        d_eq = fifo_formula(A, S)
        worst = max(worst, float(np.abs(d_code - d_eq).max()))
    return worst


if __name__ == "__main__":
    dq, causal, T = check_queue()
    print(f"(a) queue update over {T} frames: max |Q_eq - Q_code| = {dq:.3g}; D <= Q in every frame: {causal}")
    print(f"(b) per-frame objective, 1000 random states: max relative |eq - Algo1_NUM| = {check_objective():.3g}")
    print(f"(c) FIFO delay, 100 random sequences: max |delta_eq - delta_code| = {check_delay():.3g} frames")
