# S1b-4: R_REF sensitivity (ST causal, frozen DRL; prereg v1.5)

Δ = (DRL − ref)/ref on p95; rows with an env are per-environment point estimates (no CI).

| rref | ref | n_traces | n_seeds | test_h | delta | ci_lo | ci_hi | env |
|---|---|---|---|---|---|---|---|---|
| 25 | H2 | 23 | 10 | 1.728 | 0.2414 | 0 | 0.5055 | nan |
| 25 | H2 | 8 | nan | nan | 0.5086 | nan | nan | E1_Verizon_walk |
| 25 | H2 | 5 | nan | nan | 0.2967 | nan | nan | E3_TMoNSA_walk |
| 25 | H2 | 10 | nan | nan | 0 | nan | nan | E4_private_static |
| 25 | H3 | 23 | 10 | 1.728 | 0.1908 | 0 | 0.3986 | nan |
| 25 | H3 | 8 | nan | nan | 0.3631 | nan | nan | E1_Verizon_walk |
| 25 | H3 | 5 | nan | nan | 0.2967 | nan | nan | E3_TMoNSA_walk |
| 25 | H3 | 10 | nan | nan | 0 | nan | nan | E4_private_static |
| 50 | H2 | 23 | 10 | 1.728 | 0.3829 | 0.3398 | 0.4434 | nan |
| 50 | H2 | 8 | nan | nan | 0.3947 | nan | nan | E1_Verizon_walk |
| 50 | H2 | 5 | nan | nan | 0.4021 | nan | nan | E3_TMoNSA_walk |
| 50 | H2 | 10 | nan | nan | 0.3638 | nan | nan | E4_private_static |
| 50 | H3 | 23 | 10 | 1.728 | 0.5966 | 0.4918 | 0.6752 | nan |
| 50 | H3 | 8 | nan | nan | 0.5249 | nan | nan | E1_Verizon_walk |
| 50 | H3 | 5 | nan | nan | 0.6338 | nan | nan | E3_TMoNSA_walk |
| 50 | H3 | 10 | nan | nan | 0.6353 | nan | nan | E4_private_static |
| 100 | H2 | 23 | 10 | 1.728 | 0.1118 | 0.0552 | 0.2175 | nan |
| 100 | H2 | 8 | nan | nan | 0.1152 | nan | nan | E1_Verizon_walk |
| 100 | H2 | 5 | nan | nan | 0.2235 | nan | nan | E3_TMoNSA_walk |
| 100 | H2 | 10 | nan | nan | 0.0532 | nan | nan | E4_private_static |
| 100 | H3 | 23 | 10 | 1.728 | 0.1148 | 0.0483 | 0.2249 | nan |
| 100 | H3 | 8 | nan | nan | 0.1284 | nan | nan | E1_Verizon_walk |
| 100 | H3 | 5 | nan | nan | 0.2309 | nan | nan | E3_TMoNSA_walk |
| 100 | H3 | 10 | nan | nan | 0.0459 | nan | nan | E4_private_static |
| median | H2 | 23 | 10 | 1.728 | 0.2309 | 0.1064 | 0.3832 | nan |
| median | H2 | 8 | nan | nan | 0.2962 | nan | nan | E1_Verizon_walk |
| median | H2 | 5 | nan | nan | 0.3811 | nan | nan | E3_TMoNSA_walk |
| median | H2 | 10 | nan | nan | 0.1035 | nan | nan | E4_private_static |
| median | H3 | 23 | 10 | 1.728 | 0.2371 | 0.0905 | 0.4165 | nan |
| median | H3 | 8 | nan | nan | 0.3232 | nan | nan | E1_Verizon_walk |
| median | H3 | 5 | nan | nan | 0.3991 | nan | nan | E3_TMoNSA_walk |
| median | H3 | 10 | nan | nan | 0.0872 | nan | nan | E4_private_static |

## Share of test frames with SNR > 1e6 (R_REF = 50: see S1b-1)

| rref | env | r_ref | snr_gt_1e6 | share_capped |
|---|---|---|---|---|
| 100 | E1_Verizon_walk | 100 | 0 | 0 |
| 100 | E3_TMoNSA_walk | 100 | 0 | 0 |
| 100 | E4_private_static | 100 | 0 | 0 |
| 25 | E1_Verizon_walk | 25 | 0.3004 | 0 |
| 25 | E3_TMoNSA_walk | 25 | 0.5209 | 0 |
| 25 | E4_private_static | 25 | 0.6622 | 0 |
| median | E1_Verizon_walk | 65 | 0.0003 | 0 |
| median | E3_TMoNSA_walk | 62.9 | 0 | 0 |
| median | E4_private_static | 84 | 0 | 0 |
