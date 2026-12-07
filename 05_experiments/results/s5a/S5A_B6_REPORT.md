# S5a B6: T/S twin for DROO on its WPMEC model (prereg v1.17)

Qhat = mean over test frames of Q/frame optimum; dQ = Qhat_DROO - Qhat_CD (absolute); d = dQ_T - dQ_S. ST, causal, 13 walking traces x 10 seeds; bootstrap seeds from 1100.

| arm | Qhat_DROO | Qhat_CD |
|---|---|---|
| S | 0.9528 | 0.9499 |
| T | 0.9755 | 0.9736 |

| quantity | est | lo | hi | p_boot |
|---|---|---|---|---|
| dQ_T | 0.0019 | 0.00018 | 0.0041 | 0.0306 |
| dQ_S | 0.00284 | 0.00013 | 0.00537 | 0.0378 |
| d | -0.00094 | -0.00362 | 0.00171 | 0.4282 |

**Rule:** CI of d contains 0 -> write exactly that

Median job time: 222 s

## Per trace (mean over seeds)

| env | test | T | S | d |
|---|---|---|---|---|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | -0.0026 | -0.00805 | 0.00546 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 0.00051 | 0.01414 | -0.01364 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | -0.00266 | -0.00176 | -0.00091 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 8e-05 | 0.00131 | -0.00123 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 0.00279 | 0.00151 | 0.00129 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 0.00303 | 0.00456 | -0.00153 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 0.01272 | 0.00423 | 0.00848 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 0.00303 | 0.0062 | -0.00316 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 0.00282 | 0.00659 | -0.00378 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 0.00143 | 0.00167 | -0.00024 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 0.00319 | 0.00357 | -0.00039 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 0.00108 | 0.00315 | -0.00207 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | -0.00076 | -0.00019 | -0.00057 |
