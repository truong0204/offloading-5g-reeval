# CD-budget at B = 2, 4, median normalisation, N = 10 (prereg v1.16, post hoc, descriptive)

Reproduction (prereg v1.16): 460 CD-budget rows (B = 10, 20) vs L1, stored rows 460, max |diff| = 0 -> MATCH

## Means over 23 traces x 10 seeds

| budget | p95 | mean_delay | backlog_norm | frac_unserved_pct | calls_mean | runs |
|---|---|---|---|---|---|---|
| 2 | 92.77 | 44.06 | 131.5 | 32.25 | 2 | 230 |
| 4 | 90.21 | 35.16 | 104.7 | 25.47 | 4 | 230 |

## Per trace (p95, mean over seeds, s)

| env | test | CD_B2 | CD_B4 |
|---|---|---|---|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 171.9 | 167 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 171.9 | 167 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 156.4 | 151.9 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 163.1 | 158.1 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 39.55 | 38.15 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 72.6 | 71.26 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 49.3 | 48.15 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 150.2 | 146.5 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 144.1 | 140.5 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 139.6 | 136.3 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 135.8 | 132.7 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 148.3 | 144.6 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 143.5 | 140.2 |
| E4_private_static | TGX_UL_r1 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r10 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r2 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r3 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r4 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r5 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r6 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r7 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r8 | 44.76 | 43.26 |
| E4_private_static | TGX_UL_r9 | 44.76 | 43.26 |
