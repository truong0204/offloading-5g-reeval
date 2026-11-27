"""Hindsight oracle (T5): exact dynamic programming on the DISCRETISED single-WD model of 03_theory/oracle.md.

Model (all quantities integer after discretisation):
  frames t = 0..T-1; data unit Delta (Mbit); energy unit eps (J)
  q_t   : backlog in data units at the start of frame t, q_0 given
  a_t   : arrivals in frame t (units), known in hindsight; available from frame t+1 (as in LyDROO)
  action (u, b): u in U_t (finite) with service capacity c_{t,u} (units/frame) and energy table g_{t,u}(b) (energy
         units), and ANY served amount b in {0..min(q_t, c_{t,u})} (partial service, prereg v1.5 / S1b-3);
         g_{t,u}(0) = 0, g nondecreasing in b. (Until v1.4 the DP only allowed b = min(q_t, c_{t,u}) while the online
         simulator could clip b to the remaining budget, so J* was not a lower bound for it: REVIEW_S2 item 6.)
  e_t   : cumulative energy used before frame t; constraint e_T <= E_max
  dynamics q_{t+1} = q_t - b_t + a_t,  e_{t+1} = e_t + g_{t,u}(b_t)
  cost  J = sum_{t=0}^{T-1} q_t  (backlog-frames; equals total waiting time of data units by Little's law)
Backward recursion  V_T(q, e) = 0;  V_t(q, e) = q + min_{u, b <= min(q, c_u), e + g_u(b) <= E_max} V_{t+1}(q - b + a_t, e + g_u(b)).
For a fixed b only the cheapest action matters (same next backlog, and V_{t+1}(q, e) is nondecreasing in the used energy e), so the
recursion runs over the lower envelope g*_t(b) = min_{u : c_u >= b} g_{t,u}(b), b = 0..max_u c_u.
Infeasible states have value +inf (action 'serve 0 at cost 0' is always available, so V_t is finite on e <= E_max).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

INF = np.inf


@dataclass
class DPInstance:
    arrivals: np.ndarray          # (T,) int units
    cap: np.ndarray               # (T, U) int units/frame
    energy: list                  # energy[t][u] -> np.ndarray of length cap[t,u]+1, int energy units, energy[..][0] = 0
    E_max: int
    q0: int = 0

    def __post_init__(self) -> None:
        T, U = self.cap.shape
        assert len(self.arrivals) == T and len(self.energy) == T
        for t in range(T):
            for u in range(U):
                g = np.asarray(self.energy[t][u])
                assert len(g) == self.cap[t, u] + 1 and g[0] == 0 and np.all(np.diff(g) >= 0)

    @property
    def Q_max(self) -> int:
        return int(self.q0 + self.arrivals.sum())


def solve_full_service(inst: DPInstance) -> tuple[float, list[int], list[int]]:
    """v1-v1.4 oracle: optimum over the RESTRICTED action set b = min(q, c_u) (kept for regression only; it is NOT a
    lower bound for policies that may serve less than min(q, c_u)). Returns (J, actions u_t, served b_t)."""
    T, U = inst.cap.shape
    Q, E = inst.Q_max, inst.E_max
    qs = np.arange(Q + 1)
    V = np.zeros((Q + 1, E + 1))                 # V_T
    arg = np.zeros((T, Q + 1, E + 1), dtype=np.uint8)
    assert U < 256
    for t in range(T - 1, -1, -1):
        best = np.full((Q + 1, E + 1), INF)
        a_t = int(inst.arrivals[t])
        for u in range(U):
            c = int(inst.cap[t, u])
            g_tab = np.asarray(inst.energy[t][u])
            cand = np.full((Q + 1, E + 1), INF)
            # q < c: everything is served, b = q, next backlog = a_t (constant), energy g_tab[q] varies with q
            for qi in range(min(c, Q + 1)):
                gi = int(g_tab[qi])
                if gi <= E and a_t <= Q:
                    cand[qi, : E + 1 - gi] = V[a_t, gi:]
            # q >= c: b = c, energy g_c constant, next backlog q - c + a_t -> one shifted block
            if c <= Q:
                gc = int(g_tab[c])
                q_hi = Q - a_t + c                      # keep q - c + a_t <= Q
                if gc <= E and q_hi >= c:
                    rows = np.arange(c, min(Q, q_hi) + 1)
                    cand[rows, : E + 1 - gc] = V[rows - c + a_t, gc:]
            better = cand < best
            best[better] = cand[better]
            arg[t][better] = u
        V = best + qs[:, None]
    J = float(V[inst.q0, 0])
    # forward pass to recover the optimal trajectory
    acts, served, q, e = [], [], inst.q0, 0
    for t in range(T):
        u = int(arg[t, q, e])
        b = min(q, int(inst.cap[t, u]))
        acts.append(u)
        served.append(b)
        e += int(np.asarray(inst.energy[t][u])[b])
        q = q - b + int(inst.arrivals[t])
    return J, acts, served


def envelope(inst: DPInstance, t: int) -> tuple[np.ndarray, np.ndarray]:
    """Lower energy envelope of frame t: g*(b) = min_{u: c_u >= b} g_u(b) and the argmin action, b = 0..max_u c_u."""
    U = inst.cap.shape[1]
    cmax = int(inst.cap[t].max())
    g = np.full(cmax + 1, np.iinfo(np.int64).max, dtype=np.int64)
    arg = np.zeros(cmax + 1, dtype=int)
    for u in range(U):
        tab = np.asarray(inst.energy[t][u], dtype=np.int64)
        c = int(inst.cap[t, u])
        better = tab[: c + 1] < g[: c + 1]
        g[: c + 1][better] = tab[better]
        arg[: c + 1][better] = u
    return g, arg


def solve(inst: DPInstance, return_policy: bool = True):
    """Exact optimum of the discretised hindsight problem WITH partial service (prereg v1.5, S1b-3).
    Returns (J*, actions u_t, served b_t); with return_policy=False returns (J*, None, None) and keeps only O(Q*E) memory.
    Time O(T * Q * E * (max_u c_u + 1))."""
    T, _ = inst.cap.shape
    Q, E = inst.Q_max, inst.E_max
    qs = np.arange(Q + 1)
    V = np.zeros((Q + 1, E + 1))
    argb = np.zeros((T, Q + 1, E + 1), dtype=np.uint8) if return_policy else None
    envs = [envelope(inst, t) for t in range(T)]
    for t in range(T - 1, -1, -1):
        g, _ = envs[t]
        assert len(g) < 256
        a_t = int(inst.arrivals[t])
        best = np.full((Q + 1, E + 1), INF)
        for b in range(len(g)):
            gb = int(g[b])
            if gb > E:
                continue
            lo, hi = b, min(Q, Q - a_t + b)            # rows q with q >= b and q - b + a_t <= Q
            if hi < lo:
                continue
            rows = np.arange(lo, hi + 1)
            cand = V[rows - b + a_t, gb:]
            blk = best[lo:hi + 1, : E + 1 - gb]
            better = cand < blk
            blk[better] = cand[better]
            if return_policy:
                argb[t, lo:hi + 1, : E + 1 - gb][better] = b
        V = best + qs[:, None]
    J = float(V[inst.q0, 0])
    if not return_policy:
        return J, None, None
    acts, served, q, e = [], [], inst.q0, 0
    for t in range(T):
        b = int(argb[t, q, e])
        g, arg = envs[t]
        acts.append(int(arg[b]))
        served.append(b)
        e += int(g[b])
        q = q - b + int(inst.arrivals[t])
    return J, acts, served


def evaluate_partial(inst: DPInstance, actions: list[int], served: list[int]) -> tuple[float, bool]:
    """Cost and feasibility of an (action, served) sequence with partial service allowed."""
    q, e, J, ok = inst.q0, 0, 0.0, True
    for t, (u, b) in enumerate(zip(actions, served)):
        J += q
        ok &= 0 <= b <= min(q, int(inst.cap[t, u]))
        e += int(np.asarray(inst.energy[t][u])[b])
        q = q - b + int(inst.arrivals[t])
    return J, ok and e <= inst.E_max


def service_capacity(inst: DPInstance, iters: int = 60) -> tuple[float, float]:
    """Hindsight service capacity of the window under the energy budget: max sum_t b_t s.t. sum_t g*_t(b_t) <= E_max,
    ignoring backlog availability. Returns (lower, upper): upper = Lagrange dual min_mu [sum_t max_b (b - mu g*_t(b)) +
    mu E_max] (>= max), lower = best feasible primal found along the dual search. Used for the stability check of S1b-3:
    if total arrivals exceed `upper`, backlog must grow under EVERY policy."""
    envs = [envelope(inst, t)[0].astype(float) for t in range(len(inst.arrivals))]
    bs = [np.arange(len(g)) for g in envs]

    def inner(mu):
        tot_b = tot_g = 0.0
        for g, b in zip(envs, bs):
            k = int(np.argmax(b - mu * g))
            tot_b += b[k]
            tot_g += g[k]
        return tot_b, tot_g
    lo_mu, hi_mu, best_primal, best_dual = 0.0, 1e3, 0.0, np.inf
    for _ in range(iters):
        mu = 0.5 * (lo_mu + hi_mu)
        tb, tg = inner(mu)
        best_dual = min(best_dual, sum(float(np.max(b - mu * g)) for g, b in zip(envs, bs)) + mu * inst.E_max)
        if tg <= inst.E_max:
            best_primal = max(best_primal, tb)
            hi_mu = mu
        else:
            lo_mu = mu
    tb0, tg0 = inner(0.0)
    if tg0 <= inst.E_max:
        best_primal = best_dual = tb0
    return best_primal, best_dual


def evaluate(inst: DPInstance, actions: list[int]) -> tuple[float, bool]:
    """Cost and feasibility of a given action sequence (used for brute force and for online policies)."""
    q, e, J = inst.q0, 0, 0.0
    for t, u in enumerate(actions):
        J += q
        b = min(q, int(inst.cap[t, u]))
        e += int(np.asarray(inst.energy[t][u])[b])
        q = q - b + int(inst.arrivals[t])
    return J, e <= inst.E_max


# ------------------------------------------------------------------ build an instance from the LyDROO physics
def from_lydroo_single_wd(snr: np.ndarray, arrivals_mbit: np.ndarray, *, delta_mbit: float = 0.5, eps_J: float = 0.005,
                          gamma_W: float = 0.08, f_levels_mhz=(0.0, 100.0, 200.0, 300.0), p_levels_W=(0.025, 0.05, 0.1),
                          W_mhz: float = 2.0, vu: float = 1.1, phi: int = 100, kappa: float = 1e-26,
                          tau_max: float = 1.0) -> DPInstance:
    """One WD of the LyDROO model with airtime share tau <= tau_max per 1-s frame (tau_max = 1/N mimics its fair share
    of the N-WD TDMA frame; tau_max = 1 is a single WD owning the whole frame). Actions: local at frequency f, or offload at power p.
    Discretisation is CONSERVATIVE for the oracle's competitors only in the sense documented in oracle.md:
    capacities are floored to whole data units and energies are ceiled to whole energy units."""
    T = len(snr)
    cum = np.floor(np.cumsum(np.asarray(arrivals_mbit, dtype=float)) / delta_mbit + 1e-9).astype(int)
    a = np.diff(np.r_[0, cum])                  # cumulative rounding: total data preserved up to < 1 unit
    caps, energy = [], []
    for t in range(T):
        ct, et = [], []
        for f in f_levels_mhz:                                     # local: b units need phi*b*delta*1e6 cycles in 1 s
            c = int(np.floor(f / phi / delta_mbit + 1e-9))
            b = np.arange(c + 1)
            fr = phi * b * delta_mbit * 1e6                        # required frequency (Hz) to serve b units in 1 s
            ct.append(c)
            et.append(np.ceil(kappa * fr ** 3 / eps_J - 1e-9).astype(int))
        for p in p_levels_W:                                       # offload: rate R Mbps at power p for tau <= 1 s
            R = W_mhz / vu * np.log2(1 + snr[t] * p)
            c = int(np.floor(tau_max * R / delta_mbit + 1e-9))
            b = np.arange(c + 1)
            tau = np.where(R > 0, b * delta_mbit / max(R, 1e-12), 0.0)
            ct.append(c)
            et.append(np.ceil(p * tau / eps_J - 1e-9).astype(int))
        caps.append(ct)
        energy.append(et)
    E_max = int(np.floor(gamma_W * T / eps_J + 1e-9))
    return DPInstance(arrivals=a, cap=np.asarray(caps, dtype=int), energy=energy, E_max=E_max)


# ------------------------------------------------------------------ scalable lower bound (Lagrangian relaxation)
def lagrangian_dual(inst: DPInstance, lam: float) -> float:
    """D(lam) = min over (u_t, b_t) of sum_t [q_t + lam * g_t] - lam * E_max  (energy constraint dualised; partial service).
    Weak duality: D(lam) <= J* for every lam >= 0. State is q only: time O(T * Q * U)."""
    T, U = inst.cap.shape
    Q = inst.Q_max
    qs = np.arange(Q + 1)
    V = np.zeros(Q + 1)
    for t in range(T - 1, -1, -1):
        best = np.full(Q + 1, INF)
        g_env, _ = envelope(inst, t)                   # partial service (v1.5): min over b <= min(q, c_u)
        for b in range(len(g_env)):
            qn = qs - b + int(inst.arrivals[t])
            val = np.where((qs >= b) & (qn <= Q), lam * g_env[b] + V[np.clip(qn, 0, Q)], INF)
            best = np.minimum(best, val)
        V = best + qs
    return float(V[inst.q0] - lam * inst.E_max)


def lagrangian_bound(inst: DPInstance, lam_max: float = 1e4, iters: int = 60) -> tuple[float, float]:
    """max_{lam >= 0} D(lam) by golden-section search (D is concave in lam). Returns (bound, lam*)."""
    lo, hi = 0.0, lam_max
    gr = (np.sqrt(5) - 1) / 2
    x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
    f1, f2 = lagrangian_dual(inst, x1), lagrangian_dual(inst, x2)
    for _ in range(iters):
        if f1 < f2:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + gr * (hi - lo)
            f2 = lagrangian_dual(inst, x2)
        else:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - gr * (hi - lo)
            f1 = lagrangian_dual(inst, x1)
    best = max((lagrangian_dual(inst, 0.0), 0.0), (f1, x1), (f2, x2))
    return best
