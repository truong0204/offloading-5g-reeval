"""Trace-driven version of the LyDROO system model (Bi et al., TWC 2021), CHANNEL PROCESS REPLACED ONLY.

Kept from the original (04_code/third_party/LyDROO/LyDROO.py, ResourceAllocation.py; imported unchanged):
  N=10 WDs, W=2 MHz, vu=1.1, P_max=0.1 W, f_max=300 MHz, phi=100 cycles/bit, kappa=1e-26, T=1 s frames,
  exponential arrivals lambda_i = 3 Mbps, energy threshold gamma_i = 0.08 J/frame, nu = 1000, V = 20,
  weights w_i in {1.5, 1}, per-frame resource allocation Algo1_NUM, MemoryDNN actor (OPN decoder, adaptive K).

Changed (documented in 04_code/third_party/PATCHES.md):
  1. Channel: h_i(t) from a measured UL throughput trace instead of i.i.d. Rician fading.
     Mapping (fixed BEFORE experiments, independent of any train/test statistic):
        R_i(t) = Rbar_i * r(t + o_i) / R_REF_MBPS,  s_i(t) = 2^(R_i(t) vu / W) - 1,  h_i(t) = s_i(t) N0 / P_max
     where Rbar_i is the original full-power rate of WD i at its mean path-loss gain h0_i (distance 120..255 m),
     R_REF_MBPS = 50 is a fixed unit-conversion constant, and o_i = i * floor(T/N) is a per-WD circular time
     offset (one trace -> N WDs). SNR floored at S_MIN to avoid division by zero during outages.
  2. Causality: the original assumes the current-frame channel is known at decision time. On 1-s traces that
     is future information. Here every online policy plans with h_hat(t) = h(t-1); the realised transmitted
     bits use the actual h(t) with the planned power and airtime (energy as planned). Only the oracle may see h(t).
  3. Metrics: per-arrival-batch FIFO delay (fluid FIFO on each WD's data queue) and energy per processed Mbit.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

_LY = Path(__file__).resolve().parents[2] / "third_party" / "LyDROO"
if str(_LY) not in sys.path:
    sys.path.insert(0, str(_LY))
from ResourceAllocation import Algo1_NUM  # noqa: E402  (original, unchanged)

# ---- original constants (LyDROO.py / ResourceAllocation.py) ----
N = 10
W = 2.0                 # MHz
VU = 1.1
P_MAX = 0.1
F_MAX = 300.0           # MHz
PHI = 100
CH_FACT = 1e10
D_FACT = 1e6
N0 = W * D_FACT * (10 ** (-17.4)) * (10 ** (-3)) * CH_FACT
ENERGY_THRESH = 0.08
NU = 1000.0
V_ORIG = 20.0
LAMBDA = 3.0
WEIGHTS = np.array([1.5 if i % 2 == 0 else 1.0 for i in range(N)])

# ---- H24 constants (fixed in prereg) ----
R_REF_MBPS = 50.0
S_MIN = 1e-3


def set_N(n: int, total_load_mbps: float = 30.0) -> None:
    """Prereg v1.8 (L1): change the number of WDs, as in Bi et al. 2021, Table II: fixed total workload 30 Mbps
    (lambda_i = 30 / N), WDs evenly spaced in [120, 255] m (h0_original), weights alternating 1.5 / 1 as in LyDROO.py.
    set_N(10) restores the original constants exactly (lambda_i = 3). Module-level rebinding: call it at the start of
    a worker job; every function reads N / LAMBDA / WEIGHTS at call time (pass K_init=N to run() explicitly)."""
    global N, LAMBDA, WEIGHTS
    N = int(n)
    LAMBDA = total_load_mbps / N
    WEIGHTS = np.array([1.5 if i % 2 == 0 else 1.0 for i in range(N)])


def h0_original() -> np.ndarray:
    dist = np.linspace(120, 255, N)
    Ad, fc, le, c = 3, 915e6, 3, 3e8
    return Ad * (c / 4 / math.pi / fc / dist) ** le * CH_FACT     # scaled, as fed to Algo1_NUM


def rbar_original() -> np.ndarray:
    return W / VU * np.log2(1 + h0_original() / N0 * P_MAX)


def trace_to_h(rate_mbps: np.ndarray, r_ref: float = R_REF_MBPS, s_max: float | None = None) -> np.ndarray:
    """(T,) measured rate -> (T, N) scaled channel gains with per-WD circular offsets.
    r_ref: unit-conversion constant (default 50 Mbps, prereg v1); other values only in the S1b-4 sensitivity arm.
    s_max: optional SNR cap (S1b-4 only: 1e30, an overflow guard; at r_ref = 25 the SNR reaches ~1e44, beyond float32
    in the actor input). Default None = no cap, identical to phases A-D."""
    T = len(rate_mbps)
    off = (np.arange(N) * (T // N)) % T
    idx = (np.arange(T)[:, None] + off[None, :]) % T
    R = rbar_original()[None, :] * rate_mbps[idx] / r_ref
    s = np.maximum(2 ** (R * VU / W) - 1, S_MIN)
    if s_max is not None:
        s = np.minimum(s, s_max)
    return s * N0 / P_MAX


def iid_rician_h(T: int, rng: np.random.Generator, factor: float = 0.3) -> np.ndarray:
    """(T, N) channel gains of the ORIGINAL LyDROO setting: racian_mec(h0, 0.3) * CHFACT of LyDROO.py, i.i.d. across
    frames and WDs, drawn from a dedicated generator (the original uses the global numpy RNG). Same scaling as
    trace_to_h (h0_original already includes CH_FACT; the Rician gain is linear in h0). Prereg v1.5 / S1b-1."""
    h0 = h0_original()[None, :]
    beta = np.sqrt(h0 * factor)
    sigma = np.sqrt(h0 * (1 - factor) / 2)
    x = sigma * rng.standard_normal((T, N)) + beta
    y = sigma * rng.standard_normal((T, N))
    return x ** 2 + y ** 2


def realise(rate_plan: np.ndarray, energy_plan: np.ndarray, mode: np.ndarray, h_hat: np.ndarray,
            h_true: np.ndarray, Q: np.ndarray) -> np.ndarray:
    """Bits actually processed when the plan (made with h_hat) meets the true channel h_true."""
    out = rate_plan.copy()
    for i in np.where(mode == 1)[0]:
        r, e = rate_plan[i], energy_plan[i]
        if r <= 0 or e <= 0:
            out[i] = 0.0
            continue
        s_hat, s_true = h_hat[i] / N0, h_true[i] / N0
        # solve for transmit power p: r/e = (W/vu) log2(1 + s_hat p) / p  (decreasing in p) -> bisection
        lo, hi = 1e-12, 10.0
        for _ in range(80):
            p = 0.5 * (lo + hi)
            if W / VU * np.log2(1 + s_hat * p) / p > r / e:
                lo = p
            else:
                hi = p
        tau = e / p
        out[i] = min(Q[i], tau * W / VU * np.log2(1 + s_true * p))
    return out


@dataclass
class EpisodeLog:
    arrivals: np.ndarray    # (T, N) Mbit arriving in frame t (available from frame t+1, as in LyDROO.py)
    served: np.ndarray      # (T, N) Mbit processed in frame t
    energy: np.ndarray      # (T, N) J consumed in frame t
    Q: np.ndarray           # (T, N) data queue at the start of frame t
    calls: np.ndarray | None = None   # (T,) critic calls in frame t (prereg v1.8; bookkeeping only)


def fifo_delays(log: EpisodeLog) -> tuple[np.ndarray, float]:
    """Per-batch delay in frames (fluid FIFO). Batch (t,i) is available from frame t+1 and completes at the
    first frame k whose cumulative service covers cumulative arrivals up to t. Returns (delays, frac_unserved);
    unserved batches get the right-censored delay T - t (lower bound)."""
    T, n = log.arrivals.shape
    out, uns = [], 0
    for i in range(n):
        ca = np.cumsum(log.arrivals[:, i])
        cs = np.cumsum(log.served[:, i])
        for t in range(T):
            if log.arrivals[t, i] <= 0:
                continue
            k = int(np.searchsorted(cs, ca[t] - 1e-9))
            if k >= T:
                uns += 1
                out.append(T - t)
            else:
                out.append(max(k - t, 1))
    d = np.asarray(out, dtype=float)
    return d, uns / max(len(d), 1)


def summarize(log: EpisodeLog) -> dict:
    d, uns = fifo_delays(log)
    served = log.served.sum()
    return dict(p95_delay_s=float(np.percentile(d, 95)), mean_delay_s=float(d.mean()),
                energy_J_per_Mbit=float(log.energy.sum() / max(served, 1e-9)),
                avg_power_W=float(log.energy.mean()), frac_unserved=uns,
                final_mean_queue_Mbit=float(log.Q[-1].mean()), throughput_Mbps=float(served / log.served.shape[0]))


# ------------------------------------------------------------------ mode-selection rules
CALLS = [0]          # critic-call counter (prereg v1.8, bookkeeping only; does not change any decision)


def lyap_value(mode, h, Q, Y, V):
    CALLS[0] += 1
    return Algo1_NUM(mode, h, WEIGHTS, Q, Y, V)


def mode_coordinate_descent(h, Q, Y, V, max_iter=3):
    """LyCD-style baseline (Bi et al. 2021, Sec. VI): greedy bit flips on the per-frame Lyapunov objective."""
    m = np.zeros(N, dtype=int)
    best = lyap_value(m, h, Q, Y, V)
    for _ in range(max_iter):
        improved = False
        for i in range(N):
            m2 = m.copy()
            m2[i] = 1 - m2[i]
            r = lyap_value(m2, h, Q, Y, V)
            if r[0] > best[0]:
                m, best, improved = m2, r, True
        if not improved:
            break
    return m, best


def mode_cd_budget(h, Q, Y, V, budget: int):
    """Coordinate descent (same flip order as mode_coordinate_descent) stopped after exactly `budget` critic calls
    (the all-local starting point counts as one call). Phase A2 (compute-matched comparison)."""
    m = np.zeros(N, dtype=int)
    best = lyap_value(m, h, Q, Y, V)
    calls = 1
    while calls < budget:
        improved = False
        for i in range(N):
            if calls >= budget:
                break
            m2 = m.copy()
            m2[i] = 1 - m2[i]
            r = lyap_value(m2, h, Q, Y, V)
            calls += 1
            if r[0] > best[0]:
                m, best, improved = m2, r, True
        if not improved:
            break
    return m, best


def mode_random_search(h, Q, Y, V, budget: int, rng: np.random.Generator):
    """Best of `budget` uniformly random binary modes under the same critic (phase A2)."""
    best_m, best = None, None
    for _ in range(budget):
        m = rng.integers(0, 2, size=N)
        r = lyap_value(m, h, Q, Y, V)
        if best is None or r[0] > best[0]:
            best_m, best = m, r
    return best_m, best


def mode_persistence_greedy(h_hat, Q):
    """H2: offload iff the equal-share full-power offload rate under the last observed channel beats local."""
    r_off = W / VU * np.log2(1 + h_hat / N0 * P_MAX)
    m0 = (r_off / N > F_MAX / PHI).astype(int)
    n_off = max(m0.sum(), 1)
    return (r_off / n_off > F_MAX / PHI).astype(int) * (Q > 0)


# ------------------------------------------------------------------ simulation loop
def _h_to_rate(h):
    return W / VU * np.log2(1 + h / N0 * P_MAX)


def _rate_to_h(r):
    return np.maximum(2 ** (np.asarray(r) * VU / W) - 1, S_MIN) * N0 / P_MAX


def run(policy: str, H: np.ndarray, rng: np.random.Generator, *, V: float = V_ORIG, mem=None, learn: bool = True,
        K_init: int = N, Delta: int = 32, csi: str = "causal", alpha: float = 1.0, fixed_K: int | None = None,
        budget: int | None = None, search_rng: np.random.Generator | None = None, arrivals: np.ndarray | None = None,
        q0: np.ndarray | None = None, y0: np.ndarray | None = None) -> tuple[EpisodeLog, object]:
    """Simulate len(H)-1 frames on channel matrix H (T, N). Frame t plans with H[t-1], realises with H[t].
    policy in {'drl', 'lyap', 'all_local', 'all_offload', 'naive_threshold'}; H1 = 'lyap' with EWMA predictor (alpha<1),
    H2 = 'lyap' with V=20, H3 = 'lyap' with V tuned on train data. For 'drl', `mem` is a LyDROO MemoryDNN (trained online iff learn).
    csi='causal': plan with a predictor of h(t) built from H[0..t] only (alpha=1 -> persistence h_hat = H[t];
    alpha<1 -> EWMA in the RATE domain). csi='genie': plan with the true channel H[t+1] (original papers' assumption;
    sensitivity arm only). Defaults reproduce the pre-registered pilot exactly.
    Phase A2 options: fixed_K (DRL: constant K, no adaptation -> 2K critic calls with OPN), policy 'cd_budget' /
    'random_search' with `budget` critic calls per frame (`search_rng` for random search).
    Prereg v1.5 options: `arrivals` (T, N) overrides the draw from rng (rng is then unused for arrivals); q0 / y0 set the
    data / virtual energy queues at frame 0 (warm start, S1b-4); default empty queues as before."""
    T = len(H) - 1
    A = rng.exponential(LAMBDA, size=(T, N)) if arrivals is None else np.asarray(arrivals, float)
    assert A.shape == (T, N)
    Q = np.zeros((T, N))
    Yq = np.zeros((T, N))
    if q0 is not None:
        Q[0] = q0
    if y0 is not None:
        Yq[0] = y0
    served = np.zeros((T, N))
    energy = np.zeros((T, N))
    K, k_idx_his = K_init, []
    ncalls = np.zeros(T, dtype=int)
    for t in range(T):
        c0 = CALLS[0]
        if t > 0:
            Q[t] = np.maximum(Q[t - 1] + A[t - 1] - served[t - 1], 0)
            Yq[t] = np.maximum(Yq[t - 1] + (energy[t - 1] - ENERGY_THRESH) * NU, 0)
        h_true = H[t + 1]                       # H index shifted: H[t] is the last completed second
        if csi == "genie":
            h_hat = h_true
        elif alpha >= 1.0:
            h_hat = H[t]
        else:
            r_ewma = _h_to_rate(H[t]) if t == 0 else alpha * _h_to_rate(H[t]) + (1 - alpha) * r_ewma
            h_hat = _rate_to_h(r_ewma)
        if policy == "drl":
            if fixed_K is not None:
                K = fixed_K
            elif t > 0 and t % Delta == 0 and k_idx_his:
                K = min(max(np.array(k_idx_his[-Delta:-1] or k_idx_his[-1:]) % K) + 2, N)
            x = np.concatenate((h_hat, Q[t] / 10000, Yq[t] / 10000))
            m_list = mem.decode(x, K, "OPN")
            res = [lyap_value(m, h_hat, Q[t], Yq[t], V) for m in m_list]
            k = int(np.argmax([r[0] for r in res]))
            k_idx_his.append(k)
            if learn:
                mem.encode(x, m_list[k])
            mode, (_, r_plan, e_plan) = m_list[k], res[k]
        elif policy == "lyap":
            mode, (_, r_plan, e_plan) = mode_coordinate_descent(h_hat, Q[t], Yq[t], V)
        elif policy == "cd_budget":
            mode, (_, r_plan, e_plan) = mode_cd_budget(h_hat, Q[t], Yq[t], V, budget)
        elif policy == "random_search":
            mode, (_, r_plan, e_plan) = mode_random_search(h_hat, Q[t], Yq[t], V, budget, search_rng)
        elif policy in ("all_local", "all_offload"):
            mode = np.zeros(N, dtype=int) if policy == "all_local" else np.ones(N, dtype=int)
            _, r_plan, e_plan = lyap_value(mode, h_hat, Q[t], Yq[t], V)
        elif policy == "naive_threshold":   # documented strawman, NOT used as a baseline
            mode = mode_persistence_greedy(h_hat, Q[t])
            _, r_plan, e_plan = lyap_value(mode, h_hat, Q[t], Yq[t], V)
        else:
            raise ValueError(policy)
        mode = np.asarray(mode, dtype=int)
        served[t] = np.minimum(realise(np.asarray(r_plan, float), np.asarray(e_plan, float), mode, h_hat, h_true, Q[t]), Q[t])
        energy[t] = e_plan
        ncalls[t] = CALLS[0] - c0
    return EpisodeLog(A, served, energy, Q, ncalls), mem


def new_actor(seed: int):
    import torch
    from memory import MemoryDNN  # original LyDROO actor, unchanged
    torch.manual_seed(seed)
    np.random.seed(seed)        # MemoryDNN.learn / opn use the global numpy RNG
    return MemoryDNN(net=[N * 3, 256, 128, N], learning_rate=0.01, training_interval=20, batch_size=128, memory_size=1024)
