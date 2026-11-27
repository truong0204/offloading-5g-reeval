import itertools

import numpy as np
import pytest

from h24.oracle import DPInstance, evaluate, from_lydroo_single_wd, lagrangian_bound, lagrangian_dual, solve


def random_instance(rng, T, U, E_max, max_cap=3, max_arr=3):
    cap = rng.integers(0, max_cap + 1, size=(T, U))
    cap[:, 0] = 0                                     # action 0 = idle (always feasible)
    energy = [[np.r_[0, np.cumsum(rng.integers(0, 3, size=cap[t, u]))] for u in range(U)] for t in range(T)]
    return DPInstance(arrivals=rng.integers(0, max_arr + 1, size=T), cap=cap, energy=energy, E_max=E_max,
                      q0=int(rng.integers(0, 3)))


def brute_force(inst):
    T, U = inst.cap.shape
    best = np.inf
    for seq in itertools.product(range(U), repeat=T):
        J, ok = evaluate(inst, list(seq))
        if ok:
            best = min(best, J)
    return best


@pytest.mark.parametrize("seed", range(40))
def test_dp_equals_brute_force(seed):
    """Regression for the v1-v1.4 restricted oracle (b = min(q, c_u)); the v1.5 oracle is tested below."""
    from h24.oracle import solve_full_service
    rng = np.random.default_rng(seed)
    inst = random_instance(rng, T=int(rng.integers(2, 7)), U=int(rng.integers(2, 4)), E_max=int(rng.integers(0, 8)))
    J, acts, served = solve_full_service(inst)
    assert J == pytest.approx(brute_force(inst))
    Jr, ok = evaluate(inst, acts)                     # recovered trajectory attains the optimum and is feasible
    assert ok and Jr == pytest.approx(J)


@pytest.mark.parametrize("seed", range(20))
def test_lagrangian_is_lower_bound(seed):
    rng = np.random.default_rng(100 + seed)
    inst = random_instance(rng, T=6, U=3, E_max=int(rng.integers(0, 10)))
    J, _, _ = solve(inst)
    for lam in [0.0, 0.3, 1.0, 5.0, 50.0]:
        assert lagrangian_dual(inst, lam) <= J + 1e-9
    lb, _ = lagrangian_bound(inst, lam_max=100.0)
    assert lb <= J + 1e-9


def test_zero_budget_means_only_free_actions():
    inst = DPInstance(arrivals=np.array([2, 0, 0]), cap=np.array([[0, 2], [0, 2], [0, 2]]),
                      energy=[[np.array([0]), np.array([0, 1, 2])]] * 3, E_max=0, q0=0)
    J, acts, served = solve(inst)
    assert J == 4                  # q = 0, 2, 2: serving costs energy, budget 0 -> nothing served
    assert served == [0, 0, 0]


def test_lydroo_single_wd_instance_builds_and_solves():
    rng = np.random.default_rng(0)
    snr = rng.uniform(50, 400, size=8)
    inst = from_lydroo_single_wd(snr, rng.exponential(3.0, size=8), delta_mbit=1.0, eps_J=0.02)
    J, acts, served = solve(inst)
    assert np.isfinite(J) and evaluate(inst, acts)[1]
    assert lagrangian_bound(inst, lam_max=1e3)[0] <= J + 1e-9


@pytest.mark.parametrize("seed", range(10))
def test_online_single_wd_never_beats_dp_and_respects_budget(seed):
    from h24.onewd import dpp_chooser, fixed_chooser, run_policy
    rng = np.random.default_rng(500 + seed)
    T = 12
    snr_true = rng.lognormal(5, 2, T)
    snr_pred = np.r_[snr_true[0], snr_true[:-1]]           # persistence
    arr = rng.exponential(3.0, T)
    it = from_lydroo_single_wd(snr_true, arr, delta_mbit=1.0, eps_J=0.04)
    ip = from_lydroo_single_wd(snr_pred, arr, delta_mbit=1.0, eps_J=0.04)
    J, _, _ = solve(it)
    for ch in [dpp_chooser(ip, 20.0), dpp_chooser(it, 20.0), fixed_chooser(3), fixed_chooser(6)]:
        r = run_policy(it, ch)
        assert r["J"] >= J - 1e-9 and r["energy_units"] <= it.E_max
    assert it.arrivals.sum() == int(np.floor(arr.sum() / 1.0 + 1e-9))    # cumulative rounding preserves total


# ---------------------------------------------------------------- prereg v1.5 / S1b-3: partial service
from h24.oracle import evaluate_partial, service_capacity, solve_full_service  # noqa: E402
from h24.onewd import fixed_chooser, run_policy, dpp_chooser  # noqa: E402


def brute_force_partial(inst):
    T, U = inst.cap.shape
    best = np.inf

    def rec(t, q, e, J):
        nonlocal best
        if e > inst.E_max:
            return
        if t == T:
            best = min(best, J)
            return
        for u in range(U):
            for b in range(min(q, int(inst.cap[t, u])) + 1):
                rec(t + 1, q - b + int(inst.arrivals[t]), e + int(np.asarray(inst.energy[t][u])[b]), J + q)
    rec(0, inst.q0, 0, 0.0)
    return best


def test_review_s2_counterexample():
    inst = DPInstance(arrivals=np.array([0, 0]), cap=np.array([[0, 2], [0, 2]]),
                      energy=[[np.array([0]), np.array([0, 1, 3])]] * 2, E_max=1, q0=2)
    assert solve_full_service(inst)[0] == 4                       # old oracle: not a lower bound
    assert run_policy(inst, fixed_chooser(1))["J"] == 3           # online policy with budget clipping
    J, acts, served = solve(inst)
    assert J == 3 == brute_force_partial(inst)
    assert served == [1, 0]


@pytest.mark.parametrize("seed", range(60))
def test_partial_dp_equals_brute_force(seed):
    rng = np.random.default_rng(1000 + seed)
    inst = random_instance(rng, T=int(rng.integers(2, 6)), U=int(rng.integers(2, 4)), E_max=int(rng.integers(0, 8)))
    J, acts, served = solve(inst)
    assert J == pytest.approx(brute_force_partial(inst))
    Jr, ok = evaluate_partial(inst, acts, served)
    assert ok and Jr == pytest.approx(J)
    assert J <= solve_full_service(inst)[0] + 1e-9                # larger action set
    assert solve(inst, return_policy=False)[0] == pytest.approx(J)


@pytest.mark.parametrize("seed", range(30))
def test_partial_dp_lower_bounds_online_policies(seed):
    rng = np.random.default_rng(2000 + seed)
    inst = random_instance(rng, T=6, U=3, E_max=int(rng.integers(0, 10)))
    J, _, _ = solve(inst)
    for u in range(3):
        assert run_policy(inst, fixed_chooser(u))["J"] >= J - 1e-9
    for V in [0.5, 5.0, 50.0]:
        assert run_policy(inst, dpp_chooser(inst, V))["J"] >= J - 1e-9
    for lam in [0.0, 0.5, 3.0]:
        assert lagrangian_dual(inst, lam) <= J + 1e-9


@pytest.mark.parametrize("seed", range(20))
def test_service_capacity_bounds(seed):
    rng = np.random.default_rng(3000 + seed)
    inst = random_instance(rng, T=5, U=3, E_max=int(rng.integers(0, 10)))
    from h24.oracle import envelope
    envs = [envelope(inst, t)[0] for t in range(5)]
    best = 0
    for bs in itertools.product(*[range(len(g)) for g in envs]):     # exact knapsack by enumeration
        if sum(int(envs[t][b]) for t, b in enumerate(bs)) <= inst.E_max:
            best = max(best, sum(bs))
    lo, hi = service_capacity(inst)
    assert lo <= best + 1e-9 and best <= hi + 1e-6
