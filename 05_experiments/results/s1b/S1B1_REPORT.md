# S1b-1: control on the original LyDROO channel (prereg v1.5)

Δ = (DRL − H2)/H2, mean over traces (IID: windows) of the mean over 10 seeds; 95 % CI stratified bootstrap (TRACE: environment → trace → seed; IID: window → seed), 10 000 resamples. Holm over the 4 primary cells.

Reproducibility of phase A (ST causal, frozen DRL): 230 (trace, seed) pairs, max |Δp95| = 0.000000 s, identical in 100.0 % of pairs.

## Primary 2×2 (genie CSI, ST), p95

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IID | ST | genie | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.2001 | 0.1626 | 0.239 | 0 | 0 |
| IID | ST | genie | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.1895 | 0.1557 | 0.2247 | 0 | 0 |
| TRACE | ST | genie | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.3775 | 0.3296 | 0.4517 | 0 | 0 |
| TRACE | ST | genie | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.374 | 0.3261 | 0.4437 | 0 | 0 |

### Same cells, mean delay

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IID | ST | genie | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.2531 | 0.2145 | 0.2927 | 0 |
| IID | ST | genie | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.2417 | 0.2064 | 0.2775 | 0 |
| TRACE | ST | genie | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.3548 | 0.2863 | 0.47 | 0 |
| TRACE | ST | genie | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.3505 | 0.2855 | 0.461 | 0 |

### Same cells, vs H3

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IID | ST | genie | DRL_frozen | empty | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.2643 | 0.223 | 0.3071 | 0 |
| IID | ST | genie | DRL_learn | empty | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.2541 | 0.2164 | 0.2924 | 0 |
| TRACE | ST | genie | DRL_frozen | empty | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.6135 | 0.5468 | 0.663 | 0 |
| TRACE | ST | genie | DRL_learn | empty | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.6093 | 0.5401 | 0.6593 | 0 |

### Trace-specific excess Δ_TRACE − Δ_IID

| drl | delta_trace_minus_iid | ci_lo | ci_hi |
|---|---|---|---|
| DRL_frozen | 0.1774 | 0.1131 | 0.2587 |
| DRL_learn | 0.1845 | 0.1236 | 0.2606 |

## Secondary cells (causal CSI and LEO), p95

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRACE | ST | causal | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.3829 | 0.3398 | 0.4434 | 0 |
| TRACE | ST | causal | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.3728 | 0.3269 | 0.4455 | 0 |
| TRACE | LEO | causal | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.4401 | 0.3823 | 0.5291 | 0 |
| TRACE | LEO | causal | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.4237 | 0.3624 | 0.5147 | 0 |
| TRACE | LEO | genie | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.4147 | 0.3746 | 0.4836 | 0 |
| TRACE | LEO | genie | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.419 | 0.3738 | 0.4752 | 0 |
| IID | ST | causal | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.2624 | 0.2223 | 0.3036 | 0 |
| IID | ST | causal | DRL_learn | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.2652 | 0.224 | 0.3069 | 0 |

### Secondary, mean delay

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRACE | ST | causal | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.4119 | 0.3274 | 0.5313 | 0 |
| TRACE | ST | causal | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.4026 | 0.3086 | 0.5328 | 0 |
| TRACE | LEO | causal | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.4538 | 0.3643 | 0.6149 | 0 |
| TRACE | LEO | causal | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.4431 | 0.3604 | 0.5938 | 0 |
| TRACE | LEO | genie | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.3793 | 0.341 | 0.4373 | 0 |
| TRACE | LEO | genie | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.3766 | 0.3463 | 0.4266 | 0 |
| IID | ST | causal | DRL_frozen | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.2603 | 0.2239 | 0.2974 | 0 |
| IID | ST | causal | DRL_learn | empty | H2 | mean_delay_s | 23 | 10 | 1.728 | 0.2568 | 0.2207 | 0.2934 | 0 |

## S1b-4: start state of the test window (ST causal, frozen DRL)

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRACE | ST | causal | DRL_frozen | empty | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.3829 | 0.3398 | 0.4434 | 0 |
| TRACE | ST | causal | DRL_frozen | inherited | H2 | p95_delay_s | 23 | 10 | 1.728 | 0.4959 | 0.391 | 0.6567 | 0 |

| channel | protocol | csi | drl | start | ref | metric | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRACE | ST | causal | DRL_frozen | empty | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.5966 | 0.4918 | 0.6752 | 0 |
| TRACE | ST | causal | DRL_frozen | inherited | H3 | p95_delay_s | 23 | 10 | 1.728 | 0.7057 | 0.6148 | 0.8277 | 0 |

## Mean p95 (s) by environment

| channel | protocol | csi | env | DRL_frozen | DRL_learn | H2 | H3 |
|---|---|---|---|---|---|---|---|
| IID | ST | causal | IID | 39.88 | 39.97 | 30.89 | 30.31 |
| IID | ST | genie | IID | 20.44 | 20.25 | 16.93 | 16.12 |
| TRACE | LEO | causal | E1_Verizon_walk | 38.59 | 38.53 | 29.5 | 28.12 |
| TRACE | LEO | causal | E3_TMoNSA_walk | 15.41 | 15.29 | 9.99 | 8.33 |
| TRACE | LEO | causal | E4_private_static | 7.98 | 7.91 | 5.7 | 4.98 |
| TRACE | LEO | genie | E1_Verizon_walk | 26.48 | 26.35 | 19.75 | 18.55 |
| TRACE | LEO | genie | E3_TMoNSA_walk | 9.05 | 8.99 | 6.14 | 5.14 |
| TRACE | LEO | genie | E4_private_static | 7.35 | 7.48 | 5.28 | 4.42 |
| TRACE | ST | causal | E1_Verizon_walk | 39.86 | 40.07 | 29.5 | 28.66 |
| TRACE | ST | causal | E3_TMoNSA_walk | 14.06 | 13.94 | 9.99 | 8.66 |
| TRACE | ST | causal | E4_private_static | 7.65 | 7.51 | 5.7 | 4.99 |
| TRACE | ST | genie | E1_Verizon_walk | 28.32 | 28.13 | 19.75 | 18.63 |
| TRACE | ST | genie | E3_TMoNSA_walk | 8.29 | 8.3 | 6.14 | 5.36 |
| TRACE | ST | genie | E4_private_static | 7.01 | 6.99 | 5.28 | 4.45 |

## Normalised backlog (Mbit per WD-frame)

| channel | protocol | csi | DRL_frozen | DRL_learn | H2 | H3 |
|---|---|---|---|---|---|---|
| IID | ST | causal | 56.04 | 55.84 | 42.95 | 36.93 |
| IID | ST | genie | 28.47 | 28.21 | 22.04 | 16.84 |
| TRACE | LEO | causal | 25.41 | 25.29 | 17.8 | 15.22 |
| TRACE | LEO | genie | 16.59 | 16.5 | 11.52 | 10 |
| TRACE | ST | causal | 25.64 | 25.6 | 17.8 | 15.5 |
| TRACE | ST | genie | 17.18 | 17.11 | 11.52 | 9.981 |

## Gate

stop = **True** (rule: IID-genie, any DRL branch: delta_p95 >= 0.20 and CI lower bound > 0).
