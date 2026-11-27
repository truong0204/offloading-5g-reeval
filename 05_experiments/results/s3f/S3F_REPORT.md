# S3f part B: post hoc analyses on stored results (prereg v1.12)

Descriptive, post hoc. CI: 95 % percentile, 10 000 resamples.

## B1. Absolute p95 in the two arms (walking stratum)

| config   | csi    | quantity         |       est |        lo |       hi |   p_boot |
|:---------|:-------|:-----------------|----------:|----------:|---------:|---------:|
| released | causal | p95_T (s) H2     |  33.29    |  17.29    |  52.54   |   0      |
| released | causal | p95_S (s) H2     |  36.66    |  16.19    |  62.95   |   0      |
| released | causal | c_H2             |   0.04451 |  -0.0536  |   0.1241 |   0.3186 |
| released | causal | p95_T (s) LyDROO |  43.42    |  23.83    |  66.87   |   0      |
| released | causal | p95_S (s) LyDROO |  43.83    |  20.59    |  73.77   |   0      |
| released | causal | c_LyDROO         |   0.1399  |   0.0309  |   0.245  |   0.0138 |
| released | causal | c_LyDROO - c_H2  |   0.09534 |   0.04844 |   0.1468 |   0      |
| released | genie  | p95_T (s) H2     |  22.52    |  10.48    |  37.76   |   0      |
| released | genie  | p95_S (s) H2     |  16.18    |   9.062   |  26.85   |   0      |
| released | genie  | c_H2             |   0.3545  |   0.137   |   0.6909 |   0      |
| released | genie  | p95_T (s) LyDROO |  29.86    |  13.42    |  49.48   |   0      |
| released | genie  | p95_S (s) LyDROO |  20.3     |  10.07    |  35.71   |   0      |
| released | genie  | c_LyDROO         |   0.4859  |   0.2724  |   0.7949 |   0      |
| released | genie  | c_LyDROO - c_H2  |   0.1313  |  -0.03309 |   0.2561 |   0.1062 |
| paper    | causal | p95_T (s) H2     |  33.29    |  17.22    |  52.7    |   0      |
| paper    | causal | p95_S (s) H2     |  36.66    |  16.11    |  62.62   |   0      |
| paper    | causal | c_H2             |   0.04451 |  -0.05131 |   0.1243 |   0.3112 |
| paper    | causal | p95_T (s) LyDROO |  43.97    |  23.75    |  67.48   |   0      |
| paper    | causal | p95_S (s) LyDROO |  44.2     |  20.81    |  74.93   |   0      |
| paper    | causal | c_LyDROO         |   0.1433  |   0.0368  |   0.2583 |   0.0096 |
| paper    | causal | c_LyDROO - c_H2  |   0.09882 |   0.04686 |   0.1566 |   0      |
| paper    | genie  | (not run)        | nan       | nan       | nan      | nan      |

**Reading rule (released, causal):** R2

## B3. Secondary metrics (Δ = (DRL − H2)/H2; computation rate: Δ > 0 = DRL better)

| item                                           | metric           |       est |        lo |        hi |   p_boot |
|:-----------------------------------------------|:-----------------|----------:|----------:|----------:|---------:|
| Table 3 released genie DRL_frozen              | p95 delay        |  0.2001   |  0.1626   |  0.239    |   0      |
| Table 3 released genie DRL_frozen              | mean delay       |  0.2531   |  0.2145   |  0.2929   |   0      |
| Table 3 released genie DRL_frozen              | mean backlog     |  0.277    |  0.2373   |  0.3185   |   0      |
| Table 3 released genie DRL_frozen              | computation rate | -0.01572  | -0.01716  | -0.01431  |   0      |
| Table 3 released genie DRL_learn               | p95 delay        |  0.1895   |  0.1557   |  0.2247   |   0      |
| Table 3 released genie DRL_learn               | mean delay       |  0.2417   |  0.207    |  0.2773   |   0      |
| Table 3 released genie DRL_learn               | mean backlog     |  0.2672   |  0.2311   |  0.3044   |   0      |
| Table 3 released genie DRL_learn               | computation rate | -0.0155   | -0.01723  | -0.01377  |   0      |
| Table 3 released causal DRL_frozen             | p95 delay        |  0.2624   |  0.2223   |  0.3036   |   0      |
| Table 3 released causal DRL_frozen             | mean delay       |  0.2603   |  0.2244   |  0.2975   |   0      |
| Table 3 released causal DRL_frozen             | mean backlog     |  0.2749   |  0.239    |  0.3121   |   0      |
| Table 3 released causal DRL_frozen             | computation rate | -0.03577  | -0.03711  | -0.03436  |   0      |
| Table 3 released causal DRL_learn              | p95 delay        |  0.2652   |  0.224    |  0.3069   |   0      |
| Table 3 released causal DRL_learn              | mean delay       |  0.2568   |  0.2214   |  0.2938   |   0      |
| Table 3 released causal DRL_learn              | mean backlog     |  0.2713   |  0.2361   |  0.3073   |   0      |
| Table 3 released causal DRL_learn              | computation rate | -0.03497  | -0.03633  | -0.03364  |   0      |
| Table 3 paper genie DRL_frozen                 | p95 delay        |  0.07966  |  0.06211  |  0.09716  |   0      |
| Table 3 paper genie DRL_frozen                 | mean delay       |  0.142    |  0.1254   |  0.1589   |   0      |
| Table 3 paper genie DRL_frozen                 | mean backlog     |  0.1622   |  0.1446   |  0.1805   |   0      |
| Table 3 paper genie DRL_frozen                 | computation rate | -0.009385 | -0.01089  | -0.007982 |   0      |
| Table 3 paper genie DRL_learn                  | p95 delay        |  0.06939  |  0.05258  |  0.08641  |   0      |
| Table 3 paper genie DRL_learn                  | mean delay       |  0.131    |  0.1157   |  0.1469   |   0      |
| Table 3 paper genie DRL_learn                  | mean backlog     |  0.1488   |  0.132    |  0.1657   |   0      |
| Table 3 paper genie DRL_learn                  | computation rate | -0.008642 | -0.01003  | -0.007313 |   0      |
| Table 3 paper causal DRL_frozen                | p95 delay        |  0.1989   |  0.1677   |  0.2308   |   0      |
| Table 3 paper causal DRL_frozen                | mean delay       |  0.2111   |  0.1835   |  0.2393   |   0      |
| Table 3 paper causal DRL_frozen                | mean backlog     |  0.2257   |  0.1988   |  0.2534   |   0      |
| Table 3 paper causal DRL_frozen                | computation rate | -0.02905  | -0.03042  | -0.02769  |   0      |
| Table 3 paper causal DRL_learn                 | p95 delay        |  0.1888   |  0.1605   |  0.218    |   0      |
| Table 3 paper causal DRL_learn                 | mean delay       |  0.2073   |  0.1822   |  0.2328   |   0      |
| Table 3 paper causal DRL_learn                 | mean backlog     |  0.2218   |  0.1964   |  0.2477   |   0      |
| Table 3 paper causal DRL_learn                 | computation rate | -0.02773  | -0.02913  | -0.02647  |   0      |
| headline (S1b-4 median, causal, ST, 23 traces) | p95 delay        |  0.2309   |  0.1059   |  0.3829   |   0      |
| headline (S1b-4 median, causal, ST, 23 traces) | mean delay       |  0.2946   |  0.2      |  0.4234   |   0      |
| headline (S1b-4 median, causal, ST, 23 traces) | mean backlog     |  0.319    |  0.224    |  0.4579   |   0      |
| headline (S1b-4 median, causal, ST, 23 traces) | computation rate | -0.02786  | -0.03542  | -0.01385  |   0      |
| Table 4 d released causal                      | p95 delay        |  0.111    |  0.05743  |  0.1692   |   0      |
| Table 4 d released causal                      | mean delay       |  0.07834  |  0.03411  |  0.1283   |   0.0002 |
| Table 4 d released causal                      | mean backlog     |  0.08046  |  0.03285  |  0.1313   |   0.0002 |
| Table 4 d released causal                      | computation rate | -0.002102 | -0.005294 |  0.001733 |   0.2286 |
| Table 4 d released genie                       | p95 delay        |  0.1189   |  0.004145 |  0.2076   |   0.0428 |
| Table 4 d released genie                       | mean delay       |  0.1091   |  0.001229 |  0.1921   |   0.0482 |
| Table 4 d released genie                       | mean backlog     |  0.1136   |  0.002286 |  0.1998   |   0.0462 |
| Table 4 d released genie                       | computation rate | -0.005922 | -0.01151  | -0.00167  |   0      |
| Table 4 d paper causal                         | p95 delay        |  0.1154   |  0.05449  |  0.177    |   0      |
| Table 4 d paper causal                         | mean delay       |  0.08333  |  0.03272  |  0.1376   |   0.0006 |
| Table 4 d paper causal                         | mean backlog     |  0.08469  |  0.03277  |  0.1409   |   0      |
| Table 4 d paper causal                         | computation rate | -0.002596 | -0.006042 |  0.001161 |   0.145  |

**Sign flips vs p95:** none

## B4. Session-level bootstrap

| env               | session                                       | test                                                                                                                   |   n_traces |
|:------------------|:----------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------|-----------:|
| E1_Verizon_walk   | Verizon-DEFAULT-ELDERB-2021-01-07             | S21MN_UL_ELDERBERRY_374_r15656, S21MN_UL_ELDERBERRY_374_r15657                                                         |          2 |
| E1_Verizon_walk   | Verizon-DEFAULT-S20UPM-2021-01-13             | S21MN_UL_S20UPM_r69, S21MN_UL_S20UPM_r70_s0, S21MN_UL_S20UPM_r70_s1, S21MN_UL_S20UPM_r70_s2, S21MN_UL_S20UPM_r77       |          5 |
| E1_Verizon_walk   | Verizon-DEFAULT-S20UPM-2021-01-21             | S21MN_UL_S20UPM_r331                                                                                                   |          1 |
| E3_TMoNSA_walk    | TMobile-NSALTE-S20UPM-2021-01-24              | S21MN_UL_S20UPM_r20075, S21MN_UL_S20UPM_r20076, S21MN_UL_S20UPM_r20077, S21MN_UL_S20UPM_r20085, S21MN_UL_S20UPM_r20086 |          5 |
| E4_private_static | private 5G-ICE-privateNSAFR1-robot-2025-08-28 | TGX_UL_r1, TGX_UL_r10, TGX_UL_r2, TGX_UL_r3, TGX_UL_r4, TGX_UL_r5, TGX_UL_r6, TGX_UL_r7, TGX_UL_r8, TGX_UL_r9          |         10 |

Walking sessions: 4

| quantity               | resampling                        |    est |      lo |     hi |   p_boot |
|:-----------------------|:----------------------------------|-------:|--------:|-------:|---------:|
| d released causal      | env-trace-seed (paper)            | 0.111  | 0.05851 | 0.1694 |   0      |
| d released causal      | session-trace-seed (primary)      | 0.111  | 0.05134 | 0.1837 |   0.0006 |
| d released causal      | env-stratified session-trace-seed | 0.111  | 0.05351 | 0.1721 |   0.0002 |
| d paper causal         | env-trace-seed (paper)            | 0.1154 | 0.05437 | 0.1779 |   0      |
| d paper causal         | session-trace-seed (primary)      | 0.1154 | 0.05967 | 0.1914 |   0      |
| d paper causal         | env-stratified session-trace-seed | 0.1154 | 0.06009 | 0.1662 |   0      |
| headline Δ (23 traces) | env-trace-seed (paper)            | 0.2309 | 0.1056  | 0.3815 |   0      |
| headline Δ (23 traces) | session-trace-seed (primary)      | 0.2309 | 0.1282  | 0.3831 |   0      |
| headline Δ (23 traces) | env-stratified session-trace-seed | 0.2309 | 0.1907  | 0.2747 |   0      |

Leave-one-session-out (d point estimate):

| config   | dropped                           |       d |   n_traces |
|:---------|:----------------------------------|--------:|-----------:|
| released | TMobile-NSALTE-S20UPM-2021-01-24  | 0.1175  |          8 |
| released | Verizon-DEFAULT-ELDERB-2021-01-07 | 0.09601 |         11 |
| released | Verizon-DEFAULT-S20UPM-2021-01-13 | 0.1172  |          8 |
| released | Verizon-DEFAULT-S20UPM-2021-01-21 | 0.1164  |         12 |
| paper    | TMobile-NSALTE-S20UPM-2021-01-24  | 0.1394  |          8 |
| paper    | Verizon-DEFAULT-ELDERB-2021-01-07 | 0.1021  |         11 |
| paper    | Verizon-DEFAULT-S20UPM-2021-01-13 | 0.1025  |          8 |
| paper    | Verizon-DEFAULT-S20UPM-2021-01-21 | 0.1204  |         12 |

LOSO range: paper: [+10.21, +13.94] pp; released: [+9.60, +11.75] pp

**Reading rule:** ≥ 4 phiên và CI theo phiên của d không chứa 0 → C2 giữ, in cả hai CI

## B6. Test-segment length

| env               |   count |   min |   median |   max |
|:------------------|--------:|------:|---------:|------:|
| E1_Verizon_walk   |       8 |   105 |      462 |   519 |
| E3_TMoNSA_walk    |       5 |   403 |      431 |   447 |
| E4_private_static |      10 |   119 |      119 |   119 |

| test                           | env               |   test_segment_len |   evaluated_frames |   delay_samples |
|:-------------------------------|:------------------|-------------------:|-------------------:|----------------:|
| S21MN_UL_S20UPM_r69            | E1_Verizon_walk   |                492 |                491 |            4910 |
| S21MN_UL_S20UPM_r70_s0         | E1_Verizon_walk   |                106 |                105 |            1050 |
| S21MN_UL_S20UPM_r70_s1         | E1_Verizon_walk   |                210 |                209 |            2090 |
| S21MN_UL_S20UPM_r70_s2         | E1_Verizon_walk   |                134 |                133 |            1330 |
| S21MN_UL_S20UPM_r77            | E1_Verizon_walk   |                454 |                453 |            4530 |
| S21MN_UL_S20UPM_r331           | E1_Verizon_walk   |                472 |                471 |            4710 |
| S21MN_UL_S20UPM_r20075         | E3_TMoNSA_walk    |                434 |                433 |            4330 |
| S21MN_UL_S20UPM_r20076         | E3_TMoNSA_walk    |                418 |                417 |            4170 |
| S21MN_UL_S20UPM_r20077         | E3_TMoNSA_walk    |                404 |                403 |            4030 |
| S21MN_UL_S20UPM_r20085         | E3_TMoNSA_walk    |                448 |                447 |            4470 |
| S21MN_UL_S20UPM_r20086         | E3_TMoNSA_walk    |                432 |                431 |            4310 |
| S21MN_UL_ELDERBERRY_374_r15656 | E1_Verizon_walk   |                520 |                519 |            5190 |
| S21MN_UL_ELDERBERRY_374_r15657 | E1_Verizon_walk   |                520 |                519 |            5190 |
| TGX_UL_r1                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r2                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r3                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r4                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r5                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r6                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r7                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r8                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r9                      | E4_private_static |                120 |                119 |            1190 |
| TGX_UL_r10                     | E4_private_static |                120 |                119 |            1190 |

