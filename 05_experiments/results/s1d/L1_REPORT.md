# L1: number of WDs (prereg v1.8)

ST, causal, median normalisation, λ_i = 30/N, 23 traces × 10 seeds. S_B = (p95 DRL-trained(B) − p95 CD-budget(B))/p95 CD-budget(B); F_B = (p95 DRL-trained(B) − p95 H2)/p95 H2. Primary family: N = 30, {S_N, S_2N, F_N, F_2N} (Holm); secondary: N = 10 and F_adaptive (Holm).

Reproducibility N = 10 vs S1b-2 med ST (DRL-trained, B = 10, 20): 460 rows, max |Δp95| = 0 s, identical in 100.0 %.

## Means

| N | key | p95 | calls_mean | calls_p99 | backlog_norm | avg_power_W |
|---|---|---|---|---|---|---|
| 10 | CD-budget_B10 | 54.03 | 10 | 10 | 52.55 | 0.07 |
| 10 | CD-budget_B20 | 27.38 | 19.95 | 20 | 35.27 | 0.078 |
| 10 | DRL-adaptive | 33.86 | 19.93 | 20 | 46.13 | 0.077 |
| 10 | DRL-trained_B10 | 38.48 | 10 | 10 | 52.33 | 0.076 |
| 10 | DRL-trained_B20 | 33.88 | 20 | 20 | 46.12 | 0.077 |
| 10 | H2 | 27.27 | 29.64 | 31 | 35.09 | 0.078 |
| 30 | CD-budget_B10 | 3 | 10 | 10 | 1.299 | 0.03 |
| 30 | CD-budget_B30 | 2.109 | 30 | 30 | 1.136 | 0.024 |
| 30 | CD-budget_B60 | 2.052 | 59.84 | 60 | 1.081 | 0.024 |
| 30 | DRL-adaptive | 2.135 | 57.08 | 60 | 1.161 | 0.027 |
| 30 | DRL-trained_B10 | 3.007 | 10 | 10 | 1.272 | 0.029 |
| 30 | DRL-trained_B30 | 2.47 | 30 | 30 | 1.192 | 0.027 |
| 30 | DRL-trained_B60 | 2.135 | 60 | 60 | 1.161 | 0.027 |
| 30 | H2 | 2.052 | 84.46 | 91 | 1.071 | 0.024 |

## Tests

| N | test | a | b | family | n_traces | n_seeds | delta | ci_lo | ci_hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | S_B10 | DRL-trained_B10 | CD-budget_B10 | secondary | 23 | 10 | -0.1999 | -0.5991 | 0.0103 | 0.0756 | 0.2268 |
| 10 | S_B20 | DRL-trained_B20 | CD-budget_B20 | secondary | 23 | 10 | 0.2232 | 0.0969 | 0.3729 | 0 | 0 |
| 10 | F_B10 | DRL-trained_B10 | H2 | secondary | 23 | 10 | 0.4142 | 0.3237 | 0.552 | 0 | 0 |
| 10 | F_B20 | DRL-trained_B20 | H2 | secondary | 23 | 10 | 0.2317 | 0.1045 | 0.3855 | 0 | 0 |
| 10 | F_adaptive | DRL-adaptive | H2 | secondary | 23 | 10 | 0.231 | 0.1045 | 0.3833 | 0 | 0 |
| 30 | S_B30 | DRL-trained_B30 | CD-budget_B30 | primary | 23 | 10 | 0.1799 | 0.0827 | 0.2435 | 0.0032 | 0.0128 |
| 30 | S_B60 | DRL-trained_B60 | CD-budget_B60 | primary | 23 | 10 | 0.0413 | 0 | 0.1308 | 0.6176 | 1 |
| 30 | S_B10 | DRL-trained_B10 | CD-budget_B10 | secondary | 23 | 10 | 0.0022 | -0.025 | 0.0373 | 0.96 | 1 |
| 30 | F_B30 | DRL-trained_B30 | H2 | primary | 23 | 10 | 0.2082 | 0.0933 | 0.2927 | 0.0032 | 0.0128 |
| 30 | F_B60 | DRL-trained_B60 | H2 | primary | 23 | 10 | 0.0413 | 0 | 0.1308 | 0.6176 | 1 |
| 30 | F_B10 | DRL-trained_B10 | H2 | secondary | 23 | 10 | 0.4725 | 0.4274 | 0.4975 | 0 | 0 |
| 30 | F_adaptive | DRL-adaptive | H2 | secondary | 23 | 10 | 0.0413 | 0 | 0.1308 | 0.6176 | 1 |

## Decision time per frame (laptop bench of the same N; calls × t_call p50 + decode p50)

| N | policy | p95_mean_s | calls_mean | calls_p99 | ms_mean | ms_p99 | fits_10ms | fits_100ms | fits_1000ms |
|---|---|---|---|---|---|---|---|---|---|
| 10 | CD-budget_B10 | 54.03 | 10 | 10 | 5.074 | 5.074 | True | True | True |
| 10 | CD-budget_B20 | 27.38 | 19.97 | 20 | 10.13 | 10.15 | False | True | True |
| 10 | DRL-adaptive | 33.86 | 19.92 | 20 | 10.16 | 10.2 | False | True | True |
| 10 | DRL-trained_B10 | 38.48 | 10 | 10 | 5.119 | 5.119 | True | True | True |
| 10 | DRL-trained_B20 | 33.88 | 20 | 20 | 10.2 | 10.2 | False | True | True |
| 10 | H2 | 27.27 | 29.71 | 31 | 15.07 | 15.73 | False | True | True |
| 30 | CD-budget_B10 | 3 | 10 | 10 | 6.518 | 6.518 | True | True | True |
| 30 | CD-budget_B30 | 2.109 | 30 | 30 | 19.55 | 19.55 | False | True | True |
| 30 | CD-budget_B60 | 2.052 | 59.89 | 60 | 39.04 | 39.11 | False | True | True |
| 30 | DRL-adaptive | 2.135 | 56.77 | 60 | 37.1 | 39.21 | False | True | True |
| 30 | DRL-trained_B10 | 3.007 | 10 | 10 | 6.563 | 6.563 | True | True | True |
| 30 | DRL-trained_B30 | 2.47 | 30 | 30 | 19.62 | 19.62 | False | True | True |
| 30 | DRL-trained_B60 | 2.135 | 60 | 60 | 39.21 | 39.21 | False | True | True |
| 30 | H2 | 2.052 | 84.25 | 91 | 54.91 | 59.31 | False | True | True |

## Pre-registered reading at N = 30

| T_f_ms | B | H2_fits | DRL_B_fits | S_B | S_ci_hi | F_B | F_ci_hi | DRL_wins_within_feasible_budget |
|---|---|---|---|---|---|---|---|---|
| 10 | 30 | False | False | 0.1799 | 0.2435 | 0.2082 | 0.2927 | False |
| 10 | 60 | False | False | 0.0413 | 0.1308 | 0.0413 | 0.1308 | False |
| 10 | 10 | False | True | 0.0022 | 0.0373 | 0.4725 | 0.4975 | False |
| 100 | 30 | True | True | 0.1799 | 0.2435 | 0.2082 | 0.2927 | False |
| 100 | 60 | True | True | 0.0413 | 0.1308 | 0.0413 | 0.1308 | False |
| 100 | 10 | True | True | 0.0022 | 0.0373 | 0.4725 | 0.4975 | False |
| 1000 | 30 | True | True | 0.1799 | 0.2435 | 0.2082 | 0.2927 | False |
| 1000 | 60 | True | True | 0.0413 | 0.1308 | 0.0413 | 0.1308 | False |
| 1000 | 10 | True | True | 0.0022 | 0.0373 | 0.4725 | 0.4975 | False |

DRL wins within a feasible budget for some T_f: **False** → if True the story becomes 'the crossover depends on N and T_f'.
