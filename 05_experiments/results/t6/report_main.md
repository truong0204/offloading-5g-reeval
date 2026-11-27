# T6 phase A (main set)

n traces = 23, seeds = 10

## Mean p95 (s) by protocol

| csi | protocol | DRL | H1 | H2 | H3 | H4a | H4b |
|---|---|---|---|---|---|---|---|
| causal | DR | 19.58 | 14.87 | 14.91 | 13.76 | 94.17 | 125.3 |
| causal | LEO | 20.24 | 14.87 | 14.91 | 13.76 | 94.17 | 125.3 |
| causal | ST | 20.25 | 14.85 | 14.91 | 14.02 | 94.17 | 125.3 |
| genie | LEO | 14.37 | 10.5 | 10.5 | 9.49 | 94.17 | 96.33 |


## E1

| comparison | n_traces | n_envs | tau_b | ci_lo | ci_hi | rank_ST | rank_other |
|---|---|---|---|---|---|---|---|
| ST vs LEO | 23 | 3 | 1 | 0.867 | 1 | H3 < H1 < H2 < DRL < H4a < H4b | H3 < H1 < H2 < DRL < H4a < H4b |
| ST vs DR | 23 | 3 | 1 | 0.867 | 1 | H3 < H1 < H2 < DRL < H4a < H4b | H3 < H1 < H2 < DRL < H4a < H4b |


## E2

| protocol | csi | scope | n_traces | n_seeds | delta_mean | ci_lo | ci_hi | p_boot | best_heuristics | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| ST | causal | all | 23 | 10 | 0.5078 | 0.3334 | 0.6345 | 0 | H1,H3 | 0 |
| ST | causal | dynamic | 13 | 10 | 0.4097 | 0.3139 | 0.5535 | 0 | H1,H3 | nan |
| ST | causal | static | 10 | 10 | 0.6353 | 0.5699 | 0.7021 | 0 | H1,H3 | nan |
| LEO | causal | all | 23 | 10 | 0.584 | 0.48 | 0.7296 | 0 | H1,H3 | 0 |
| LEO | causal | dynamic | 13 | 10 | 0.5821 | 0.4294 | 0.7684 | 0 | H1,H3 | nan |
| LEO | causal | static | 10 | 10 | 0.5864 | 0.541 | 0.6349 | 0 | H1,H3 | nan |
| DR | causal | all | 23 | 10 | 0.408 | 0.3568 | 0.4902 | 0 | H1,H3 | 0 |
| DR | causal | dynamic | 13 | 10 | 0.4412 | 0.3621 | 0.5258 | 0 | H1,H3 | nan |
| DR | causal | static | 10 | 10 | 0.3647 | 0.3344 | 0.3966 | 0 | H1,H3 | nan |
| LEO | genie | all | 23 | 10 | 0.6863 | 0.5819 | 0.7762 | 0 | H3 | nan |
| LEO | genie | dynamic | 13 | 10 | 0.6612 | 0.5343 | 0.8049 | 0 | H3 | nan |
| LEO | genie | static | 10 | 10 | 0.719 | 0.6733 | 0.7636 | 0 | H3 | nan |


## R2 (LB gap, energy-feasible runs)

| protocol | csi | policy | n_runs | n_energy_over | gap_median | gap_mean | lb_violations |
|---|---|---|---|---|---|---|---|
| DR | causal | DRL | 230 | 0 | 0.766 | 0.745 | 0 |
| DR | causal | H1 | 230 | 0 | 0.629 | 0.623 | 0 |
| DR | causal | H2 | 230 | 0 | 0.635 | 0.628 | 0 |
| DR | causal | H3 | 230 | 0 | 0.544 | 0.554 | 0 |
| DR | causal | H4a | 230 | 0 | 0.958 | 0.966 | 0 |
| DR | causal | H4b | 230 | 0 | 0.968 | 0.967 | 0 |
| LEO | causal | DRL | 690 | 0 | 0.77 | 0.749 | 0 |
| LEO | causal | H1 | 690 | 0 | 0.629 | 0.623 | 0 |
| LEO | causal | H2 | 690 | 0 | 0.635 | 0.628 | 0 |
| LEO | causal | H3 | 690 | 0 | 0.544 | 0.554 | 0 |
| LEO | causal | H4a | 690 | 0 | 0.958 | 0.966 | 0 |
| LEO | causal | H4b | 690 | 0 | 0.968 | 0.967 | 0 |
| LEO | genie | DRL | 690 | 0 | 0.636 | 0.654 | 0 |
| LEO | genie | H1 | 690 | 0 | 0.478 | 0.505 | 0 |
| LEO | genie | H2 | 690 | 0 | 0.478 | 0.505 | 0 |
| LEO | genie | H3 | 690 | 0 | 0.396 | 0.429 | 0 |
| LEO | genie | H4a | 690 | 0 | 0.958 | 0.966 | 0 |
| LEO | genie | H4b | 690 | 0 | 0.955 | 0.96 | 0 |
| ST | causal | DRL | 230 | 0 | 0.757 | 0.738 | 0 |
| ST | causal | H1 | 230 | 0 | 0.629 | 0.624 | 0 |
| ST | causal | H2 | 230 | 0 | 0.635 | 0.628 | 0 |
| ST | causal | H3 | 230 | 0 | 0.57 | 0.556 | 0 |
| ST | causal | H4a | 230 | 0 | 0.958 | 0.966 | 0 |
| ST | causal | H4b | 230 | 0 | 0.968 | 0.967 | 0 |

