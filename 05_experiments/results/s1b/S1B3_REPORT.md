# S1b-3: phase D v2 (partial-service oracle, λ and Δ sweep, ε = 0.002 J; prereg v1.5)

Gap per (trace, seed) = (ΣJ − ΣJ*) / ΣJ* or / ΣJ over the 120-frame windows; median over traces of the mean over seeds; 95 % CI stratified bootstrap (environment → trace → seed).

## Stability (share of windows)

| lam | delta | not | stabilisable | undetermined |
|---|---|---|---|---|
| 0.5 | 0.25 | 0 | 1 | 0 |
| 0.5 | 0.5 | 0 | 1 | 0 |
| 0.5 | 1 | 0 | 1 | 0 |
| 1 | 0.25 | 0 | 1 | 0 |
| 1 | 0.5 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 | 0 |
| 1.5 | 0.25 | 0 | 1 | 0 |
| 1.5 | 0.5 | 0 | 1 | 0 |
| 1.5 | 1 | 0 | 1 | 0 |
| 3 | 0.25 | 0.87 | 0.117 | 0.013 |
| 3 | 0.5 | 0.904 | 0.096 | 0 |
| 3 | 1 | 0.961 | 0.017 | 0.022 |

Stable λ (≥ 80 % stabilisable at Δ = 0.25): [0.5, 1.0, 1.5]

## Gaps

| lam | delta | policy | gap_def | n_traces | test_h | median_gap | ci_lo | ci_hi |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.25 | dpp_causal | over_Jstar | 23 | 1.526 | 0.0008 | 0 | 0.0026 |
| 0.5 | 0.25 | dpp_causal | over_J | 23 | 1.526 | 0.0008 | 0 | 0.0026 |
| 0.5 | 0.25 | dpp_genie | over_Jstar | 23 | 1.526 | 0.0008 | 0 | 0.0024 |
| 0.5 | 0.25 | dpp_genie | over_J | 23 | 1.526 | 0.0008 | 0 | 0.0024 |
| 0.5 | 0.25 | all_local | over_Jstar | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 0.25 | all_local | over_J | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 0.25 | all_offload | over_Jstar | 23 | 1.526 | 0.0269 | 0.0057 | 0.0737 |
| 0.5 | 0.25 | all_offload | over_J | 23 | 1.526 | 0.0261 | 0.0056 | 0.0683 |
| 0.5 | 0.5 | dpp_causal | over_Jstar | 23 | 1.526 | 0.0259 | 0.0011 | 0.0277 |
| 0.5 | 0.5 | dpp_causal | over_J | 23 | 1.526 | 0.0245 | 0.0011 | 0.0262 |
| 0.5 | 0.5 | dpp_genie | over_Jstar | 23 | 1.526 | 0.0259 | 0.0011 | 0.0276 |
| 0.5 | 0.5 | dpp_genie | over_J | 23 | 1.526 | 0.0245 | 0.0011 | 0.0262 |
| 0.5 | 0.5 | all_local | over_Jstar | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 0.5 | all_local | over_J | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 0.5 | all_offload | over_Jstar | 23 | 1.526 | 0.0338 | 0.0065 | 0.0952 |
| 0.5 | 0.5 | all_offload | over_J | 23 | 1.526 | 0.0326 | 0.0064 | 0.0862 |
| 0.5 | 1 | dpp_causal | over_Jstar | 23 | 1.526 | 0.0627 | 0.0022 | 0.0648 |
| 0.5 | 1 | dpp_causal | over_J | 23 | 1.526 | 0.0563 | 0.0022 | 0.0582 |
| 0.5 | 1 | dpp_genie | over_Jstar | 23 | 1.526 | 0.05 | 0.0011 | 0.0644 |
| 0.5 | 1 | dpp_genie | over_J | 23 | 1.526 | 0.0463 | 0.0011 | 0.0582 |
| 0.5 | 1 | all_local | over_Jstar | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 1 | all_local | over_J | 23 | 1.526 | 0 | 0 | 0 |
| 0.5 | 1 | all_offload | over_Jstar | 23 | 1.526 | 0.0738 | 0.0205 | 0.1785 |
| 0.5 | 1 | all_offload | over_J | 23 | 1.526 | 0.0683 | 0.0199 | 0.15 |
| 1 | 0.25 | dpp_causal | over_Jstar | 23 | 1.526 | 0.0514 | 0.0235 | 0.0895 |
| 1 | 0.25 | dpp_causal | over_J | 23 | 1.526 | 0.0487 | 0.0229 | 0.0815 |
| 1 | 0.25 | dpp_genie | over_Jstar | 23 | 1.526 | 0.033 | 0.0223 | 0.0686 |
| 1 | 0.25 | dpp_genie | over_J | 23 | 1.526 | 0.0318 | 0.0217 | 0.0638 |
| 1 | 0.25 | all_local | over_Jstar | 23 | 1.526 | 0.0003 | 0 | 0.0021 |
| 1 | 0.25 | all_local | over_J | 23 | 1.526 | 0.0003 | 0 | 0.0021 |
| 1 | 0.25 | all_offload | over_Jstar | 23 | 1.526 | 0.123 | 0.0552 | 0.2781 |
| 1 | 0.25 | all_offload | over_J | 23 | 1.526 | 0.1092 | 0.0522 | 0.2142 |
| 1 | 0.5 | dpp_causal | over_Jstar | 23 | 1.526 | 0.0773 | 0.0322 | 0.1187 |
| 1 | 0.5 | dpp_causal | over_J | 23 | 1.526 | 0.0712 | 0.031 | 0.1052 |
| 1 | 0.5 | dpp_genie | over_Jstar | 23 | 1.526 | 0.0535 | 0.0287 | 0.095 |
| 1 | 0.5 | dpp_genie | over_J | 23 | 1.526 | 0.0505 | 0.0278 | 0.0861 |
| 1 | 0.5 | all_local | over_Jstar | 23 | 1.526 | 0 | 0 | 0.0013 |
| 1 | 0.5 | all_local | over_J | 23 | 1.526 | 0 | 0 | 0.0013 |
| 1 | 0.5 | all_offload | over_Jstar | 23 | 1.526 | 0.1518 | 0.0627 | 0.367 |
| 1 | 0.5 | all_offload | over_J | 23 | 1.526 | 0.1312 | 0.0588 | 0.2647 |
| 1 | 1 | dpp_causal | over_Jstar | 23 | 1.526 | 0.1344 | 0.0512 | 0.3847 |
| 1 | 1 | dpp_causal | over_J | 23 | 1.526 | 0.1164 | 0.0482 | 0.2599 |
| 1 | 1 | dpp_genie | over_Jstar | 23 | 1.526 | 0.0918 | 0.0401 | 0.1942 |
| 1 | 1 | dpp_genie | over_J | 23 | 1.526 | 0.0834 | 0.0382 | 0.1597 |
| 1 | 1 | all_local | over_Jstar | 23 | 1.526 | 0 | 0 | 0.0004 |
| 1 | 1 | all_local | over_J | 23 | 1.526 | 0 | 0 | 0.0004 |
| 1 | 1 | all_offload | over_Jstar | 23 | 1.526 | 0.2516 | 0.1438 | 0.7218 |
| 1 | 1 | all_offload | over_J | 23 | 1.526 | 0.1988 | 0.1245 | 0.4067 |
| 1.5 | 0.25 | dpp_causal | over_Jstar | 23 | 1.526 | 0.205 | 0.106 | 0.5075 |
| 1.5 | 0.25 | dpp_causal | over_J | 23 | 1.526 | 0.1655 | 0.0951 | 0.3204 |
| 1.5 | 0.25 | dpp_genie | over_Jstar | 23 | 1.526 | 0.1474 | 0.0969 | 0.3507 |
| 1.5 | 0.25 | dpp_genie | over_J | 23 | 1.526 | 0.1264 | 0.0876 | 0.2496 |
| 1.5 | 0.25 | all_local | over_Jstar | 23 | 1.526 | 0.6739 | 0.5368 | 0.8253 |
| 1.5 | 0.25 | all_local | over_J | 23 | 1.526 | 0.2856 | 0.2555 | 0.3975 |
| 1.5 | 0.25 | all_offload | over_Jstar | 23 | 1.526 | 0.3126 | 0.1488 | 0.9891 |
| 1.5 | 0.25 | all_offload | over_J | 23 | 1.526 | 0.2342 | 0.1288 | 0.4702 |
| 1.5 | 0.5 | dpp_causal | over_Jstar | 23 | 1.526 | 0.355 | 0.1666 | 0.9218 |
| 1.5 | 0.5 | dpp_causal | over_J | 23 | 1.526 | 0.2527 | 0.1412 | 0.4426 |
| 1.5 | 0.5 | dpp_genie | over_Jstar | 23 | 1.526 | 0.2457 | 0.1486 | 0.572 |
| 1.5 | 0.5 | dpp_genie | over_J | 23 | 1.526 | 0.1908 | 0.1283 | 0.3433 |
| 1.5 | 0.5 | all_local | over_Jstar | 23 | 1.526 | 0.5496 | 0.4884 | 0.7263 |
| 1.5 | 0.5 | all_local | over_J | 23 | 1.526 | 0.2606 | 0.238 | 0.3717 |
| 1.5 | 0.5 | all_offload | over_Jstar | 23 | 1.526 | 0.4438 | 0.1698 | 1.513 |
| 1.5 | 0.5 | all_offload | over_J | 23 | 1.526 | 0.2987 | 0.1443 | 0.5713 |
| 1.5 | 1 | dpp_causal | over_Jstar | 23 | 1.526 | 0.8369 | 0.2712 | 3.515 |
| 1.5 | 1 | dpp_causal | over_J | 23 | 1.526 | 0.4207 | 0.2113 | 0.7452 |
| 1.5 | 1 | dpp_genie | over_Jstar | 23 | 1.526 | 0.5485 | 0.2111 | 1.462 |
| 1.5 | 1 | dpp_genie | over_J | 23 | 1.526 | 0.3304 | 0.1729 | 0.5578 |
| 1.5 | 1 | all_local | over_Jstar | 23 | 1.526 | 0.696 | 0.5852 | 0.8569 |
| 1.5 | 1 | all_local | over_J | 23 | 1.526 | 0.2863 | 0.257 | 0.4082 |
| 1.5 | 1 | all_offload | over_Jstar | 23 | 1.526 | 0.9153 | 0.4764 | 3.714 |
| 1.5 | 1 | all_offload | over_J | 23 | 1.526 | 0.4451 | 0.3198 | 0.7524 |
| 3 | 0.25 | dpp_causal | over_Jstar | 23 | 1.526 | 0.4597 | 0.426 | 0.7499 |
| 3 | 0.25 | dpp_causal | over_J | 23 | 1.526 | 0.3105 | 0.2878 | 0.4206 |
| 3 | 0.25 | dpp_genie | over_Jstar | 23 | 1.526 | 0.4218 | 0.3887 | 0.5731 |
| 3 | 0.25 | dpp_genie | over_J | 23 | 1.526 | 0.2915 | 0.2707 | 0.3565 |
| 3 | 0.25 | all_local | over_Jstar | 23 | 1.526 | 3.266 | 1.863 | 3.408 |
| 3 | 0.25 | all_local | over_J | 23 | 1.526 | 0.7302 | 0.6394 | 0.7459 |
| 3 | 0.25 | all_offload | over_Jstar | 23 | 1.526 | 0.8433 | 0.5675 | 1.28 |
| 3 | 0.25 | all_offload | over_J | 23 | 1.526 | 0.4472 | 0.3527 | 0.5443 |
| 3 | 0.5 | dpp_causal | over_Jstar | 23 | 1.526 | 0.8479 | 0.7786 | 0.9878 |
| 3 | 0.5 | dpp_causal | over_J | 23 | 1.526 | 0.441 | 0.426 | 0.4853 |
| 3 | 0.5 | dpp_genie | over_Jstar | 23 | 1.526 | 0.705 | 0.5972 | 0.8091 |
| 3 | 0.5 | dpp_genie | over_J | 23 | 1.526 | 0.398 | 0.366 | 0.436 |
| 3 | 0.5 | all_local | over_Jstar | 23 | 1.526 | 2.723 | 1.604 | 3.155 |
| 3 | 0.5 | all_local | over_J | 23 | 1.526 | 0.7199 | 0.6057 | 0.7303 |
| 3 | 0.5 | all_offload | over_Jstar | 23 | 1.526 | 0.8799 | 0.6574 | 1.367 |
| 3 | 0.5 | all_offload | over_J | 23 | 1.526 | 0.4567 | 0.3863 | 0.5569 |
| 3 | 1 | dpp_causal | over_Jstar | 23 | 1.526 | 0.9807 | 0.6505 | 1.24 |
| 3 | 1 | dpp_causal | over_J | 23 | 1.526 | 0.4878 | 0.3836 | 0.5429 |
| 3 | 1 | dpp_genie | over_Jstar | 23 | 1.526 | 0.7483 | 0.4645 | 1.037 |
| 3 | 1 | dpp_genie | over_J | 23 | 1.526 | 0.4229 | 0.3097 | 0.4967 |
| 3 | 1 | all_local | over_Jstar | 23 | 1.526 | 1.825 | 1.224 | 1.945 |
| 3 | 1 | all_local | over_J | 23 | 1.526 | 0.6057 | 0.5394 | 0.6428 |
| 3 | 1 | all_offload | over_Jstar | 23 | 1.526 | 0.9689 | 0.865 | 1.521 |
| 3 | 1 | all_offload | over_J | 23 | 1.526 | 0.4812 | 0.4512 | 0.5818 |

## Pre-registered rule

DPP-genie gap (J − J*)/J* < 5 % at Δ = 0.25 for every stable λ → phase D to appendix: **False**
