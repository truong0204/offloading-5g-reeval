# S7a part B: per-frame regret of LyDROO against CD at LyDROO's states (prereg v1.18, exploratory)

r_t = 100 (G_CD - G_Ly) / G_CD over frames with G_CD > 0 (positive: LyDROO worse); R = run mean; terciles of total backlog within each run; disagree = share of frames with a different offloading set. Stratified bootstrap env -> trace -> seed, 10 000 resamples, seeds from 1200; CIs are descriptive.

| cond   | quantity        |     est |      lo |     hi |   p_boot |
|:-------|:----------------|--------:|--------:|-------:|---------:|
| orig   | R_T             |  5.7763 |  4.7284 | 7.2474 |   0      |
| orig   | R_J             |  4.325  |  3.3789 | 5.7237 |   0      |
| orig   | R_S             |  4.3737 |  3.5114 | 5.5791 |   0      |
| orig   | d_R = R_T - R_J |  1.4513 |  0.7744 | 2.279  |   0      |
| orig   | R_J - R_S       | -0.0486 | -0.3265 | 0.2241 |   0.6852 |
| orig   | R_low_T         |  6.0542 |  5.1582 | 7.1581 |   0      |
| orig   | R_low_J         |  4.9333 |  4.0234 | 6.1943 |   0      |
| orig   | R_low_S         |  4.9795 |  4.0515 | 6.1035 |   0      |
| orig   | R_mid_T         |  5.7753 |  4.4133 | 7.6215 |   0      |
| orig   | R_mid_J         |  4.1873 |  3.2386 | 5.6574 |   0      |
| orig   | R_mid_S         |  4.1451 |  3.3587 | 5.343  |   0      |
| orig   | R_high_T        |  5.4992 |  4.4599 | 6.9933 |   0      |
| orig   | R_high_J        |  3.8584 |  2.8088 | 5.4348 |   0      |
| orig   | R_high_S        |  4.0009 |  2.9629 | 5.3491 |   0      |
| orig   | disagree_T      |  0.7697 |  0.7278 | 0.8064 |   0      |
| orig   | disagree_J      |  0.6477 |  0.6075 | 0.6864 |   0      |
| orig   | disagree_S      |  0.6645 |  0.6331 | 0.6944 |   0      |
| gain   | R_T             |  7.1018 |  6.7956 | 7.4224 |   0      |
| gain   | R_J             |  6.9929 |  6.6963 | 7.2819 |   0      |
| gain   | R_S             |  7.1207 |  6.7597 | 7.5021 |   0      |
| gain   | d_R = R_T - R_J |  0.1089 | -0.1307 | 0.3903 |   0.3514 |
| gain   | R_J - R_S       | -0.1278 | -0.4481 | 0.1151 |   0.3584 |
| gain   | R_low_T         |  7.6767 |  7.4091 | 7.9874 |   0      |
| gain   | R_low_J         |  7.5155 |  7.2543 | 7.7782 |   0      |
| gain   | R_low_S         |  7.7876 |  7.4831 | 8.0975 |   0      |
| gain   | R_mid_T         |  6.8934 |  6.4448 | 7.3073 |   0      |
| gain   | R_mid_J         |  6.8472 |  6.3996 | 7.2957 |   0      |
| gain   | R_mid_S         |  6.8856 |  6.3636 | 7.3508 |   0      |
| gain   | R_high_T        |  6.7391 |  6.3352 | 7.1654 |   0      |
| gain   | R_high_J        |  6.6185 |  6.3061 | 6.9465 |   0      |
| gain   | R_high_S        |  6.6937 |  6.2314 | 7.1669 |   0      |
| gain   | disagree_T      |  0.8983 |  0.8942 | 0.9028 |   0      |
| gain   | disagree_J      |  0.8928 |  0.882  | 0.9013 |   0      |
| gain   | disagree_S      |  0.8951 |  0.8889 | 0.9006 |   0      |
| load   | R_T             |  8.2528 |  7.2482 | 9.0714 |   0      |
| load   | R_J             |  7.8086 |  6.8712 | 8.608  |   0      |
| load   | R_S             |  7.6625 |  6.7818 | 8.3123 |   0      |
| load   | d_R = R_T - R_J |  0.4443 |  0.1145 | 0.7589 |   0.0118 |
| load   | R_J - R_S       |  0.1461 | -0.1103 | 0.4646 |   0.3562 |
| load   | R_low_T         |  7.4796 |  5.948  | 8.4691 |   0      |
| load   | R_low_J         |  7.4447 |  5.6355 | 8.7324 |   0      |
| load   | R_low_S         |  7.1991 |  5.735  | 8.1713 |   0      |
| load   | R_mid_T         |  8.7157 |  7.8384 | 9.4636 |   0      |
| load   | R_mid_J         |  8.2145 |  7.4995 | 8.8619 |   0      |
| load   | R_mid_S         |  8.1069 |  7.2566 | 8.7325 |   0      |
| load   | R_high_T        |  8.558  |  7.8067 | 9.3219 |   0      |
| load   | R_high_J        |  7.7643 |  7.1209 | 8.3349 |   0      |
| load   | R_high_S        |  7.6786 |  7.0972 | 8.1465 |   0      |
| load   | disagree_T      |  0.9457 |  0.9133 | 0.9748 |   0      |
| load   | disagree_J      |  0.9304 |  0.8877 | 0.9661 |   0      |
| load   | disagree_S      |  0.9294 |  0.8783 | 0.9672 |   0      |

**Reading rules:**

- orig: rule 1 (CI of d_R above 0): temporal order makes per-frame decisions worse
- gain: rules 1-2 do not apply (d_R [-0.131, 0.39], d_order CI [-4.33, 0.66])
- load: rule 1 (CI of d_R above 0): temporal order makes per-frame decisions worse
- rule 3 (R_S CI above 0 in every condition): yes

## Bookkeeping

| cond   | arm   |   runs |   excluded_frames |   frames |   neg_share |
|:-------|:------|-------:|------------------:|---------:|------------:|
| gain   | J     |    130 |               130 |    50310 |   0.0680102 |
| gain   | S     |    130 |               130 |    50310 |   0.0673097 |
| gain   | T     |    130 |               130 |    50310 |   0.065336  |
| load   | J     |    130 |               130 |    50310 |   0.0606334 |
| load   | S     |    130 |               130 |    50310 |   0.0621791 |
| load   | T     |    130 |               130 |    50310 |   0.0581724 |
| orig   | J     |    130 |               130 |    50310 |   0.0776966 |
| orig   | S     |    130 |               130 |    50310 |   0.0819304 |
| orig   | T     |    130 |               130 |    50310 |   0.0761183 |
