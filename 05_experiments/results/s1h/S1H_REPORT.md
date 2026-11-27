# S1h: K2 with the 'paper' actor (prereg v1.11)

Pipeline check (released actor, S21MN_UL_ELDERBERRY_374_r15656, seed 0, causal, T) vs S1b-6: 2 rows, max |Δp95| = 0 s.
H2 rows recomputed in the S1h jobs vs S1b-6: 260 rows, max |Δp95| = 0 s.

Jobs: 260/260. Dynamic tier (E1 + E3), causal CSI, DRL frozen vs H2 on p95, d = Δ_T − Δ_S paired by (trace, seed); mean over traces of the mean over seeds; CI stratified bootstrap env → trace → seed, 10 000 resamples, S1b-6 seeds. One preregistered test (no Holm family).

**Preregistered reading (v1.11 H-3):** CI of d_paper excludes 0 (positive) → **"K2 holds under both training settings"**; report both values.

| actor | traces | seeds | Δ_T (%) | Δ_S (%) | d = T − S (pp) | p boot |
|---|---|---|---|---|---|---|
| paper (S1h) | 13 | 10 | +33.96 [+25.85; +40.57] | +22.42 [+15.52; +32.09] | +11.54 [+5.48; +17.86] | 0.0000 |
| released (S1b-6) | 13 | 10 | +32.88 [+24.46; +40.00] | +21.78 [+16.32; +29.64] | +11.10 [+5.79; +16.88] | 0.0000 |

Descriptive (not preregistered as a test): d_paper − d_released paired by (trace, seed) = +0.44 pp [-3.59; +3.41].

## By environment (mean over traces of the mean over seeds; descriptive)

| actor | env | Δ_T (%) | Δ_S (%) | d (pp) |
|---|---|---|---|---|
| paper | E1_Verizon_walk | +31.74 | +17.80 | +13.94 |
| paper | E3_TMoNSA_walk | +37.52 | +29.80 | +7.72 |
| released | E1_Verizon_walk | +29.62 | +17.87 | +11.75 |
| released | E3_TMoNSA_walk | +38.11 | +28.04 | +10.08 |

## A2/A3 K trajectories (S1g JSON, DECISIONS_S2g §3 fix 1; descriptive, no run)

K = mean over 1 000-frame blocks. `frames on final K` = frames since the start of the final constant plateau (block resolution).

| arm   |   N |   seed |   K_1k |   K_10k |   K_20k |   K_30k |   K_min_block |   plateau_start_frame |   frames_on_final_K |   drop_last_5k |
|:------|----:|-------:|-------:|--------:|--------:|--------:|--------------:|----------------------:|--------------------:|---------------:|
| A2    |  10 |      0 |  10    |    9    |    2.52 |    2    |          2    |                 20000 |               10000 |           0    |
| A2    |  10 |      1 |  10    |    7    |    3    |    2    |          2    |                 27000 |                3000 |           1    |
| A2    |  10 |      2 |   9.9  |    4.82 |    3    |    2    |          2    |                 23000 |                7000 |           0    |
| A2    |  10 |      3 |  10    |    4.47 |    3    |    3    |          3    |                 11000 |               19000 |           0    |
| A2    |  10 |      4 |   9.38 |    3.25 |    3    |    2    |          2    |                 25000 |                5000 |           0.03 |
| A2    |  30 |      0 |  26.5  |   21    |   19    |   16    |         16    |                 27000 |                3000 |           3    |
| A2    |  30 |      1 |  24.22 |   20    |   18    |   14    |         14    |                 29000 |                1000 |           2.42 |
| A2    |  30 |      2 |  26.28 |   22    |   21    |   21    |         21    |                 19000 |               11000 |           0    |
| A2    |  30 |      3 |  26.12 |   19    |   17    |   16    |         16    |                 23000 |                7000 |           0    |
| A2    |  30 |      4 |  26.21 |   20    |   19    |   19    |         19    |                 14000 |               16000 |           0    |
| A3    |  30 |      0 |  26.41 |   20    |   17    |   15.57 |         15.57 |                 29000 |                1000 |           1.43 |
| A3    |  30 |      1 |  25.67 |   21    |   20.26 |   19    |         19    |                 21000 |                9000 |           0    |
| A3    |  30 |      2 |  26.11 |   22    |   20    |   17.54 |         17.54 |                 29000 |                1000 |           1.46 |
| A3    |  30 |      3 |  24.7  |   19    |   19    |   17    |         17    |                 23000 |                7000 |           0    |
| A3    |  30 |      4 |  25.37 |   19    |   17    |   16    |         16    |                 26000 |                4000 |           1    |
