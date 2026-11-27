"""LOWER BOUND for the multi-WD LyDROO model on a known trace window (Q6 option (c), multi-WD part).

Hindsight problem, true channels and arrivals known (t = 0..T-1, i = 1..N), relaxed in three ways, each of which can
only ENLARGE the feasible set (so the optimum is a valid lower bound on the backlog of any policy that respects the
same per-WD energy budget):
  R1  binary local/offload exclusivity dropped;
  R2  LyDROO's long-term average power constraint replaced by a per-WD energy budget over the window:
      sum_t (eL + eO) <= gamma * T * budget_factor;
  R3  outer linearisation (an LP):
      * offload rate r_{t,i}(p) = (W/vu) log2(1 + s_{t,i} p) is CONCAVE in p, so it lies below each of its tangents
        r(p_k) + r'(p_k)(p - p_k). With airtime tau and energy eO = p tau (perspective):
            o <= (r(p_k) - r'(p_k) p_k) tau + r'(p_k) eO     for every tangent point p_k;
      * local energy eL(l) = kappa (phi l 1e6)^3 is CONVEX in bits l, so it lies above each tangent:
            eL >= eL(l_k) + eL'(l_k)(l - l_k)               for every tangent point l_k.
Remaining constraints: eO <= P_max tau, sum_i tau <= 1, l <= f_max/phi, queue Q_{t+1} = Q_t + A_t - l - o,
l + o <= Q_t, Q_0 = 0. Objective: minimise sum_{t,i} Q_{t,i}  (t = 0..T-1), same as the online backlog.
Tangent points for the offload rate: see _offload_tangents (slope-capped subset; s reaches ~1e22 because of the
Shannon inversion of high measured rates on W = 2 MHz).
"""
from __future__ import annotations

import time

import cvxpy as cp
import numpy as np

from . import lyenv as L

KAPPA = 1e-26


def _offload_tangents(s: np.ndarray, K: int, b_max: float):
    """Tangents of the concave rate r(p) = c ln(1 + s p), p in [0, P_max], as o <= alpha*tau + beta*eO.
    Every tangent of a concave function is a valid upper bound on the whole interval, so ANY subset of tangents
    gives a valid relaxation. We keep only tangent points whose slope beta = c s / (1 + s p) <= b_max (Mbit/J):
    p_k >= p_lo = max(0, (c s / b_max - 1) / s). This bounds the LP coefficients (s reaches ~1e22) at the price of a
    looser bound where s p is small; the price is measured empirically (tightness vs online policies, vs K, b_max)."""
    c = L.W / L.VU / np.log(2)
    p_lo = np.clip((c * s / b_max - 1.0) / s, 0.0, L.P_MAX)
    lo = np.log(np.maximum(p_lo, L.P_MAX * 1e-9))
    hi = np.log(L.P_MAX)
    out = []
    for k in range(K):
        p = np.exp(lo + (hi - lo) * k / max(K - 1, 1))
        p = np.clip(p, p_lo, L.P_MAX)
        x = s * p
        beta = c * s / (1.0 + x)
        alpha = c * np.log1p(x) - beta * p
        out.append((alpha, beta))
    return out


def lower_bound(H: np.ndarray, A: np.ndarray, *, gamma: float = L.ENERGY_THRESH, budget_factor: float = 1.0,
                K_off: int = 24, K_loc: int = 24, b_max: float = 1e4, solver: str = "CLARABEL") -> dict:
    """H: (>= T+1, N) scaled channel gains exactly as passed to lyenv.run (frame t realises with H[t+1]);
    A: (T, N) arrivals of that run (common random numbers)."""
    T, N = A.shape
    s = np.maximum(H[1:T + 1] / L.N0, 1e-12)
    l = cp.Variable((T, N), nonneg=True)
    o = cp.Variable((T, N), nonneg=True)
    tau = cp.Variable((T, N), nonneg=True)
    eL = cp.Variable((T, N), nonneg=True)
    eO = cp.Variable((T, N), nonneg=True)
    Q = cp.Variable((T + 1, N), nonneg=True)
    lmax = L.F_MAX / L.PHI
    c = [Q[0] == 0, Q[1:] == Q[:-1] + A - l - o, l + o <= Q[:-1], l <= lmax,
         eO <= L.P_MAX * tau, cp.sum(tau, axis=1) <= 1,
         cp.sum(eL + eO, axis=0) <= gamma * T * budget_factor]
    for a_k, b_k in _offload_tangents(s, K_off, b_max):
        c.append(o <= cp.multiply(a_k, tau) + cp.multiply(b_k, eO))
    kk = KAPPA * (L.PHI * 1e6) ** 3                   # eL(l) = kk * l^3  (l in Mbit)
    for lk in np.linspace(0.0, lmax, K_loc):
        c.append(eL >= kk * lk ** 3 + 3 * kk * lk ** 2 * (l - lk))
    prob = cp.Problem(cp.Minimize(cp.sum(Q[:-1])), c)
    t0 = time.time()
    prob.solve(solver=solver)
    return dict(lb_backlog=float(prob.value), status=prob.status, solve_s=time.time() - t0, T=T, N=N, K_off=K_off, K_loc=K_loc, b_max=b_max)
