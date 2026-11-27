# Exploratory (NOT confirmatory, prereg v1.8): DRL − H2 gap vs H2 backlog

Units: (trace, seed) runs of S1b-4 (R_REF 25/100/median, causal) and S1b-6 (T/S, causal/genie). backlog_H2 = H2's mean queue (Mbit per WD-frame). Spearman ρ(Δ, backlog_H2) = 0.157 over 1610 runs (units not independent).

## By quintile of H2 backlog

| bin | backlog_lo | backlog_hi | n | delta_mean | delta_median |
|---|---|---|---|---|---|
| 0 | 2.878 | 12.86 | 322 | 0.1971 | 0.125 |
| 1 | 12.91 | 20.07 | 322 | 0.189 | 0.1667 |
| 2 | 20.09 | 25.58 | 322 | 0.1324 | 0.1111 |
| 3 | 25.6 | 35.68 | 323 | 0.1672 | 0.0998 |
| 4 | 35.78 | 218.8 | 321 | 0.2699 | 0.2308 |

## By source

| src | n | backlog_H2 | delta |
|---|---|---|---|
| S1b-4 R_REF 100 | 230 | 66.11 | 0.1118 |
| S1b-4 R_REF 25 | 230 | 6.659 | 0.2414 |
| S1b-4 R_REF median | 230 | 35.09 | 0.2309 |
| S1b-6 S causal | 230 | 39.18 | 0.1673 |
| S1b-6 S genie | 230 | 20.92 | 0.1465 |
| S1b-6 T causal | 230 | 35.09 | 0.2309 |
| S1b-6 T genie | 230 | 24.96 | 0.2086 |
