# T6 phase A (full set)

n traces = 33, seeds = 10

## Mean p95 (s) by protocol

| csi | protocol | DRL | H1 | H2 | H3 | H4a | H4b |
|---|---|---|---|---|---|---|---|
| causal | DR | 34.34 | 26.33 | 27.26 | 25.98 | 104.6 | 158.9 |
| causal | LEO | 35.02 | 26.33 | 27.26 | 25.98 | 104.6 | 158.9 |
| causal | ST | 34.52 | 26.24 | 27.26 | 26.25 | 104.6 | 158.9 |
| genie | LEO | 23.33 | 16.4 | 16.4 | 15.37 | 104.6 | 123.1 |


## E1

| comparison | n_traces | n_envs | tau_b | ci_lo | ci_hi | rank_ST | rank_other |
|---|---|---|---|---|---|---|---|
| ST vs LEO | 33 | 4 | 0.867 | 0.867 | 1 | H1 < H3 < H2 < DRL < H4a < H4b | H3 < H1 < H2 < DRL < H4a < H4b |
| ST vs DR | 33 | 4 | 0.867 | 0.867 | 1 | H1 < H3 < H2 < DRL < H4a < H4b | H3 < H1 < H2 < DRL < H4a < H4b |


## E2

| protocol | csi | scope | n_traces | n_seeds | delta_mean | ci_lo | ci_hi | p_boot | best_heuristics | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| ST | causal | all | 33 | 10 | 0.463 | 0.2731 | 0.5981 | 0 | H1,H2,H3 | 0 |
| ST | causal | dynamic | 23 | 10 | 0.3881 | 0.2285 | 0.5276 | 0 | H1,H2,H3 | nan |
| ST | causal | static | 10 | 10 | 0.6353 | 0.5699 | 0.7021 | 0 | H1,H2,H3 | nan |
| LEO | causal | all | 33 | 10 | 0.5104 | 0.3456 | 0.6524 | 0 | H1,H3 | 0 |
| LEO | causal | dynamic | 23 | 10 | 0.4773 | 0.2321 | 0.7266 | 0 | H1,H3 | nan |
| LEO | causal | static | 10 | 10 | 0.5864 | 0.541 | 0.6349 | 0 | H1,H3 | nan |
| DR | causal | all | 33 | 10 | 0.3959 | 0.3347 | 0.462 | 0 | H1,H3 | 0 |
| DR | causal | dynamic | 23 | 10 | 0.4094 | 0.3181 | 0.4884 | 0 | H1,H3 | nan |
| DR | causal | static | 10 | 10 | 0.3647 | 0.3344 | 0.3966 | 0 | H1,H3 | nan |
| LEO | genie | all | 33 | 10 | 0.643 | 0.5452 | 0.744 | 0 | H3 | nan |
| LEO | genie | dynamic | 23 | 10 | 0.6099 | 0.5034 | 0.7686 | 0 | H3 | nan |
| LEO | genie | static | 10 | 10 | 0.719 | 0.6733 | 0.7636 | 0 | H3 | nan |


## R2 (LB gap, energy-feasible runs)

| protocol | csi | policy | n_runs | n_energy_over | gap_median | gap_mean | lb_violations |
|---|---|---|---|---|---|---|---|
| DR | causal | DRL | 330 | 0 | 0.847 | 0.794 | 0 |
| DR | causal | H1 | 330 | 0 | 0.747 | 0.697 | 0 |
| DR | causal | H2 | 330 | 0 | 0.771 | 0.704 | 0 |
| DR | causal | H3 | 330 | 0 | 0.681 | 0.645 | 0 |
| DR | causal | H4a | 330 | 0 | 0.959 | 0.962 | 0 |
| DR | causal | H4b | 330 | 0 | 0.977 | 0.97 | 0 |
| LEO | causal | DRL | 990 | 0 | 0.853 | 0.798 | 0 |
| LEO | causal | H1 | 990 | 0 | 0.747 | 0.697 | 0 |
| LEO | causal | H2 | 990 | 0 | 0.771 | 0.704 | 0 |
| LEO | causal | H3 | 990 | 0 | 0.681 | 0.645 | 0 |
| LEO | causal | H4a | 990 | 0 | 0.959 | 0.962 | 0 |
| LEO | causal | H4b | 990 | 0 | 0.977 | 0.97 | 0 |
| LEO | genie | DRL | 990 | 0 | 0.69 | 0.708 | 0 |
| LEO | genie | H1 | 990 | 0 | 0.546 | 0.578 | 0 |
| LEO | genie | H2 | 990 | 0 | 0.546 | 0.578 | 0 |
| LEO | genie | H3 | 990 | 0 | 0.461 | 0.511 | 0 |
| LEO | genie | H4a | 990 | 0 | 0.959 | 0.962 | 0 |
| LEO | genie | H4b | 990 | 0 | 0.969 | 0.963 | 0 |
| ST | causal | DRL | 330 | 0 | 0.846 | 0.79 | 0 |
| ST | causal | H1 | 330 | 0 | 0.751 | 0.698 | 0 |
| ST | causal | H2 | 330 | 0 | 0.771 | 0.704 | 0 |
| ST | causal | H3 | 330 | 0 | 0.678 | 0.646 | 0 |
| ST | causal | H4a | 330 | 0 | 0.959 | 0.962 | 0 |
| ST | causal | H4b | 330 | 0 | 0.977 | 0.97 | 0 |

