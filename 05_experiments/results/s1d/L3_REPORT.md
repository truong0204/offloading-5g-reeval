# L3: block shuffle, dose-response (prereg v1.8)

Dynamic tier (E1, E3; 13 traces × 10 seeds), median normalisation, frozen DRL vs H2. Δ_L = (p95_DRL − p95_H2)/p95_H2 with the trace shuffled in blocks of L frames; L = 1 is S1b-6 arm S, L = inf is S1b-6 arm T. slope = least-squares slope of Δ_L on rank(L) ∈ {1, 2, 3, 4} per (trace, seed). 95 % CI stratified bootstrap (environment → trace → seed), 10 000 resamples. Causal = primary.

| csi | quantity | n_traces | n_seeds | est | ci_lo | ci_hi | p_boot |
|---|---|---|---|---|---|---|---|
| causal | delta_L1 | 13 | 10 | 0.2178 | 0.1638 | 0.2961 | 0 |
| causal | delta_L5 | 13 | 10 | 0.2459 | 0.177 | 0.3292 | 0 |
| causal | delta_L20 | 13 | 10 | 0.2828 | 0.2271 | 0.3561 | 0 |
| causal | delta_Linf | 13 | 10 | 0.3288 | 0.2448 | 0.4002 | 0 |
| causal | slope | 13 | 10 | 0.037 | 0.0204 | 0.0556 | 0 |
| causal | inc_5_1 | 13 | 10 | 0.0281 | -0.0711 | 0.1281 | 0.7528 |
| causal | inc_20_5 | 13 | 10 | 0.0369 | -0.0032 | 0.0756 | 0.0686 |
| causal | inc_inf_20 | 13 | 10 | 0.0461 | -0.0386 | 0.1463 | 0.312 |
| causal | d_inf_1 | 13 | 10 | 0.111 | 0.0576 | 0.1687 | 0 |
| genie | delta_L1 | 13 | 10 | 0.178 | 0.0947 | 0.2879 | 0 |
| genie | delta_L5 | 13 | 10 | 0.2419 | 0.1444 | 0.362 | 0 |
| genie | delta_L20 | 13 | 10 | 0.2838 | 0.2172 | 0.3805 | 0 |
| genie | delta_Linf | 13 | 10 | 0.2969 | 0.235 | 0.3695 | 0 |
| genie | slope | 13 | 10 | 0.0399 | 0.002 | 0.0701 | 0.0384 |
| genie | inc_5_1 | 13 | 10 | 0.0639 | 0.0282 | 0.1064 | 0.0004 |
| genie | inc_20_5 | 13 | 10 | 0.0419 | -0.0045 | 0.0915 | 0.0752 |
| genie | inc_inf_20 | 13 | 10 | 0.0132 | -0.0603 | 0.0736 | 0.6238 |
| genie | d_inf_1 | 13 | 10 | 0.1189 | 0.006 | 0.2067 | 0.0382 |

## Mean lag-1 autocorrelation of the test segment by L

| env | 1 | 5 | 20 | inf |
|---|---|---|---|---|
| E1_Verizon_walk | -0.002 | 0.259 | 0.31 | 0.326 |
| E3_TMoNSA_walk | 0.002 | 0.263 | 0.314 | 0.334 |

## Pre-registered reading

- causal: trend (slope CI > 0) **True**, monotone **True**
- genie: trend (slope CI > 0) **True**, monotone **True**

If monotone (causal): mechanism 'long runs of bad channel'; otherwise K2 is reported as a contrast only.
