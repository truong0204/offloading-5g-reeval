# B3: shuffled twin at a lower arrival load (prereg v1.14)

Delta = (DRL frozen - H2)/H2 (%), d = Delta_T - Delta_S (pp); bootstrap env -> trace -> seed, 10 000 resamples, seeds from 800.

| metric | quantity | est | lo | hi | p_boot |
|---|---|---|---|---|---|
| p95 | Delta_T | 34.04 | 28.56 | 38.94 | 0 |
| p95 | Delta_S | 35.49 | 24.17 | 46.28 | 0 |
| p95 | d | -1.449 | -11.37 | 7.817 | 0.908 |
| backlog | Delta_T | 29.86 | 21.47 | 36.66 | 0 |
| backlog | Delta_S | 31.12 | 19.77 | 43.17 | 0 |
| backlog | d | -1.261 | -6.925 | 3.164 | 0.836 |
| mean | Delta_T | 24.48 | 15.88 | 32.09 | 0 |
| mean | Delta_S | 26.54 | 15.05 | 39.16 | 0 |
| mean | d | -2.055 | -7.517 | 1.979 | 0.658 |

**Rule:** R2: CI contains 0 or d <= 0 -> STOP, report to Cowork; R3: H2 p95 < 4 frames on more than half of the traces -> mean backlog is the main number

Floor check (R3): {"traces_H2_p95_below_4": 8, "traces": 13}

## Per trace (p95, mean over seeds, %)

| env | test | T | S | d |
|---|---|---|---|---|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 36.45 | 41.96 | -5.52 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 25.54 | 39.19 | -13.65 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 42.61 | 80.92 | -38.31 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 31.67 | 32.5 | -0.83 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 48.67 | 25.83 | 22.83 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 39.17 | 36.67 | 2.5 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 21.48 | 18.5 | 2.98 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 31.67 | 43.33 | -11.67 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 40 | 33.33 | 6.67 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 20.33 | 20 | 0.33 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 26.67 | 16.67 | 10 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 37.5 | 30 | 7.5 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 40.83 | 42.5 | -1.67 |

## Censored share (%)

| env | arm | policy | mean | max |
|---|---|---|---|---|
| E1_Verizon_walk | S | DRL_frozen | 1.74 | 7.98 |
| E1_Verizon_walk | S | H2 | 1.2 | 3.74 |
| E1_Verizon_walk | T | DRL_frozen | 1.48 | 4.14 |
| E1_Verizon_walk | T | H2 | 1.15 | 2.67 |
| E3_TMoNSA_walk | S | DRL_frozen | 0.48 | 0.67 |
| E3_TMoNSA_walk | S | H2 | 0.41 | 0.53 |
| E3_TMoNSA_walk | T | DRL_frozen | 0.52 | 0.69 |
| E3_TMoNSA_walk | T | H2 | 0.42 | 0.65 |
