"""Online policies on the DISCRETISED single-WD model of 03_theory/oracle.md (T6 phase D, prereg v1).

Two instances are built from the same trace segment and arrivals:
  inst_true : capacities/energies from the TRUE channel of frame t (what happens)        -> used by the DP oracle
  inst_pred : capacities/energies from the predicted channel h_hat(t) = h(t-1)           -> what a causal policy sees
Every policy must respect the HARD window budget E_max with the realised energy: if the realised energy of the chosen
action would exceed the remaining budget, the policy serves the largest b whose realised energy still fits.
"""
from __future__ import annotations

import numpy as np

from .oracle import DPInstance, evaluate


def _clip_to_budget(g_tab: np.ndarray, b: int, remaining: int) -> int:
    while b > 0 and g_tab[b] > remaining:
        b -= 1
    return b


def simulate(inst_true: DPInstance, choose) -> dict:
    """choose(t, q, Y, remaining) -> action u. Returns backlog J, served, energy used."""
    T = len(inst_true.arrivals)
    q, used, J, Y = inst_true.q0, 0, 0.0, 0.0
    for t in range(T):
        J += q
        u = choose(t, q, Y, inst_true.E_max - used)
        g_tab = np.asarray(inst_true.energy[t][u])
        b = _clip_to_budget(g_tab, min(q, int(inst_true.cap[t, u])), inst_true.E_max - used)
        g = int(g_tab[b])
        used += g
        Y = max(Y + g - Y_TARGET[0], 0.0)
        q = q - b + int(inst_true.arrivals[t])
    return dict(J=J, energy_units=used, budget_units=inst_true.E_max)


Y_TARGET = [0.0]            # per-frame energy target in energy units (set by run_policy)


def dpp_chooser(inst_seen: DPInstance, V: float, weight: float = 1.5, nu: float = 1.0):
    """Drift-plus-penalty on the instance the policy SEES (predicted or genie): max (q + V w) b - nu Y g."""
    def choose(t, q, Y, remaining):
        best, bu = -np.inf, 0
        for u in range(inst_seen.cap.shape[1]):
            g_tab = np.asarray(inst_seen.energy[t][u])
            b = _clip_to_budget(g_tab, min(q, int(inst_seen.cap[t, u])), remaining)
            sc = (q + V * weight) * b - nu * Y * g_tab[b]
            if sc > best:
                best, bu = sc, u
        return bu
    return choose


def fixed_chooser(u_fixed: int):
    return lambda t, q, Y, remaining: u_fixed


def run_policy(inst_true: DPInstance, choose) -> dict:
    Y_TARGET[0] = inst_true.E_max / len(inst_true.arrivals)
    return simulate(inst_true, choose)


__all__ = ["simulate", "dpp_chooser", "fixed_chooser", "run_policy", "evaluate"]
