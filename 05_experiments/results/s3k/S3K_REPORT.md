# S3k part B: censored delays (prereg v1.13, post hoc)

## B1. Share of censored batches (%), mean and max over runs; share of runs with > 5 % censored

| family                   | config       | env               | csi    | arm   | L   | policy                      |   runs |   mean_pct |   max_pct |   runs_gt5_pct | note                                                        |
|:-------------------------|:-------------|:------------------|:-------|:------|:----|:----------------------------|-------:|-----------:|----------:|---------------:|:------------------------------------------------------------|
| original channel         | paper-stated | IID               | causal | –     | –   | LyDROO                      |    230 |      12.93 |     22.95 |         100    | nan                                                         |
| original channel         | paper-stated | IID               | causal | –     | –   | LyDROO (continues learning) |    230 |      12.8  |     22.67 |         100    | nan                                                         |
| original channel         | paper-stated | IID               | genie  | –     | –   | LyDROO                      |    230 |       5.84 |     12.86 |          55.65 | nan                                                         |
| original channel         | paper-stated | IID               | genie  | –     | –   | LyDROO (continues learning) |    230 |       5.81 |     13.71 |          53.91 | nan                                                         |
| original channel         | released     | IID               | causal | –     | –   | LyDROO                      |    230 |      13.57 |     22.86 |         100    | nan                                                         |
| original channel         | released     | IID               | causal | –     | –   | LyDROO (continues learning) |    230 |      13.5  |     21.52 |         100    | nan                                                         |
| original channel         | released     | IID               | causal | –     | –   | H2                          |    230 |      10.24 |     18.57 |         100    | nan                                                         |
| original channel         | released     | IID               | genie  | –     | –   | LyDROO                      |    230 |       6.51 |     13.62 |          59.57 | nan                                                         |
| original channel         | released     | IID               | genie  | –     | –   | LyDROO (continues learning) |    230 |       6.51 |     13.36 |          59.57 | nan                                                         |
| original channel         | released     | IID               | genie  | –     | –   | H2                          |    230 |       5.01 |     11.43 |          50.43 | nan                                                         |
| headline                 | released     | E1_Verizon_walk   | causal | T     | –   | LyDROO                      |     80 |      11.62 |     27.05 |          90    | nan                                                         |
| headline                 | released     | E1_Verizon_walk   | causal | T     | –   | H2                          |     80 |       8.69 |     21.66 |          71.25 | nan                                                         |
| headline                 | released     | E3_TMoNSA_walk    | causal | T     | –   | LyDROO                      |     50 |       3.78 |      7.67 |          20    | nan                                                         |
| headline                 | released     | E3_TMoNSA_walk    | causal | T     | –   | H2                          |     50 |       2.43 |      5.75 |           2    | nan                                                         |
| headline                 | released     | E4_private_static | causal | T     | –   | LyDROO                      |    100 |      13.3  |     17.82 |         100    | nan                                                         |
| headline                 | released     | E4_private_static | causal | T     | –   | H2                          |    100 |      10.49 |     14.2  |         100    | nan                                                         |
| shuffled twins           | paper-stated | E1_Verizon_walk   | causal | S     | –   | LyDROO                      |     80 |      13.04 |     35.33 |          77.5  | nan                                                         |
| shuffled twins           | paper-stated | E1_Verizon_walk   | causal | S     | –   | H2                          |     80 |      10.21 |     30.55 |          73.75 | nan                                                         |
| shuffled twins           | paper-stated | E1_Verizon_walk   | causal | T     | –   | LyDROO                      |     80 |      11.88 |     27.47 |          88.75 | nan                                                         |
| shuffled twins           | paper-stated | E1_Verizon_walk   | causal | T     | –   | H2                          |     80 |       8.69 |     21.66 |          71.25 | nan                                                         |
| shuffled twins           | paper-stated | E3_TMoNSA_walk    | causal | S     | –   | LyDROO                      |     50 |       3.34 |      9.73 |          16    | nan                                                         |
| shuffled twins           | paper-stated | E3_TMoNSA_walk    | causal | S     | –   | H2                          |     50 |       2.31 |      6.94 |           4    | nan                                                         |
| shuffled twins           | paper-stated | E3_TMoNSA_walk    | causal | T     | –   | LyDROO                      |     50 |       3.76 |      7.65 |          22    | nan                                                         |
| shuffled twins           | paper-stated | E3_TMoNSA_walk    | causal | T     | –   | H2                          |     50 |       2.43 |      5.75 |           2    | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | causal | S     | –   | LyDROO                      |     80 |      12.89 |     35.63 |          77.5  | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | causal | S     | –   | H2                          |     80 |      10.21 |     30.55 |          73.75 | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | causal | T     | –   | LyDROO                      |     80 |      11.62 |     27.05 |          90    | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | causal | T     | –   | H2                          |     80 |       8.69 |     21.66 |          71.25 | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | genie  | S     | –   | LyDROO                      |     80 |       5    |     18.98 |          38.75 | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | genie  | S     | –   | H2                          |     80 |       3.42 |     13.29 |          15    | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | genie  | T     | –   | LyDROO                      |     80 |       7.09 |     20.06 |          53.75 | nan                                                         |
| shuffled twins           | released     | E1_Verizon_walk   | genie  | T     | –   | H2                          |     80 |       4.71 |     13.82 |          32.5  | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | causal | S     | –   | LyDROO                      |     50 |       3.32 |      9.42 |          14    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | causal | S     | –   | H2                          |     50 |       2.31 |      6.94 |           4    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | causal | T     | –   | LyDROO                      |     50 |       3.78 |      7.67 |          20    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | causal | T     | –   | H2                          |     50 |       2.43 |      5.75 |           2    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | genie  | S     | –   | LyDROO                      |     50 |       1.14 |      2.16 |           0    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | genie  | S     | –   | H2                          |     50 |       0.98 |      1.74 |           0    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | genie  | T     | –   | LyDROO                      |     50 |       1.61 |      2.95 |           0    | nan                                                         |
| shuffled twins           | released     | E3_TMoNSA_walk    | genie  | T     | –   | H2                          |     50 |       1.17 |      1.95 |           0    | nan                                                         |
| shuffled twins           | released     | E4_private_static | causal | S     | –   | LyDROO                      |    100 |      13.27 |     17.31 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | causal | S     | –   | H2                          |    100 |      10.41 |     14.03 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | causal | T     | –   | LyDROO                      |    100 |      13.3  |     17.82 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | causal | T     | –   | H2                          |    100 |      10.49 |     14.2  |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | genie  | S     | –   | LyDROO                      |    100 |      12.64 |     16.72 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | genie  | S     | –   | H2                          |    100 |       9.7  |     13.36 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | genie  | T     | –   | LyDROO                      |    100 |      12.55 |     17.14 |         100    | nan                                                         |
| shuffled twins           | released     | E4_private_static | genie  | T     | –   | H2                          |    100 |       9.66 |     13.28 |         100    | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | causal | block | 5   | LyDROO                      |     80 |       9.98 |     29.11 |          68.75 | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | causal | block | 5   | H2                          |     80 |       7.58 |     24.03 |          57.5  | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | causal | block | 20  | LyDROO                      |     80 |      10.99 |     28.05 |          78.75 | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | causal | block | 20  | H2                          |     80 |       8.09 |     23.74 |          62.5  | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | genie  | block | 5   | LyDROO                      |     80 |       5.62 |     19.38 |          37.5  | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | genie  | block | 5   | H2                          |     80 |       3.69 |     13.74 |          16.25 | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | genie  | block | 20  | LyDROO                      |     80 |       6.29 |     19.81 |          48.75 | nan                                                         |
| block shuffling          | released     | E1_Verizon_walk   | genie  | block | 20  | H2                          |     80 |       4.08 |     14.1  |          22.5  | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | causal | block | 5   | LyDROO                      |     50 |       2.68 |      6.33 |           8    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | causal | block | 5   | H2                          |     50 |       1.91 |      4    |           0    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | causal | block | 20  | LyDROO                      |     50 |       3.14 |      8.99 |          14    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | causal | block | 20  | H2                          |     50 |       2.2  |      6    |           4    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | genie  | block | 5   | LyDROO                      |     50 |       1.25 |      2.33 |           0    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | genie  | block | 5   | H2                          |     50 |       1.04 |      1.95 |           0    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | genie  | block | 20  | LyDROO                      |     50 |       1.46 |      2.53 |           0    | nan                                                         |
| block shuffling          | released     | E3_TMoNSA_walk    | genie  | block | 20  | H2                          |     50 |       1.11 |      2.02 |           0    | nan                                                         |
| budget-matched (Table 6) | released     | all               | causal | –     | –   | all                         |    nan |     nan    |    nan    |         nan    | not stored (S1b-2, L1, phase A2 JSON have no frac_unserved) |

**Original-channel rule:** NOT below 1 %: original-channel means range 5.01-13.57 %

## B2. d_c = (c_LyDROO,T - c_H2,T) - (c_LyDROO,S - c_H2,S), walking, one-frame-old (pp)

| config       |   d_c_pp |    lo |    hi |   p_boot |   pairs |
|:-------------|---------:|------:|------:|---------:|--------:|
| released     |    0.282 | -0.02 | 0.533 |    0.066 |     130 |
| paper-stated |    0.335 |  0.05 | 0.628 |    0.022 |     130 |

**Reading rule (released):** CI contains 0 -> 'similar on intact and shuffled traces'

## B3. Bounded pairs (all four runs < 5 % censored), released, one-frame-old

| env             |   pairs |   bounded_pairs |   traces_with_bounded |
|:----------------|--------:|----------------:|----------------------:|
| E1_Verizon_walk |      80 |               8 |                     1 |
| E3_TMoNSA_walk  |      50 |              40 |                     5 |

Per trace:

| env             | test                           |   bounded |
|:----------------|:-------------------------------|----------:|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 |         0 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 |         0 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331           |         0 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69            |         8 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0         |         0 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1         |         0 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2         |         0 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77            |         0 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20075         |        10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20076         |        10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20077         |        10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20085         |         3 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20086         |         7 |

Result: {"bounded_pairs": 48, "of_pairs": 130, "traces": 6, "d_pp": 13.7059250509731, "lo": 8.929947403703517, "hi": 28.854504076029357, "rule": "point estimate > 0: add a descriptive row to Table E.9"}

d per trace on bounded pairs:

| env             | test                   |   mean |   size |
|:----------------|:-----------------------|-------:|-------:|
| E1_Verizon_walk | S21MN_UL_S20UPM_r69    | 0.25   |      8 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20075 | 0.1675 |     10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20076 | 0.1452 |     10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20077 | 0.0889 |     10 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20085 | 0.1202 |      3 |
| E3_TMoNSA_walk  | S21MN_UL_S20UPM_r20086 | 0.0506 |      7 |

