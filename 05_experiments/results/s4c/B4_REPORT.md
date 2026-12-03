# B4: shuffled twin under the gain-proportional mapping (prereg v1.14)

Naming (prereg v1.15): prereg v1.14 called this mapping "rate-preserving linear". That name is wrong: the rate-preserving mapping is Eq. (10) of the paper ("rate mapping"); B4 makes the channel gain proportional to throughput ("gain-proportional mapping"), h_i(t) = hbar_i r(t + o_i)/R_ref, so the full-power rate is a logarithmic function of throughput. Numbers and rules are unchanged.

Delta = (DRL frozen - H2)/H2 (%), d = Delta_T - Delta_S (pp); bootstrap env -> trace -> seed, 10 000 resamples, seeds from 700.

| metric | quantity | est | lo | hi | p_boot |
|---|---|---|---|---|---|
| p95 | Delta_T | 23.18 | 17.33 | 28.93 | 0 |
| p95 | Delta_S | 24.68 | 19.09 | 30.24 | 0 |
| p95 | d | -1.502 | -3.366 | 0.564 | 0.153 |
| backlog | Delta_T | 36.94 | 29.78 | 44.57 | 0 |
| backlog | Delta_S | 37.59 | 31.58 | 43.54 | 0 |
| backlog | d | -0.656 | -3.026 | 1.923 | 0.713 |
| mean | Delta_T | 34.26 | 27.66 | 41.21 | 0 |
| mean | Delta_S | 34.88 | 29.22 | 40.36 | 0 |
| mean | d | -0.623 | -2.822 | 1.805 | 0.712 |

**Rule:** R2: CI contains 0 or d <= 0 -> STOP, report to Cowork

Floor check (R3): {"traces_H2_p95_below_4": 0, "traces": 13}

## Per trace (p95, mean over seeds, %)

| env | test | T | S | d |
|---|---|---|---|---|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 20.44 | 25.28 | -4.84 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 32.79 | 32.25 | 0.54 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 15.15 | 17.87 | -2.71 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 31.27 | 31.35 | -0.08 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 11.52 | 11.19 | 0.33 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 10.89 | 16.54 | -5.65 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 11.32 | 9.79 | 1.53 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 28.1 | 31.33 | -3.23 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 28.04 | 31.56 | -3.52 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 30.97 | 27.26 | 3.71 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 25.6 | 27.03 | -1.42 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 27.04 | 31.67 | -4.63 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 28.16 | 27.72 | 0.44 |

## Censored share (%)

| env | arm | policy | mean | max |
|---|---|---|---|---|
| E1_Verizon_walk | S | DRL_frozen | 11.05 | 22.48 |
| E1_Verizon_walk | S | H2 | 8.19 | 18.75 |
| E1_Verizon_walk | T | DRL_frozen | 10.37 | 19.6 |
| E1_Verizon_walk | T | H2 | 7.8 | 15.14 |
| E3_TMoNSA_walk | S | DRL_frozen | 6.28 | 9.73 |
| E3_TMoNSA_walk | S | H2 | 4 | 6.82 |
| E3_TMoNSA_walk | T | DRL_frozen | 6 | 8.64 |
| E3_TMoNSA_walk | T | H2 | 3.84 | 6.69 |
