# S1b-6: temporal structure vs operating point (prereg v1.7)

Channel: per-environment median normalisation. Δ = (DRL frozen − H2)/H2 on p95; arm T = measured trace, arm S = same trace with frame order shuffled (train half and test segment, fixed permutation per (trace, seed)), arm I = original i.i.d. Rician (S1b-1). d = Δ_T − Δ_S paired by (trace, seed). Mean over traces of the mean over seeds; 95 % CI stratified bootstrap (environment → trace → seed), 10 000 resamples; Holm over {pooled, dynamic, static} within each CSI (causal = primary family).

Arm T causal vs S1b-4 'median': 460 (trace, seed, policy) rows, max |Δp95| = 0 s, identical in 100.0 %.

## Tests

| csi | stratum | n_traces | n_seeds | T_est | T_lo | T_hi | S_est | S_lo | S_hi | d_est | d_lo | d_hi | p_boot | p_holm | family |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| causal | pooled | 23 | 10 | 0.2309 | 0.1064 | 0.3832 | 0.1673 | 0.1027 | 0.2763 | 0.0636 | 0.0041 | 0.1415 | 0.0284 | 0.0568 | primary |
| causal | dynamic | 13 | 10 | 0.3288 | 0.2446 | 0.4 | 0.2178 | 0.1632 | 0.2964 | 0.111 | 0.0579 | 0.1688 | 0 | 0 | primary |
| causal | static | 10 | 10 | 0.1035 | 0.0855 | 0.1204 | 0.1016 | 0.0889 | 0.1152 | 0.0019 | -0.0186 | 0.0217 | 0.84 | 0.84 | primary |
| genie | pooled | 23 | 10 | 0.2086 | 0.0954 | 0.3363 | 0.1465 | 0.0978 | 0.2395 | 0.0621 | -0.0159 | 0.1849 | 0.1624 | 0.3248 | secondary |
| genie | dynamic | 13 | 10 | 0.2969 | 0.2368 | 0.3681 | 0.178 | 0.0939 | 0.2837 | 0.1189 | 0.0018 | 0.2076 | 0.0472 | 0.1416 | secondary |
| genie | static | 10 | 10 | 0.0938 | 0.0806 | 0.1071 | 0.1056 | 0.0902 | 0.1228 | -0.0118 | -0.0322 | 0.0071 | 0.2368 | 0.3248 | secondary |

## Arm I (S1b-1, original i.i.d. channel, ST, frozen DRL vs H2)

| csi | delta | ci_lo | ci_hi |
|---|---|---|---|
| causal | 0.2624 | 0.2223 | 0.3036 |
| genie | 0.2001 | 0.1626 | 0.239 |

## Mean by environment

| csi | arm | env | delta | DRL_frozen | H2 |
|---|---|---|---|---|---|
| causal | S | E1_Verizon_walk | 0.1787 | 56.58 | 48.18 |
| causal | S | E3_TMoNSA_walk | 0.2804 | 23.42 | 18.24 |
| causal | S | E4_private_static | 0.1016 | 21.34 | 19.4 |
| causal | T | E1_Verizon_walk | 0.2962 | 53.92 | 41.99 |
| causal | T | E3_TMoNSA_walk | 0.3811 | 26.63 | 19.38 |
| causal | T | E4_private_static | 0.1035 | 21.43 | 19.44 |
| genie | S | E1_Verizon_walk | 0.2223 | 26.18 | 20.12 |
| genie | S | E3_TMoNSA_walk | 0.1071 | 10.88 | 9.882 |
| genie | S | E4_private_static | 0.1056 | 20.54 | 18.6 |
| genie | T | E1_Verizon_walk | 0.301 | 39.26 | 29.43 |
| genie | T | E3_TMoNSA_walk | 0.2905 | 14.83 | 11.47 |
| genie | T | E4_private_static | 0.0938 | 20.41 | 18.7 |

## Lag-1 autocorrelation and CV of each trace (rate domain; arm S averaged over seeds)

| test | env | test_lag1_S | test_lag1_T | test_cv_S | test_cv_T | train_lag1_S | train_lag1_T | train_cv_S | train_cv_T |
|---|---|---|---|---|---|---|---|---|---|
| S21MN_UL_ELDERBERRY_374_r15656 | E1_Verizon_walk | -0.006 | 0.824 | 0.588 | 0.588 | -0.014 | 0.849 | 0.55 | 0.55 |
| S21MN_UL_ELDERBERRY_374_r15657 | E1_Verizon_walk | 0.005 | 0.817 | 0.391 | 0.391 | 0.012 | 0.824 | 0.419 | 0.419 |
| S21MN_UL_S20UPM_r20075 | E3_TMoNSA_walk | 0.015 | 0.47 | 0.293 | 0.293 | 0.008 | 0.209 | 0.407 | 0.407 |
| S21MN_UL_S20UPM_r20076 | E3_TMoNSA_walk | 0.007 | 0.237 | 0.246 | 0.246 | -0.007 | 0.22 | 0.395 | 0.395 |
| S21MN_UL_S20UPM_r20077 | E3_TMoNSA_walk | -0.019 | 0.266 | 0.252 | 0.252 | 0 | 0.22 | 0.382 | 0.382 |
| S21MN_UL_S20UPM_r20085 | E3_TMoNSA_walk | 0.011 | 0.391 | 0.321 | 0.321 | -0.011 | 0.221 | 0.493 | 0.493 |
| S21MN_UL_S20UPM_r20086 | E3_TMoNSA_walk | -0.003 | 0.303 | 0.24 | 0.24 | -0.006 | 0.524 | 0.661 | 0.661 |
| S21MN_UL_S20UPM_r331 | E1_Verizon_walk | -0 | 0.411 | 0.928 | 0.928 | -0.012 | 0.831 | 0.763 | 0.763 |
| S21MN_UL_S20UPM_r69 | E1_Verizon_walk | -0.011 | 0.3 | 0.287 | 0.287 | -0.002 | 0.479 | 0.405 | 0.405 |
| S21MN_UL_S20UPM_r70_s0 | E1_Verizon_walk | 0.024 | 0.354 | 0.285 | 0.285 | -0.002 | 0.796 | 0.425 | 0.425 |
| S21MN_UL_S20UPM_r70_s1 | E1_Verizon_walk | -0.021 | -0.096 | 0.235 | 0.235 | 0.006 | -0.061 | 0.226 | 0.226 |
| S21MN_UL_S20UPM_r70_s2 | E1_Verizon_walk | -0.009 | -0.289 | 0.325 | 0.325 | 0.011 | 0.407 | 0.3 | 0.3 |
| S21MN_UL_S20UPM_r77 | E1_Verizon_walk | 0.004 | 0.29 | 0.294 | 0.294 | -0.025 | 0.422 | 0.36 | 0.36 |
| TGX_UL_r1 | E4_private_static | 0.006 | -0.241 | 0.056 | 0.056 | -0.063 | -0.451 | 0.078 | 0.078 |
| TGX_UL_r10 | E4_private_static | -0.035 | -0.42 | 0.069 | 0.069 | -0 | -0.39 | 0.07 | 0.07 |
| TGX_UL_r2 | E4_private_static | -0.002 | -0.403 | 0.063 | 0.063 | -0.007 | -0.309 | 0.06 | 0.06 |
| TGX_UL_r3 | E4_private_static | -0.069 | -0.265 | 0.053 | 0.053 | -0.024 | -0.466 | 0.077 | 0.077 |
| TGX_UL_r4 | E4_private_static | -0 | -0.342 | 0.065 | 0.065 | -0.032 | -0.293 | 0.057 | 0.057 |
| TGX_UL_r5 | E4_private_static | -0.055 | -0.33 | 0.063 | 0.063 | -0.008 | -0.32 | 0.072 | 0.072 |
| TGX_UL_r6 | E4_private_static | 0.011 | -0.286 | 0.056 | 0.056 | -0.013 | -0.354 | 0.078 | 0.078 |
| TGX_UL_r7 | E4_private_static | -0.043 | -0.185 | 0.055 | 0.055 | -0.043 | -0.401 | 0.073 | 0.073 |
| TGX_UL_r8 | E4_private_static | -0.034 | -0.227 | 0.05 | 0.05 | 0.014 | -0.461 | 0.066 | 0.066 |
| TGX_UL_r9 | E4_private_static | -0.064 | -0.325 | 0.062 | 0.062 | 0.018 | -0.312 | 0.07 | 0.07 |

## Pre-registered reading rule

CI of Δ_T − Δ_S contains 0 in all three strata: causal **False**, genie **False** → if True: 'the gap does not depend on the temporal structure of the measured trace; it is a function of the operating point'.

D6 condition 1 (causal, dynamic stratum, CI excludes 0): **True**
