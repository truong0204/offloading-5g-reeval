import os

import numpy as np
import pytest

from h24 import traces as T
from h24.dedup import longest_identical_run, max_window_corr


def test_to_1hz_duplicates_gaps_and_split():
    # seconds 0..199 with a duplicate at 5, a 3-s gap at 50..52, a 10-s gap at 150..159, then 160..399
    sec = list(range(0, 50)) + [5] + list(range(53, 150)) + list(range(160, 400))
    rate = [float(s % 7) for s in sec]
    rate[50] = 999.0                                   # the duplicate must be dropped (first kept)
    out = T.to_1hz(np.array(sec), np.array(rate), "x", "UL", {})
    assert [o.trace_id for o in out] == ["x_s0", "x_s1"]
    a, b = out
    assert a.duration_s == 150 and b.duration_s == 240
    assert 999.0 not in a.rate_mbps
    assert a.rate_mbps[5] == 5.0
    # zero-order hold over 50..52 uses the value at 49
    assert np.all(a.rate_mbps[50:53] == 49 % 7)
    assert a.meta["held_seconds"] == 3


def test_to_1hz_drops_short_segments_nan_and_negative():
    sec = np.r_[np.arange(0, 50), np.arange(100, 400)]
    rate = np.r_[np.ones(50), -np.ones(300)]
    rate[120] = np.nan
    out = T.to_1hz(sec, rate, "y", "UL", {})
    assert len(out) == 1 and out[0].duration_s == 300      # 50-s piece < MIN_SEGMENT_S dropped
    assert out[0].rate_mbps.min() == 0.0                    # negatives clipped


def test_trace_rejects_non_contiguous():
    with pytest.raises(AssertionError):
        T.Trace("z", np.array([0, 2]), np.array([1.0, 1.0]), "UL")


def test_dedup_detects_copy_not_noise():
    rng = np.random.default_rng(0)
    a = np.round(rng.gamma(2, 20, 600), 1)
    b = np.r_[rng.gamma(2, 20, 100), a[200:400], rng.gamma(2, 20, 100)]
    c = np.round(rng.gamma(2, 20, 600), 1)
    assert longest_identical_run(a, b) == 200
    assert longest_identical_run(a, c) < 5
    assert max_window_corr(a, b) > 0.99
    # constant stretches (outages) are not evidence of duplication
    assert longest_identical_run(np.zeros(300), np.zeros(300)) == 0


@pytest.mark.skipif(not os.environ.get("H24_DATA_ROOT"), reason="needs H24_DATA_ROOT")
def test_real_mnwild_ul():
    tr = T.load_sigcomm21_mnwild("UL")
    runs = {t.meta["run"] for t in tr}
    assert len(runs) == 20
    assert all(t.direction == "UL" and t.meta["protocol"] == "TCP" for t in tr)
    assert all(np.all(np.diff(t.t) == 1) for t in tr)
    assert 5.5 * 3600 < sum(t.duration_s for t in tr) < 6.5 * 3600


@pytest.mark.skipif(not os.environ.get("H24_DATA_ROOT"), reason="needs H24_DATA_ROOT")
def test_real_targetx_ul():
    tr = T.load_targetx_wzl("UL")
    assert sorted(t.meta["run"] for t in tr) == list(range(1, 11))
    assert all(t.duration_s == 300 for t in tr)
    # 1-s aggregate must reproduce iperf3's own whole-run sender average (81.8 Mbps for uplink1)
    r1 = [t for t in tr if t.meta["run"] == 1][0]
    assert abs(r1.rate_mbps.mean() - 81.8) < 0.5


def test_lyenv_defaults_unchanged_and_genie_differs():
    from h24 import lyenv as L
    rng = np.random.default_rng(1)
    H = L.trace_to_h(rng.gamma(2.0, 25.0, 61))
    a, _ = L.run("lyap", H, np.random.default_rng(0))
    b, _ = L.run("lyap", H, np.random.default_rng(0), csi="causal", alpha=1.0)
    g, _ = L.run("lyap", H, np.random.default_rng(0), csi="genie")
    assert np.array_equal(a.served, b.served)                  # explicit defaults == pilot behaviour
    assert not np.array_equal(a.served, g.served)
    for pol in ("all_local", "all_offload"):
        log, _ = L.run(pol, H, np.random.default_rng(0))
        assert np.all(log.served <= log.Q + 1e-9)


def test_phase_a2_budgets_are_exact():
    from h24 import lyenv as L
    calls = {"n": 0}
    orig = L.lyap_value

    def counted(*a, **k):
        calls["n"] += 1
        return orig(*a, **k)
    L.lyap_value = counted
    try:
        rng = np.random.default_rng(3)
        H = L.trace_to_h(rng.gamma(2.0, 25.0, 41))
        for B in (2, 4, 10, 20):
            for pol in ("cd_budget", "random_search"):
                calls["n"] = 0
                L.run(pol, H, np.random.default_rng(0), budget=B, search_rng=np.random.default_rng(1))
                assert calls["n"] <= 40 * B and (pol == "cd_budget" or calls["n"] == 40 * B)
            mem = L.new_actor(0)
            calls["n"] = 0
            L.run("drl", H, np.random.default_rng(0), mem=mem, learn=False, fixed_K=B // 2)
            assert calls["n"] == 40 * B                       # OPN: 2K candidates per frame
        # defaults unchanged: lyap without budget still = full coordinate descent
        a, _ = L.run("lyap", H, np.random.default_rng(0))
        b, _ = L.run("cd_budget", H, np.random.default_rng(0), budget=10_000)
        assert np.allclose(a.served, b.served)
    finally:
        L.lyap_value = orig
