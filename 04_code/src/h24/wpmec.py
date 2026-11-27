"""Trace-driven DROO on its ORIGINAL system model (wireless-powered MEC, Huang et al. TMC 2020). T6 phase B.

Kept from the original (04_code/third_party/DROO, imported unchanged): N = 10 WDs, per-frame resource allocation
`optimization.bisection(h, m)` (weighted sum computation rate for binary mode m), `memoryPyTorch.MemoryDNN`
(net [N, 120, 80, N], lr 0.01, training interval 10, batch 128, memory 1024), order-preserving decoder 'OP',
adaptive K with Delta = 32, input scaling h * 1e6.
Changed (PATCHES.md): the i.i.d. fading of data_10.mat is replaced by a measured-trace fading factor:
    h_i(t) = hbar_i * r(t + o_i) / R_REF_MBPS,    hbar_i = mean of column i of data_10.mat (original mean gain),
    R_REF_MBPS = 50 (same fixed constant as phase A), o_i = i * floor(T/N) circular offsets, floor 1e-3 * hbar_i.
Causality: a causal policy decides with h(t-1) and is scored with h(t); genie decides with h(t).
Metric: normalised computation rate  Qhat(t) = Q(m_t, h(t)) / max_m Q(m, h(t))  (denominator by enumerating all 2^N
modes with the true channel, i.e. the per-frame hindsight optimum; computed once per test frame).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_DROO = Path(__file__).resolve().parents[2] / "third_party" / "DROO"
if str(_DROO) not in sys.path:
    sys.path.insert(0, str(_DROO))
from optimization import bisection  # noqa: E402  (original, unchanged)

N = 10
R_REF_MBPS = 50.0
_MODES = np.array(list(itertools.product([0, 1], repeat=N)))


def hbar() -> np.ndarray:
    import scipy.io as sio
    return sio.loadmat(str(_DROO / "data" / "data_10"))["input_h"].mean(axis=0)


def trace_to_h(rate_mbps: np.ndarray, hb: np.ndarray | None = None) -> np.ndarray:
    hb = hbar() if hb is None else hb
    T = len(rate_mbps)
    off = (np.arange(N) * (T // N)) % T
    idx = (np.arange(T)[:, None] + off[None, :]) % T
    return np.maximum(hb[None, :] * rate_mbps[idx] / R_REF_MBPS, 1e-3 * hb[None, :])


def Q(h: np.ndarray, m: np.ndarray) -> float:
    return float(bisection(h, np.asarray(m))[0])


def frame_optimum(h: np.ndarray) -> float:
    return max(Q(h, m) for m in _MODES)


def mode_cd(h: np.ndarray, max_iter: int = 3) -> np.ndarray:
    """Coordinate descent over binary modes (the near-optimal CD benchmark used by DROO's data generation)."""
    m = np.zeros(N, dtype=int)
    best = Q(h, m)
    for _ in range(max_iter):
        improved = False
        for i in range(N):
            m2 = m.copy()
            m2[i] = 1 - m2[i]
            v = Q(h, m2)
            if v > best:
                m, best, improved = m2, v, True
        if not improved:
            break
    return m


def new_actor(seed: int):
    import torch
    from memoryPyTorch import MemoryDNN  # original DROO actor, unchanged
    torch.manual_seed(seed)
    np.random.seed(seed)
    return MemoryDNN(net=[N, 120, 80, N], learning_rate=0.01, training_interval=10, batch_size=128, memory_size=1024)


def run_droo(mem, Hs: np.ndarray, *, learn: bool, csi: str = "causal", Delta: int = 32) -> np.ndarray:
    """Hs: (T+1, N). Frame t: decide with Hs[t] (causal) or Hs[t+1] (genie); score with Hs[t+1].
    Returns Q(m_t, h_true(t)) per frame. Same loop as mainPyTorch.py (adaptive K, OP decoder, encode best)."""
    T = len(Hs) - 1
    K, k_idx, out = N, [], np.zeros(T)
    for t in range(T):
        if t > 0 and t % Delta == 0 and len(k_idx) > 1:
            K = min(max(k_idx[-Delta:-1]) + 2, N)
        h_dec = Hs[t + 1] if csi == "genie" else Hs[t]
        m_list = mem.decode(h_dec * 1e6, K, "OP")
        r_list = [Q(h_dec, m) for m in m_list]
        k = int(np.argmax(r_list))
        k_idx.append(k)
        if learn:
            mem.encode(h_dec * 1e6, m_list[k])
        out[t] = Q(Hs[t + 1], m_list[k])
    return out


def run_fixed(Hs: np.ndarray, rule: str, csi: str = "causal") -> np.ndarray:
    T = len(Hs) - 1
    out = np.zeros(T)
    for t in range(T):
        h_dec = Hs[t + 1] if csi == "genie" else Hs[t]
        if rule == "CD":
            m = mode_cd(h_dec)
        elif rule == "all_local":
            m = np.zeros(N, dtype=int)
        elif rule == "all_offload":
            m = np.ones(N, dtype=int)
        else:
            raise ValueError(rule)
        out[t] = Q(Hs[t + 1], m)
    return out
