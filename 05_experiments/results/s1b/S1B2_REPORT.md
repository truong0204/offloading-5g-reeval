# S1b-2: phase A2 under LEO and DR (prereg v1.5 design, run under v1.7)

Run as a deliberate deviation from v1.5 (the S1b-1 gate fired at 0.2001), by Cowork decision of 24-11.

G_B = (p95_trained-elsewhere − p95_trained-ST)/p95_trained-ST; vs_untrained = (p95_trained-elsewhere − p95_untrained)/p95_untrained. LEO averaged over source environments. Two channel maps: med = per-environment median normalisation (main number, v1.7), r50 = R_REF 50 Mbps (registered in v1). Per map: primary family {G_LEO_B4, G_LEO_B10} (Holm), secondary = the rest (Holm).

## Mean p95 (s)

| protocol | budget | p95 | DRL-trained | DRL-untrained | map |
|---|---|---|---|---|---|
| DR | 2 | 56.39 | 55.15 | 77.36 | med |
| DR | 4 | 46.38 | 47.26 | 72.25 | med |
| DR | 10 | 37.83 | 38.48 | 57.39 | med |
| DR | 20 | 33.51 | 33.88 | 36.08 | med |
| LEO | 2 | 60.26 | 55.15 | 77.36 | med |
| LEO | 4 | 49.66 | 47.26 | 72.25 | med |
| LEO | 10 | 39.6 | 38.48 | 57.39 | med |
| LEO | 20 | 34.51 | 33.88 | 36.08 | med |
| DR | 2 | 33.93 | 33.39 | 47.87 | r50 |
| DR | 4 | 28.65 | 29.13 | 43.18 | r50 |
| DR | 10 | 22.12 | 23.57 | 31.93 | r50 |
| DR | 20 | 19.58 | 20.22 | 21.01 | r50 |
| LEO | 2 | 34.04 | 33.39 | 47.87 | r50 |
| LEO | 4 | 29.43 | 29.13 | 43.18 | r50 |
| LEO | 10 | 23.48 | 23.57 | 31.93 | r50 |
| LEO | 20 | 20.23 | 20.22 | 21.01 | r50 |

## Tests

| map | test | protocol | budget | ref | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | p_boot | family | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| med | G_LEO_B2 | LEO | 2 | DRL-trained | 23 | 10 | 1.728 | 0.1359 | -0.0172 | 0.4732 | 0.0988 | secondary | 0.4968 |
| med | vs_untrained_LEO_B2 | LEO | 2 | DRL-untrained | 23 | 10 | 1.728 | -0.1571 | -0.2809 | -0.0313 | 0 | secondary | 0 |
| med | G_LEO_B4 | LEO | 4 | DRL-trained | 23 | 10 | 1.728 | 0.0966 | -0.0362 | 0.3854 | 0.22 | primary | 0.3592 |
| med | vs_untrained_LEO_B4 | LEO | 4 | DRL-untrained | 23 | 10 | 1.728 | -0.2628 | -0.3996 | -0.1482 | 0 | secondary | 0 |
| med | G_LEO_B10 | LEO | 10 | DRL-trained | 23 | 10 | 1.728 | 0.0476 | -0.0164 | 0.1719 | 0.1796 | primary | 0.3592 |
| med | vs_untrained_LEO_B10 | LEO | 10 | DRL-untrained | 23 | 10 | 1.728 | -0.2888 | -0.4021 | -0.2194 | 0 | secondary | 0 |
| med | G_LEO_B20 | LEO | 20 | DRL-trained | 23 | 10 | 1.728 | 0.0298 | 0.0049 | 0.075 | 0.011 | secondary | 0.088 |
| med | vs_untrained_LEO_B20 | LEO | 20 | DRL-untrained | 23 | 10 | 1.728 | -0.0322 | -0.0709 | 0.0045 | 0.0828 | secondary | 0.4968 |
| med | G_DR_B2 | DR | 2 | DRL-trained | 23 | 10 | 1.728 | 0.076 | -0.0352 | 0.3743 | 0.4096 | secondary | 1 |
| med | vs_untrained_DR_B2 | DR | 2 | DRL-untrained | 23 | 10 | 1.728 | -0.1931 | -0.3414 | -0.0371 | 0 | secondary | 0 |
| med | G_DR_B4 | DR | 4 | DRL-trained | 23 | 10 | 1.728 | 0.023 | -0.0587 | 0.2278 | 0.6674 | secondary | 1 |
| med | vs_untrained_DR_B4 | DR | 4 | DRL-untrained | 23 | 10 | 1.728 | -0.3002 | -0.4654 | -0.1564 | 0 | secondary | 0 |
| med | G_DR_B10 | DR | 10 | DRL-trained | 23 | 10 | 1.728 | -0.0028 | -0.0306 | 0.0492 | 0.8728 | secondary | 1 |
| med | vs_untrained_DR_B10 | DR | 10 | DRL-untrained | 23 | 10 | 1.728 | -0.3161 | -0.4634 | -0.2228 | 0 | secondary | 0 |
| med | G_DR_B20 | DR | 20 | DRL-trained | 23 | 10 | 1.728 | -0.0025 | -0.0174 | 0.0107 | 0.7122 | secondary | 1 |
| med | vs_untrained_DR_B20 | DR | 20 | DRL-untrained | 23 | 10 | 1.728 | -0.0606 | -0.1286 | -0.0001 | 0.0498 | secondary | 0.3486 |
| r50 | G_LEO_B2 | LEO | 2 | DRL-trained | 23 | 10 | 1.728 | 0.2067 | -0.0627 | 0.4293 | 0.094 | secondary | 0.5964 |
| r50 | vs_untrained_LEO_B2 | LEO | 2 | DRL-untrained | 23 | 10 | 1.728 | -0.1938 | -0.3354 | -0.0559 | 0 | secondary | 0 |
| r50 | G_LEO_B4 | LEO | 4 | DRL-trained | 23 | 10 | 1.728 | 0.1993 | -0.0383 | 0.4191 | 0.0854 | primary | 0.1708 |
| r50 | vs_untrained_LEO_B4 | LEO | 4 | DRL-untrained | 23 | 10 | 1.728 | -0.2277 | -0.3672 | -0.0924 | 0 | secondary | 0 |
| r50 | G_LEO_B10 | LEO | 10 | DRL-trained | 23 | 10 | 1.728 | 0.0861 | -0.0158 | 0.2367 | 0.102 | primary | 0.1708 |
| r50 | vs_untrained_LEO_B10 | LEO | 10 | DRL-untrained | 23 | 10 | 1.728 | -0.2091 | -0.3036 | -0.1192 | 0 | secondary | 0 |
| r50 | G_LEO_B20 | LEO | 20 | DRL-trained | 23 | 10 | 1.728 | 0.0468 | 0.0036 | 0.0965 | 0.0338 | secondary | 0.3042 |
| r50 | vs_untrained_LEO_B20 | LEO | 20 | DRL-untrained | 23 | 10 | 1.728 | -0.0073 | -0.0468 | 0.0263 | 0.7112 | secondary | 1 |
| r50 | G_DR_B2 | DR | 2 | DRL-trained | 23 | 10 | 1.728 | 0.2614 | -0.1605 | 0.6281 | 0.1326 | secondary | 0.663 |
| r50 | vs_untrained_DR_B2 | DR | 2 | DRL-untrained | 23 | 10 | 1.728 | -0.1674 | -0.3697 | 0.0163 | 0.0736 | secondary | 0.5888 |
| r50 | G_DR_B4 | DR | 4 | DRL-trained | 23 | 10 | 1.728 | 0.2153 | -0.1564 | 0.5226 | 0.2216 | secondary | 0.8864 |
| r50 | vs_untrained_DR_B4 | DR | 4 | DRL-untrained | 23 | 10 | 1.728 | -0.2218 | -0.4132 | -0.04 | 0.0006 | secondary | 0.006 |
| r50 | G_DR_B10 | DR | 10 | DRL-trained | 23 | 10 | 1.728 | 0.0334 | -0.1099 | 0.1912 | 0.5444 | secondary | 1 |
| r50 | vs_untrained_DR_B10 | DR | 10 | DRL-untrained | 23 | 10 | 1.728 | -0.245 | -0.3612 | -0.1343 | 0 | secondary | 0 |
| r50 | G_DR_B20 | DR | 20 | DRL-trained | 23 | 10 | 1.728 | 0.0099 | -0.0506 | 0.0782 | 0.6654 | secondary | 1 |
| r50 | vs_untrained_DR_B20 | DR | 20 | DRL-untrained | 23 | 10 | 1.728 | -0.0414 | -0.1004 | 0.0025 | 0.0852 | secondary | 0.5964 |

## D6 condition 2 (med map, primary: some 95 % CI excludes 0)

**False**
